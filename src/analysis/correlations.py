"""
Módulo de análise de correlações.
Pearson, Spearman, Kendall e correlações cruzadas mutação × expressão.
"""

import pandas as pd
import numpy as np
from typing import Dict, List, Optional

from scipy.stats import spearmanr

from config.settings import P_VALUE_THRESHOLD
from src.utils.logger import get_logger

logger = get_logger(__name__)


class CorrelationAnalyzer:
    """
    Análises de correlação entre variáveis clínicas, genômicas e de expressão.
    """

    def __init__(self, df: pd.DataFrame):
        self.df = df.copy()

    def multimethod_correlation(
        self,
        columns: Optional[List[str]] = None,
        methods: List[str] = None,
    ) -> Dict[str, pd.DataFrame]:
        """
        Calcula matrizes de correlação com múltiplos métodos.

        Args:
            columns: Colunas a incluir. Se None, usa colunas numéricas de interesse.
            methods: Métodos de correlação. Default: ['pearson', 'spearman', 'kendall']

        Returns:
            Dict com {método: DataFrame de correlação}
        """
        if methods is None:
            methods = ["pearson", "spearman", "kendall"]

        if columns is None:
            columns = self._select_numeric_columns()

        df_num = self.df[columns].dropna()
        results = {}

        for method in methods:
            corr = df_num.corr(method=method)
            results[method] = corr
            logger.info(f"  Correlação {method}: {corr.shape[0]}×{corr.shape[1]}")

        return results

    def gene_expression_correlation(
        self,
        genes: Optional[List[str]] = None,
    ) -> Dict:
        """
        Correlação de Spearman entre expressões gênicas.

        Args:
            genes: Lista de genes (sem prefixo EXP_). Se None, usa todos EXP_*.

        Returns:
            Dict com: correlation_matrix, p_value_matrix
        """
        if genes:
            exp_cols = [f"EXP_{g}" for g in genes]
        else:
            exp_cols = [c for c in self.df.columns if c.startswith("EXP_")]

        exp_cols = [c for c in exp_cols if c in self.df.columns]
        df_genes = self.df[exp_cols].dropna()

        if df_genes.empty:
            return {"error": "Sem dados de expressão disponíveis."}

        # Correlação com p-values
        n = len(exp_cols)
        corr_matrix = pd.DataFrame(np.zeros((n, n)), index=exp_cols, columns=exp_cols)
        pval_matrix = pd.DataFrame(np.ones((n, n)), index=exp_cols, columns=exp_cols)

        for i in range(n):
            for j in range(i, n):
                if i == j:
                    corr_matrix.iloc[i, j] = 1.0
                    pval_matrix.iloc[i, j] = 0.0
                else:
                    corr, pval = spearmanr(df_genes.iloc[:, i], df_genes.iloc[:, j])
                    corr_matrix.iloc[i, j] = corr
                    corr_matrix.iloc[j, i] = corr
                    pval_matrix.iloc[i, j] = pval
                    pval_matrix.iloc[j, i] = pval

        return {
            "correlation": corr_matrix,
            "p_values": pval_matrix,
            "n_samples": len(df_genes),
        }

    def mutation_expression_impact(self) -> pd.DataFrame:
        """
        Cruzamento: impacto de cada mutação nos níveis de expressão.

        Calcula a diferença de médias (mutado vs selvagem) para cada par
        mutação × expressão.

        Returns:
            DataFrame com colunas: mutation, expression, diff_mean, n_mutated, n_wildtype
        """
        mut_cols = [c for c in self.df.columns if c.startswith("MUT_")]
        exp_cols = [c for c in self.df.columns if c.startswith("EXP_")]

        results = []

        for mut in mut_cols:
            for exp in exp_cols:
                g1 = self.df[self.df[mut] == 1][exp].dropna()
                g0 = self.df[self.df[mut] == 0][exp].dropna()

                if len(g1) > 5 and len(g0) > 5:
                    diff = g1.mean() - g0.mean()
                    results.append({
                        "mutation": mut,
                        "expression": exp,
                        "diff_mean": diff,
                        "mean_mutated": g1.mean(),
                        "mean_wildtype": g0.mean(),
                        "n_mutated": len(g1),
                        "n_wildtype": len(g0),
                    })

        df_result = pd.DataFrame(results)
        if not df_result.empty:
            logger.info(
                f"✓ Cruzamento mutação×expressão: {len(df_result)} pares analisados"
            )

        return df_result

    def _select_numeric_columns(self) -> List[str]:
        """Seleciona colunas numéricas de interesse."""
        priority = ["AGE", "OS_MONTHS"]
        exp_cols = sorted([c for c in self.df.columns if c.startswith("EXP_")])
        return [c for c in priority + exp_cols if c in self.df.columns]
