"""
Merger de datasets.
Une dados clínicos, mutações e expressão em um único DataFrame master.
"""

import pandas as pd
from pathlib import Path
from typing import Optional

from config.settings import DATA_PROCESSED_DIR
from src.utils.logger import get_logger
from src.utils.validators import validate_master_dataset

logger = get_logger(__name__)


class DataMerger:
    """
    Combina dados clínicos, mutações e expressão em um DataFrame master.

    O merge é feito via PATIENT_ID usando left join para preservar
    todos os pacientes clínicos.
    """

    def merge(
        self,
        clinical: pd.DataFrame,
        mutations: pd.DataFrame,
        expression: pd.DataFrame,
        save: bool = True,
    ) -> pd.DataFrame:
        """
        Realiza o merge dos três datasets.

        Args:
            clinical: DataFrame de dados clínicos processados
            mutations: DataFrame de flags de mutação (MUT_*)
            expression: DataFrame de expressão gênica (EXP_*)
            save: Se True, salva o resultado em parquet

        Returns:
            DataFrame master unificado
        """
        logger.info("Unificando datasets...")
        logger.info(f"  Clínico:   {len(clinical)} pacientes")
        logger.info(f"  Mutações:  {len(mutations)} pacientes")
        logger.info(f"  Expressão: {len(expression)} pacientes")

        # Merge 1: Clínica + Mutações
        df = clinical.merge(mutations, on="PATIENT_ID", how="left")
        logger.info(f"  Após merge com mutações: {len(df)} linhas")

        # Merge 2: + Expressão
        df = df.merge(expression, on="PATIENT_ID", how="left")
        logger.info(f"  Após merge com expressão: {len(df)} linhas")

        # Preencher mutações vazias com 0 (sem mutação reportada)
        mut_cols = [c for c in df.columns if c.startswith("MUT_")]
        df[mut_cols] = df[mut_cols].fillna(0).astype(int)

        # Validar dataset master
        report = validate_master_dataset(df)

        # Salvar em parquet
        if save:
            self._save_master(df)

        return df

    def _save_master(self, df: pd.DataFrame) -> Path:
        """Salva o dataset master processado."""
        DATA_PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
        path = DATA_PROCESSED_DIR / "df_master.parquet"
        df.to_parquet(path, index=False)
        logger.info(f"✓ Dataset master salvo: {path}")
        return path

    @staticmethod
    def load_master(path: Optional[Path] = None) -> pd.DataFrame:
        """
        Carrega o dataset master processado.

        Args:
            path: Caminho do arquivo. Se None, usa o padrão.

        Returns:
            DataFrame master
        """
        if path is None:
            path = DATA_PROCESSED_DIR / "df_master.parquet"

        if not path.exists():
            raise FileNotFoundError(
                f"Dataset master não encontrado: {path}. "
                "Execute o pipeline de processamento primeiro."
            )

        df = pd.read_parquet(path)
        logger.info(f"✓ Dataset master carregado: {len(df)} pacientes de {path}")
        return df
