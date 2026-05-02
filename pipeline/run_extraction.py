"""
Pipeline de extração de dados.
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.extraction.cbioportal_client import CBioPortalExtractor
from src.utils.logger import get_logger

logger = get_logger(__name__)


def run():
    """Executa a extração de dados."""
    extractor = CBioPortalExtractor()
    data = extractor.extract_all()
    return data


if __name__ == "__main__":
    run()
