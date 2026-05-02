"""
Cliente para extração de dados do cBioPortal via API REST.

Suporta dois modos de operação:
1. API pybioportal (preferido) — dados retornam como DataFrames
2. Fallback local — lê arquivos TSV da pasta data/ (compatibilidade)

O modo é selecionado automaticamente: tenta API primeiro, se falhar usa local.
"""

import os
from pathlib import Path
from typing import List, Optional

import pandas as pd

from config.settings import (
    STUDY_ID,
    GENES_OF_INTEREST,
    DATA_RAW_DIR,
    DATA_DIR,
)
from src.extraction.cache_manager import CacheManager
from src.utils.logger import get_logger

logger = get_logger(__name__)


class CBioPortalExtractor:
    """
    Extrai dados clínicos, de mutação e expressão do cBioPortal.

    Tenta usar a API pybioportal primeiro. Se o pacote não estiver
    instalado ou a API estiver indisponível, faz fallback para
    leitura de arquivos locais.

    Atributos:
        study_id: ID do estudo no cBioPortal
        genes: Lista de genes de interesse
        cache: Gerenciador de cache
    """

    def __init__(
        self,
        study_id: str = STUDY_ID,
        genes: List[str] = None,
        cache: CacheManager = None,
    ):
        self.study_id = study_id
        self.genes = genes or GENES_OF_INTEREST
        self.cache = cache or CacheManager()
        self._api_available = self._check_api()

    def _check_api(self) -> bool:
        """Verifica se pybioportal está disponível."""
        try:
            import pybioportal  # noqa: F401
            logger.info("✓ pybioportal disponível — usando API cBioPortal")
            return True
        except ImportError:
            logger.info(
                "⚠ pybioportal não instalado — usando fallback local. "
                "Instale com: pip install pybioportal"
            )
            return False

    # =========================================================================
    # EXTRAÇÃO VIA API
    # =========================================================================

    def _extract_clinical_api(self) -> pd.DataFrame:
        """Extrai dados clínicos via API pybioportal."""
        import pybioportal as pbp

        cache_key = f"clinical_{self.study_id}"
        cached = self.cache.get(cache_key)
        if cached is not None:
            return cached

        logger.info(f"Extraindo dados clínicos do estudo {self.study_id}...")

        try:
            df = pbp.clinical_data.fetch_all_clinical_data_in_study(
                study_id=self.study_id,
                clinical_data_type="PATIENT",
            )
            # Pivotar de formato longo para largo
            if "clinicalAttributeId" in df.columns:
                df = df.pivot(
                    index="patientId",
                    columns="clinicalAttributeId",
                    values="value",
                ).reset_index()
                df = df.rename(columns={"patientId": "PATIENT_ID"})

            self.cache.set(cache_key, df)
            logger.info(f"✓ Dados clínicos: {len(df)} pacientes")
            return df

        except Exception as e:
            logger.error(f"Erro na API clínica: {e}")
            return pd.DataFrame()

    def _extract_mutations_api(self) -> pd.DataFrame:
        """Extrai dados de mutação via API pybioportal."""
        import pybioportal as pbp

        cache_key = f"mutations_{self.study_id}_{'_'.join(self.genes)}"
        cached = self.cache.get(cache_key)
        if cached is not None:
            return cached

        logger.info(f"Extraindo mutações para genes: {self.genes}...")

        try:
            # Obter o ID do perfil molecular de mutações
            mol_profile_id = f"{self.study_id}_mutations"

            # Obter lista de amostras
            sample_lists = pbp.sample_lists.get_all_sample_lists_in_study(
                study_id=self.study_id,
            )

            # Usar a lista de amostras que inclui mutações
            sample_list_id = None
            for _, row in sample_lists.iterrows():
                sid = row.get("sampleListId", "")
                if "sequenced" in str(sid).lower() or "all" in str(sid).lower():
                    sample_list_id = sid
                    break

            if sample_list_id is None:
                sample_list_id = sample_lists["sampleListId"].iloc[0]

            df = pbp.mutations.get_mutations_in_molecular_profile_by_sample_list_id(
                molecular_profile_id=mol_profile_id,
                sample_list_id=sample_list_id,
                entry_point_gene_symbols=self.genes,
            )

            self.cache.set(cache_key, df)
            logger.info(f"✓ Mutações: {len(df)} registros")
            return df

        except Exception as e:
            logger.error(f"Erro na API de mutações: {e}")
            return pd.DataFrame()

    def _extract_expression_api(self) -> pd.DataFrame:
        """Extrai dados de expressão gênica via API pybioportal."""
        import pybioportal as pbp

        cache_key = f"expression_{self.study_id}_{'_'.join(self.genes)}"
        cached = self.cache.get(cache_key)
        if cached is not None:
            return cached

        logger.info(f"Extraindo expressão gênica para genes: {self.genes}...")

        try:
            mol_profile_id = f"{self.study_id}_mrna_seq_v2_rsem_zscores_ref_all_samples"

            sample_lists = pbp.sample_lists.get_all_sample_lists_in_study(
                study_id=self.study_id,
            )
            sample_list_id = sample_lists["sampleListId"].iloc[0]

            df = pbp.molecular_data.get_all_molecular_data_in_molecular_profile_by_sample_list_id(
                molecular_profile_id=mol_profile_id,
                sample_list_id=sample_list_id,
                entry_point_gene_symbols=self.genes,
            )

            self.cache.set(cache_key, df)
            logger.info(f"✓ Expressão: {len(df)} registros")
            return df

        except Exception as e:
            logger.error(f"Erro na API de expressão: {e}")
            return pd.DataFrame()

    # =========================================================================
    # FALLBACK LOCAL (lê arquivos TSV)
    # =========================================================================

    def _find_data_dir(self) -> Path:
        """Encontra o diretório de dados (raw ou legado)."""
        # Primeiro tenta data/raw, depois data/ diretamente (legado)
        if (DATA_RAW_DIR / "data_clinical_patient.txt").exists():
            return DATA_RAW_DIR
        elif (DATA_DIR / "data_clinical_patient.txt").exists():
            return DATA_DIR
        else:
            raise FileNotFoundError(
                "Arquivos de dados não encontrados. "
                "Execute a extração via API ou coloque os arquivos em data/raw/"
            )

    def _extract_clinical_local(self) -> pd.DataFrame:
        """Lê dados clínicos de arquivo local."""
        data_dir = self._find_data_dir()
        path = data_dir / "data_clinical_patient.txt"
        logger.info(f"Lendo dados clínicos de: {path}")

        df = pd.read_csv(path, sep="\t", comment="#")
        logger.info(f"✓ Dados clínicos locais: {len(df)} pacientes")
        return df

    def _extract_mutations_local(self) -> pd.DataFrame:
        """Lê dados de mutação de arquivo local."""
        data_dir = self._find_data_dir()
        path = data_dir / "data_mutations.txt"
        logger.info(f"Lendo mutações de: {path}")

        df = pd.read_csv(path, sep="\t", comment="#", low_memory=False)
        logger.info(f"✓ Mutações locais: {len(df)} registros")
        return df

    def _extract_expression_local(self) -> pd.DataFrame:
        """Lê dados de expressão gênica de arquivo local."""
        data_dir = self._find_data_dir()

        # Tentar Z-scores primeiro, depois RSEM bruto
        for filename in [
            "data_mrna_seq_v2_rsem_zscores_ref_all_samples.txt",
            "data_mrna_seq_v2_rsem.txt",
        ]:
            path = data_dir / filename
            if path.exists():
                logger.info(f"Lendo expressão gênica de: {path}")
                df = pd.read_csv(path, sep="\t", comment="#")
                logger.info(f"✓ Expressão local: {len(df)} genes × {len(df.columns)-2} amostras")
                return df

        raise FileNotFoundError("Arquivos de expressão gênica não encontrados.")

    def _extract_clinical_sample_local(self) -> Optional[pd.DataFrame]:
        """Lê dados clínicos de amostra (opcional)."""
        data_dir = self._find_data_dir()
        path = data_dir / "data_clinical_sample.txt"
        if path.exists():
            return pd.read_csv(path, sep="\t", comment="#")
        return None

    # =========================================================================
    # INTERFACE PÚBLICA
    # =========================================================================

    def extract_clinical(self) -> pd.DataFrame:
        """
        Extrai dados clínicos (API ou local).

        Returns:
            DataFrame com dados clínicos dos pacientes
        """
        if self._api_available:
            df = self._extract_clinical_api()
            if not df.empty:
                return df
            logger.warning("API retornou vazio. Tentando fallback local...")

        return self._extract_clinical_local()

    def extract_mutations(self) -> pd.DataFrame:
        """
        Extrai dados de mutações (API ou local).

        Returns:
            DataFrame com dados de mutações
        """
        if self._api_available:
            df = self._extract_mutations_api()
            if not df.empty:
                return df
            logger.warning("API retornou vazio. Tentando fallback local...")

        return self._extract_mutations_local()

    def extract_expression(self) -> pd.DataFrame:
        """
        Extrai dados de expressão gênica (API ou local).

        Returns:
            DataFrame com dados de expressão
        """
        if self._api_available:
            df = self._extract_expression_api()
            if not df.empty:
                return df
            logger.warning("API retornou vazio. Tentando fallback local...")

        return self._extract_expression_local()

    def extract_all(self) -> dict:
        """
        Extrai todos os dados necessários.

        Returns:
            Dicionário com DataFrames: clinical, mutations, expression
        """
        logger.info("=" * 60)
        logger.info(f"EXTRAÇÃO DE DADOS — Estudo: {self.study_id}")
        logger.info(f"Genes: {self.genes}")
        logger.info(f"Modo: {'API cBioPortal' if self._api_available else 'Local (fallback)'}")
        logger.info("=" * 60)

        data = {
            "clinical": self.extract_clinical(),
            "mutations": self.extract_mutations(),
            "expression": self.extract_expression(),
        }

        # Tentar carregar sample data (opcional)
        if not self._api_available:
            try:
                data["clinical_sample"] = self._extract_clinical_sample_local()
            except Exception:
                data["clinical_sample"] = None

        total = sum(len(df) for df in data.values() if df is not None)
        logger.info(f"✓ Extração completa: {total} registros totais")

        return data
