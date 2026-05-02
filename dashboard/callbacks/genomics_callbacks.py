"""Callbacks de genômica."""
from dash import Input, Output, html
from src.analysis.correlations import CorrelationAnalyzer
from src.analysis.hypothesis_tests import HypothesisTestAnalyzer
from src.visualization.plotly_charts import create_correlation_heatmap, create_impact_heatmap


def register(app, df_master):
    corr_analyzer = CorrelationAnalyzer(df_master)
    hyp_analyzer = HypothesisTestAnalyzer(df_master)

    @app.callback(Output("genomics-gene-corr", "figure"), Input("genomics-corr-method", "value"))
    def update_gene_corr(_):
        result = corr_analyzer.gene_expression_correlation()
        if "error" in result:
            import plotly.graph_objects as go
            return go.Figure()
        return create_correlation_heatmap(result["correlation"], "Correlação Spearman — Expressão Gênica")

    @app.callback(Output("genomics-mut-impact", "figure"), Input("genomics-corr-method", "value"))
    def update_impact(_):
        impact = corr_analyzer.mutation_expression_impact()
        return create_impact_heatmap(impact, "Δ Média: Mutado vs. Selvagem")

    @app.callback(Output("genomics-full-corr", "figure"), Input("genomics-corr-method", "value"))
    def update_full_corr(method):
        results = corr_analyzer.multimethod_correlation(methods=[method])
        if method in results:
            return create_correlation_heatmap(results[method], f"Correlação — {method.capitalize()}")
        import plotly.graph_objects as go
        return go.Figure()

    @app.callback(Output("genomics-cooccurrence", "children"), Input("genomics-corr-method", "value"))
    def update_cooccurrence(_):
        mut_cols = sorted([c for c in df_master.columns if c.startswith("MUT_")])
        items = []
        for i in range(len(mut_cols)):
            for j in range(i + 1, len(mut_cols)):
                try:
                    res = hyp_analyzer.chi2_cooccurrence(mut_cols[i], mut_cols[j])
                    sig_class = "badge-success" if res["significant"] else "badge-info"
                    items.append(html.Div([
                        html.Span(f"{mut_cols[i]} × {mut_cols[j]}: ",
                                  style={"fontWeight": "600", "color": "#f1f5f9"}),
                        html.Span(f"χ² = {res['chi2']:.2f}, p = {res['p_value']:.2e} ",
                                  style={"color": "#94a3b8"}),
                        html.Span("Sig." if res["significant"] else "N.S.", className=f"badge {sig_class}"),
                    ], style={"marginBottom": "12px"}))
                except Exception:
                    pass
        return items if items else "Sem dados de co-ocorrência."
