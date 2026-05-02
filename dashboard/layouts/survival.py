"""Layout: Análise de Sobrevida."""
from dash import html, dcc


def layout(df_master=None):
    mut_cols = []
    cat_cols = []
    if df_master is not None:
        mut_cols = sorted([c for c in df_master.columns if c.startswith("MUT_")])
        cat_cols = ["SUBTYPE", "STAGE_SIMPLIFICADO", "RADIATION_THERAPY", "RACE"]
        cat_cols = [c for c in cat_cols if c in df_master.columns]

    gene_options = [{"label": c.replace("MUT_", ""), "value": c} for c in mut_cols]
    cat_options = [{"label": c, "value": c} for c in cat_cols]
    all_options = gene_options + cat_options

    return html.Div([
        html.Div([
            html.H1("📈 Análise de Sobrevida"),
            html.P("Curvas de Kaplan-Meier, teste Log-Rank e modelos de Cox"),
        ], className="page-header"),

        # Filters
        html.Div([
            html.Label("Estratificar por:"),
            dcc.Dropdown(
                id="survival-group-col",
                options=all_options,
                value="MUT_TP53" if "MUT_TP53" in mut_cols else (mut_cols[0] if mut_cols else None),
                clearable=False,
                style={"width": "250px"},
            ),
        ], className="filter-bar"),

        # KM Chart
        html.Div([
            html.H3("Curva de Kaplan-Meier"),
            html.P("Selecione uma variável para comparar grupos de sobrevida", className="subtitle"),
            dcc.Graph(id="survival-km-chart", style={"height": "500px"}),
        ], className="chart-card"),

        # Insight
        html.Div(id="survival-insight", className="insight-box"),

        # Cox
        html.Div([
            html.Div([
                html.H3("Modelo de Cox — Univariado"),
                html.Div(id="survival-cox-uni"),
            ], className="chart-card"),
            html.Div([
                html.H3("Modelo de Cox — Multivariado"),
                dcc.Graph(id="survival-cox-multi", style={"height": "400px"}),
            ], className="chart-card"),
        ], className="grid-2"),

        # Screening
        html.Div([
            html.H3("Screening Univariado — Todas as Variáveis"),
            html.P("Hazard Ratio e significância de cada feature individualmente", className="subtitle"),
            dcc.Graph(id="survival-screening"),
        ], className="chart-card"),
    ])
