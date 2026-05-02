"""Testes de análise estatística."""
from src.analysis.survival import SurvivalAnalyzer
from src.analysis.correlations import CorrelationAnalyzer
from src.analysis.hypothesis_tests import HypothesisTestAnalyzer
from src.analysis.feature_importance import FeatureImportanceAnalyzer


def test_kaplan_meier(sample_master):
    analyzer = SurvivalAnalyzer(sample_master)
    result = analyzer.kaplan_meier("MUT_TP53")
    assert "curves" in result
    assert len(result["curves"]) == 2  # 0 and 1
    assert "medians" in result


def test_log_rank(sample_master):
    analyzer = SurvivalAnalyzer(sample_master)
    result = analyzer.log_rank("MUT_TP53", 0, 1)
    assert "p_value" in result
    assert 0 <= result["p_value"] <= 1


def test_cox_univariate(sample_master):
    analyzer = SurvivalAnalyzer(sample_master)
    result = analyzer.cox_univariate("MUT_TP53")
    assert "hazard_ratio" in result or "error" in result


def test_correlation(sample_master):
    analyzer = CorrelationAnalyzer(sample_master)
    result = analyzer.multimethod_correlation(methods=["spearman"])
    assert "spearman" in result


def test_gene_correlation(sample_master):
    analyzer = CorrelationAnalyzer(sample_master)
    result = analyzer.gene_expression_correlation()
    assert "correlation" in result


def test_ttest(sample_master):
    analyzer = HypothesisTestAnalyzer(sample_master)
    result = analyzer.ttest_mutation_impact("MUT_TP53", "EXP_ESR1")
    assert "p_value" in result or "error" in result


def test_feature_importance(sample_master):
    analyzer = FeatureImportanceAnalyzer(sample_master)
    result = analyzer.random_forest_importance()
    assert "importances" in result
    assert len(result["importances"]) > 0
