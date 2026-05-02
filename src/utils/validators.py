"""
Validadores de dados para garantir integridade do pipeline.
"""

import pandas as pd
import numpy as np
from src.utils.logger import get_logger

logger = get_logger(__name__)


def validate_clinical_data(df: pd.DataFrame) -> pd.DataFrame:
    """
    Valida dados clínicos essenciais.

    Verifica:
        - Presença de colunas obrigatórias
        - Tipos de dados corretos
        - Valores de OS_MONTHS positivos

    Args:
        df: DataFrame com dados clínicos

    Returns:
        DataFrame validado

    Raises:
        ValueError: Se colunas obrigatórias estão ausentes
    """
    required_cols = ["PATIENT_ID", "OS_MONTHS", "EVENT"]
    missing = [c for c in required_cols if c not in df.columns]

    if missing:
        raise ValueError(
            f"Colunas obrigatórias ausentes nos dados clínicos: {missing}"
        )

    # Verificar tipos
    if not pd.api.types.is_numeric_dtype(df["OS_MONTHS"]):
        logger.warning("OS_MONTHS não é numérico. Convertendo...")
        df["OS_MONTHS"] = pd.to_numeric(df["OS_MONTHS"], errors="coerce")

    if not pd.api.types.is_numeric_dtype(df["EVENT"]):
        logger.warning("EVENT não é numérico. Convertendo...")
        df["EVENT"] = pd.to_numeric(df["EVENT"], errors="coerce")

    # Verificar integridade
    n_null_time = df["OS_MONTHS"].isna().sum()
    n_negative_time = (df["OS_MONTHS"] <= 0).sum()
    n_null_event = df["EVENT"].isna().sum()

    if n_null_time > 0:
        logger.warning(f"{n_null_time} pacientes sem tempo de sobrevida.")
    if n_negative_time > 0:
        logger.warning(f"{n_negative_time} pacientes com tempo <= 0.")
    if n_null_event > 0:
        logger.warning(f"{n_null_event} pacientes sem status de evento.")

    logger.info(
        f"✓ Dados clínicos validados: {len(df)} pacientes, "
        f"{df['EVENT'].sum():.0f} eventos ({df['EVENT'].mean()*100:.1f}%)"
    )

    return df


def validate_mutation_matrix(df: pd.DataFrame) -> pd.DataFrame:
    """
    Valida matriz de mutações (flags binários).

    Args:
        df: DataFrame com colunas MUT_*

    Returns:
        DataFrame validado
    """
    mut_cols = [c for c in df.columns if c.startswith("MUT_")]

    if not mut_cols:
        logger.warning("Nenhuma coluna de mutação (MUT_*) encontrada.")
        return df

    # Verificar que são binários (0/1)
    for col in mut_cols:
        unique_vals = df[col].dropna().unique()
        if not set(unique_vals).issubset({0, 1, 0.0, 1.0}):
            logger.warning(
                f"Coluna {col} contém valores não-binários: {unique_vals}"
            )

    # Relatório
    for col in mut_cols:
        n_mut = df[col].sum()
        pct = n_mut / len(df) * 100
        logger.info(f"  {col}: {n_mut:.0f} mutações ({pct:.1f}%)")

    return df


def validate_expression_data(df: pd.DataFrame) -> pd.DataFrame:
    """
    Valida dados de expressão gênica.

    Args:
        df: DataFrame com colunas EXP_*

    Returns:
        DataFrame validado
    """
    exp_cols = [c for c in df.columns if c.startswith("EXP_")]

    if not exp_cols:
        logger.warning("Nenhuma coluna de expressão (EXP_*) encontrada.")
        return df

    for col in exp_cols:
        n_null = df[col].isna().sum()
        if n_null > 0:
            pct_null = n_null / len(df) * 100
            logger.info(f"  {col}: {n_null} nulos ({pct_null:.1f}%)")

    logger.info(f"✓ Dados de expressão validados: {len(exp_cols)} genes")

    return df


def validate_master_dataset(df: pd.DataFrame) -> dict:
    """
    Validação completa do dataset master para análise.

    Args:
        df: DataFrame master unificado

    Returns:
        Dicionário com métricas de qualidade
    """
    report = {
        "total_patients": len(df),
        "total_events": int(df.get("EVENT", pd.Series()).sum()),
        "event_rate": float(df.get("EVENT", pd.Series()).mean()) if "EVENT" in df.columns else 0,
        "mutation_columns": [c for c in df.columns if c.startswith("MUT_")],
        "expression_columns": [c for c in df.columns if c.startswith("EXP_")],
        "null_percentage": float(df.isnull().mean().mean() * 100),
        "columns": list(df.columns),
    }

    logger.info("=" * 60)
    logger.info("RELATÓRIO DE QUALIDADE DO DATASET MASTER")
    logger.info("=" * 60)
    logger.info(f"  Pacientes totais:     {report['total_patients']}")
    logger.info(f"  Eventos (óbitos):     {report['total_events']}")
    logger.info(f"  Taxa de eventos:      {report['event_rate']:.1%}")
    logger.info(f"  Colunas de mutação:   {len(report['mutation_columns'])}")
    logger.info(f"  Colunas de expressão: {len(report['expression_columns'])}")
    logger.info(f"  Nulos médios:         {report['null_percentage']:.1f}%")
    logger.info("=" * 60)

    return report
