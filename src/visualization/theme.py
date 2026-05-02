"""
Tema visual centralizado para o dashboard.
Define cores, fontes, estilos de gráficos Plotly.
"""

# Paleta de cores premium (dark mode)
COLORS = {
    "bg_primary": "#0a0e17",
    "bg_secondary": "#111827",
    "bg_card": "#1a1f2e",
    "bg_card_hover": "#242b3d",
    "border": "rgba(255,255,255,0.06)",
    "text_primary": "#f1f5f9",
    "text_secondary": "#94a3b8",
    "text_muted": "#64748b",
    "accent_blue": "#3b82f6",
    "accent_cyan": "#06b6d4",
    "accent_purple": "#8b5cf6",
    "accent_pink": "#ec4899",
    "accent_green": "#10b981",
    "accent_amber": "#f59e0b",
    "accent_red": "#ef4444",
    "gradient_start": "#3b82f6",
    "gradient_end": "#8b5cf6",
    "success": "#10b981",
    "warning": "#f59e0b",
    "danger": "#ef4444",
}

# Sequência de cores para gráficos
COLOR_SEQUENCE = [
    COLORS["accent_blue"],
    COLORS["accent_pink"],
    COLORS["accent_cyan"],
    COLORS["accent_purple"],
    COLORS["accent_green"],
    COLORS["accent_amber"],
    COLORS["accent_red"],
]

# Paleta para mutação (binário)
MUTATION_COLORS = {
    0: COLORS["accent_blue"],
    1: COLORS["accent_pink"],
    "Selvagem": COLORS["accent_blue"],
    "Mutado": COLORS["accent_pink"],
    "Baixo": COLORS["accent_blue"],
    "Alto": COLORS["accent_pink"],
    "Baixo Risco": COLORS["accent_green"],
    "Alto Risco": COLORS["accent_red"],
}

# Layout padrão Plotly
PLOTLY_LAYOUT = dict(
    paper_bgcolor="rgba(0,0,0,0)",
    plot_bgcolor="rgba(0,0,0,0)",
    font=dict(family="Inter, sans-serif", color=COLORS["text_primary"], size=13),
    title_font=dict(size=18, color=COLORS["text_primary"]),
    legend=dict(
        bgcolor="rgba(0,0,0,0.3)",
        bordercolor=COLORS["border"],
        borderwidth=1,
        font=dict(size=12),
    ),
    xaxis=dict(
        gridcolor="rgba(255,255,255,0.05)",
        zerolinecolor="rgba(255,255,255,0.1)",
    ),
    yaxis=dict(
        gridcolor="rgba(255,255,255,0.05)",
        zerolinecolor="rgba(255,255,255,0.1)",
    ),
    margin=dict(l=60, r=30, t=60, b=50),
    hoverlabel=dict(
        bgcolor=COLORS["bg_card"],
        font_size=13,
        font_family="Inter, sans-serif",
    ),
)

# Heatmap colorscale
HEATMAP_COLORSCALE = [
    [0.0, "#3b82f6"],
    [0.25, "#6366f1"],
    [0.5, "#1a1f2e"],
    [0.75, "#db2777"],
    [1.0, "#ef4444"],
]

CORRELATION_COLORSCALE = [
    [0.0, "#3b82f6"],
    [0.5, "#1a1f2e"],
    [1.0, "#ef4444"],
]
