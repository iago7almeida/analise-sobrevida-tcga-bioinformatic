"""
Módulo de análise de sobrevida.
Kaplan-Meier, Log-Rank, Cox Proportional Hazards.
"""

import pandas as pd
import numpy as np
from typing import Dict, List, Optional, Tuple

from lifelines import KaplanMeierFitter, CoxPHFitter
from lifelines.statistics import logrank_test

from config.settings import (
    SURVIVAL_TIME_COL,
    SURVIVAL_EVENT_COL,
    P_VALUE_THRESHOLD,
    MIN_PATIENTS_PER_GROUP,
    COX_PENALIZER,
)
from src.utils.logger import get_logger

logger = get_logger(__name__)


class SurvivalAnalyzer:
    """
    Análises de sobrevida: Kaplan-Meier, Log-Rank e Cox PH.

    Todas as análises retornam dicionários estruturados com
    resultados, prontos para uso no dashboard.
    """

    def __init__(self, df: pd.DataFrame):
        """
        Args:
            df: DataFrame master com colunas OS_MONTHS, EVENT e variáveis de interesse
        """
        self.df = df.copy()
        self.time_col = SURVIVAL_TIME_COL
        self.event_col = SURVIVAL_EVENT_COL

    # =========================================================================
    # KAPLAN-MEIER
    # =========================================================================

    def kaplan_meier(
        self,
        group_col: str,
        groups: Optional[List] = None,
    ) -> Dict:
        """
        Calcula curvas de Kaplan-Meier estratificadas por grupo.

        Args:
            group_col: Coluna para estratificar (ex: 'MUT_TP53', 'SUBTYPE')
            groups: Lista de valores da coluna para incluir. Se None, usa todos.

        Returns:
            Dict com:
                - 'curves': {grupo: DataFrame com timeline e survival}
                - 'medians': {grupo: sobrevida mediana}
                - 'n_patients': {grupo: contagem}
                - 'ci': {grupo: DataFrame com confidence intervals}
        """
        df = self.df.dropna(subset=[group_col, self.time_col, self.event_col])

        if groups is None:
            groups = sorted(df[group_col].unique())

        results = {
            "curves": {},
            "medians": {},
            "n_patients": {},
            "ci": {},
            "group_col": group_col,
        }

        kmf = KaplanMeierFitter()

        for group in groups:
            mask = df[group_col] == group
            group_data = df[mask]

            if len(group_data) < MIN_PATIENTS_PER_GROUP:
                logger.warning(
                    f"Grupo '{group}' tem apenas {len(group_data)} pacientes "
                    f"(mínimo: {MIN_PATIENTS_PER_GROUP}). Ignorando."
                )
                continue

            kmf.fit(
                durations=group_data[self.time_col],
                event_observed=group_data[self.event_col],
                label=str(group),
            )

            results["curves"][group] = kmf.survival_function_.reset_index()
            results["medians"][group] = kmf.median_survival_time_
            results["n_patients"][group] = len(group_data)
            results["ci"][group] = kmf.confidence_interval_survival_function_.reset_index()

        return results

    # =========================================================================
    # LOG-RANK TEST
    # =========================================================================

    def log_rank(
        self,
        group_col: str,
        group_a=None,
        group_b=None,
    ) -> Dict:
        """
        Teste Log-Rank para comparação de dois grupos.

        Args:
            group_col: Coluna de agrupamento
            group_a, group_b: Valores dos grupos a comparar.
                              Se None, usa os dois primeiros valores únicos.

        Returns:
            Dict com: test_statistic, p_value, significant
        """
        df = self.df.dropna(subset=[group_col, self.time_col, self.event_col])

        unique_vals = sorted(df[group_col].unique())
        if group_a is None:
            group_a = unique_vals[0]
        if group_b is None:
            group_b = unique_vals[1] if len(unique_vals) > 1 else unique_vals[0]

        mask_a = df[group_col] == group_a
        mask_b = df[group_col] == group_b

        result = logrank_test(
            df[mask_a][self.time_col],
            df[mask_b][self.time_col],
            event_observed_A=df[mask_a][self.event_col],
            event_observed_B=df[mask_b][self.event_col],
        )

        return {
            "test_statistic": result.test_statistic,
            "p_value": result.p_value,
            "significant": result.p_value < P_VALUE_THRESHOLD,
            "group_a": group_a,
            "group_b": group_b,
            "n_a": mask_a.sum(),
            "n_b": mask_b.sum(),
        }

    # =========================================================================
    # COX PROPORTIONAL HAZARDS
    # =========================================================================

    def cox_univariate(self, covariate: str) -> Dict:
        """
        Modelo de Cox univariado para uma covariável.

        Args:
            covariate: Nome da coluna (ex: 'MUT_TP53', 'AGE')

        Returns:
            Dict com: hazard_ratio, ci_lower, ci_upper, p_value, concordance
        """
        cols = [self.time_col, self.event_col, covariate]
        df = self.df[cols].dropna()

        if len(df) < MIN_PATIENTS_PER_GROUP * 2:
            return {"error": f"Dados insuficientes ({len(df)} registros)"}

        # Verificar variância
        if df[covariate].nunique() <= 1:
            return {"error": f"Sem variância em '{covariate}'"}

        cph = CoxPHFitter()
        try:
            cph.fit(df, duration_col=self.time_col, event_col=self.event_col)

            summary = cph.summary
            return {
                "covariate": covariate,
                "hazard_ratio": float(summary.loc[covariate, "exp(coef)"]),
                "ci_lower": float(summary.loc[covariate, "exp(coef) lower 95%"]),
                "ci_upper": float(summary.loc[covariate, "exp(coef) upper 95%"]),
                "p_value": float(summary.loc[covariate, "p"]),
                "concordance": float(cph.concordance_index_),
                "significant": float(summary.loc[covariate, "p"]) < P_VALUE_THRESHOLD,
                "n_patients": len(df),
                "n_events": int(df[self.event_col].sum()),
            }
        except Exception as e:
            return {"error": str(e), "covariate": covariate}

    def cox_multivariate(self, covariates: List[str]) -> Dict:
        """
        Modelo de Cox multivariado.

        Args:
            covariates: Lista de covariáveis

        Returns:
            Dict com: summary (DataFrame), concordance, coefficients
        """
        cols = [self.time_col, self.event_col] + covariates
        df = self.df[cols].dropna()

        # Remover colunas sem variância
        valid_cols = [c for c in covariates if df[c].nunique() > 1]
        removed = set(covariates) - set(valid_cols)
        if removed:
            logger.warning(f"Colunas sem variância removidas: {removed}")

        df = df[[self.time_col, self.event_col] + valid_cols]

        cph = CoxPHFitter()
        cph.fit(df, duration_col=self.time_col, event_col=self.event_col)

        summary = cph.summary.copy()
        summary["significant"] = summary["p"] < P_VALUE_THRESHOLD

        return {
            "summary": summary,
            "concordance": float(cph.concordance_index_),
            "n_patients": len(df),
            "n_events": int(df[self.event_col].sum()),
            "covariates": valid_cols,
        }

    def cox_penalized(
        self,
        covariates: List[str],
        penalizer: float = COX_PENALIZER,
    ) -> Dict:
        """
        Modelo de Cox com penalização L2 (Ridge).

        Útil quando há muitas covariáveis ou colinearidade.

        Args:
            covariates: Lista de covariáveis
            penalizer: Força da penalização

        Returns:
            Dict com resultados do modelo
        """
        cols = [self.time_col, self.event_col] + covariates
        df = self.df[cols].dropna()

        # Remover colunas sem variância
        valid_cols = [c for c in covariates if df[c].nunique() > 1]
        df = df[[self.time_col, self.event_col] + valid_cols]

        cph = CoxPHFitter(penalizer=penalizer)
        cph.fit(df, duration_col=self.time_col, event_col=self.event_col)

        return {
            "summary": cph.summary.copy(),
            "concordance": float(cph.concordance_index_),
            "n_patients": len(df),
            "penalizer": penalizer,
            "covariates": valid_cols,
        }

    # =========================================================================
    # SCREENING UNIVARIADO SISTEMÁTICO
    # =========================================================================

    def screening_univariate(
        self,
        prefixes: Tuple[str, ...] = ("MUT_", "EXP_"),
    ) -> pd.DataFrame:
        """
        Screening sistemático: Cox univariado para todas as variáveis.

        Args:
            prefixes: Tupla de prefixos de colunas para incluir

        Returns:
            DataFrame com resultados ordenados por p-value
        """
        features = [c for c in self.df.columns if c.startswith(prefixes)]
        results = []

        logger.info(f"Screening univariado: {len(features)} features...")

        for f in features:
            result = self.cox_univariate(f)
            if "error" not in result:
                results.append(result)

        if not results:
            logger.warning("Nenhum resultado significativo no screening.")
            return pd.DataFrame()

        df_results = pd.DataFrame(results)
        df_results = df_results.sort_values("p_value")

        n_sig = df_results["significant"].sum()
        logger.info(
            f"✓ Screening: {n_sig}/{len(df_results)} variáveis significativas "
            f"(p < {P_VALUE_THRESHOLD})"
        )

        return df_results

    # =========================================================================
    # TMB (Tumor Mutation Burden)
    # =========================================================================

    def tmb_analysis(self) -> Dict:
        """
        Análise de Carga Mutacional Tumoral.

        Calcula TMB e estratifica pacientes em Alto/Baixo.
        """
        mut_cols = [c for c in self.df.columns if c.startswith("MUT_")]

        if not mut_cols:
            return {"error": "Nenhuma coluna de mutação encontrada."}

        df = self.df.copy()
        df["TMB"] = df[mut_cols].sum(axis=1)

        # Categorizar por mediana
        median_tmb = df["TMB"].median()
        df["TMB_CAT"] = df["TMB"].apply(
            lambda x: "Alto" if x > median_tmb else "Baixo"
        )

        # Kaplan-Meier para TMB Alto vs Baixo
        km_results = SurvivalAnalyzer(df).kaplan_meier("TMB_CAT")

        # Log-Rank
        lr_results = SurvivalAnalyzer(df).log_rank("TMB_CAT", "Alto", "Baixo")

        return {
            "tmb_distribution": df["TMB"].describe().to_dict(),
            "tmb_median": float(median_tmb),
            "n_alto": int((df["TMB_CAT"] == "Alto").sum()),
            "n_baixo": int((df["TMB_CAT"] == "Baixo").sum()),
            "km_results": km_results,
            "logrank": lr_results,
        }
