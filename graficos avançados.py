"""
Dashboard E-commerce - Análise Estatística
Requer: pip install dash dash-bootstrap-components plotly pandas scipy
Executar: python app_ecommerce.py
Acesse: http://127.0.0.1:8050
"""

import pandas as pd
import numpy as np
from scipy import stats

import dash
from dash import dcc, html, Input, Output
import dash_bootstrap_components as dbc
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots

# ─────────────────────────────────────────────
# 1. CARREGAMENTO E PREPARAÇÃO DOS DADOS
# ─────────────────────────────────────────────
df = pd.read_csv("ecommerce_estatistica.csv")

# Normalizar Gênero (agrupar categorias pequenas)
genero_map = {
    "Masculino": "Masculino",
    "Feminino": "Feminino",
    "Meninos": "Infantil",
    "Meninas": "Infantil",
    "Sem gênero infantil": "Infantil",
    "Bebês": "Infantil",
}
df["Gênero_Agrup"] = df["Gênero"].map(genero_map).fillna("Outros")

# Normalizar Temporada
temporada_map = {
    "primavera/verão": "Primavera/Verão",
    "outono/inverno": "Outono/Inverno",
    "não definido": "Não Definido",
    "2021": "Não Definido",
    "primavera-verão outono-inverno": "Todas",
    "primavera-verão - outono-inverno": "Todas",
    "primavera/verão/outono/inverno": "Todas",
}
df["Temporada_Clean"] = df["Temporada"].map(temporada_map).fillna("Não Definido")

# Ordem de quantidade vendida
qtd_order = ["+5", "+25", "+50", "+100", "+1000", "+10mil", "+50mil"]
df["Qtd_Vendidos"] = pd.Categorical(df["Qtd_Vendidos"], categories=qtd_order, ordered=True)

# Top marcas (para gráfico de barra)
top_marcas = df["Marca"].value_counts().head(10).index.tolist()
df_top = df[df["Marca"].isin(top_marcas)].copy()

# Paleta de cores
COLORS = {
    "primary": "#5C6BC0",
    "secondary": "#26A69A",
    "accent": "#EF5350",
    "bg": "#0F172A",
    "card": "#1E293B",
    "text": "#E2E8F0",
    "muted": "#94A3B8",
    "border": "#334155",
}

PALETTE = px.colors.qualitative.Pastel

# ─────────────────────────────────────────────
# 2. FUNÇÕES DE GERAÇÃO DOS GRÁFICOS
# ─────────────────────────────────────────────

def fig_histograma():
    fig = px.histogram(
        df, x="Preço", nbins=30,
        color="Gênero_Agrup",
        barmode="overlay",
        title="Distribuição de Preços por Gênero",
        labels={"Preço": "Preço (R$)", "Gênero_Agrup": "Gênero"},
        color_discrete_sequence=PALETTE,
        opacity=0.8,
    )
    fig.update_layout(**layout_base())
    fig.update_traces(marker_line_width=0.5, marker_line_color="white")
    return fig


def fig_dispersao():
    fig = px.scatter(
        df, x="Preço", y="N_Avaliações",
        color="Gênero_Agrup",
        size="Desconto",
        hover_data=["Marca", "Nota", "Qtd_Vendidos"],
        title="Dispersão: Preço × Avaliações (tamanho = Desconto)",
        labels={
            "Preço": "Preço (R$)",
            "N_Avaliações": "Número de Avaliações",
            "Gênero_Agrup": "Gênero",
        },
        color_discrete_sequence=PALETTE,
    )
    fig.update_layout(**layout_base())
    return fig


def fig_heatmap():
    cols = {
        "Nota": "Nota",
        "N_Avaliações": "Avaliações",
        "Desconto": "Desconto (%)",
        "Preço": "Preço (R$)",
        "Qtd_Vendidos_Cod": "Qtd Vendida",
    }
    corr = df[list(cols.keys())].corr().rename(columns=cols, index=cols)
    fig = go.Figure(
        go.Heatmap(
            z=corr.values,
            x=corr.columns.tolist(),
            y=corr.index.tolist(),
            colorscale="RdBu",
            zmid=0,
            text=corr.round(2).values,
            texttemplate="%{text}",
            showscale=True,
            colorbar=dict(tickfont=dict(color=COLORS["text"])),
        )
    )
    fig.update_layout(
        title="Mapa de Calor – Correlação entre Variáveis",
        **layout_base(),
    )
    return fig


def fig_barras():
    media = (
        df_top.groupby("Marca")["Preço"]
        .mean()
        .sort_values(ascending=False)
        .reset_index()
    )
    fig = px.bar(
        media, x="Marca", y="Preço",
        color="Preço",
        color_continuous_scale="Teal",
        title="Preço Médio por Marca (Top 10)",
        labels={"Preço": "Preço Médio (R$)", "Marca": "Marca"},
        text_auto=".2f",
    )
    fig.update_traces(textposition="outside", textfont_color=COLORS["text"])
    fig.update_coloraxes(showscale=False)
    fig.update_layout(**layout_base())
    return fig


def fig_pizza():
    contagem = df["Temporada_Clean"].value_counts().reset_index()
    contagem.columns = ["Temporada", "Quantidade"]
    fig = px.pie(
        contagem, names="Temporada", values="Quantidade",
        title="Distribuição de Produtos por Temporada",
        color_discrete_sequence=PALETTE,
        hole=0.4,
    )
    fig.update_traces(
        textinfo="percent+label",
        textfont_size=13,
        pull=[0.05] * len(contagem),
    )
    fig.update_layout(**layout_base())
    return fig


def fig_densidade():
    fig = go.Figure()
    for genero, color in zip(
        df["Gênero_Agrup"].unique(), PALETTE
    ):
        subset = df[df["Gênero_Agrup"] == genero]["Nota"].dropna()
        if len(subset) < 3:
            continue
        kde_x = np.linspace(subset.min(), subset.max(), 200)
        kde = stats.gaussian_kde(subset)
        fig.add_trace(
            go.Scatter(
                x=kde_x, y=kde(kde_x),
                mode="lines",
                fill="tozeroy",
                name=genero,
                line=dict(color=color, width=2),
                opacity=0.6,
            )
        )
    fig.update_layout(
        title="Densidade de Notas por Gênero",
        xaxis_title="Nota",
        yaxis_title="Densidade",
        **layout_base(),
    )
    return fig


def fig_regressao():
    mask = df[["Preço", "N_Avaliações"]].notna().all(axis=1)
    x = df.loc[mask, "Preço"].values
    y = df.loc[mask, "N_Avaliações"].values
    slope, intercept, r_value, p_value, std_err = stats.linregress(x, y)
    x_line = np.linspace(x.min(), x.max(), 100)
    y_line = slope * x_line + intercept

    fig = go.Figure()
    fig.add_trace(
        go.Scatter(
            x=x, y=y,
            mode="markers",
            marker=dict(color=COLORS["secondary"], size=6, opacity=0.7),
            name="Produtos",
        )
    )
    fig.add_trace(
        go.Scatter(
            x=x_line, y=y_line,
            mode="lines",
            line=dict(color=COLORS["accent"], width=2.5),
            name=f"Regressão (R²={r_value**2:.3f})",
        )
    )
    fig.update_layout(
        title=f"Regressão Linear: Preço × Avaliações  |  R² = {r_value**2:.3f}  |  p = {p_value:.4f}",
        xaxis_title="Preço (R$)",
        yaxis_title="Número de Avaliações",
        **layout_base(),
    )
    return fig


def layout_base():
    return dict(
        template="plotly_dark",
        paper_bgcolor=COLORS["card"],
        plot_bgcolor=COLORS["card"],
        font=dict(color=COLORS["text"], family="Inter, sans-serif"),
        title_font=dict(size=16, color=COLORS["text"]),
        legend=dict(
            bgcolor=COLORS["bg"],
            bordercolor=COLORS["border"],
            borderwidth=1,
            font=dict(color=COLORS["text"]),
        ),
        margin=dict(t=55, b=40, l=50, r=30),
    )


# ─────────────────────────────────────────────
# 3. KPI CARDS
# ─────────────────────────────────────────────

def kpi_card(titulo, valor, sub="", cor=COLORS["primary"]):
    return dbc.Card(
        dbc.CardBody([
            html.P(titulo, className="text-muted mb-1", style={"fontSize": "0.85rem"}),
            html.H3(valor, style={"color": cor, "fontWeight": "700", "margin": "0"}),
            html.Small(sub, style={"color": COLORS["muted"]}),
        ]),
        style={
            "backgroundColor": COLORS["card"],
            "border": f"1px solid {COLORS['border']}",
            "borderRadius": "12px",
        },
    )


# ─────────────────────────────────────────────
# 4. LAYOUT
# ─────────────────────────────────────────────

app = dash.Dash(
    __name__,
    external_stylesheets=[dbc.themes.DARKLY],
    title="E-commerce Analytics",
)

header = dbc.Navbar(
    dbc.Container([
        html.Span("🛍️", style={"fontSize": "1.6rem", "marginRight": "10px"}),
        dbc.NavbarBrand(
            "E-commerce Analytics Dashboard",
            style={"fontWeight": "700", "fontSize": "1.2rem", "color": "white"},
        ),
        dbc.Nav(
            dbc.NavItem(
                html.Span(
                    f"{len(df):,} produtos analisados",
                    style={"color": COLORS["muted"], "fontSize": "0.85rem"},
                )
            ),
            className="ms-auto",
        ),
    ], fluid=True),
    color=COLORS["bg"],
    dark=True,
    style={"borderBottom": f"1px solid {COLORS['border']}", "padding": "8px 0"},
)

kpis = dbc.Container([
    dbc.Row([
        dbc.Col(kpi_card("Total de Produtos", f"{len(df)}", cor=COLORS["primary"]), md=3),
        dbc.Col(kpi_card("Nota Média", f"{df['Nota'].mean():.2f} ⭐", cor="#FFD700"), md=3),
        dbc.Col(kpi_card("Preço Médio", f"R$ {df['Preço'].mean():.2f}", cor=COLORS["secondary"]), md=3),
        dbc.Col(kpi_card("Desconto Médio", f"{df['Desconto'].mean():.1f}%", cor=COLORS["accent"]), md=3),
    ], className="g-3 mb-4"),
], fluid=True, className="mt-4")

# Filtros
filtros = dbc.Container([
    dbc.Card([
        dbc.CardBody([
            dbc.Row([
                dbc.Col([
                    html.Label("Filtrar por Gênero", style={"fontSize": "0.85rem", "color": COLORS["muted"]}),
                    dcc.Dropdown(
                        id="filtro-genero",
                        options=[{"label": g, "value": g} for g in sorted(df["Gênero_Agrup"].unique())],
                        multi=True,
                        placeholder="Todos os gêneros",
                        style={"fontSize": "0.9rem"},
                    ),
                ], md=4),
                dbc.Col([
                    html.Label("Faixa de Preço (R$)", style={"fontSize": "0.85rem", "color": COLORS["muted"]}),
                    dcc.RangeSlider(
                        id="filtro-preco",
                        min=int(df["Preço"].min()),
                        max=int(df["Preço"].max()) + 1,
                        value=[int(df["Preço"].min()), int(df["Preço"].max()) + 1],
                        marks={
                            int(df["Preço"].min()): f"R${int(df['Preço'].min())}",
                            100: "R$100",
                            200: "R$200",
                            int(df["Preço"].max()) + 1: f"R${int(df['Preço'].max())+1}",
                        },
                        tooltip={"placement": "bottom", "always_visible": False},
                    ),
                ], md=5),
                dbc.Col([
                    html.Label("Temporada", style={"fontSize": "0.85rem", "color": COLORS["muted"]}),
                    dcc.Dropdown(
                        id="filtro-temporada",
                        options=[{"label": t, "value": t} for t in sorted(df["Temporada_Clean"].unique())],
                        multi=True,
                        placeholder="Todas as temporadas",
                        style={"fontSize": "0.9rem"},
                    ),
                ], md=3),
            ], className="g-3"),
        ])
    ], style={"backgroundColor": COLORS["card"], "border": f"1px solid {COLORS['border']}", "borderRadius": "12px"}),
], fluid=True, className="mb-4")

# Gráficos
graficos = dbc.Container([
    # Linha 1: Histograma + Dispersão
    dbc.Row([
        dbc.Col(dcc.Graph(id="hist", config={"displayModeBar": False}), md=6),
        dbc.Col(dcc.Graph(id="scatter", config={"displayModeBar": False}), md=6),
    ], className="g-3 mb-3"),
    # Linha 2: Heatmap + Pizza
    dbc.Row([
        dbc.Col(dcc.Graph(id="heatmap", config={"displayModeBar": False}), md=7),
        dbc.Col(dcc.Graph(id="pizza", config={"displayModeBar": False}), md=5),
    ], className="g-3 mb-3"),
    # Linha 3: Barras + Densidade
    dbc.Row([
        dbc.Col(dcc.Graph(id="barras", config={"displayModeBar": False}), md=6),
        dbc.Col(dcc.Graph(id="densidade", config={"displayModeBar": False}), md=6),
    ], className="g-3 mb-3"),
    # Linha 4: Regressão (full width)
    dbc.Row([
        dbc.Col(dcc.Graph(id="regressao", config={"displayModeBar": False}), md=12),
    ], className="g-3 mb-3"),
], fluid=True)

footer = html.Footer(
    html.P(
        "Dashboard E-commerce Analytics | Dados: ecommerce_estatistica.csv",
        className="text-center text-muted",
        style={"fontSize": "0.8rem", "padding": "16px 0"},
    )
)

app.layout = html.Div(
    [header, kpis, filtros, graficos, footer],
    style={"backgroundColor": COLORS["bg"], "minHeight": "100vh"},
)


# ─────────────────────────────────────────────
# 5. CALLBACKS
# ─────────────────────────────────────────────

@app.callback(
    Output("hist", "figure"),
    Output("scatter", "figure"),
    Output("heatmap", "figure"),
    Output("pizza", "figure"),
    Output("barras", "figure"),
    Output("densidade", "figure"),
    Output("regressao", "figure"),
    Input("filtro-genero", "value"),
    Input("filtro-preco", "value"),
    Input("filtro-temporada", "value"),
)
def atualizar_graficos(generos, preco_range, temporadas):
    dff = df.copy()

    if generos:
        dff = dff[dff["Gênero_Agrup"].isin(generos)]
    if preco_range:
        dff = dff[(dff["Preço"] >= preco_range[0]) & (dff["Preço"] <= preco_range[1])]
    if temporadas:
        dff = dff[dff["Temporada_Clean"].isin(temporadas)]

    # Histograma
    hist = px.histogram(
        dff, x="Preço", nbins=25,
        color="Gênero_Agrup", barmode="overlay",
        title="Distribuição de Preços por Gênero",
        labels={"Preço": "Preço (R$)", "Gênero_Agrup": "Gênero"},
        color_discrete_sequence=PALETTE, opacity=0.8,
    )
    hist.update_layout(**layout_base())
    hist.update_traces(marker_line_width=0.5, marker_line_color="white")

    # Dispersão
    scatter = px.scatter(
        dff, x="Preço", y="N_Avaliações",
        color="Gênero_Agrup", size="Desconto",
        hover_data=["Marca", "Nota"],
        title="Dispersão: Preço × Avaliações",
        labels={"Preço": "Preço (R$)", "N_Avaliações": "Nº Avaliações", "Gênero_Agrup": "Gênero"},
        color_discrete_sequence=PALETTE,
    )
    scatter.update_layout(**layout_base())

    # Heatmap (não muda com filtro — usa df completo para manter consistência)
    cols_k = {"Nota": "Nota", "N_Avaliações": "Avaliações", "Desconto": "Desconto (%)", "Preço": "Preço (R$)", "Qtd_Vendidos_Cod": "Qtd Vendida"}
    corr = dff[list(cols_k.keys())].corr().rename(columns=cols_k, index=cols_k)
    heatmap = go.Figure(go.Heatmap(
        z=corr.values, x=corr.columns.tolist(), y=corr.index.tolist(),
        colorscale="RdBu", zmid=0,
        text=corr.round(2).values, texttemplate="%{text}",
        colorbar=dict(tickfont=dict(color=COLORS["text"])),
    ))
    heatmap.update_layout(title="Mapa de Calor – Correlações", **layout_base())

    # Pizza – Temporada
    cnt = dff["Temporada_Clean"].value_counts().reset_index()
    cnt.columns = ["Temporada", "Quantidade"]
    pizza = px.pie(
        cnt, names="Temporada", values="Quantidade",
        title="Distribuição por Temporada",
        color_discrete_sequence=PALETTE, hole=0.4,
    )
    pizza.update_traces(textinfo="percent+label", pull=[0.05] * len(cnt))
    pizza.update_layout(**layout_base())

    # Barras
    top_m = dff["Marca"].value_counts().head(10).index.tolist()
    media_m = (
        dff[dff["Marca"].isin(top_m)].groupby("Marca")["Preço"]
        .mean().sort_values(ascending=False).reset_index()
    )
    barras = px.bar(
        media_m, x="Marca", y="Preço",
        color="Preço", color_continuous_scale="Teal",
        title="Preço Médio por Marca (Top 10)",
        labels={"Preço": "Preço Médio (R$)"}, text_auto=".2f",
    )
    barras.update_traces(textposition="outside", textfont_color=COLORS["text"])
    barras.update_coloraxes(showscale=False)
    barras.update_layout(**layout_base())

    # Densidade
    dens = go.Figure()
    for genero, color in zip(dff["Gênero_Agrup"].unique(), PALETTE):
        sub = dff[dff["Gênero_Agrup"] == genero]["Nota"].dropna()
        if len(sub) < 3:
            continue
        kde_x = np.linspace(sub.min(), sub.max(), 200)
        kde = stats.gaussian_kde(sub)
        dens.add_trace(go.Scatter(
            x=kde_x, y=kde(kde_x), mode="lines",
            fill="tozeroy", name=genero,
            line=dict(color=color, width=2), opacity=0.6,
        ))
    dens.update_layout(title="Densidade de Notas por Gênero", xaxis_title="Nota", yaxis_title="Densidade", **layout_base())

    # Regressão
    mask = dff[["Preço", "N_Avaliações"]].notna().all(axis=1)
    xv = dff.loc[mask, "Preço"].values
    yv = dff.loc[mask, "N_Avaliações"].values
    reg = go.Figure()
    if len(xv) > 2:
        slope, intercept, r_value, p_value, _ = stats.linregress(xv, yv)
        x_line = np.linspace(xv.min(), xv.max(), 100)
        reg.add_trace(go.Scatter(x=xv, y=yv, mode="markers", marker=dict(color=COLORS["secondary"], size=6, opacity=0.7), name="Produtos"))
        reg.add_trace(go.Scatter(x=x_line, y=slope * x_line + intercept, mode="lines", line=dict(color=COLORS["accent"], width=2.5), name=f"Regressão (R²={r_value**2:.3f})"))
        reg.update_layout(title=f"Regressão Linear: Preço × Avaliações  |  R² = {r_value**2:.3f}  |  p = {p_value:.4f}", xaxis_title="Preço (R$)", yaxis_title="Nº Avaliações", **layout_base())
    else:
        reg.update_layout(title="Dados insuficientes para regressão", **layout_base())

    return hist, scatter, heatmap, pizza, barras, dens, reg


# ─────────────────────────────────────────────
# 6. EXECUÇÃO
# ─────────────────────────────────────────────
if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0", port=8050)