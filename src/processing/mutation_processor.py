"""
Processador de dados de mutação.
Cria matriz binária de mutações (0/1) por paciente e gene.
"""

import pandas as pd
import numpy as np
from typing import List

from config.settings import GENES_OF_INTEREST
from src.utils.logger import get_logger

logger = get_logger(__name__)


class MutationProcessor:
    """
    Processa dados brutos de mutação em matriz binária.

    Transforma o DataFrame longo de mutações (uma linha por mutação)
    em uma matriz paciente × gene com flags 0/1.
    """

    def __init__(self, genes: List[str] = None):
        self.genes = genes or GENES_OF_INTEREST

    def process(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Processa dados de mutação em matriz binária.

        Args:
            df: DataFrame bruto de mutações (formato longo)

        Returns:
            DataFrame com colunas MUT_<gene> (0/1), indexado por PATIENT_ID
        """
        logger.info(f"Processando mutações para {len(self.genes)} genes...")

        df = df.copy()

        # Identificar coluna do gene
        gene_col = self._find_gene_column(df)
        sample_col = self._find_sample_column(df)

        if gene_col is None or sample_col is None:
            logger.error("Colunas de gene ou amostra não encontradas.")
            return pd.DataFrame()

        # Filtrar genes de interesse
        df_filtered = df[df[gene_col].isin(self.genes)].copy()
        logger.info(
            f"  Mutações filtradas: {len(df_filtered)} de {len(df)} "
            f"({len(df_filtered)/len(df)*100:.1f}%)"
        )

        # Simplificar IDs TCGA (remover sufixo de amostra: -01, -02, etc.)
        df_filtered["PATIENT_ID"] = df_filtered[sample_col].str[:12]

        # Criar crosstab (contagem de mutações por paciente × gene)
        mut_matrix = pd.crosstab(
            df_filtered["PATIENT_ID"],
            df_filtered[gene_col],
        )

        # Converter para binário (0/1)
        mut_matrix = (mut_matrix > 0).astype(int)

        # Prefixar colunas com MUT_
        mut_matrix.columns = [f"MUT_{col}" for col in mut_matrix.columns]
        mut_matrix.index.name = "PATIENT_ID"

        # Garantir que todos os genes de interesse tenham coluna
        for gene in self.genes:
            col_name = f"MUT_{gene}"
            if col_name not in mut_matrix.columns:
                mut_matrix[col_name] = 0
                logger.info(f"  Gene {gene}: sem mutações encontradas → MUT_{gene} = 0")

        # Relatório
        for col in sorted(mut_matrix.columns):
            n_mut = mut_matrix[col].sum()
            pct = n_mut / len(mut_matrix) * 100
            logger.info(f"  {col}: {n_mut} pacientes ({pct:.1f}%)")

        logger.info(f"✓ Matriz de mutações: {mut_matrix.shape[0]} pacientes × {mut_matrix.shape[1]} genes")
        return mut_matrix.reset_index()

    @staticmethod
    def _find_gene_column(df: pd.DataFrame) -> str:
        """Encontra a coluna do símbolo do gene."""
        candidates = ["Hugo_Symbol", "hugo_symbol", "gene", "Gene", "entrezGeneId"]
        for col in candidates:
            if col in df.columns:
                return col
        return None

    @staticmethod
    def _find_sample_column(df: pd.DataFrame) -> str:
        """Encontra a coluna do ID da amostra."""
        candidates = [
            "Tumor_Sample_Barcode", "sampleId", "sample_id",
            "SAMPLE_ID", "tumor_sample_barcode",
        ]
        for col in candidates:
            if col in df.columns:
                return col
        return None
