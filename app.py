"""
SGI · Cost Intelligence Platform · Demo funcional
Plataforma de inteligencia de costos para directores de operaciones.

5 módulos:
1. Centro de Decisiones (Home)
2. Costo Real por Orden
3. Análisis de Causas Raíz
4. Recomendaciones de IA
5. Simulador de Escenarios
"""

import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta
from pathlib import Path

# ════════════════════════════════════════════════════════════════════
# CONFIGURACIÓN
# ════════════════════════════════════════════════════════════════════
st.set_page_config(
    page_title="SGI · Cost Intelligence",
    page_icon="◆",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Paleta de colores
BLUE = "#2D6FE8"
BLUE_DARK = "#003882"
GREEN = "#10B981"
RED = "#EF4444"
ORANGE = "#F59E0B"
GRAY = "#6B7280"
DARK_BG = "#0A0E1A"
CARD_BG = "#131A2C"

# CSS personalizado
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Fraunces:wght@400;600;700&family=Inter:wght@300;400;500;600&family=JetBrains+Mono:wght@400;500&display=swap');

    .stApp {
        background: #0A0E1A;
        color: #F5F7FA;
    }

    /* Headings */
    h1, h2, h3 { font-family: 'Fraunces', serif !important; letter-spacing: -0.02em; }
    h1 { color: #F5F7FA !important; font-weight: 600 !important; }
    h2 { color: #F5F7FA !important; font-weight: 600 !important; }
    h3 { color: #5C92FF !important; font-weight: 600 !important; }

    /* Body */
    .stMarkdown, p { font-family: 'Inter', sans-serif; color: #F5F7FA; }

    /* Sidebar */
    section[data-testid="stSidebar"] {
        background: #0F1422;
        border-right: 1px solid #1F2840;
    }
    section[data-testid="stSidebar"] h1 { font-size: 28px; }
    section[data-testid="stSidebar"] .stRadio > div { gap: 4px; }

    /* Métricas */
    [data-testid="stMetricValue"] {
        font-family: 'Fraunces', serif !important;
        font-size: 38px !important;
        font-weight: 700 !important;
        letter-spacing: -0.02em !important;
    }
    [data-testid="stMetricLabel"] {
        font-family: 'JetBrains Mono', monospace !important;
        font-size: 11px !important;
        color: #8B95B0 !important;
        text-transform: uppercase;
        letter-spacing: 0.1em;
    }
    [data-testid="stMetricDelta"] {
        font-family: 'Inter', sans-serif !important;
        font-size: 13px !important;
    }

    /* Tablas */
    .stDataFrame { background: #131A2C; border-radius: 8px; }

    /* Botones */
    .stButton > button {
        background: #2D6FE8;
        color: white;
        border: none;
        border-radius: 6px;
        font-family: 'Inter', sans-serif;
        font-weight: 500;
    }
    .stButton > button:hover {
        background: #5C92FF;
        transform: translateY(-1px);
    }

    /* Tabs */
    .stTabs [data-baseweb="tab-list"] { gap: 24px; border-bottom: 1px solid #1F2840; }
    .stTabs [data-baseweb="tab"] {
        background: transparent;
        font-family: 'JetBrains Mono', monospace;
        font-size: 12px;
        text-transform: uppercase;
        letter-spacing: 0.08em;
        color: #8B95B0;
    }
    .stTabs [aria-selected="true"] { color: #5C92FF !important; }

    /* Custom cards */
    .insight-card {
        background: linear-gradient(145deg, #131A2C 0%, rgba(19,26,44,0.6) 100%);
        border: 1px solid #1F2840;
        border-radius: 12px;
        padding: 24px;
        margin: 12px 0;
    }
    .insight-card.critical { border-left: 4px solid #EF4444; }
    .insight-card.warning  { border-left: 4px solid #F59E0B; }
    .insight-card.success  { border-left: 4px solid #10B981; }
    .insight-card.info     { border-left: 4px solid #2D6FE8; }

    .badge {
        display: inline-block;
        padding: 4px 12px;
        border-radius: 100px;
        font-family: 'JetBrains Mono', monospace;
        font-size: 10px;
        text-transform: uppercase;
        letter-spacing: 0.1em;
        font-weight: 500;
    }
    .badge-critical { background: rgba(239,68,68,0.15); color: #EF4444; }
    .badge-warning  { background: rgba(245,158,11,0.15); color: #F59E0B; }
    .badge-success  { background: rgba(16,185,129,0.15); color: #10B981; }
    .badge-info     { background: rgba(45,111,232,0.15); color: #5C92FF; }

    /* Action item */
    .action-item {
        background: #131A2C;
        border: 1px solid #1F2840;
        border-radius: 12px;
        padding: 24px;
        margin: 16px 0;
    }
    .action-impact {
        font-family: 'Fraunces', serif;
        font-size: 32px;
        font-weight: 600;
        color: #10B981;
        letter-spacing: -0.02em;
    }
</style>
""", unsafe_allow_html=True)

# ════════════════════════════════════════════════════════════════════
# CARGA DE DATOS
# ════════════════════════════════════════════════════════════════════
@st.cache_data
def cargar_datos():
    df = pd.read_csv(Path(__file__).parent / "ordenes.csv")
    df["fecha"] = pd.to_datetime(df["fecha"])
    df["hora_inicio"] = pd.to_datetime(df["hora_inicio"])
    return df

df = cargar_datos()

# ════════════════════════════════════════════════════════════════════
# SIDEBAR · NAVEGACIÓN
# ════════════════════════════════════════════════════════════════════
with st.sidebar:
    st.markdown(f"""
    <div style="padding: 8px 0 24px 0; border-bottom: 1px solid #1F2840;">
        <div style="font-family: 'Fraunces', serif; font-size: 32px; font-weight: 700; color: #F5F7FA; letter-spacing: -0.02em;">
            SGI<span style="color: #5C92FF;">.</span>
        </div>
        <div style="font-family: 'Inter'; font-size: 12px; color: #8B95B0; margin-top: -4px;">
            Cost Intelligence Platform
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("##### Planta")
    st.markdown(f"""
    <div style="font-size: 14px; color: #F5F7FA; padding: 8px 0;">
        AlimentosCo — Sopó<br>
        <span style="font-size: 11px; color: #8B95B0; font-family: 'JetBrains Mono';">
            ENERO – MARZO 2026
        </span>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("---")

    pagina = st.radio(
        "NAVEGACIÓN",
        ["⚡ Centro de Decisiones", "◆ Costo Real por Orden", "▦ Causas Raíz", "✦ Recomendaciones IA", "⚙ Simulador"],
        label_visibility="collapsed",
    )

    st.markdown("---")

    # Filtros globales
    st.markdown("##### Filtros")
    fecha_min = df["fecha"].min().date()
    fecha_max = df["fecha"].max().date()

    rango_fechas = st.date_input(
        "Período",
        (fecha_min, fecha_max),
        min_value=fecha_min,
        max_value=fecha_max,
        label_visibility="collapsed",
    )

    lineas_sel = st.multiselect(
        "Líneas",
        options=sorted(df["linea"].unique()),
        default=sorted(df["linea"].unique()),
    )

    # Aplicar filtros
    if isinstance(rango_fechas, tuple) and len(rango_fechas) == 2:
        fi, ff = rango_fechas
        df_filt = df[
            (df["fecha"].dt.date >= fi) &
            (df["fecha"].dt.date <= ff) &
            (df["linea"].isin(lineas_sel))
        ].copy()
    else:
        df_filt = df[df["linea"].isin(lineas_sel)].copy()

    st.markdown(f"""
    <div style="margin-top: 24px; padding: 12px; background: #0A0E1A; border-radius: 8px; border: 1px solid #1F2840;">
        <div style="font-family: 'JetBrains Mono'; font-size: 10px; color: #8B95B0; text-transform: uppercase; letter-spacing: 0.1em;">
            Órdenes en período
        </div>
        <div style="font-family: 'Fraunces', serif; font-size: 28px; font-weight: 600; color: #5C92FF;">
            {len(df_filt):,}
        </div>
    </div>
    """, unsafe_allow_html=True)


# ════════════════════════════════════════════════════════════════════
# HELPERS
# ════════════════════════════════════════════════════════════════════
def fmt_cop(x, decimals=1):
    """Formato compacto de pesos colombianos"""
    if abs(x) >= 1e9:
        return f"${x/1e9:.{decimals}f}B"
    elif abs(x) >= 1e6:
        return f"${x/1e6:.{decimals}f}M"
    elif abs(x) >= 1e3:
        return f"${x/1e3:.0f}K"
    return f"${x:,.0f}"


def plot_template():
    return dict(
        plot_bgcolor="rgba(0,0,0,0)",
        paper_bgcolor="rgba(0,0,0,0)",
        font=dict(family="Inter", color="#F5F7FA", size=12),
        margin=dict(l=20, r=20, t=40, b=20),
        xaxis=dict(gridcolor="#1F2840", linecolor="#1F2840"),
        yaxis=dict(gridcolor="#1F2840", linecolor="#1F2840"),
    )


# ════════════════════════════════════════════════════════════════════
# PÁGINA 1 · CENTRO DE DECISIONES (HOME)
# ════════════════════════════════════════════════════════════════════
if pagina.startswith("⚡"):
    st.title("Centro de Decisiones")
    st.markdown(f"""<p style="color: #8B95B0; font-size: 16px; margin-top: -16px; margin-bottom: 32px;">
    Lo más importante que necesita atención esta semana — con el costo de no actuar.
    </p>""", unsafe_allow_html=True)

    # ── KPIs principales ──
    col1, col2, col3, col4 = st.columns(4)

    desviacion_total = df_filt["desviacion_cop"].sum()
    costo_real_total = df_filt["costo_vapor_real_cop"].sum()
    pct_ordenes_criticas = (df_filt["estado"] == "Desviación crítica").mean() * 100
    ahorro_potencial = desviacion_total * 0.5  # 50% recuperable

    with col1:
        st.metric(
            "Desviación de costo (período)",
            fmt_cop(desviacion_total),
            f"+{desviacion_total/df_filt['costo_vapor_std_cop'].sum()*100:.1f}% vs estándar",
            delta_color="inverse",
        )
    with col2:
        st.metric(
            "Costo de vapor real",
            fmt_cop(costo_real_total),
            f"{len(df_filt):,} órdenes",
            delta_color="off",
        )
    with col3:
        st.metric(
            "Órdenes en estado crítico",
            f"{pct_ordenes_criticas:.0f}%",
            f"{(df_filt['estado']=='Desviación crítica').sum()} de {len(df_filt)}",
            delta_color="inverse",
        )
    with col4:
        st.metric(
            "Ahorro potencial recuperable",
            fmt_cop(ahorro_potencial),
            "Si actúas en próximos 30 días",
            delta_color="off",
        )

    st.markdown("<br>", unsafe_allow_html=True)

    # ── 3 ALERTAS CRÍTICAS DEL MOMENTO ──
    st.markdown("### Lo que necesita tu atención esta semana")

    # Calcular las top 3 alertas reales
    # Alerta 1: Combinación operador + turno + línea con peor desviación
    alerta1 = df_filt.groupby(["linea", "turno", "operador"]).agg(
        desv=("desviacion_cop", "sum"),
        ordenes=("orden_id", "count"),
        desv_pct=("desviacion_pct", "mean"),
    ).reset_index().sort_values("desv", ascending=False).iloc[0]

    # Alerta 2: SKU con mayor desviación absoluta
    alerta2 = df_filt.groupby("sku").agg(
        desv=("desviacion_cop", "sum"),
        ordenes=("orden_id", "count"),
        linea=("linea", "first"),
    ).reset_index().sort_values("desv", ascending=False).iloc[0]

    # Alerta 3: Día de semana con mayor desviación
    df_filt["dia_semana"] = df_filt["fecha"].dt.day_name()
    map_dias = {"Monday":"Lunes","Tuesday":"Martes","Wednesday":"Miércoles",
                "Thursday":"Jueves","Friday":"Viernes","Saturday":"Sábado","Sunday":"Domingo"}
    df_filt["dia_es"] = df_filt["dia_semana"].map(map_dias)
    alerta3 = df_filt.groupby("dia_es").agg(
        desv_pct=("desviacion_pct", "mean"),
        desv=("desviacion_cop", "sum"),
        ordenes=("orden_id", "count"),
    ).reset_index().sort_values("desv_pct", ascending=False).iloc[0]

    col_a, col_b, col_c = st.columns(3)

    with col_a:
        st.markdown(f"""
        <div class="insight-card critical">
            <div class="badge badge-critical">CRÍTICO · ALERTA 1</div>
            <h3 style="margin: 16px 0 8px 0; color: #F5F7FA !important; font-size: 22px;">
                {alerta1['operador']}
            </h3>
            <div style="color: #8B95B0; font-size: 13px; margin-bottom: 16px;">
                {alerta1['linea']} · Turno {alerta1['turno']}
            </div>
            <div style="font-family: 'Fraunces', serif; font-size: 32px; font-weight: 600; color: #EF4444; line-height: 1;">
                +{alerta1['desv_pct']:.1f}%
            </div>
            <div style="color: #8B95B0; font-size: 12px; margin-top: 4px;">
                Sobre el consumo estándar
            </div>
            <div style="margin-top: 20px; padding-top: 16px; border-top: 1px solid #1F2840;">
                <div style="font-family: 'JetBrains Mono'; font-size: 10px; color: #8B95B0; letter-spacing: 0.1em; text-transform: uppercase;">
                    Pérdida acumulada
                </div>
                <div style="color: #F5F7FA; font-size: 16px; font-weight: 600; margin-top: 4px;">
                    {fmt_cop(alerta1['desv'])} en {int(alerta1['ordenes'])} órdenes
                </div>
            </div>
        </div>
        """, unsafe_allow_html=True)

    with col_b:
        st.markdown(f"""
        <div class="insight-card warning">
            <div class="badge badge-warning">ATENCIÓN · ALERTA 2</div>
            <h3 style="margin: 16px 0 8px 0; color: #F5F7FA !important; font-size: 22px;">
                {alerta2['sku']}
            </h3>
            <div style="color: #8B95B0; font-size: 13px; margin-bottom: 16px;">
                {alerta2['linea']}
            </div>
            <div style="font-family: 'Fraunces', serif; font-size: 32px; font-weight: 600; color: #F59E0B; line-height: 1;">
                {fmt_cop(alerta2['desv'])}
            </div>
            <div style="color: #8B95B0; font-size: 12px; margin-top: 4px;">
                SKU con mayor pérdida acumulada
            </div>
            <div style="margin-top: 20px; padding-top: 16px; border-top: 1px solid #1F2840;">
                <div style="font-family: 'JetBrains Mono'; font-size: 10px; color: #8B95B0; letter-spacing: 0.1em; text-transform: uppercase;">
                    Distribuido en
                </div>
                <div style="color: #F5F7FA; font-size: 16px; font-weight: 600; margin-top: 4px;">
                    {int(alerta2['ordenes'])} órdenes del período
                </div>
            </div>
        </div>
        """, unsafe_allow_html=True)

    with col_c:
        st.markdown(f"""
        <div class="insight-card info">
            <div class="badge badge-info">PATRÓN · ALERTA 3</div>
            <h3 style="margin: 16px 0 8px 0; color: #F5F7FA !important; font-size: 22px;">
                {alerta3['dia_es']}s
            </h3>
            <div style="color: #8B95B0; font-size: 13px; margin-bottom: 16px;">
                Día de la semana con mayor desviación
            </div>
            <div style="font-family: 'Fraunces', serif; font-size: 32px; font-weight: 600; color: #5C92FF; line-height: 1;">
                +{alerta3['desv_pct']:.1f}%
            </div>
            <div style="color: #8B95B0; font-size: 12px; margin-top: 4px;">
                Promedio semanal de desviación
            </div>
            <div style="margin-top: 20px; padding-top: 16px; border-top: 1px solid #1F2840;">
                <div style="font-family: 'JetBrains Mono'; font-size: 10px; color: #8B95B0; letter-spacing: 0.1em; text-transform: uppercase;">
                    Costo del patrón
                </div>
                <div style="color: #F5F7FA; font-size: 16px; font-weight: 600; margin-top: 4px;">
                    {fmt_cop(alerta3['desv'])} en {int(alerta3['ordenes'])} órdenes
                </div>
            </div>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("<br><br>", unsafe_allow_html=True)

    # ── EVOLUCIÓN TEMPORAL ──
    st.markdown("### Evolución del costo de vapor en el período")

    df_dia = df_filt.groupby("fecha").agg(
        costo_real=("costo_vapor_real_cop", "sum"),
        costo_std=("costo_vapor_std_cop", "sum"),
        desviacion=("desviacion_cop", "sum"),
    ).reset_index()

    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=df_dia["fecha"], y=df_dia["costo_std"],
        name="Costo estándar",
        line=dict(color="#5A6480", width=2, dash="dash"),
        hovertemplate="<b>%{x|%d %b}</b><br>Estándar: $%{y:,.0f}<extra></extra>",
    ))
    fig.add_trace(go.Scatter(
        x=df_dia["fecha"], y=df_dia["costo_real"],
        name="Costo real",
        line=dict(color="#5C92FF", width=3),
        fill="tonexty",
        fillcolor="rgba(239,68,68,0.1)",
        hovertemplate="<b>%{x|%d %b}</b><br>Real: $%{y:,.0f}<extra></extra>",
    ))
    fig.update_layout(
        height=380,
        hovermode="x unified",
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
        **plot_template(),
    )
    st.plotly_chart(fig, use_container_width=True)


# ════════════════════════════════════════════════════════════════════
# PÁGINA 2 · COSTO REAL POR ORDEN
# ════════════════════════════════════════════════════════════════════
elif pagina.startswith("◆"):
    st.title("Costo Real por Orden")
    st.markdown(f"""<p style="color: #8B95B0; font-size: 16px; margin-top: -16px; margin-bottom: 32px;">
    La trazabilidad que tu ERP no tiene. Cada orden con su costo real, su should-cost, y la desviación explicada.
    </p>""", unsafe_allow_html=True)

    # Top órdenes con mayor desviación
    tab1, tab2, tab3 = st.tabs(["Órdenes con desviación crítica", "Distribución del consumo", "Histórico completo"])

    with tab1:
        st.markdown("##### Top 20 órdenes con mayor desviación absoluta")
        top_ordenes = df_filt.sort_values("desviacion_cop", ascending=False).head(20)[
            ["orden_id", "fecha", "linea", "sku", "turno", "operador",
             "cantidad_producida", "vapor_std_kg", "vapor_real_kg",
             "desviacion_cop", "desviacion_pct", "estado"]
        ].copy()
        top_ordenes["fecha"] = top_ordenes["fecha"].dt.strftime("%d %b")
        top_ordenes["desviacion_cop"] = top_ordenes["desviacion_cop"].apply(lambda x: f"${x:,.0f}")
        top_ordenes["desviacion_pct"] = top_ordenes["desviacion_pct"].apply(lambda x: f"+{x:.1f}%")
        top_ordenes.columns = ["Orden", "Fecha", "Línea", "SKU", "Turno", "Operador",
                                "Cant.", "Vapor Std (kg)", "Vapor Real (kg)",
                                "Desviación", "%", "Estado"]
        st.dataframe(top_ordenes, use_container_width=True, hide_index=True, height=400)

    with tab2:
        st.markdown("##### Distribución del consumo de vapor por unidad — comparación SKU")

        df_sku = df_filt.groupby("sku").agg(
            std_promedio=("vapor_std_kg", lambda x: (x / df_filt.loc[x.index, "cantidad_producida"]).mean()),
            real_min=("vapor_kg_por_unidad", "min"),
            real_max=("vapor_kg_por_unidad", "max"),
            real_promedio=("vapor_kg_por_unidad", "mean"),
            ordenes=("orden_id", "count"),
        ).reset_index().sort_values("real_promedio", ascending=True)

        fig = go.Figure()
        fig.add_trace(go.Scatter(
            x=df_sku["real_min"], y=df_sku["sku"],
            mode="markers", name="Mínimo real",
            marker=dict(color="#10B981", size=12, symbol="line-ns", line=dict(width=2)),
        ))
        fig.add_trace(go.Scatter(
            x=df_sku["real_max"], y=df_sku["sku"],
            mode="markers", name="Máximo real",
            marker=dict(color="#EF4444", size=12, symbol="line-ns", line=dict(width=2)),
        ))
        fig.add_trace(go.Scatter(
            x=df_sku["real_promedio"], y=df_sku["sku"],
            mode="markers", name="Promedio real",
            marker=dict(color="#5C92FF", size=14, symbol="diamond"),
        ))
        # Líneas que conectan min-max
        for _, row in df_sku.iterrows():
            fig.add_shape(
                type="line",
                x0=row["real_min"], x1=row["real_max"],
                y0=row["sku"], y1=row["sku"],
                line=dict(color="#1F2840", width=2),
            )

        fig.update_layout(
            height=500,
            xaxis_title="Vapor consumido por unidad (kg)",
            yaxis_title="",
            **plot_template(),
        )
        st.plotly_chart(fig, use_container_width=True)

        st.markdown("""
        <div class="insight-card info">
            <strong style="color: #5C92FF;">Insight:</strong>
            <span style="color: #F5F7FA;">El rango entre el mínimo y el máximo de cada SKU representa la <strong>variabilidad operativa real</strong> — el dinero que vive en ese rango es lo que SGI te ayuda a recuperar.</span>
        </div>
        """, unsafe_allow_html=True)

    with tab3:
        st.markdown("##### Histórico completo · todas las órdenes filtradas")

        # Buscador
        col1, col2 = st.columns([2, 1])
        with col1:
            buscar = st.text_input("Buscar por orden, SKU u operador", "")
        with col2:
            estado_filtro = st.selectbox("Estado", ["Todos", "OK", "Revisar", "Desviación crítica"])

        df_hist = df_filt.copy()
        if buscar:
            mask = (
                df_hist["orden_id"].str.contains(buscar, case=False, na=False) |
                df_hist["sku"].str.contains(buscar, case=False, na=False) |
                df_hist["operador"].str.contains(buscar, case=False, na=False)
            )
            df_hist = df_hist[mask]
        if estado_filtro != "Todos":
            df_hist = df_hist[df_hist["estado"] == estado_filtro]

        df_show = df_hist[["orden_id", "fecha", "linea", "sku", "turno", "operador",
                            "cantidad_producida", "costo_vapor_real_cop", "desviacion_cop",
                            "desviacion_pct", "estado"]].copy()
        df_show["fecha"] = df_show["fecha"].dt.strftime("%d %b")
        df_show["costo_vapor_real_cop"] = df_show["costo_vapor_real_cop"].apply(lambda x: f"${x:,.0f}")
        df_show["desviacion_cop"] = df_show["desviacion_cop"].apply(lambda x: f"${x:,.0f}")
        df_show["desviacion_pct"] = df_show["desviacion_pct"].apply(lambda x: f"{x:+.1f}%")
        df_show.columns = ["Orden", "Fecha", "Línea", "SKU", "Turno", "Operador",
                            "Cantidad", "Costo real", "Desviación COP", "%", "Estado"]
        st.dataframe(df_show, use_container_width=True, hide_index=True, height=500)

        st.caption(f"Mostrando {len(df_show):,} órdenes")


# ════════════════════════════════════════════════════════════════════
# PÁGINA 3 · ANÁLISIS DE CAUSAS RAÍZ
# ════════════════════════════════════════════════════════════════════
elif pagina.startswith("▦"):
    st.title("Análisis de Causas Raíz")
    st.markdown(f"""<p style="color: #8B95B0; font-size: 16px; margin-top: -16px; margin-bottom: 32px;">
    Por qué se pierde plata. Cruce automático entre línea, turno, operador y SKU.
    </p>""", unsafe_allow_html=True)

    tab1, tab2, tab3, tab4 = st.tabs(["Por turno", "Por operador", "Por línea + SKU", "Pareto general"])

    with tab1:
        col1, col2 = st.columns([1, 1])

        with col1:
            st.markdown("##### Desviación promedio por turno")
            df_turno = df_filt.groupby("turno").agg(
                desv_pct=("desviacion_pct", "mean"),
                desv_cop=("desviacion_cop", "sum"),
                ordenes=("orden_id", "count"),
            ).reset_index()
            df_turno = df_turno.set_index("turno").reindex(["Mañana", "Tarde", "Noche"]).reset_index()

            fig = go.Figure()
            colors = ["#10B981" if v < 5 else ("#F59E0B" if v < 8 else "#EF4444") for v in df_turno["desv_pct"]]
            fig.add_trace(go.Bar(
                x=df_turno["turno"], y=df_turno["desv_pct"],
                marker_color=colors,
                text=[f"+{v:.1f}%" for v in df_turno["desv_pct"]],
                textposition="outside",
                textfont=dict(family="Fraunces", size=18, color="#F5F7FA"),
                hovertemplate="<b>%{x}</b><br>Desviación: +%{y:.1f}%<extra></extra>",
            ))
            fig.update_layout(
                height=350,
                yaxis_title="Desviación promedio (%)",
                showlegend=False,
                **plot_template(),
            )
            st.plotly_chart(fig, use_container_width=True)

        with col2:
            st.markdown("##### Pérdida acumulada por turno")
            fig2 = px.bar(
                df_turno.sort_values("desv_cop", ascending=True),
                x="desv_cop", y="turno", orientation="h",
                text=df_turno.sort_values("desv_cop", ascending=True)["desv_cop"].apply(lambda x: fmt_cop(x)),
                color_discrete_sequence=["#5C92FF"],
            )
            fig2.update_traces(textposition="outside", textfont=dict(family="Fraunces", size=14, color="#F5F7FA"))
            fig2.update_layout(
                height=350,
                xaxis_title="Pérdida acumulada (COP)",
                yaxis_title="",
                **plot_template(),
            )
            st.plotly_chart(fig2, use_container_width=True)

        # Insight
        peor_turno = df_turno.loc[df_turno["desv_pct"].idxmax()]
        st.markdown(f"""
        <div class="insight-card critical">
            <div class="badge badge-critical">Patrón identificado</div>
            <h3 style="margin: 12px 0 8px 0; color: #F5F7FA !important;">
                El turno {peor_turno['turno']} concentra la mayor ineficiencia
            </h3>
            <p style="color: #8B95B0; font-size: 14px; line-height: 1.6;">
                Las órdenes del turno {peor_turno['turno']} tienen un consumo de vapor <strong style="color: #EF4444;">+{peor_turno['desv_pct']:.1f}% sobre el estándar</strong>,
                contra el promedio de los otros turnos. Esto representa una pérdida acumulada de <strong style="color: #F5F7FA;">{fmt_cop(peor_turno['desv_cop'])}</strong>
                en {int(peor_turno['ordenes'])} órdenes del período.
            </p>
        </div>
        """, unsafe_allow_html=True)

    with tab2:
        st.markdown("##### Ranking de operadores · desviación promedio")

        df_op = df_filt.groupby(["operador", "linea", "turno"]).agg(
            desv_pct=("desviacion_pct", "mean"),
            desv_cop=("desviacion_cop", "sum"),
            ordenes=("orden_id", "count"),
        ).reset_index()
        df_op = df_op[df_op["ordenes"] >= 5].sort_values("desv_pct", ascending=False)

        fig = px.bar(
            df_op.head(10).sort_values("desv_pct"),
            x="desv_pct", y="operador", orientation="h",
            color="desv_pct",
            color_continuous_scale=["#10B981", "#F59E0B", "#EF4444"],
            hover_data={"linea": True, "turno": True, "ordenes": True, "desv_cop": ":,.0f"},
            text=df_op.head(10).sort_values("desv_pct")["desv_pct"].apply(lambda x: f"+{x:.1f}%"),
        )
        fig.update_traces(textposition="outside", textfont=dict(family="Fraunces", size=12))
        fig.update_layout(
            height=480,
            xaxis_title="Desviación promedio (%)",
            yaxis_title="",
            coloraxis_showscale=False,
            **plot_template(),
        )
        st.plotly_chart(fig, use_container_width=True)

        peor_op = df_op.iloc[0]
        mejor_op = df_op.iloc[-1]

        col_a, col_b = st.columns(2)
        with col_a:
            st.markdown(f"""
            <div class="insight-card critical">
                <div class="badge badge-critical">Mayor desviación</div>
                <h3 style="margin: 12px 0 8px 0; color: #F5F7FA !important; font-size: 20px;">{peor_op['operador']}</h3>
                <div style="color: #8B95B0; font-size: 13px; margin-bottom: 12px;">{peor_op['linea']} · {peor_op['turno']}</div>
                <div style="font-family: 'Fraunces'; font-size: 28px; font-weight: 600; color: #EF4444;">+{peor_op['desv_pct']:.1f}%</div>
                <div style="color: #8B95B0; font-size: 12px; margin-top: 8px;">{int(peor_op['ordenes'])} órdenes · pérdida {fmt_cop(peor_op['desv_cop'])}</div>
            </div>
            """, unsafe_allow_html=True)
        with col_b:
            st.markdown(f"""
            <div class="insight-card success">
                <div class="badge badge-success">Mejor desempeño</div>
                <h3 style="margin: 12px 0 8px 0; color: #F5F7FA !important; font-size: 20px;">{mejor_op['operador']}</h3>
                <div style="color: #8B95B0; font-size: 13px; margin-bottom: 12px;">{mejor_op['linea']} · {mejor_op['turno']}</div>
                <div style="font-family: 'Fraunces'; font-size: 28px; font-weight: 600; color: #10B981;">{mejor_op['desv_pct']:+.1f}%</div>
                <div style="color: #8B95B0; font-size: 12px; margin-top: 8px;">{int(mejor_op['ordenes'])} órdenes · referencia interna</div>
            </div>
            """, unsafe_allow_html=True)

    with tab3:
        st.markdown("##### Heatmap · pérdida acumulada por línea y SKU")

        df_pivot = df_filt.pivot_table(
            index="sku", columns="linea", values="desviacion_cop", aggfunc="sum", fill_value=0
        )

        fig = go.Figure(go.Heatmap(
            z=df_pivot.values,
            x=df_pivot.columns, y=df_pivot.index,
            colorscale=[[0, "#0A0E1A"], [0.5, "#5C92FF"], [1, "#EF4444"]],
            text=[[fmt_cop(v) if v > 0 else "" for v in row] for row in df_pivot.values],
            texttemplate="%{text}",
            textfont={"family": "Inter", "size": 11, "color": "#F5F7FA"},
            hovertemplate="<b>%{y}</b><br>%{x}<br>Pérdida: $%{z:,.0f}<extra></extra>",
        ))
        fig.update_layout(
            height=500,
            xaxis_title="",
            yaxis_title="",
            **plot_template(),
        )
        st.plotly_chart(fig, use_container_width=True)

    with tab4:
        st.markdown("##### Pareto · 80% de la pérdida está en pocas combinaciones")

        df_pareto = df_filt.groupby(["linea", "sku", "turno"]).agg(
            desv=("desviacion_cop", "sum"),
            ordenes=("orden_id", "count"),
        ).reset_index().sort_values("desv", ascending=False)
        df_pareto = df_pareto[df_pareto["desv"] > 0].head(15)
        df_pareto["combo"] = df_pareto["sku"] + " · " + df_pareto["turno"]
        df_pareto["acumulado_pct"] = (df_pareto["desv"].cumsum() / df_pareto["desv"].sum()) * 100

        fig = go.Figure()
        fig.add_trace(go.Bar(
            x=df_pareto["combo"], y=df_pareto["desv"],
            marker_color="#5C92FF",
            yaxis="y",
            name="Pérdida COP",
            hovertemplate="<b>%{x}</b><br>Pérdida: $%{y:,.0f}<extra></extra>",
        ))
        fig.add_trace(go.Scatter(
            x=df_pareto["combo"], y=df_pareto["acumulado_pct"],
            mode="lines+markers",
            line=dict(color="#F59E0B", width=2),
            marker=dict(size=8),
            yaxis="y2",
            name="% acumulado",
            hovertemplate="<b>%{x}</b><br>Acumulado: %{y:.0f}%<extra></extra>",
        ))
        fig.update_layout(
            height=500,
            xaxis=dict(tickangle=-45),
            yaxis=dict(title="Pérdida (COP)", gridcolor="#1F2840"),
            yaxis2=dict(title="% acumulado", overlaying="y", side="right", range=[0,100], gridcolor="rgba(0,0,0,0)"),
            legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
            **{k: v for k, v in plot_template().items() if k not in ["xaxis", "yaxis"]},
        )
        st.plotly_chart(fig, use_container_width=True)

        n_para_80 = (df_pareto["acumulado_pct"] <= 80).sum() + 1
        st.markdown(f"""
        <div class="insight-card info">
            <strong style="color: #5C92FF;">Pareto identifica que:</strong>
            <span style="color: #F5F7FA;">Las primeras <strong>{n_para_80} combinaciones</strong> de SKU + turno concentran el 80% de toda la pérdida.
            Atacar específicamente estos focos ofrece el mayor ROI por hora invertida del equipo.</span>
        </div>
        """, unsafe_allow_html=True)


# ════════════════════════════════════════════════════════════════════
# PÁGINA 4 · RECOMENDACIONES IA
# ════════════════════════════════════════════════════════════════════
elif pagina.startswith("✦"):
    st.title("Recomendaciones del modelo predictivo")
    st.markdown(f"""<p style="color: #8B95B0; font-size: 16px; margin-top: -16px; margin-bottom: 32px;">
    Las 5 acciones específicas para implementar este mes, ordenadas por impacto cuantificado.
    </p>""", unsafe_allow_html=True)

    # Calcular recomendaciones reales basadas en los datos
    # Recomendación 1: Capacitar al peor operador-turno
    peor_combo = df_filt.groupby(["operador", "linea", "turno"]).agg(
        desv=("desviacion_cop", "sum"),
        desv_pct=("desviacion_pct", "mean"),
        ordenes=("orden_id", "count"),
    ).reset_index()
    peor_combo = peor_combo[peor_combo["ordenes"] >= 5].sort_values("desv", ascending=False).iloc[0]

    # Recomendación 2: Cambiar parámetros del peor SKU
    peor_sku = df_filt.groupby("sku").agg(
        desv=("desviacion_cop", "sum"),
        desv_pct=("desviacion_pct", "mean"),
        ordenes=("orden_id", "count"),
        linea=("linea", "first"),
    ).reset_index().sort_values("desv", ascending=False).iloc[0]

    # Recomendación 3: Atacar el peor turno
    df_filt["dia_semana"] = df_filt["fecha"].dt.day_name()
    desv_lunes = df_filt[df_filt["dia_semana"] == "Monday"]["desviacion_pct"].mean()
    desv_otros = df_filt[df_filt["dia_semana"] != "Monday"]["desviacion_pct"].mean()
    impacto_lunes = df_filt[df_filt["dia_semana"] == "Monday"]["desviacion_cop"].sum() * 0.5

    # Recomendación 4: Línea con mayor potencial
    peor_linea = df_filt.groupby("linea").agg(
        desv=("desviacion_cop", "sum"),
        ordenes=("orden_id", "count"),
    ).reset_index().sort_values("desv", ascending=False).iloc[0]

    # Recomendación 5: SKUs con baja consistencia (rango muy amplio)
    df_var = df_filt.groupby("sku").agg(
        rango=("vapor_kg_por_unidad", lambda x: x.max() - x.min()),
        promedio=("vapor_kg_por_unidad", "mean"),
        ordenes=("orden_id", "count"),
    ).reset_index()
    df_var["coef_var"] = df_var["rango"] / df_var["promedio"]
    sku_inconsistente = df_var.sort_values("coef_var", ascending=False).iloc[0]
    impacto_consistencia = df_filt[df_filt["sku"] == sku_inconsistente["sku"]]["desviacion_cop"].sum() * 0.4

    recomendaciones = [
        {
            "prioridad": 1,
            "tipo": "Capacitación dirigida",
            "color": RED,
            "color_class": "critical",
            "titulo": f"Capacitar a {peor_combo['operador']} en operación de {peor_combo['linea']}",
            "descripcion": f"El operador presenta una desviación promedio de +{peor_combo['desv_pct']:.1f}% sobre el estándar, "
                          f"concentrando una pérdida acumulada de {fmt_cop(peor_combo['desv'])} en {int(peor_combo['ordenes'])} órdenes "
                          f"durante el turno {peor_combo['turno']}. Comparado con el operador de mejor desempeño en la misma línea, "
                          f"existe una brecha medible y entrenable.",
            "accion": "Sesión de capacitación de 4h con el operador de referencia interna + observación de turno + ajuste de procedimiento estándar.",
            "impacto_mensual": peor_combo['desv'] / 3 * 0.6,  # 60% recuperable, mensualizado
            "tiempo_implementacion": "1 semana",
            "complejidad": "Baja",
        },
        {
            "prioridad": 2,
            "tipo": "Optimización de receta",
            "color": ORANGE,
            "color_class": "warning",
            "titulo": f"Revisar parámetros estándar de {peor_sku['sku']}",
            "descripcion": f"Este SKU presenta consistentemente +{peor_sku['desv_pct']:.1f}% de desviación en {int(peor_sku['ordenes'])} órdenes del período, "
                          f"acumulando {fmt_cop(peor_sku['desv'])} de exceso. La consistencia del patrón sugiere que el estándar de consumo "
                          f"establecido en el ERP puede estar desactualizado o que existen condiciones de proceso recuperables.",
            "accion": "Auditoría de los parámetros de proceso (temperatura, tiempo, presión) durante 5 corridas. Comparar con receta original. Ajustar.",
            "impacto_mensual": peor_sku['desv'] / 3 * 0.45,
            "tiempo_implementacion": "2-3 semanas",
            "complejidad": "Media",
        },
        {
            "prioridad": 3,
            "tipo": "Procedimiento de arranque",
            "color": ORANGE,
            "color_class": "warning",
            "titulo": "Implementar protocolo de arranque controlado los lunes",
            "descripcion": f"Las órdenes producidas los lunes muestran +{desv_lunes-desv_otros:.1f} puntos porcentuales más de desviación "
                          f"que el promedio de otros días. Esto sugiere que el arranque de semana después del paro dominical genera "
                          f"un sobreconsumo evitable que se mantiene durante toda la jornada.",
            "accion": "Protocolo de pre-calentamiento controlado domingo en la noche + checklist de arranque para supervisor de turno mañana del lunes.",
            "impacto_mensual": impacto_lunes / 3,
            "tiempo_implementacion": "1 semana",
            "complejidad": "Baja",
        },
        {
            "prioridad": 4,
            "tipo": "Foco de inversión",
            "color": BLUE,
            "color_class": "info",
            "titulo": f"Priorizar {peor_linea['linea']} para próximo proyecto de mejora",
            "descripcion": f"Esta línea concentra {fmt_cop(peor_linea['desv'])} de pérdida acumulada en el período, "
                          f"siendo el área de mayor oportunidad absoluta de la planta. Cualquier inversión en mantenimiento, "
                          f"automatización o capacitación dirigida a esta línea tendrá el mayor retorno por peso invertido.",
            "accion": "Diagnóstico técnico profundo de la línea: estado de aislamiento térmico, calibración de instrumentos, fugas en la red de vapor.",
            "impacto_mensual": peor_linea['desv'] / 3 * 0.3,
            "tiempo_implementacion": "1 mes",
            "complejidad": "Alta",
        },
        {
            "prioridad": 5,
            "tipo": "Estandarización",
            "color": BLUE,
            "color_class": "info",
            "titulo": f"Estandarizar procedimiento operativo para {sku_inconsistente['sku']}",
            "descripcion": f"Este SKU presenta el mayor coeficiente de variación entre órdenes — el rango de consumo entre la orden "
                          f"más eficiente y la menos eficiente es de {sku_inconsistente['rango']:.2f} kg/unidad. Esto indica que distintos "
                          f"operadores o turnos están ejecutando el mismo SKU de formas diferentes.",
            "accion": "Documentar procedimiento operativo estándar (POE) con el operador de mejor desempeño. Distribuir y entrenar a todos los turnos.",
            "impacto_mensual": impacto_consistencia / 3,
            "tiempo_implementacion": "3 semanas",
            "complejidad": "Media",
        },
    ]

    impacto_total_mensual = sum(r["impacto_mensual"] for r in recomendaciones)
    impacto_anual = impacto_total_mensual * 12

    # Header con impacto total
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("Impacto mensual estimado", fmt_cop(impacto_total_mensual), "Si implementas las 5", delta_color="off")
    with col2:
        st.metric("Impacto anual proyectado", fmt_cop(impacto_anual), "Recurrente", delta_color="off")
    with col3:
        st.metric("Tiempo total de implementación", "4 semanas", "En paralelo", delta_color="off")

    st.markdown("<br>", unsafe_allow_html=True)

    # Renderizar cada recomendación
    for rec in recomendaciones:
        st.markdown(f"""
        <div class="action-item" style="border-left: 4px solid {rec['color']};">
            <div style="display: flex; justify-content: space-between; align-items: flex-start; margin-bottom: 12px;">
                <div>
                    <div class="badge badge-{rec['color_class']}">PRIORIDAD {rec['prioridad']} · {rec['tipo']}</div>
                    <h3 style="margin: 12px 0 4px 0; color: #F5F7FA !important; font-size: 22px;">{rec['titulo']}</h3>
                </div>
                <div style="text-align: right;">
                    <div class="action-impact">{fmt_cop(rec['impacto_mensual'])}</div>
                    <div style="font-family: 'JetBrains Mono'; font-size: 10px; color: #8B95B0; letter-spacing: 0.1em; text-transform: uppercase; margin-top: 2px;">
                        Impacto mensual
                    </div>
                </div>
            </div>
            <p style="color: #8B95B0; line-height: 1.6; margin: 16px 0;">{rec['descripcion']}</p>
            <div style="background: #0A0E1A; border-radius: 8px; padding: 16px; margin: 16px 0;">
                <div style="font-family: 'JetBrains Mono'; font-size: 10px; color: #5C92FF; letter-spacing: 0.1em; text-transform: uppercase; margin-bottom: 8px;">
                    Acción concreta
                </div>
                <div style="color: #F5F7FA; font-size: 14px; line-height: 1.6;">{rec['accion']}</div>
            </div>
            <div style="display: flex; gap: 24px; margin-top: 16px; padding-top: 16px; border-top: 1px solid #1F2840;">
                <div>
                    <div style="font-family: 'JetBrains Mono'; font-size: 10px; color: #8B95B0; text-transform: uppercase; letter-spacing: 0.1em;">Tiempo</div>
                    <div style="color: #F5F7FA; font-size: 13px; font-weight: 500; margin-top: 2px;">{rec['tiempo_implementacion']}</div>
                </div>
                <div>
                    <div style="font-family: 'JetBrains Mono'; font-size: 10px; color: #8B95B0; text-transform: uppercase; letter-spacing: 0.1em;">Complejidad</div>
                    <div style="color: #F5F7FA; font-size: 13px; font-weight: 500; margin-top: 2px;">{rec['complejidad']}</div>
                </div>
                <div>
                    <div style="font-family: 'JetBrains Mono'; font-size: 10px; color: #8B95B0; text-transform: uppercase; letter-spacing: 0.1em;">ROI estimado</div>
                    <div style="color: #10B981; font-size: 13px; font-weight: 500; margin-top: 2px;">Alto</div>
                </div>
            </div>
        </div>
        """, unsafe_allow_html=True)


# ════════════════════════════════════════════════════════════════════
# PÁGINA 5 · SIMULADOR DE ESCENARIOS
# ════════════════════════════════════════════════════════════════════
elif pagina.startswith("⚙"):
    st.title("Simulador de Escenarios")
    st.markdown(f"""<p style="color: #8B95B0; font-size: 16px; margin-top: -16px; margin-bottom: 32px;">
    Modela el impacto en pesos de cualquier cambio operativo antes de ejecutarlo en planta.
    </p>""", unsafe_allow_html=True)

    col_inputs, col_resultados = st.columns([1, 1.3])

    with col_inputs:
        st.markdown("### Parámetros del escenario")

        st.markdown("##### Línea a simular")
        linea_sim = st.selectbox("Línea", sorted(df_filt["linea"].unique()), label_visibility="collapsed")

        df_linea = df_filt[df_filt["linea"] == linea_sim]

        st.markdown("##### Cambio 1 · Mejorar al peor operador")
        operadores_linea = df_linea.groupby("operador").agg(desv=("desviacion_pct", "mean")).reset_index()
        operadores_linea = operadores_linea.sort_values("desv", ascending=False)
        peor_op_linea = operadores_linea.iloc[0]["operador"] if len(operadores_linea) else None

        mejorar_op = st.checkbox(f"Capacitar a {peor_op_linea} hasta el promedio del equipo", value=True)

        st.markdown("##### Cambio 2 · Estandarización del turno noche")
        mejorar_noche = st.checkbox("Reducir desviación del turno noche al nivel del turno mañana", value=True)

        st.markdown("##### Cambio 3 · Ajuste de receta")
        sku_sim_options = sorted(df_linea["sku"].unique())
        sku_sim = st.selectbox("SKU a optimizar", sku_sim_options)
        reduccion_sku = st.slider("Reducción esperada del consumo del SKU (%)", 0, 15, 8)

        st.markdown("##### Volumen futuro")
        volumen_factor = st.slider("Factor de volumen vs período actual", 0.7, 1.5, 1.0, 0.05)

    with col_resultados:
        st.markdown("### Impacto proyectado")

        # CÁLCULO DEL ESCENARIO
        # Baseline: desviación actual de la línea
        baseline_costo = df_linea["costo_vapor_real_cop"].sum()
        baseline_desv = df_linea["desviacion_cop"].sum()

        ahorro_simulado = 0

        # Cambio 1: mejorar al peor operador
        if mejorar_op and peor_op_linea:
            df_peor = df_linea[df_linea["operador"] == peor_op_linea]
            promedio_equipo = df_linea[df_linea["operador"] != peor_op_linea]["desviacion_pct"].mean()
            mejora = (df_peor["desviacion_pct"].mean() - promedio_equipo) / 100
            ahorro_op = df_peor["costo_vapor_real_cop"].sum() * mejora
            ahorro_simulado += max(0, ahorro_op)

        # Cambio 2: turno noche al nivel del de mañana
        if mejorar_noche:
            df_noche = df_linea[df_linea["turno"] == "Noche"]
            df_manana = df_linea[df_linea["turno"] == "Mañana"]
            if len(df_noche) > 0 and len(df_manana) > 0:
                desv_noche = df_noche["desviacion_pct"].mean() / 100
                desv_manana = df_manana["desviacion_pct"].mean() / 100
                mejora_noche = max(0, desv_noche - desv_manana)
                ahorro_noche = df_noche["costo_vapor_std_cop"].sum() * mejora_noche
                ahorro_simulado += ahorro_noche

        # Cambio 3: receta SKU
        df_sku_sim = df_linea[df_linea["sku"] == sku_sim]
        ahorro_sku = df_sku_sim["costo_vapor_real_cop"].sum() * (reduccion_sku / 100)
        ahorro_simulado += ahorro_sku

        # Aplicar factor de volumen
        ahorro_simulado *= volumen_factor

        # Costo proyectado
        costo_proyectado = (baseline_costo - ahorro_simulado) * volumen_factor
        ahorro_anual = ahorro_simulado * 4  # extrapolar 90 días a año

        # Métricas resultado
        col1, col2 = st.columns(2)
        with col1:
            st.metric(
                "Ahorro proyectado · período",
                fmt_cop(ahorro_simulado),
                f"-{ahorro_simulado/baseline_costo*100:.1f}% del costo base",
                delta_color="normal",
            )
        with col2:
            st.metric(
                "Ahorro proyectado · 12 meses",
                fmt_cop(ahorro_anual),
                "Recurrente",
                delta_color="off",
            )

        # Comparación visual
        fig = go.Figure()
        fig.add_trace(go.Bar(
            x=["Costo actual", "Costo proyectado"],
            y=[baseline_costo, costo_proyectado],
            marker_color=["#5A6480", "#10B981"],
            text=[fmt_cop(baseline_costo), fmt_cop(costo_proyectado)],
            textposition="outside",
            textfont=dict(family="Fraunces", size=18, color="#F5F7FA"),
        ))
        fig.update_layout(
            height=380,
            showlegend=False,
            yaxis_title="Costo de vapor (COP)",
            **plot_template(),
        )
        st.plotly_chart(fig, use_container_width=True)

        # Desglose
        st.markdown("##### Desglose del ahorro")
        if mejorar_op and peor_op_linea:
            ahorro_op_disp = max(0, df_linea[df_linea["operador"] == peor_op_linea]["costo_vapor_real_cop"].sum() *
                                ((df_linea[df_linea["operador"] == peor_op_linea]["desviacion_pct"].mean() -
                                  df_linea[df_linea["operador"] != peor_op_linea]["desviacion_pct"].mean()) / 100))
            st.markdown(f"""<div style="display: flex; justify-content: space-between; padding: 12px 0; border-bottom: 1px solid #1F2840;">
            <span style="color: #F5F7FA;">Capacitación · {peor_op_linea}</span>
            <span style="font-family: 'JetBrains Mono'; color: #10B981; font-weight: 600;">{fmt_cop(ahorro_op_disp * volumen_factor)}</span>
            </div>""", unsafe_allow_html=True)

        if mejorar_noche:
            df_noche = df_linea[df_linea["turno"] == "Noche"]
            df_manana_in = df_linea[df_linea["turno"] == "Mañana"]
            if len(df_noche) > 0 and len(df_manana_in) > 0:
                mejora_noche_in = max(0, (df_noche["desviacion_pct"].mean() - df_manana_in["desviacion_pct"].mean()) / 100)
                ahorro_noche_disp = df_noche["costo_vapor_std_cop"].sum() * mejora_noche_in * volumen_factor
                st.markdown(f"""<div style="display: flex; justify-content: space-between; padding: 12px 0; border-bottom: 1px solid #1F2840;">
                <span style="color: #F5F7FA;">Estandarización turno noche</span>
                <span style="font-family: 'JetBrains Mono'; color: #10B981; font-weight: 600;">{fmt_cop(ahorro_noche_disp)}</span>
                </div>""", unsafe_allow_html=True)

        st.markdown(f"""<div style="display: flex; justify-content: space-between; padding: 12px 0; border-bottom: 1px solid #1F2840;">
        <span style="color: #F5F7FA;">Ajuste de receta · {sku_sim} (-{reduccion_sku}%)</span>
        <span style="font-family: 'JetBrains Mono'; color: #10B981; font-weight: 600;">{fmt_cop(ahorro_sku * volumen_factor)}</span>
        </div>""", unsafe_allow_html=True)

        # Insight final
        if ahorro_simulado > 0:
            st.markdown(f"""
            <div class="insight-card success" style="margin-top: 24px;">
                <strong style="color: #10B981;">Recomendación:</strong>
                <span style="color: #F5F7FA;">Este escenario combinado generaría un ahorro recurrente de <strong>{fmt_cop(ahorro_anual)}/año</strong>
                en {linea_sim}. La inversión necesaria (capacitación + auditoría de receta) se estima en menos de 4 semanas de equipo
                con un ROI superior al 300%.</span>
            </div>
            """, unsafe_allow_html=True)


# ════════════════════════════════════════════════════════════════════
# FOOTER (siempre visible)
# ════════════════════════════════════════════════════════════════════
st.markdown("<br><br>", unsafe_allow_html=True)
st.markdown("""
<div style="text-align: center; padding: 24px; border-top: 1px solid #1F2840; margin-top: 48px;">
    <div style="font-family: 'JetBrains Mono', monospace; font-size: 11px; color: #5A6480; letter-spacing: 0.1em;">
        SGI · COST INTELLIGENCE PLATFORM · DEMO
    </div>
    <div style="color: #5A6480; font-size: 11px; margin-top: 8px;">
        Datos simulados de planta industrial de lácteos · Funcional para cualquier industria con insumos críticos medibles
    </div>
</div>
""", unsafe_allow_html=True)
