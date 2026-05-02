"""Fixtures compartilhadas para testes."""
import pytest
import pandas as pd
import numpy as np
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))


@pytest.fixture
def sample_clinical():
    """DataFrame clínico de teste."""
    np.random.seed(42)
    n = 100
    return pd.DataFrame({
        "PATIENT_ID": [f"TCGA-XX-{i:04d}" for i in range(n)],
        "OS_STATUS": np.random.choice(["0:LIVING", "1:DECEASED"], n, p=[0.7, 0.3]),
        "OS_MONTHS": np.random.exponential(60, n),
        "AGE": np.random.normal(58, 12, n).astype(int),
        "SEX": "Female",
        "SUBTYPE": np.random.choice(["BRCA_LumA", "BRCA_LumB", "BRCA_Her2", "BRCA_Basal"], n),
        "AJCC_PATHOLOGIC_TUMOR_STAGE": np.random.choice(
            ["STAGE IA", "STAGE IIA", "STAGE IIB", "STAGE IIIA", "STAGE IV"], n
        ),
        "RACE": np.random.choice(["White", "Black or African American", "Asian"], n),
        "RADIATION_THERAPY": np.random.choice(["Yes", "No"], n),
    })


@pytest.fixture
def sample_mutations():
    """DataFrame de mutações de teste."""
    np.random.seed(42)
    records = []
    genes = ["TP53", "PIK3CA", "GATA3", "ESR1"]
    for i in range(200):
        records.append({
            "Hugo_Symbol": np.random.choice(genes),
            "Tumor_Sample_Barcode": f"TCGA-XX-{np.random.randint(0, 100):04d}-01",
            "Variant_Classification": "Missense_Mutation",
        })
    return pd.DataFrame(records)


@pytest.fixture
def sample_expression():
    """DataFrame de expressão de teste (formato largo)."""
    np.random.seed(42)
    genes = ["TP53", "PIK3CA", "GATA3", "ESR1"]
    data = {"Hugo_Symbol": genes, "Entrez_Gene_Id": [7157, 5290, 2625, 2099]}
    for i in range(100):
        data[f"TCGA-XX-{i:04d}-01"] = np.random.normal(0, 1, len(genes))
    return pd.DataFrame(data)


@pytest.fixture
def sample_master(sample_clinical):
    """DataFrame master de teste."""
    df = sample_clinical.copy()
    df["EVENT"] = df["OS_STATUS"].apply(lambda x: 1 if "DECEASED" in str(x) else 0)
    np.random.seed(42)
    df["MUT_TP53"] = np.random.choice([0, 1], len(df), p=[0.65, 0.35])
    df["MUT_PIK3CA"] = np.random.choice([0, 1], len(df), p=[0.7, 0.3])
    df["MUT_GATA3"] = np.random.choice([0, 1], len(df), p=[0.9, 0.1])
    df["MUT_ESR1"] = np.random.choice([0, 1], len(df), p=[0.95, 0.05])
    df["EXP_TP53"] = np.random.normal(0, 1, len(df))
    df["EXP_PIK3CA"] = np.random.normal(0, 1, len(df))
    df["EXP_GATA3"] = np.random.normal(0, 1, len(df))
    df["EXP_ESR1"] = np.random.normal(0, 1, len(df))
    df["STAGE_SIMPLIFICADO"] = df["AJCC_PATHOLOGIC_TUMOR_STAGE"].str.extract(r"(STAGE [IVX]+)").fillna("Desconhecido")
    return df
