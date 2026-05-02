"""
Modelos de risco: Risk Score customizado e regressões.
"""
import pandas as pd
import numpy as np
from typing import Dict
import statsmodels.api as sm
from config.settings import SURVIVAL_TIME_COL, SURVIVAL_EVENT_COL, RISK_SCORE_WEIGHTS
from src.utils.logger import get_logger

logger = get_logger(__name__)


class RiskModelAnalyzer:
    def __init__(self, df: pd.DataFrame):
        self.df = df.copy()

    def compute_risk_score(self, weights: Dict[str, float] = None) -> pd.DataFrame:
        """Calcula score de risco customizado."""
        weights = weights or RISK_SCORE_WEIGHTS
        df = self.df.copy()
        df["RISK_SCORE"] = sum(
            df[col].fillna(0) * w for col, w in weights.items() if col in df.columns
        )
        median = df["RISK_SCORE"].median()
        df["RISK_GROUP"] = df["RISK_SCORE"].apply(
            lambda x: "Alto Risco" if x > median else "Baixo Risco"
        )
        logger.info(f"Risk Score: Alto={int((df['RISK_GROUP']=='Alto Risco').sum())}, "
                     f"Baixo={int((df['RISK_GROUP']=='Baixo Risco').sum())}")
        return df

    def linear_regression(self, predictors: list, target: str = "OS_MONTHS") -> Dict:
        """Regressão linear: preditores → sobrevida."""
        valid = [p for p in predictors if p in self.df.columns]
        df = self.df[valid + [target]].dropna()
        X = sm.add_constant(df[valid])
        y = df[target]
        model = sm.OLS(y, X).fit()
        return {
            "r_squared": float(model.rsquared),
            "adj_r_squared": float(model.rsquared_adj),
            "f_pvalue": float(model.f_pvalue),
            "coefficients": model.params.to_dict(),
            "p_values": model.pvalues.to_dict(),
            "n_obs": int(model.nobs),
            "summary_text": str(model.summary()),
        }

    def mediation_analysis(self, mutation: str, expression: str) -> Dict:
        """Análise de mediação: Mutação → Expressão → Sobrevida."""
        df = self.df[[mutation, expression, SURVIVAL_TIME_COL, SURVIVAL_EVENT_COL]].dropna()
        # Path a: mutation -> expression
        X1 = sm.add_constant(df[mutation])
        model_a = sm.OLS(df[expression], X1).fit()
        # Path b: expression -> survival (linear)
        X2 = sm.add_constant(df[expression])
        model_b = sm.OLS(df[SURVIVAL_TIME_COL], X2).fit()
        return {
            "path_a_coef": float(model_a.params.get(mutation, 0)),
            "path_a_pval": float(model_a.pvalues.get(mutation, 1)),
            "path_b_coef": float(model_b.params.get(expression, 0)),
            "path_b_pval": float(model_b.pvalues.get(expression, 1)),
            "indirect_effect": float(
                model_a.params.get(mutation, 0) * model_b.params.get(expression, 0)
            ),
        }
