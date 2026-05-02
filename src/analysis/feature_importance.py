"""
Feature importance e modelos preditivos.
"""
import pandas as pd
import numpy as np
from typing import Dict
from sklearn.ensemble import RandomForestClassifier
from config.settings import RF_N_ESTIMATORS, RF_RANDOM_STATE, SURVIVAL_EVENT_COL
from src.utils.logger import get_logger

logger = get_logger(__name__)


class FeatureImportanceAnalyzer:
    def __init__(self, df: pd.DataFrame):
        self.df = df.copy()

    def random_forest_importance(self, extra_features: list = None) -> Dict:
        """Random Forest para ranking de importância de variáveis."""
        features = [c for c in self.df.columns if c.startswith(("MUT_", "EXP_"))]
        if extra_features:
            features += [f for f in extra_features if f in self.df.columns]
        features = list(set(features))

        X = self.df[features].copy().fillna(self.df[features].median())
        y = self.df[SURVIVAL_EVENT_COL]

        # Remover colunas constantes
        X = X.loc[:, X.nunique() > 1]

        rf = RandomForestClassifier(n_estimators=RF_N_ESTIMATORS, random_state=RF_RANDOM_STATE)
        rf.fit(X, y)

        importances = pd.Series(rf.feature_importances_, index=X.columns).sort_values(ascending=False)

        logger.info(f"✓ Random Forest: {len(X.columns)} features, accuracy={rf.score(X, y):.3f}")
        logger.info(f"  Top 5: {importances.head().to_dict()}")

        return {
            "importances": importances,
            "top_features": importances.head(15).to_dict(),
            "accuracy": float(rf.score(X, y)),
            "n_features": len(X.columns),
            "n_samples": len(X),
        }
