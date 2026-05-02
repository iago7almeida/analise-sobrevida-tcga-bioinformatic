"""
Processador de dados clínicos.
Limpa e transforma dados clínicos brutos do TCGA.
"""

import pandas as pd
import numpy as np

from config.settings import (
    SURVIVAL_TIME_COL,
    SURVIVAL_EVENT_COL,
    SURVIVAL_STATUS_COL,
    DECEASED_PATTERN,
)
from src.utils.logger import get_logger

logger = get_logger(__name__)


class ClinicalProcessor:
    """
    Processa dados clínicos do TCGA para análise de sobrevida.

    Responsabilidades:
        - Converter OS_STATUS para binário (EVENT)
        - Garantir tipos numéricos corretos
        - Remover pacientes sem dados de sobrevida
        - Simplificar estágios tumorais
    """

    def process(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Pipeline completo de processamento clínico.

        Args:
            df: DataFrame bruto de dados clínicos

        Returns:
            DataFrame limpo e processado
        """
        logger.info(f"Processando dados clínicos: {len(df)} pacientes...")

        df = df.copy()
        df = self._standardize_patient_id(df)
        df = self._create_event_column(df)
        df = self._convert_numeric_columns(df)
        df = self._remove_invalid_survival(df)
        df = self._simplify_stage(df)
        df = self._clean_categorical(df)

        logger.info(f"✓ Processamento clínico: {len(df)} pacientes válidos")
        return df

    def _standardize_patient_id(self, df: pd.DataFrame) -> pd.DataFrame:
        """Padroniza a coluna de ID do paciente."""
        if "PATIENT_ID" not in df.columns:
            # Tentar encontrar coluna equivalente
            for col in ["patientId", "patient_id", "PATIENT_ID"]:
                if col in df.columns:
                    df = df.rename(columns={col: "PATIENT_ID"})
                    break

        if "PATIENT_ID" not in df.columns:
            raise ValueError("Coluna PATIENT_ID não encontrada nos dados clínicos.")

        # Simplificar IDs TCGA (remover sufixos de amostra)
        df["PATIENT_ID"] = df["PATIENT_ID"].apply(
            lambda x: x[:12] if isinstance(x, str) and x.startswith("TCGA") else x
        )

        return df

    def _create_event_column(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Converte OS_STATUS para coluna binária EVENT.
        1 = Óbito, 0 = Vivo/Censurado
        """
        if SURVIVAL_STATUS_COL in df.columns:
            df[SURVIVAL_EVENT_COL] = df[SURVIVAL_STATUS_COL].apply(
                self._map_survival_status
            )
            n_events = df[SURVIVAL_EVENT_COL].sum()
            logger.info(
                f"  Eventos mapeados: {n_events:.0f} óbitos / "
                f"{len(df) - n_events:.0f} censurados"
            )
        elif SURVIVAL_EVENT_COL not in df.columns:
            logger.warning(
                f"Colunas {SURVIVAL_STATUS_COL} e {SURVIVAL_EVENT_COL} não encontradas."
            )

        return df

    @staticmethod
    def _map_survival_status(status) -> int:
        """Mapeia OS_STATUS para binário."""
        if pd.isna(status):
            return 0
        status_str = str(status).upper()
        if "DECEASED" in status_str or status_str.startswith("1:"):
            return 1
        return 0

    def _convert_numeric_columns(self, df: pd.DataFrame) -> pd.DataFrame:
        """Garante que colunas numéricas estão com tipo correto."""
        numeric_cols = [
            SURVIVAL_TIME_COL,
            "AGE",
            "DAYS_LAST_FOLLOWUP",
            "DAYS_TO_BIRTH",
            "WEIGHT",
            "OS_MONTHS",
            "DSS_MONTHS",
            "DFS_MONTHS",
            "PFS_MONTHS",
        ]

        for col in numeric_cols:
            if col in df.columns:
                df[col] = pd.to_numeric(df[col], errors="coerce")

        return df

    def _remove_invalid_survival(self, df: pd.DataFrame) -> pd.DataFrame:
        """Remove pacientes sem dados válidos de sobrevida."""
        initial = len(df)

        # Remover nulos em OS_MONTHS
        df = df.dropna(subset=[SURVIVAL_TIME_COL])

        # Remover tempos <= 0
        df = df[df[SURVIVAL_TIME_COL] > 0]

        removed = initial - len(df)
        if removed > 0:
            logger.info(f"  Removidos {removed} pacientes sem sobrevida válida")

        return df

    def _simplify_stage(self, df: pd.DataFrame) -> pd.DataFrame:
        """Simplifica estágios tumorais (STAGE I, II, III, IV)."""
        stage_col = "AJCC_PATHOLOGIC_TUMOR_STAGE"
        if stage_col in df.columns:
            df["STAGE_SIMPLIFICADO"] = (
                df[stage_col]
                .str.extract(r"(STAGE [IVX]+)", expand=False)
                .fillna("Desconhecido")
            )
            logger.info(f"  Estágios: {df['STAGE_SIMPLIFICADO'].value_counts().to_dict()}")
        return df

    def _clean_categorical(self, df: pd.DataFrame) -> pd.DataFrame:
        """Limpa variáveis categóricas comuns."""
        cat_cols = [
            "SEX", "RACE", "ETHNICITY", "SUBTYPE",
            "RADIATION_THERAPY", "HISTORY_NEOADJUVANT_TRTYN",
        ]
        for col in cat_cols:
            if col in df.columns:
                # Remover espaços e padronizar case
                df[col] = df[col].astype(str).str.strip()

        return df
