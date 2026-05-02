"""
Dashboard Principal — Análise de Sobrevida TCGA
Multi-page app com Dash + Plotly
"""
import sys
from pathlib import Path

# Adicionar raiz do projeto ao path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import dash
from dash import html, dcc, Input, Output
import dash_bootstrap_components as dbc
import plotly.graph_objects as go
import plotly.express as px

from config.settings import DASH_HOST, DASH_PORT, DASH_DEBUG, STUDY_DISPLAY_NAME
from src.processing.data_merger import DataMerger
from src.analysis.survival import SurvivalAnalyzer
from src.analysis.risk_models import RiskModelAnalyzer
from src.analysis.feature_importance import FeatureImportanceAnalyzer
from src.visualization.plotly_charts import create_km_chart, create_bar_chart
from src.visualization.theme import COLORS, COLOR_SEQUENCE, PLOTLY_LAYOUT

from dashboard.layouts import overview, survival, genomics, demographics, risk_model
from dashboard.callbacks import survival_callbacks, genomics_callbacks, demographics_callbacks


def create_app():
    """Cria e configura a aplicação Dash."""
    # Carregar dados
    try:
        df_master = DataMerger.load_master()
    except FileNotFoundError:
        print("⚠ Dataset master não encontrado. Execute primeiro:")
        print("  python main.py --process")
        sys.exit(1)

    # Inicializar app
    app = dash.Dash(
        __name__,
        suppress_callback_exceptions=True,
        external_stylesheets=[dbc.themes.BOOTSTRAP],
        title=f"Sobrevida TCGA — {STUDY_DISPLAY_NAME}",
        meta_tags=[{"name": "viewport", "content": "width=device-width, initial-scale=1"}],
    )

    # =========================================================================
    # LAYOUT PRINCIPAL
    # =========================================================================
    app.layout = html.Div([
        dcc.Store(id="page-store", data="overview"),
        dcc.Location(id="url", refresh=False),

        # Sidebar
        html.Div([
            html.Div([
                html.Span("🧬", className="icon"),
                html.Div([
                    html.H2("TCGA Sobrevida"),
                    html.P("Análise Genômica"),
                ]),
            ], className="sidebar-logo"),

            html.Div([
                html.Div([html.Span("📊", className="nav-icon"), "Visão Geral"],
                          className="nav-item active", id="nav-overview"),
                html.Div([html.Span("📈", className="nav-icon"), "Sobrevida"],
                          className="nav-item", id="nav-survival"),
                html.Div([html.Span("🧬", className="nav-icon"), "Genômica"],
                          className="nav-item", id="nav-genomics"),
                html.Div([html.Span("👥", className="nav-icon"), "Demografia"],
                          className="nav-item", id="nav-demographics"),
                html.Div([html.Span("⚡", className="nav-icon"), "Modelo de Risco"],
                          className="nav-item", id="nav-risk"),
            ]),
        ], className="sidebar"),

        # Main Content
        html.Div(id="page-content", className="main-content"),
    ])

    # =========================================================================
    # NAVEGAÇÃO
    # =========================================================================
    @app.callback(
        [Output("page-content", "children"),
         Output("page-store", "data"),
         Output("nav-overview", "className"),
         Output("nav-survival", "className"),
         Output("nav-genomics", "className"),
         Output("nav-demographics", "className"),
         Output("nav-risk", "className")],
        [Input("nav-overview", "n_clicks"),
         Input("nav-survival", "n_clicks"),
         Input("nav-genomics", "n_clicks"),
         Input("nav-demographics", "n_clicks"),
         Input("nav-risk", "n_clicks")],
        prevent_initial_call=False,
    )
    def navigate(n1, n2, n3, n4, n5):
        nav_ids = ["nav-overview", "nav-survival", "nav-genomics", "nav-demographics", "nav-risk"]

        ctx = dash.callback_context
        if not ctx.triggered or ctx.triggered[0]["prop_id"] == ".":
            active_id = "nav-overview"
        else:
            active_id = ctx.triggered[0]["prop_id"].split(".")[0]

        # Gerar classNames: "nav-item active" para o ativo, "nav-item" para os demais
        classes = ["nav-item active" if nid == active_id else "nav-item" for nid in nav_ids]

        pages = {
            "nav-overview": (overview.layout(df_master), "overview"),
            "nav-survival": (survival.layout(df_master), "survival"),
            "nav-genomics": (genomics.layout(df_master), "genomics"),
            "nav-demographics": (demographics.layout(df_master), "demographics"),
            "nav-risk": (risk_model.layout(df_master), "risk"),
        }
        content, store = pages.get(active_id, (overview.layout(df_master), "overview"))

        return [content, store] + classes

    # =========================================================================
    # OVERVIEW CHARTS (static on load)
    # =========================================================================
    @app.callback(
        [Output("overview-subtype-chart", "figure"),
         Output("overview-mutation-freq", "figure"),
         Output("overview-age-dist", "figure"),
         Output("overview-stage-dist", "figure")],
        Input("page-store", "data"),
    )
    def update_overview(page):
        # Subtype
        fig_sub = go.Figure()
        if "SUBTYPE" in df_master.columns:
            counts = df_master["SUBTYPE"].value_counts()
            fig_sub = go.Figure(go.Bar(
                x=counts.index, y=counts.values,
                marker=dict(color=COLOR_SEQUENCE[:len(counts)]),
            ))
            fig_sub.update_layout(**PLOTLY_LAYOUT, title="Subtipos Moleculares")

        # Mutation freq
        mut_cols = [c for c in df_master.columns if c.startswith("MUT_")]
        mut_counts = {c.replace("MUT_", ""): df_master[c].sum() for c in mut_cols}
        fig_mut = go.Figure(go.Bar(
            x=list(mut_counts.keys()), y=list(mut_counts.values()),
            marker=dict(color=COLOR_SEQUENCE[1]),
        ))
        fig_mut.update_layout(**PLOTLY_LAYOUT, title="Frequência de Mutações")

        # Age
        fig_age = go.Figure()
        if "AGE" in df_master.columns:
            fig_age = go.Figure(go.Histogram(
                x=df_master["AGE"].dropna(), nbinsx=30,
                marker=dict(color=COLOR_SEQUENCE[0], line=dict(width=0)),
            ))
            fig_age.update_layout(**PLOTLY_LAYOUT, title="Distribuição de Idade")

        # Stage
        fig_stage = go.Figure()
        if "STAGE_SIMPLIFICADO" in df_master.columns:
            counts = df_master["STAGE_SIMPLIFICADO"].value_counts()
            fig_stage = go.Figure(go.Bar(
                x=counts.index, y=counts.values,
                marker=dict(color=COLOR_SEQUENCE[2]),
            ))
            fig_stage.update_layout(**PLOTLY_LAYOUT, title="Distribuição por Estágio")

        return fig_sub, fig_mut, fig_age, fig_stage

    # =========================================================================
    # RISK MODEL CHARTS
    # =========================================================================
    @app.callback(
        [Output("risk-feature-importance", "figure"),
         Output("risk-km-score", "figure"),
         Output("risk-insight", "children")],
        Input("page-store", "data"),
    )
    def update_risk(page):
        # Feature Importance
        fi = FeatureImportanceAnalyzer(df_master)
        fi_result = fi.random_forest_importance(extra_features=["AGE"])
        fig_fi = create_bar_chart(
            fi_result["importances"].head(15),
            "Top 15 — Importância para Predição de Desfecho"
        )

        # Risk Score KM
        rm = RiskModelAnalyzer(df_master)
        df_risk = rm.compute_risk_score()
        sa = SurvivalAnalyzer(df_risk)
        km = sa.kaplan_meier("RISK_GROUP")
        lr = sa.log_rank("RISK_GROUP", "Alto Risco", "Baixo Risco")
        fig_km = create_km_chart(km, "Sobrevida — Score de Risco Genético", lr)

        # Insight
        top3 = list(fi_result["importances"].head(3).index)
        insight = html.Div([
            html.Strong("💡 Insight: "),
            f"As 3 variáveis mais preditivas do desfecho são: {', '.join(top3)}. ",
            f"O modelo Random Forest obteve accuracy de {fi_result['accuracy']:.1%} na classificação do evento. ",
            f"O score de risco genético customizado {'mostra' if lr.get('significant') else 'não mostra'} "
            f"diferença significativa entre os grupos (p = {lr.get('p_value', 1):.2e}).",
        ])
        return fig_fi, fig_km, insight

    # =========================================================================
    # REGISTRAR CALLBACKS DOS MÓDULOS
    # =========================================================================
    survival_callbacks.register(app, df_master)
    genomics_callbacks.register(app, df_master)
    demographics_callbacks.register(app, df_master)

    return app


if __name__ == "__main__":
    app = create_app()
    app.run(host=DASH_HOST, port=DASH_PORT, debug=DASH_DEBUG)
