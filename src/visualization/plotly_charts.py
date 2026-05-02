"""
Funções de criação de gráficos Plotly interativos.
"""
import pandas as pd
import numpy as np
import plotly.graph_objects as go
import plotly.express as px
from typing import Dict, List, Optional
from src.visualization.theme import (
    COLORS, COLOR_SEQUENCE, MUTATION_COLORS,
    PLOTLY_LAYOUT, HEATMAP_COLORSCALE, CORRELATION_COLORSCALE,
)


def create_km_chart(km_results: Dict, title: str = "", logrank: Dict = None) -> go.Figure:
    """Cria curva de Kaplan-Meier interativa com CI."""
    fig = go.Figure()
    colors = list(COLOR_SEQUENCE)

    for i, (group, curve_df) in enumerate(km_results.get("curves", {}).items()):
        color = MUTATION_COLORS.get(group, MUTATION_COLORS.get(str(group), colors[i % len(colors)]))
        # Column name is the group label (could be 0, 1, 'Alto', etc.)
        value_cols = [c for c in curve_df.columns if c != "timeline"]
        if not value_cols:
            continue
        col_name = value_cols[0]

        n = km_results.get("n_patients", {}).get(group, "?")
        median = km_results.get("medians", {}).get(group, float("inf"))

        # Build label
        if isinstance(median, (int, float)) and not np.isinf(median) and not np.isnan(median):
            label = f"{group} (n={n}, mediana={median:.1f}m)"
        else:
            label = f"{group} (n={n}, mediana=N/A)"

        fig.add_trace(go.Scatter(
            x=curve_df["timeline"], y=curve_df[col_name],
            mode="lines", name=label,
            line=dict(color=color, width=2.5),
            hovertemplate="Tempo: %{x:.1f} meses<br>Sobrevida: %{y:.1%}<extra></extra>",
        ))

        # CI shading
        ci_data = km_results.get("ci", {}).get(group)
        if ci_data is not None and len(ci_data.columns) >= 3:
            # CI has 'index' or 'timeline' as first col, then lower and upper
            time_col = "timeline" if "timeline" in ci_data.columns else ci_data.columns[0]
            ci_cols = [c for c in ci_data.columns if c != time_col]
            if len(ci_cols) >= 2:
                lower_col, upper_col = ci_cols[0], ci_cols[1]
                ci_time = ci_data[time_col].values
                ci_lower = ci_data[lower_col].values
                ci_upper = ci_data[upper_col].values

                fig.add_trace(go.Scatter(
                    x=np.concatenate([ci_time, ci_time[::-1]]),
                    y=np.concatenate([ci_upper, ci_lower[::-1]]),
                    fill="toself",
                    fillcolor=f"rgba({_hex_to_rgb(color)},0.1)",
                    line=dict(color="rgba(0,0,0,0)"),
                    showlegend=False, hoverinfo="skip",
                ))

    # Annotations
    annotations = []
    if logrank and "p_value" in logrank:
        p = logrank["p_value"]
        sig = "✓ Significativo" if logrank.get("significant") else "✗ Não significativo"
        annotations.append(dict(
            text=f"Log-Rank p = {p:.2e} ({sig})",
            xref="paper", yref="paper", x=0.98, y=0.02,
            showarrow=False, font=dict(size=12, color=COLORS["text_secondary"]),
            bgcolor=COLORS["bg_card"], bordercolor=COLORS["border"],
        ))

    layout_opts = {k: v for k, v in PLOTLY_LAYOUT.items()}
    layout_opts["yaxis"] = dict(**PLOTLY_LAYOUT.get("yaxis", {}), range=[0, 1.05])

    fig.update_layout(
        **layout_opts, title=title or "Curva de Kaplan-Meier",
        xaxis_title="Tempo (Meses)", yaxis_title="Probabilidade de Sobrevida",
        annotations=annotations,
    )
    return fig


def _hex_to_rgb(hex_color: str) -> str:
    """Convert hex color to r,g,b string."""
    hex_color = hex_color.lstrip("#")
    if len(hex_color) == 6:
        r, g, b = int(hex_color[:2], 16), int(hex_color[2:4], 16), int(hex_color[4:6], 16)
        return f"{r},{g},{b}"
    return "100,100,100"


def create_correlation_heatmap(corr_matrix: pd.DataFrame, title: str = "") -> go.Figure:
    """Cria heatmap de correlação interativo."""
    fig = go.Figure(go.Heatmap(
        z=corr_matrix.values.astype(float),
        x=[str(c) for c in corr_matrix.columns],
        y=[str(c) for c in corr_matrix.index],
        colorscale=CORRELATION_COLORSCALE, zmid=0, zmin=-1, zmax=1,
        text=np.round(corr_matrix.values.astype(float), 2), texttemplate="%{text}",
        textfont=dict(size=12, color=COLORS["text_primary"]),
        hovertemplate="%{y} × %{x}<br>Correlação: %{z:.3f}<extra></extra>",
    ))
    layout_opts = {k: v for k, v in PLOTLY_LAYOUT.items()}
    layout_opts["yaxis"] = dict(**PLOTLY_LAYOUT.get("yaxis", {}), autorange="reversed")
    fig.update_layout(**layout_opts, title=title or "Matriz de Correlação")
    return fig


def create_forest_plot(summary_df: pd.DataFrame, title: str = "") -> go.Figure:
    """Cria forest plot dos coeficientes do modelo Cox."""
    fig = go.Figure()
    summary_df = summary_df.sort_values("exp(coef)")

    for i, (idx, row) in enumerate(summary_df.iterrows()):
        hr = row["exp(coef)"]
        ci_l = row.get("exp(coef) lower 95%", hr * 0.8)
        ci_u = row.get("exp(coef) upper 95%", hr * 1.2)
        sig = row.get("p", 1) < 0.05
        color = COLORS["accent_pink"] if sig else COLORS["text_muted"]

        fig.add_trace(go.Scatter(
            x=[ci_l, ci_u], y=[str(idx), str(idx)], mode="lines",
            line=dict(color=color, width=2), showlegend=False,
        ))
        fig.add_trace(go.Scatter(
            x=[hr], y=[str(idx)], mode="markers",
            marker=dict(size=10, color=color, symbol="diamond"),
            showlegend=False,
            hovertemplate=f"{idx}<br>HR: {hr:.2f} [{ci_l:.2f}–{ci_u:.2f}]<br>p: {row.get('p', 'N/A'):.4f}<extra></extra>",
        ))

    fig.add_vline(x=1, line_dash="dash", line_color=COLORS["text_muted"], opacity=0.5)
    fig.update_layout(**PLOTLY_LAYOUT, title=title or "Forest Plot — Hazard Ratios",
                       xaxis_title="Hazard Ratio (exp(coef))")
    return fig


def create_bar_chart(data: pd.Series, title: str = "", horizontal: bool = True) -> go.Figure:
    """Cria gráfico de barras estilizado."""
    if horizontal:
        fig = go.Figure(go.Bar(
            x=data.values, y=[str(x) for x in data.index], orientation="h",
            marker=dict(color=COLOR_SEQUENCE[0], line=dict(width=0)),
            hovertemplate="%{y}: %{x:.4f}<extra></extra>",
        ))
    else:
        fig = go.Figure(go.Bar(
            x=[str(x) for x in data.index], y=data.values,
            marker=dict(color=COLOR_SEQUENCE[0], line=dict(width=0)),
        ))
    fig.update_layout(**PLOTLY_LAYOUT, title=title)
    return fig


def create_scatter(df, x, y, color=None, title="") -> go.Figure:
    """Scatter plot interativo."""
    fig = px.scatter(df.dropna(subset=[x, y]), x=x, y=y, color=color,
                     color_discrete_sequence=COLOR_SEQUENCE, opacity=0.7)
    fig.update_layout(**PLOTLY_LAYOUT, title=title)
    return fig


def create_boxplot(df, x, y, title="") -> go.Figure:
    """Boxplot interativo."""
    fig = px.box(df.dropna(subset=[x, y]), x=x, y=y,
                 color=x, color_discrete_sequence=COLOR_SEQUENCE)
    fig.update_layout(**PLOTLY_LAYOUT, title=title, showlegend=False)
    return fig


def create_impact_heatmap(impact_df: pd.DataFrame, title: str = "") -> go.Figure:
    """Heatmap de impacto mutação → expressão."""
    if impact_df.empty:
        return go.Figure().update_layout(**PLOTLY_LAYOUT, title="Sem dados")
    pivot = impact_df.pivot(index="expression", columns="mutation", values="diff_mean")
    return create_correlation_heatmap(pivot.fillna(0), title or "Impacto Mutação → Expressão")
