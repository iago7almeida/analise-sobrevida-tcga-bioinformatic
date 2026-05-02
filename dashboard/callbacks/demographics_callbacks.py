"""Callbacks de demografia."""
from dash import Input, Output
from src.visualization.plotly_charts import create_scatter, create_boxplot
from src.visualization.theme import COLOR_SEQUENCE


def register(app, df_master):

    @app.callback(
        [Output("demo-age-scatter", "figure"),
         Output("demo-stage-box", "figure"),
         Output("demo-race-box", "figure"),
         Output("demo-age-stage", "figure")],
        Input("page-store", "data"),
    )
    def update_demographics(_):
        import plotly.graph_objects as go

        # Age vs Survival
        color_col = "EVENT" if "EVENT" in df_master.columns else None
        fig1 = create_scatter(df_master, "AGE", "OS_MONTHS", color_col, "Idade vs. Tempo de Sobrevida") \
            if "AGE" in df_master.columns else go.Figure()

        # Stage boxplot
        fig2 = create_boxplot(df_master, "STAGE_SIMPLIFICADO", "OS_MONTHS", "Sobrevida por Estágio") \
            if "STAGE_SIMPLIFICADO" in df_master.columns else go.Figure()

        # Race boxplot
        fig3 = go.Figure()
        if "RACE" in df_master.columns:
            top_races = df_master["RACE"].value_counts().nlargest(4).index
            df_race = df_master[df_master["RACE"].isin(top_races)]
            fig3 = create_boxplot(df_race, "RACE", "OS_MONTHS", "Sobrevida por Raça")

        # Age by Stage
        fig4 = create_boxplot(df_master, "STAGE_SIMPLIFICADO", "AGE", "Idade por Estágio") \
            if "STAGE_SIMPLIFICADO" in df_master.columns else go.Figure()

        return fig1, fig2, fig3, fig4
