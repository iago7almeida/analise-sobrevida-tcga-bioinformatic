"""Layout: Perfil Genômico."""
from dash import html, dcc


def layout(df_master=None):
    return html.Div([
        html.Div([
            html.H1("🧬 Perfil Genômico"),
            html.P("Correlações, co-ocorrência de mutações e impacto na expressão gênica"),
        ], className="page-header"),

        html.Div([
            html.Div([
                html.H3("Correlação entre Expressões Gênicas (Spearman)"),
                dcc.Graph(id="genomics-gene-corr", style={"height": "450px"}),
            ], className="chart-card"),
            html.Div([
                html.H3("Impacto das Mutações na Expressão"),
                html.P("Diferença de médias: mutado vs. selvagem", className="subtitle"),
                dcc.Graph(id="genomics-mut-impact", style={"height": "450px"}),
            ], className="chart-card"),
        ], className="grid-2"),

        html.Div([
            html.Div([
                html.H3("Matrizes de Correlação — Multimétodo"),
                dcc.Dropdown(
                    id="genomics-corr-method",
                    options=[
                        {"label": "Pearson", "value": "pearson"},
                        {"label": "Spearman", "value": "spearman"},
                        {"label": "Kendall", "value": "kendall"},
                    ],
                    value="spearman", clearable=False,
                    style={"width": "200px", "marginBottom": "16px"},
                ),
                dcc.Graph(id="genomics-full-corr", style={"height": "450px"}),
            ], className="chart-card"),
            html.Div([
                html.H3("Co-ocorrência de Mutações (Qui-Quadrado)"),
                html.Div(id="genomics-cooccurrence"),
            ], className="chart-card"),
        ], className="grid-2"),
    ])
