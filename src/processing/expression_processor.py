"""
Processador de dados de expressão gênica.
Transpõe e normaliza dados de expressão para formato paciente × gene.
"""

import pandas as pd
import numpy as np
from typing import List

from config.settings import GENES_OF_INTEREST
from src.utils.logger import get_logger

logger = get_logger(__name__)


class ExpressionProcessor:
    """
    Processa dados de expressão gênica (RNA-Seq RSEM / Z-scores).

    Transforma o DataFrame gene × amostra em formato
    paciente × gene com prefixo EXP_.
    """

    def __init__(self, genes: List[str] = None):
        self.genes = genes or GENES_OF_INTEREST

    def process(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Processa dados de expressão gênica.

        Args:
            df: DataFrame bruto de expressão (genes nas linhas, amostras nas colunas)

        Returns:
            DataFrame com colunas EXP_<gene>, indexado por PATIENT_ID
        """
        logger.info(f"Processando expressão gênica para {len(self.genes)} genes...")

        df = df.copy()

        # Verificar formato — pode ser longo (API) ou largo (local)
        if self._is_long_format(df):
            return self._process_long_format(df)
        else:
            return self._process_wide_format(df)

    def _is_long_format(self, df: pd.DataFrame) -> bool:
        """Detecta se os dados estão em formato longo (API) ou largo (local)."""
        long_indicators = ["patientId", "sampleId", "value", "entrezGeneId"]
        return any(col in df.columns for col in long_indicators)

    def _process_long_format(self, df: pd.DataFrame) -> pd.DataFrame:
        """Processa dados de expressão em formato longo (API pybioportal)."""
        logger.info("  Formato detectado: longo (API)")

        # Identificar colunas
        gene_col = None
        for c in ["hugoGeneSymbol", "Hugo_Symbol", "gene"]:
            if c in df.columns:
                gene_col = c
                break

        patient_col = None
        for c in ["patientId", "sampleId"]:
            if c in df.columns:
                patient_col = c
                break

        value_col = None
        for c in ["value", "Value"]:
            if c in df.columns:
                value_col = c
                break

        if not all([gene_col, patient_col, value_col]):
            logger.error(f"Colunas não encontradas: gene={gene_col}, patient={patient_col}, value={value_col}")
            return pd.DataFrame()

        # Filtrar genes de interesse
        df_filtered = df[df[gene_col].isin(self.genes)]

        # Simplificar patient ID
        df_filtered = df_filtered.copy()
        df_filtered["PATIENT_ID"] = df_filtered[patient_col].str[:12]

        # Pivotar para formato largo
        df_pivot = df_filtered.pivot_table(
            index="PATIENT_ID",
            columns=gene_col,
            values=value_col,
            aggfunc="mean",  # Média caso haja duplicatas
        )

        df_pivot.columns = [f"EXP_{col}" for col in df_pivot.columns]
        return df_pivot.reset_index()

    def _process_wide_format(self, df: pd.DataFrame) -> pd.DataFrame:
        """Processa dados de expressão em formato largo (arquivo local)."""
        logger.info("  Formato detectado: largo (local)")

        # Identificar coluna do gene
        gene_col = "Hugo_Symbol"
        if gene_col not in df.columns:
            for c in df.columns:
                if "symbol" in c.lower() or "gene" in c.lower():
                    gene_col = c
                    break

        # Filtrar genes de interesse
        df_filtered = df[df[gene_col].isin(self.genes)].copy()

        if df_filtered.empty:
            logger.warning(f"Nenhum dos genes {self.genes} encontrado nos dados de expressão.")
            return pd.DataFrame()

        # Configurar índice
        df_filtered = df_filtered.set_index(gene_col)

        # Remover colunas não-amostra
        cols_to_drop = ["Entrez_Gene_Id", "entrez_gene_id", "Entrez_Gene_ID"]
        for col in cols_to_drop:
            if col in df_filtered.columns:
                df_filtered = df_filtered.drop(columns=[col])

        # Simplificar IDs TCGA nas colunas
        df_filtered.columns = [
            c[:12] if isinstance(c, str) and c.startswith("TCGA") else c
            for c in df_filtered.columns
        ]

        # Remover duplicatas de colunas (mesmo paciente, amostras diferentes)
        df_filtered = df_filtered.T.groupby(level=0).mean()

        # Renomear colunas com prefixo
        df_filtered.columns = [f"EXP_{col}" for col in df_filtered.columns]
        df_filtered.index.name = "PATIENT_ID"

        # Converter tipos
        for col in df_filtered.columns:
            df_filtered[col] = pd.to_numeric(df_filtered[col], errors="coerce")

        # Relatório
        for col in sorted(df_filtered.columns):
            n_valid = df_filtered[col].notna().sum()
            logger.info(
                f"  {col}: {n_valid} valores válidos, "
                f"média={df_filtered[col].mean():.2f}, "
                f"std={df_filtered[col].std():.2f}"
            )

        logger.info(
            f"✓ Expressão processada: {df_filtered.shape[0]} pacientes × "
            f"{df_filtered.shape[1]} genes"
        )

        return df_filtered.reset_index()
