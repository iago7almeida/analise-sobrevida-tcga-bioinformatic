"""Layout: Modelo de Risco."""
from dash import html, dcc


def layout(df_master=None):
    return html.Div([
        html.Div([
            html.H1("⚡ Modelo de Risco"),
            html.P("Feature importance, risk score e modelo preditivo"),
        ], className="page-header"),

        html.Div([
            html.Div([
                html.H3("Importância das Variáveis (Random Forest)"),
                html.P("Ranking de features que melhor predizem o desfecho clínico", className="subtitle"),
                dcc.Graph(id="risk-feature-importance", style={"height": "500px"}),
            ], className="chart-card"),
            html.Div([
                html.H3("Curva KM — Score de Risco Customizado"),
                html.P("Estratificação por assinatura genética de risco", className="subtitle"),
                dcc.Graph(id="risk-km-score", style={"height": "500px"}),
            ], className="chart-card"),
        ], className="grid-2"),

        html.Div(id="risk-insight", className="insight-box"),
    ])
