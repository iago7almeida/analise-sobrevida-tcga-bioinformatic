"""
Testes de hipóteses estatísticos.
T-test, Mann-Whitney U, ANOVA, Qui-Quadrado.
"""

import pandas as pd
import numpy as np
from typing import Dict, List
from scipy.stats import ttest_ind, mannwhitneyu, f_oneway, chi2_contingency
from config.settings import P_VALUE_THRESHOLD
from src.utils.logger import get_logger

logger = get_logger(__name__)


class HypothesisTestAnalyzer:
    def __init__(self, df: pd.DataFrame):
        self.df = df.copy()

    def ttest_mutation_impact(self, mutation_col: str, target_col: str) -> Dict:
        g_mut = self.df[self.df[mutation_col] == 1][target_col].dropna()
        g_wt = self.df[self.df[mutation_col] == 0][target_col].dropna()
        if len(g_mut) < 5 or len(g_wt) < 5:
            return {"error": "Grupos insuficientes"}
        stat, p = ttest_ind(g_mut, g_wt)
        return {
            "test": "t-test", "mutation": mutation_col, "target": target_col,
            "statistic": float(stat), "p_value": float(p),
            "significant": p < P_VALUE_THRESHOLD,
            "mean_mutated": float(g_mut.mean()), "mean_wildtype": float(g_wt.mean()),
            "n_mutated": len(g_mut), "n_wildtype": len(g_wt),
        }

    def mannwhitney_screening(self) -> pd.DataFrame:
        mut_cols = [c for c in self.df.columns if c.startswith("MUT_")]
        exp_cols = [c for c in self.df.columns if c.startswith("EXP_")]
        results = []
        for mut in mut_cols:
            for exp in exp_cols:
                g1 = self.df[self.df[mut] == 1][exp].dropna()
                g0 = self.df[self.df[mut] == 0][exp].dropna()
                if len(g1) > 5 and len(g0) > 5:
                    stat, p = mannwhitneyu(g1, g0, alternative="two-sided")
                    results.append({
                        "mutation": mut, "expression": exp,
                        "statistic": float(stat), "p_value": float(p),
                        "significant": p < P_VALUE_THRESHOLD,
                        "diff_mean": float(g1.mean() - g0.mean()),
                    })
        df_r = pd.DataFrame(results)
        return df_r.sort_values("p_value") if not df_r.empty else df_r

    def chi2_cooccurrence(self, gene_a: str, gene_b: str) -> Dict:
        table = pd.crosstab(self.df[gene_a], self.df[gene_b])
        chi2, p, dof, expected = chi2_contingency(table)
        return {
            "gene_a": gene_a, "gene_b": gene_b,
            "chi2": float(chi2), "p_value": float(p),
            "significant": p < P_VALUE_THRESHOLD,
            "contingency_table": table,
        }

    def anova_by_group(self, group_col: str, target_col: str) -> Dict:
        df = self.df.dropna(subset=[group_col, target_col])
        groups = [g[target_col].values for _, g in df.groupby(group_col) if len(g) >= 5]
        if len(groups) < 2:
            return {"error": "Menos de 2 grupos válidos."}
        stat, p = f_oneway(*groups)
        return {
            "group_col": group_col, "target_col": target_col,
            "f_statistic": float(stat), "p_value": float(p),
            "significant": p < P_VALUE_THRESHOLD, "n_groups": len(groups),
        }
