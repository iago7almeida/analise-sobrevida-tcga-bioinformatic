"""Layout: Demografia Clínica."""
from dash import html, dcc


def layout(df_master=None):
    return html.Div([
        html.Div([
            html.H1("👥 Demografia Clínica"),
            html.P("Análise de variáveis demográficas e clínicas"),
        ], className="page-header"),

        html.Div([
            html.Div([
                html.H3("Idade vs. Sobrevida"),
                dcc.Graph(id="demo-age-scatter", style={"height": "400px"}),
            ], className="chart-card"),
            html.Div([
                html.H3("Sobrevida por Estágio"),
                dcc.Graph(id="demo-stage-box", style={"height": "400px"}),
            ], className="chart-card"),
        ], className="grid-2"),

        html.Div([
            html.Div([
                html.H3("Sobrevida por Raça"),
                dcc.Graph(id="demo-race-box", style={"height": "400px"}),
            ], className="chart-card"),
            html.Div([
                html.H3("Idade por Estágio"),
                dcc.Graph(id="demo-age-stage", style={"height": "400px"}),
            ], className="chart-card"),
        ], className="grid-2"),
    ])
