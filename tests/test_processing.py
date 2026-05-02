"""Testes de processamento de dados."""
from src.processing.clinical_processor import ClinicalProcessor
from src.processing.mutation_processor import MutationProcessor
from src.processing.expression_processor import ExpressionProcessor
from src.processing.data_merger import DataMerger


def test_clinical_processing(sample_clinical):
    processor = ClinicalProcessor()
    result = processor.process(sample_clinical)
    assert "EVENT" in result.columns
    assert "OS_MONTHS" in result.columns
    assert result["EVENT"].dtype in ["int64", "float64"]
    assert (result["OS_MONTHS"] > 0).all()
    assert len(result) > 0


def test_mutation_processing(sample_mutations):
    processor = MutationProcessor()
    result = processor.process(sample_mutations)
    assert "PATIENT_ID" in result.columns
    mut_cols = [c for c in result.columns if c.startswith("MUT_")]
    assert len(mut_cols) == 4
    assert result[mut_cols].isin([0, 1]).all().all()


def test_expression_processing(sample_expression):
    processor = ExpressionProcessor()
    result = processor.process(sample_expression)
    assert "PATIENT_ID" in result.columns
    exp_cols = [c for c in result.columns if c.startswith("EXP_")]
    assert len(exp_cols) == 4


def test_data_merge(sample_clinical, sample_mutations, sample_expression):
    clinical = ClinicalProcessor().process(sample_clinical)
    mutations = MutationProcessor().process(sample_mutations)
    expression = ExpressionProcessor().process(sample_expression)
    merger = DataMerger()
    result = merger.merge(clinical, mutations, expression, save=False)
    assert len(result) > 0
    assert "EVENT" in result.columns
    assert any(c.startswith("MUT_") for c in result.columns)
    assert any(c.startswith("EXP_") for c in result.columns)
