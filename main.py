#!/usr/bin/env python3
"""
Entrypoint principal — Análise de Sobrevida TCGA

Uso:
    python main.py --process              # Extrai e processa dados
    python main.py --dashboard            # Inicia dashboard (requer dados processados)
    python main.py --process --dashboard  # Pipeline completo + dashboard
    python main.py --clear-cache          # Limpa cache de API
"""

import sys
import argparse
from pathlib import Path

# Garantir que o diretório raiz está no path
sys.path.insert(0, str(Path(__file__).resolve().parent))


def main():
    parser = argparse.ArgumentParser(
        description="Análise de Sobrevida de Pacientes Oncológicos — TCGA",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=__doc__,
    )
    parser.add_argument("--process", action="store_true", help="Executar pipeline de extração e processamento")
    parser.add_argument("--dashboard", action="store_true", help="Iniciar dashboard interativo")
    parser.add_argument("--clear-cache", action="store_true", help="Limpar cache de dados")

    args = parser.parse_args()

    if not any([args.process, args.dashboard, args.clear_cache]):
        parser.print_help()
        return

    if args.clear_cache:
        from src.extraction.cache_manager import CacheManager
        cache = CacheManager()
        n = cache.clear()
        print(f"Cache limpo: {n} arquivos removidos.")

    if args.process:
        from pipeline.run_full_pipeline import run
        run()

    if args.dashboard:
        from dashboard.app import create_app
        app = create_app()
        from config.settings import DASH_HOST, DASH_PORT, DASH_DEBUG
        print(f"\n🚀 Dashboard disponível em: http://{DASH_HOST}:{DASH_PORT}")
        app.run(host=DASH_HOST, port=DASH_PORT, debug=DASH_DEBUG)


if __name__ == "__main__":
    main()
