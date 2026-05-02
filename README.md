# 🧬 Impacto de Mutações Genéticas na Sobrevida de Pacientes Oncológicos

[![Python 3.10+](https://img.shields.io/badge/Python-3.10+-3776AB?logo=python&logoColor=white)](https://python.org)
[![Dash](https://img.shields.io/badge/Dash-Plotly-119DFF?logo=plotly&logoColor=white)](https://dash.plotly.com)
[![TCGA](https://img.shields.io/badge/Data-TCGA%20PanCancer-green)](https://www.cbioportal.org)

## 📌 Visão Geral

Plataforma de análise de sobrevida que investiga a relação entre **mutações genéticas somáticas** e o prognóstico de pacientes com câncer, utilizando dados do **The Cancer Genome Atlas (TCGA) — PanCancer Atlas**.

O projeto inclui um **dashboard interativo** com storytelling visual, cobrindo análise de sobrevida (Kaplan-Meier, Cox PH), perfil genômico, demografia clínica e modelos preditivos de risco.

### ✨ Destaques

- 🌐 **Extração via API** — Dados do cBioPortal via `pybioportal` (escalável para qualquer câncer)
- 📊 **Dashboard Interativo** — 5 páginas com gráficos Plotly, filtros dinâmicos e dark mode premium
- 🧪 **Pipeline Modular** — Arquitetura em camadas (extração → processamento → análise → visualização)
- 📈 **Análise Estatística Completa** — KM, Log-Rank, Cox, Random Forest, correlações multi-método
- 🧬 **Multi-Câncer** — Trocar o tipo de câncer requer apenas uma variável de ambiente

## 🛠️ Tecnologias

| Camada | Tecnologia |
|:---|:---|
| **Linguagem** | Python 3.10+ |
| **Dashboard** | Dash + Plotly + Bootstrap |
| **Extração** | pybioportal (API cBioPortal) |
| **Análise** | lifelines, scipy, statsmodels, scikit-learn |
| **Dados** | pandas, numpy, pyarrow |

## 📁 Estrutura do Projeto

```
├── config/          # Configurações centralizadas
├── src/
│   ├── extraction/  # Extração de dados (API / local)
│   ├── processing/  # Limpeza e transformação
│   ├── analysis/    # Análises estatísticas
│   ├── visualization/ # Gráficos Plotly
│   └── utils/       # Logger, validadores
├── dashboard/       # App Dash multi-página
├── pipeline/        # Orquestração do pipeline
├── tests/           # Testes unitários
├── data/            # Dados (brutos, processados, cache)
├── main.py          # Entrypoint CLI
└── Makefile         # Comandos de conveniência
```

## 🚀 Como Executar

### 1. Setup

```bash
git clone https://github.com/iago7almeida/analise-sobrevida-tcga
cd analise-sobrevida-tcga
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
```

### 2. Processar Dados

```bash
# Processa dados (usa API ou arquivos locais como fallback)
python main.py --process
```

### 3. Dashboard

```bash
# Inicia dashboard interativo em http://localhost:8050
python main.py --dashboard
```

### Ou com Make

```bash
make setup      # Instalar dependências
make process    # Pipeline de dados
make dashboard  # Iniciar dashboard
make all        # Tudo junto
make test       # Rodar testes
```

## 📊 Análises Disponíveis

| Análise | Descrição |
|:---|:---|
| **Kaplan-Meier** | Curvas de sobrevida com IC 95% e filtros dinâmicos |
| **Log-Rank** | Comparação estatística entre grupos |
| **Cox PH** | Hazard ratios univariados e multivariados |
| **Correlações** | Pearson, Spearman, Kendall entre variáveis |
| **Random Forest** | Ranking de importância de features |
| **Risk Score** | Assinatura genética customizada de risco |
| **TMB** | Carga mutacional tumoral |

## 🔧 Configuração

Copie `.env.example` para `.env` e ajuste:

```bash
# Trocar câncer (ex: Glioblastoma)
TCGA_STUDY_ID=gbm_tcga_pan_can_atlas_2018

# Dashboard
DASH_PORT=8050
DASH_DEBUG=True
```

## 📜 Licença

Este projeto é de uso acadêmico. Dados TCGA são públicos e disponíveis via [cBioPortal](https://www.cbioportal.org/).
