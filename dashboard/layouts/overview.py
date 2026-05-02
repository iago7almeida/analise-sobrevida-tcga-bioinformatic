"""Layout: Visão Geral / KPIs."""
from dash import html, dcc
import dash_bootstrap_components as dbc


def create_kpi_card(label, value, detail="", accent="#3b82f6"):
    return html.Div([
        html.Div(label, className="kpi-label"),
        html.Div(str(value), className="kpi-value"),
        html.Div(detail, className="kpi-detail"),
    ], className="kpi-card fade-in", style={"--accent": accent})


def layout(df_master=None):
    if df_master is None:
        return html.Div("Carregando dados...", className="main-content")

    n_patients = len(df_master)
    n_events = int(df_master.get("EVENT", 0).sum()) if "EVENT" in df_master.columns else 0
    event_rate = n_events / n_patients * 100 if n_patients > 0 else 0
    median_surv = df_master["OS_MONTHS"].median() if "OS_MONTHS" in df_master.columns else 0
    mut_cols = [c for c in df_master.columns if c.startswith("MUT_")]
    most_mutated = ""
    if mut_cols:
        mut_counts = {c: df_master[c].sum() for c in mut_cols}
        most_mutated = max(mut_counts, key=mut_counts.get).replace("MUT_", "")

    age_mean = df_master["AGE"].mean() if "AGE" in df_master.columns else 0

    return html.Div([
        html.Div([
            html.H1("📊 Visão Geral do Estudo"),
            html.P("Panorama dos dados clínicos e genômicos — TCGA Breast Cancer"),
        ], className="page-header"),

        # KPIs
        html.Div([
            create_kpi_card("Pacientes", f"{n_patients:,}", "no dataset final", "#3b82f6"),
            create_kpi_card("Eventos (Óbitos)", f"{n_events}", f"{event_rate:.1f}% taxa de eventos", "#ef4444"),
            create_kpi_card("Sobrevida Mediana", f"{median_surv:.1f}", "meses", "#10b981"),
            create_kpi_card("Gene Mais Mutado", most_mutated, f"{mut_counts.get(f'MUT_{most_mutated}', 0):.0f} pacientes" if most_mutated else "", "#8b5cf6"),
            create_kpi_card("Idade Média", f"{age_mean:.1f}", "anos", "#f59e0b"),
        ], className="kpi-row"),

        # Charts
        html.Div([
            html.Div([
                html.H3("Distribuição de Subtipos Moleculares"),
                dcc.Graph(id="overview-subtype-chart"),
            ], className="chart-card"),
            html.Div([
                html.H3("Frequência de Mutações por Gene"),
                dcc.Graph(id="overview-mutation-freq"),
            ], className="chart-card"),
        ], className="grid-2"),

        html.Div([
            html.Div([
                html.H3("Distribuição de Idade"),
                dcc.Graph(id="overview-age-dist"),
            ], className="chart-card"),
            html.Div([
                html.H3("Distribuição por Estágio"),
                dcc.Graph(id="overview-stage-dist"),
            ], className="chart-card"),
        ], className="grid-2"),
    ])
