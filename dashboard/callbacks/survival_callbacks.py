"""Callbacks de sobrevida."""
from dash import Input, Output, html
import numpy as np
from src.analysis.survival import SurvivalAnalyzer
from src.visualization.plotly_charts import create_km_chart, create_forest_plot, create_bar_chart


def register(app, df_master):
    analyzer = SurvivalAnalyzer(df_master)

    @app.callback(
        [Output("survival-km-chart", "figure"),
         Output("survival-insight", "children")],
        Input("survival-group-col", "value"),
    )
    def update_km(group_col):
        if not group_col:
            import plotly.graph_objects as go
            return go.Figure(), "Selecione uma variável."

        km = analyzer.kaplan_meier(group_col)
        lr = analyzer.log_rank(group_col) if len(km.get("curves", {})) == 2 else None
        fig = create_km_chart(km, f"Sobrevida por {group_col}", lr)

        # Build insight
        parts = []
        for g, med in km.get("medians", {}).items():
            n = km["n_patients"].get(g, "?")
            if isinstance(med, (int, float)) and not np.isinf(med):
                parts.append(f"**{g}** (n={n}): mediana = {med:.1f} meses")
            else:
                parts.append(f"**{g}** (n={n}): mediana não alcançada")

        insight_text = " | ".join(parts)
        if lr:
            p = lr["p_value"]
            sig = "✓ Significativo" if lr["significant"] else "✗ Não significativo"
            insight_text += f" | Log-Rank p = {p:.2e} ({sig})"

        insight = html.Div([
            html.Strong("💡 Insight: "),
            insight_text,
        ])
        return fig, insight

    @app.callback(
        Output("survival-cox-uni", "children"),
        Input("survival-group-col", "value"),
    )
    def update_cox_uni(group_col):
        if not group_col:
            return "Selecione uma variável."
        result = analyzer.cox_univariate(group_col)
        if "error" in result:
            return f"Erro: {result['error']}"
        hr = result["hazard_ratio"]
        p = result["p_value"]
        ci = f"[{result['ci_lower']:.2f} – {result['ci_upper']:.2f}]"
        c_idx = result["concordance"]
        sig = "badge-success" if result["significant"] else "badge-danger"
        return html.Div([
            html.Div([
                html.Span("Hazard Ratio: ", style={"color": "#94a3b8"}),
                html.Span(f"{hr:.3f} {ci}", style={"fontWeight": "700", "fontSize": "18px"}),
            ], style={"marginBottom": "8px"}),
            html.Div([
                html.Span("p-value: ", style={"color": "#94a3b8"}),
                html.Span(f"{p:.2e}", style={"fontWeight": "600"}),
                html.Span(" " + ("Significativo" if result["significant"] else "Não significativo"),
                           className=f"badge {sig}", style={"marginLeft": "8px"}),
            ], style={"marginBottom": "8px"}),
            html.Div([
                html.Span("Concordância: ", style={"color": "#94a3b8"}),
                html.Span(f"{c_idx:.3f}"),
            ]),
        ])

    @app.callback(
        Output("survival-cox-multi", "figure"),
        Input("survival-group-col", "value"),
    )
    def update_cox_multi(_):
        import plotly.graph_objects as go
        mut_cols = [c for c in df_master.columns if c.startswith("MUT_")]
        covs = mut_cols + (["AGE"] if "AGE" in df_master.columns else [])
        try:
            result = analyzer.cox_multivariate(covs)
            return create_forest_plot(result["summary"], "Cox Multivariado — Forest Plot")
        except Exception:
            return go.Figure()

    @app.callback(
        Output("survival-screening", "figure"),
        Input("survival-group-col", "value"),
    )
    def update_screening(_):
        import plotly.graph_objects as go
        try:
            df_screen = analyzer.screening_univariate()
            if df_screen.empty:
                return go.Figure()
            sig = df_screen[df_screen["significant"]]
            if sig.empty:
                sig = df_screen.head(10)
            series = sig.set_index("covariate")["hazard_ratio"].head(15)
            return create_bar_chart(series, "Hazard Ratio — Features Significativas")
        except Exception:
            return go.Figure()
