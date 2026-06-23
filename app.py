pip install streamlit pandas plotly

import streamlit as st
import pandas as pd
import json
import os
from datetime import date, datetime
import plotly.express as px
import plotly.graph_objects as go

# ── Config ──────────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Mis Finanzas",
    page_icon="💜",
    layout="wide",
    initial_sidebar_state="expanded"
)

DATA_FILE = "datos.json"
CATEGORIAS_GASTO = ["Vivienda", "Alimentación", "Transporte", "Entretenimiento", "Salud", "Educación", "Ropa", "Otros"]

# ── Estilos ──────────────────────────────────────────────────────────────────
st.markdown("""
<style>
    .metric-card {
        background: #EEEDFE;
        border-radius: 12px;
        padding: 1rem 1.2rem;
        border-left: 4px solid #534AB7;
    }
    .metric-label { font-size: 12px; color: #534AB7; font-weight: 600; margin-bottom: 4px; }
    .metric-value { font-size: 24px; font-weight: 700; color: #3C3489; }
    .meta-card {
        background: white;
        border-radius: 12px;
        padding: 1rem;
        border: 1px solid #D3D1C7;
        margin-bottom: 10px;
    }
    .meta-title { font-weight: 600; color: #3C3489; font-size: 15px; }
    .meta-sub { font-size: 12px; color: #888780; margin-top: 2px; }
    h1, h2, h3 { color: #3C3489; }
</style>
""", unsafe_allow_html=True)

# ── Persistencia ─────────────────────────────────────────────────────────────
def cargar_datos():
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, "r") as f:
            return json.load(f)
    return {"movimientos": [], "metas": []}

def guardar_datos(datos):
    with open(DATA_FILE, "w") as f:
        json.dump(datos, f, ensure_ascii=False, indent=2)

datos = cargar_datos()

# ── Sidebar ───────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("## 💜 Mis Finanzas")
    st.markdown("---")
    pagina = st.radio("Navegación", ["📊 Dashboard", "💰 Movimientos", "🎯 Metas"], label_visibility="collapsed")
    st.markdown("---")
    st.caption("Tu app de finanzas personales · v1.0")

# ════════════════════════════════════════════════════════════════════════════
# PÁGINA: DASHBOARD
# ════════════════════════════════════════════════════════════════════════════
if pagina == "📊 Dashboard":
    st.title("📊 Dashboard")

    movs = pd.DataFrame(datos["movimientos"]) if datos["movimientos"] else pd.DataFrame(columns=["fecha","categoria","tipo","monto","descripcion"])
    metas = datos["metas"]

    # Filtro de mes
    mes_actual = date.today().strftime("%Y-%m")
    col_fil, _ = st.columns([2, 4])
    with col_fil:
        mes_sel = st.text_input("Mes (YYYY-MM)", value=mes_actual)

    if not movs.empty:
        movs["mes"] = pd.to_datetime(movs["fecha"]).dt.strftime("%Y-%m")
        movs_mes = movs[movs["mes"] == mes_sel]
    else:
        movs_mes = movs

    ingresos = movs_mes[movs_mes["tipo"] == "Ingreso"]["monto"].sum() if not movs_mes.empty else 0
    gastos   = movs_mes[movs_mes["tipo"] == "Gasto"]["monto"].sum()   if not movs_mes.empty else 0
    balance  = ingresos - gastos
    pct_ahorro = (balance / ingresos * 100) if ingresos > 0 else 0

    # Métricas
    c1, c2, c3, c4 = st.columns(4)
    with c1:
        st.markdown(f"""<div class="metric-card">
            <div class="metric-label">💚 INGRESOS</div>
            <div class="metric-value">${ingresos:,.0f}</div></div>""", unsafe_allow_html=True)
    with c2:
        st.markdown(f"""<div class="metric-card" style="border-left-color:#A32D2D; background:#FCEBEB;">
            <div class="metric-label" style="color:#A32D2D;">🔴 GASTOS</div>
            <div class="metric-value" style="color:#A32D2D;">${gastos:,.0f}</div></div>""", unsafe_allow_html=True)
    with c3:
        color = "#0F6E56" if balance >= 0 else "#A32D2D"
        bg    = "#E1F5EE" if balance >= 0 else "#FCEBEB"
        st.markdown(f"""<div class="metric-card" style="border-left-color:{color}; background:{bg};">
            <div class="metric-label" style="color:{color};">💰 BALANCE</div>
            <div class="metric-value" style="color:{color};">${balance:,.0f}</div></div>""", unsafe_allow_html=True)
    with c4:
        st.markdown(f"""<div class="metric-card" style="border-left-color:#185FA5; background:#E6F1FB;">
            <div class="metric-label" style="color:#185FA5;">📈 % AHORRADO</div>
            <div class="metric-value" style="color:#185FA5;">{pct_ahorro:.1f}%</div></div>""", unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    # Gráficas
    if not movs_mes.empty and gastos > 0:
        col_g1, col_g2 = st.columns(2)
        with col_g1:
            st.subheader("Gastos por categoría")
            gastos_cat = movs_mes[movs_mes["tipo"] == "Gasto"].groupby("categoria")["monto"].sum().reset_index()
            fig = px.pie(gastos_cat, values="monto", names="categoria",
                         color_discrete_sequence=["#534AB7","#0F6E56","#185FA5","#A32D2D","#BA7517","#639922","#3C3489","#888780"])
            fig.update_layout(margin=dict(t=0,b=0,l=0,r=0), height=280)
            st.plotly_chart(fig, use_container_width=True)

        with col_g2:
            st.subheader("Ingresos vs Gastos")
            fig2 = go.Figure(go.Bar(
                x=["Ingresos", "Gastos", "Balance"],
                y=[ingresos, gastos, balance],
                marker_color=["#0F6E56", "#A32D2D", "#534AB7"],
                text=[f"${v:,.0f}" for v in [ingresos, gastos, balance]],
                textposition="outside"
            ))
            fig2.update_layout(margin=dict(t=0,b=0,l=0,r=0), height=280, showlegend=False)
            st.plotly_chart(fig2, use_container_width=True)
    else:
        st.info("Registra movimientos para ver las gráficas 👆")

    # Metas
    st.subheader("🎯 Mis metas")
    if metas:
        cols = st.columns(min(len(metas), 3))
        for i, meta in enumerate(metas):
            obj     = meta.get("objetivo", 0)
            ahorro  = meta.get("ahorrado", 0)
            pct     = (ahorro / obj * 100) if obj > 0 else 0
            faltan  = max(0, obj - ahorro)
            with cols[i % 3]:
                st.markdown(f"""<div class="meta-card">
                    <div class="meta-title">{meta.get('emoji','🎯')} {meta['nombre']}</div>
                    <div class="meta-sub">Meta: ${obj:,.0f}</div>
                    <div class="meta-sub">Ahorrado: ${ahorro:,.0f} · Faltan: ${faltan:,.0f}</div>
                </div>""", unsafe_allow_html=True)
                st.progress(min(pct / 100, 1.0), text=f"{pct:.0f}%")
    else:
        st.info("Aún no tienes metas. ¡Ve a la pestaña 🎯 Metas para crear una!")

# ════════════════════════════════════════════════════════════════════════════
# PÁGINA: MOVIMIENTOS
# ════════════════════════════════════════════════════════════════════════════
elif pagina == "💰 Movimientos":
    st.title("💰 Movimientos")

    # Formulario
    with st.expander("➕ Registrar nuevo movimiento", expanded=True):
        c1, c2 = st.columns(2)
        with c1:
            fecha  = st.date_input("Fecha", value=date.today())
            tipo   = st.selectbox("Tipo", ["Gasto", "Ingreso"])
        with c2:
            cat_ops = CATEGORIAS_GASTO if tipo == "Gasto" else ["Salario", "Freelance", "Otros ingresos"]
            cat    = st.selectbox("Categoría", cat_ops)
            monto  = st.number_input("Monto (COP $)", min_value=0, step=1000)
        desc = st.text_input("Descripción (opcional)")
        if st.button("Guardar movimiento", type="primary"):
            if monto > 0:
                datos["movimientos"].append({
                    "fecha": str(fecha),
                    "categoria": cat,
                    "tipo": tipo,
                    "monto": monto,
                    "descripcion": desc
                })
                guardar_datos(datos)
                st.success("✅ Movimiento guardado")
                st.rerun()
            else:
                st.warning("El monto debe ser mayor a 0")

    # Tabla
    st.subheader("Historial")
    if datos["movimientos"]:
        df = pd.DataFrame(datos["movimientos"])
        df = df.sort_values("fecha", ascending=False)
        df["monto"] = df["monto"].apply(lambda x: f"${x:,.0f}")
        df.columns = ["Fecha", "Categoría", "Tipo", "Monto", "Descripción"]
        st.dataframe(df, use_container_width=True, hide_index=True)

        if st.button("🗑️ Borrar todos los movimientos"):
            datos["movimientos"] = []
            guardar_datos(datos)
            st.rerun()
    else:
        st.info("Aún no tienes movimientos registrados.")

# ════════════════════════════════════════════════════════════════════════════
# PÁGINA: METAS
# ════════════════════════════════════════════════════════════════════════════
elif pagina == "🎯 Metas":
    st.title("🎯 Mis metas")

    with st.expander("➕ Crear nueva meta", expanded=True):
        c1, c2 = st.columns(2)
        with c1:
            nombre  = st.text_input("¿Cuál es tu sueño?", placeholder="Ej: Viaje a Europa")
            emoji   = st.text_input("Emoji (opcional)", value="🎯", max_chars=2)
        with c2:
            objetivo = st.number_input("Cuánto necesitas (COP $)", min_value=0, step=100000)
            ahorrado = st.number_input("Cuánto ya tienes ahorrado (COP $)", min_value=0, step=100000)
        fecha_limite = st.date_input("Fecha límite")

        if st.button("Guardar meta", type="primary"):
            if nombre and objetivo > 0:
                datos["metas"].append({
                    "nombre": nombre,
                    "emoji": emoji,
                    "objetivo": objetivo,
                    "ahorrado": ahorrado,
                    "fecha_limite": str(fecha_limite)
                })
                guardar_datos(datos)
                st.success("✅ Meta guardada")
                st.rerun()
            else:
                st.warning("Escribe un nombre y un objetivo mayor a 0")

    st.subheader("Mis sueños")
    if datos["metas"]:
        for i, meta in enumerate(datos["metas"]):
            obj    = meta.get("objetivo", 0)
            ahorro = meta.get("ahorrado", 0)
            pct    = (ahorro / obj * 100) if obj > 0 else 0
            faltan = max(0, obj - ahorro)

            # Calcular cuota mensual
            try:
                fl = datetime.strptime(meta.get("fecha_limite", ""), "%Y-%m-%d").date()
                hoy = date.today()
                meses = max(1, (fl.year - hoy.year) * 12 + (fl.month - hoy.month))
                cuota = faltan / meses
            except:
                cuota = 0
                meses = 0

            with st.container():
                c1, c2, c3 = st.columns([3, 2, 1])
                with c1:
                    st.markdown(f"**{meta.get('emoji','🎯')} {meta['nombre']}**")
                    st.progress(min(pct / 100, 1.0), text=f"{pct:.0f}% · ${ahorro:,.0f} de ${obj:,.0f}")
                with c2:
                    st.metric("Faltan", f"${faltan:,.0f}")
                    if cuota > 0:
                        st.caption(f"≈ ${cuota:,.0f}/mes por {meses} meses")
                with c3:
                    nuevo_ahorro = st.number_input(f"Actualizar ahorro", min_value=0,
                                                    value=int(ahorro), step=50000, key=f"meta_{i}",
                                                    label_visibility="collapsed")
                    if st.button("💾", key=f"save_{i}"):
                        datos["metas"][i]["ahorrado"] = nuevo_ahorro
                        guardar_datos(datos)
                        st.rerun()
                st.divider()
    else:
        st.info("Aún no tienes metas. ¡Crea una arriba!")
