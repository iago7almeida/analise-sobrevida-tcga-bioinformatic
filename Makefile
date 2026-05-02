.PHONY: setup process dashboard all clean test help

help: ## Mostrar ajuda
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | sort | awk 'BEGIN {FS = ":.*?## "}; {printf "\033[36m%-15s\033[0m %s\n", $$1, $$2}'

setup: ## Instalar dependências
	pip install -r requirements.txt

process: ## Executar pipeline de extração e processamento
	python main.py --process

dashboard: ## Iniciar dashboard interativo
	python main.py --dashboard

all: process dashboard ## Pipeline completo + dashboard

clean: ## Limpar cache e dados processados
	python main.py --clear-cache
	rm -rf data/processed/*.parquet

test: ## Rodar testes
	pytest tests/ -v --tb=short
