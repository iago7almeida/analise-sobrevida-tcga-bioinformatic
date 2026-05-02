"""
Pipeline completo: Extração → Processamento → Análise.
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.extraction.cbioportal_client import CBioPortalExtractor
from src.processing.clinical_processor import ClinicalProcessor
from src.processing.mutation_processor import MutationProcessor
from src.processing.expression_processor import ExpressionProcessor
from src.processing.data_merger import DataMerger
from src.utils.logger import get_logger

logger = get_logger(__name__)


def run():
    """Executa pipeline completo de dados."""
    logger.info("=" * 60)
    logger.info("PIPELINE COMPLETO — INÍCIO")
    logger.info("=" * 60)

    # 1. Extração
    logger.info("\n[1/4] EXTRAÇÃO DE DADOS")
    extractor = CBioPortalExtractor()
    raw_data = extractor.extract_all()

    # 2. Processamento Clínico
    logger.info("\n[2/4] PROCESSAMENTO CLÍNICO")
    clinical = ClinicalProcessor().process(raw_data["clinical"])

    # 3. Processamento Genômico
    logger.info("\n[3/4] PROCESSAMENTO GENÔMICO")
    mutations = MutationProcessor().process(raw_data["mutations"])
    expression = ExpressionProcessor().process(raw_data["expression"])

    # 4. Merge
    logger.info("\n[4/4] MERGE E VALIDAÇÃO")
    df_master = DataMerger().merge(clinical, mutations, expression)

    logger.info("=" * 60)
    logger.info("PIPELINE COMPLETO — FIM")
    logger.info(f"Dataset master: {len(df_master)} pacientes, {len(df_master.columns)} colunas")
    logger.info("=" * 60)

    return df_master


if __name__ == "__main__":
    run()
