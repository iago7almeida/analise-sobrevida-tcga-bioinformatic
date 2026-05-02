"""
Configurações centralizadas do projeto.
Todas as constantes, paths e parâmetros ficam aqui.
"""

import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

# =============================================================================
# PATHS
# =============================================================================

PROJECT_ROOT = Path(__file__).resolve().parent.parent

DATA_DIR = PROJECT_ROOT / "data"
DATA_RAW_DIR = DATA_DIR / "raw"
DATA_PROCESSED_DIR = DATA_DIR / "processed"
DATA_CACHE_DIR = DATA_DIR / "cache"

OUTPUT_DIR = PROJECT_ROOT / "output"
FIGURES_DIR = OUTPUT_DIR / "figures"
REPORTS_DIR = OUTPUT_DIR / "reports"

# Garantir que os diretórios existam
for _dir in [DATA_RAW_DIR, DATA_PROCESSED_DIR, DATA_CACHE_DIR, FIGURES_DIR, REPORTS_DIR]:
    _dir.mkdir(parents=True, exist_ok=True)

# =============================================================================
# ESTUDO TCGA
# =============================================================================

# ID do estudo no cBioPortal
# Trocar este valor para analisar outro tipo de câncer:
#   - "gbm_tcga_pan_can_atlas_2018"  → Glioblastoma
#   - "luad_tcga_pan_can_atlas_2018" → Pulmão (Adenocarcinoma)
#   - "coadread_tcga_pan_can_atlas_2018" → Colorretal
STUDY_ID = os.getenv("TCGA_STUDY_ID", "brca_tcga_pan_can_atlas_2018")

# Nome legível do estudo (para títulos de gráficos)
STUDY_DISPLAY_NAME = os.getenv(
    "TCGA_STUDY_NAME",
    "Carcinoma Invasivo de Mama (TCGA-BRCA)"
)

# =============================================================================
# GENES DE INTERESSE
# =============================================================================

# Genes driver principais para análise
GENES_OF_INTEREST = [
    "TP53",     # Supressor tumoral — mais mutado em câncer de mama
    "PIK3CA",   # Oncogene — via PI3K/AKT
    "GATA3",    # Fator de transcrição — diferenciação luminal
    "ESR1",     # Receptor de estrogênio — alvo terapêutico
]

# Genes adicionais para análise expandida (opcional)
GENES_EXTENDED = [
    "CDH1",     # E-caderina — lobular
    "MAP3K1",   # MAPK pathway
    "PTEN",     # Supressor — via PI3K
    "KMT2C",    # Remodelação de cromatina (aka MLL3)
    "CBFB",     # Fator de transcrição
    "RUNX1",    # Fator de transcrição
]

# =============================================================================
# PARÂMETROS DE ANÁLISE
# =============================================================================

# Sobrevida
SURVIVAL_TIME_COL = "OS_MONTHS"
SURVIVAL_EVENT_COL = "EVENT"
SURVIVAL_STATUS_COL = "OS_STATUS"
DECEASED_PATTERN = "1:DECEASED"

# Limiares estatísticos
P_VALUE_THRESHOLD = 0.05
HAZARD_RATIO_SIGNIFICANT = 1.5
MIN_PATIENTS_PER_GROUP = 10

# Cox Regression
COX_PENALIZER = 0.1

# Random Forest
RF_N_ESTIMATORS = 100
RF_RANDOM_STATE = 42

# Risk Score (pesos para score customizado)
RISK_SCORE_WEIGHTS = {
    "EXP_TP53": 1.5,
    "EXP_ESR1": -0.8,
}

# =============================================================================
# CACHE
# =============================================================================

CACHE_ENABLED = True
CACHE_TTL_HOURS = 24 * 7  # 1 semana

# =============================================================================
# DASHBOARD
# =============================================================================

DASH_HOST = os.getenv("DASH_HOST", "127.0.0.1")
DASH_PORT = int(os.getenv("DASH_PORT", "8050"))
DASH_DEBUG = os.getenv("DASH_DEBUG", "True").lower() == "true"

# =============================================================================
# LOGGING
# =============================================================================

LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")
LOG_FORMAT = "%(asctime)s | %(name)-25s | %(levelname)-7s | %(message)s"
LOG_DATE_FORMAT = "%Y-%m-%d %H:%M:%S"

# =============================================================================
# cBioPortal API
# =============================================================================

CBIOPORTAL_BASE_URL = os.getenv(
    "CBIOPORTAL_URL",
    "https://www.cbioportal.org"
)
