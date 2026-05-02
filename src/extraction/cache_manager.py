"""
Gerenciador de cache para evitar requests repetidos à API.
Armazena respostas em formato Parquet para leitura eficiente.
"""

import hashlib
import time
from pathlib import Path
from typing import Optional

import pandas as pd

from config.settings import DATA_CACHE_DIR, CACHE_ENABLED, CACHE_TTL_HOURS
from src.utils.logger import get_logger

logger = get_logger(__name__)


class CacheManager:
    """
    Gerencia cache local de DataFrames em formato Parquet.

    Atributos:
        cache_dir: Diretório de cache
        ttl_seconds: Tempo de vida do cache em segundos
        enabled: Se o cache está habilitado
    """

    def __init__(
        self,
        cache_dir: Path = DATA_CACHE_DIR,
        ttl_hours: int = CACHE_TTL_HOURS,
        enabled: bool = CACHE_ENABLED,
    ):
        self.cache_dir = cache_dir
        self.cache_dir.mkdir(parents=True, exist_ok=True)
        self.ttl_seconds = ttl_hours * 3600
        self.enabled = enabled

    def _get_cache_path(self, key: str) -> Path:
        """Gera o path do arquivo de cache baseado na chave."""
        hashed = hashlib.md5(key.encode()).hexdigest()
        return self.cache_dir / f"{hashed}.parquet"

    def get(self, key: str) -> Optional[pd.DataFrame]:
        """
        Recupera dados do cache se existir e não estiver expirado.

        Args:
            key: Identificador único da query

        Returns:
            DataFrame se encontrado no cache, None caso contrário
        """
        if not self.enabled:
            return None

        cache_path = self._get_cache_path(key)

        if not cache_path.exists():
            return None

        # Verificar TTL
        age_seconds = time.time() - cache_path.stat().st_mtime
        if age_seconds > self.ttl_seconds:
            logger.info(f"Cache expirado para '{key}' (idade: {age_seconds/3600:.1f}h)")
            cache_path.unlink()
            return None

        try:
            df = pd.read_parquet(cache_path)
            logger.info(f"✓ Cache hit: '{key}' ({len(df)} registros)")
            return df
        except Exception as e:
            logger.warning(f"Erro ao ler cache '{key}': {e}")
            cache_path.unlink(missing_ok=True)
            return None

    def set(self, key: str, df: pd.DataFrame) -> None:
        """
        Salva DataFrame no cache.

        Args:
            key: Identificador único da query
            df: DataFrame para cachear
        """
        if not self.enabled or df is None or df.empty:
            return

        cache_path = self._get_cache_path(key)
        try:
            df.to_parquet(cache_path, index=False)
            logger.info(f"✓ Cache salvo: '{key}' ({len(df)} registros)")
        except Exception as e:
            logger.warning(f"Erro ao salvar cache '{key}': {e}")

    def clear(self) -> int:
        """
        Limpa todo o cache.

        Returns:
            Número de arquivos removidos
        """
        count = 0
        for f in self.cache_dir.glob("*.parquet"):
            f.unlink()
            count += 1
        logger.info(f"Cache limpo: {count} arquivos removidos")
        return count

    def stats(self) -> dict:
        """Retorna estatísticas do cache."""
        files = list(self.cache_dir.glob("*.parquet"))
        total_size = sum(f.stat().st_size for f in files)
        return {
            "files": len(files),
            "total_size_mb": total_size / (1024 * 1024),
            "cache_dir": str(self.cache_dir),
            "enabled": self.enabled,
            "ttl_hours": self.ttl_seconds / 3600,
        }
