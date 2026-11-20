"""MacroLab — dashboard académico de MCO para FIX e INPC, México 2020–2025."""
from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import streamlit as st

from analysis import clean_input, sample, regress, model_text, description

ROOT = Path(__file__).resolve().parent
TEAL = "#0b837c"
NAVY = "#15334d"
RED = "#cc6770"
GOLD = "#d49c46"
PALE = "#f3f7fa"

st.set_page_config(
    page_title="MacroLab | Tipo de cambio e inflación",
    page_icon="📈",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown("""
<style>
  .block-container {max-width: 1250px; padding-top: 1.4rem; padding-bottom: 2rem;}
  h1, h2, h3 {color: #15334d; letter-spacing: -0.03em;}
  [data-testid='stMetric'] {
    background: white; border: 1px solid #dfe8ef; border-radius: 12px;
    padding: 18px 18px 13px; box-shadow: 0 2px 10px #0b213608;
  }
  [data-testid='stMetricLabel'] {font-weight: 650; color: #486075;}
  .muted {color: #657a89; font-size: 0.9rem;}
  .hero {background: linear-gradient(115deg, #102e48 0%, #1a5362 74%, #0c827b 100%);
    border-radius: 20px; padding: 27px 35px; color: white; margin: 0 0 17px;}
  .hero h1 {color: white; margin: 3px 0 8px; font-size: 2.3rem;}
  .hero p {color: #e0eef2; font-size: 1.02rem; margin: 0;}
  .eyebrow {font-size: 0.74rem; text-transform: uppercase; letter-spacing: .18em;
    font-weight: bold; color: #a0ece5;}
  .info-card {background: white; border: 1px solid #dfe8ef; border-radius: 14px;
    padding: 19px 21px; margin: 14px 0 6px;}
  .info-card strong {color: #15334d;}
  .tiny {color: #677d91; font-size: .8rem;}
  [data-testid='stSidebar'] {background-color: #f0f5f7;}
</style>
""", unsafe_allow_html=True)

st.markdown("""
<div class='hero'>
  <div class='eyebrow'>UNAM · ENES León · Macroeconomía II</div>
  <h1>MacroLab <span style='color:#a0ece5'>/ FIX e inflación</span></h1>
  <p>Explora la regresión lineal simple entre el tipo de cambio peso-dólar y el INPC general de México.</p>
</div>
""", unsafe_allow_html=True)

with st.sidebar:
    st.header("⚙️ Configuración")
    uploaded = st.file_uploader("Sustituir base (CSV)", type=["csv"],
                                help="Columnas: fecha (AAAA-MM), FIX_promedio_mensual e INPC_general. En caso contrario se usa la base incluida.")
    try:
        raw = clean_input(uploaded if uploaded is not None else ROOT / "datos_fix_inpc.csv")
    except Exception as exc:
        st.error(f"No se pudo leer el CSV: {exc}")
        st.stop()
    choices = raw["fecha"].tolist()[1:]
    if not choices:
        st.error("Se requieren al menos dos meses consecutivos.")
        st.stop()
    default_start = choices.index("2020-01") if "2020-01" in choices else 0
    default_end = choices.index("2025-12") if "2025-12" in choices else len(choices)-1
    start, end = st.select_slider("Periodo a analizar", options=choices,
                                  value=(choices[default_start], choices[default_end]))
    lag = st.slider("Rezago económico de X (meses)", 0, 3, 0,
                    help="0 = compara X e Y del mismo mes. 2 = X de hace dos meses con la Y actual.")
    excl = st.checkbox("Excluir marzo y abril de 2020", value=False,
                       help="Solo prueba de sensibilidad; no se deben borrar automáticamente del análisis principal.")
    covariance = st.selectbox("Errores estándar e inferencia", ["Clásico MCO", "Robusto HC3", "HAC (2 rezagos)"],
                              index=0,
                              help="HAC corrige la estimación de errores estándar; no agrega variables ni cambia la pendiente de MCO.")
    st.divider()
    st.caption("**Sobre los datos**")
    st.caption("La base integrada es una compilación previa de las series de INEGI y Banxico. Se identificaron verificaciones parciales; falta cotejo directo completo del FIX de 2024–2025. No se presenta como exportación oficial autenticada.")
    st.caption("[INEGI – INPC](https://www.inegi.org.mx/temas/inpc/) · [Banxico – SIE CF86](https://www.banxico.org.mx/SieInternet/consultarDirectorioInternetAction.do?accion=consultarCuadro&idCuadro=CF86)")

try:
    selected = sample(raw, start, end, lag, excl)
    m = regress(selected, covariance, lag)
except Exception as exc:
    st.error(f"No se puede estimar con esta configuración: {exc}")
    st.stop()

if m.n < 40:
    st.warning(f"Esta selección tiene {m.n} observaciones. La rúbrica recomienda al menos 40.")

st.markdown("<div class='muted'>Análisis seleccionado: <strong>" + start + " a " + end + "</strong> · Una X, una Y · " + str(m.n) + " observaciones útiles</div>", unsafe_allow_html=True)

c1,c2,c3,c4=st.columns(4)
c1.metric("Pendiente b₁", f"{m.slope:+.4f}", help="Puntos porcentuales de inflación estimada por 1% adicional de variación del FIX")
c2.metric("R²", f"{m.r2:.4f}", help="Fracción de variabilidad mensual de Y explicada por el ajuste")
c3.metric("Valor p de b₁", f"{m.p_slope:.4f}", help="Calculado con el tipo de errores estándar seleccionado")
c4.metric("Observaciones", f"{m.n}", help="Pares mensuales válidos")

st.markdown(f"<div class='info-card'><strong>Ecuación estimada</strong><br><span style='font-size:1.35rem;color:{NAVY}'>{model_text(m)}</span><br><span class='tiny'>X = variación mensual del FIX (%); Y = inflación mensual del INPC (%). La pendiente se expresa en puntos porcentuales por 1% de X.</span></div>", unsafe_allow_html=True)


def base_layout(fig, title="", height=390):
    fig.update_layout(
        template="plotly_white", height=height, title=dict(text=title, font=dict(size=17, color=NAVY)),
        margin=dict(l=38,r=28,t=55,b=40),
        font=dict(family="Arial, sans-serif", color=NAVY),
        legend=dict(orientation="h", y=-.17),
        paper_bgcolor="white", plot_bgcolor="white",
        hovermode="closest",
    )
    fig.update_xaxes(showgrid=True, gridcolor="#e8edf1")
    fig.update_yaxes(showgrid=True, gridcolor="#e8edf1")
    return fig


def scatter_chart(data, model):
    fig = go.Figure()
    regular = data.loc[~data["fecha"].isin(["2020-03","2020-04"])]
    special = data.loc[data["fecha"].isin(["2020-03","2020-04"])]
    for pts,name,color,size in [(regular,"Meses de la muestra",TEAL,9),(special,"Marzo y abril de 2020",RED,14)]:
        if pts.empty: continue
        fig.add_trace(go.Scatter(
            x=pts["X_modelo_pct"],y=pts["Y_inflacion_mensual_pct"],
            mode="markers+text" if name.startswith("Marzo") else "markers",
            text=pts["fecha"] if name.startswith("Marzo") else None,
            textposition="top center", textfont=dict(size=11, color=RED),
            marker=dict(size=size, color=color, opacity=0.85, line=dict(width=1,color="white")),
            name=name, customdata=pts["fecha"],
            hovertemplate="Mes: %{customdata}<br>X (FIX): %{x:.2f}%<br>Y (inflación): %{y:.2f}%<extra></extra>"
        ))
    xx = np.linspace(min(data["X_modelo_pct"].min(),0)-1,
                     max(data["X_modelo_pct"].max(),0)+1,100)
    fig.add_trace(go.Scatter(x=xx, y=model.intercept+model.slope*xx,
                             mode="lines",line=dict(color=GOLD,width=3),name="Recta MCO",
                             hovertemplate="X=%{x:.2f}% · Ŷ=%{y:.2f}%<extra></extra>"))
    base_layout(fig,"Relación entre el FIX y la inflación")
    fig.update_xaxes(title="Variación mensual del FIX (%)" if lag==0 else f"Variación del FIX {lag} mes(es) antes (%)")
    fig.update_yaxes(title="Inflación mensual del INPC (%)")
    return fig


def evolution_chart(data):
    fig = make_subplots(specs=[[{"secondary_y":True}]])
    fig.add_trace(go.Bar(x=data["fecha"],y=data["X_variacion_FIX_pct"],
                         name="Variación del FIX",marker_color=TEAL,opacity=.48,
                         hovertemplate="%{x} · FIX %{y:+.2f}%<extra></extra>"),secondary_y=False)
    fig.add_trace(go.Scatter(x=data["fecha"],y=data["Y_inflacion_mensual_pct"],
                             name="Inflación INPC",mode="lines+markers",
                             marker=dict(size=4),line=dict(color=RED,width=2.5),
                             hovertemplate="%{x} · inflación %{y:+.2f}%<extra></extra>"),secondary_y=True)
    base_layout(fig,"Evolución mensual de ambas variables")
    fig.update_yaxes(title="Variación FIX (%)",secondary_y=False)
    fig.update_yaxes(title="Inflación INPC (%)",secondary_y=True,showgrid=False)
    fig.update_xaxes(title="Mes",nticks=10)
    return fig


def residual_chart(data):
    fig=go.Figure()
    colors=[RED if r<0 else TEAL for r in data["residuo_pp"]]
    fig.add_trace(go.Bar(x=data["fecha"],y=data["residuo_pp"],
                         marker_color=colors,name="Residuo (Y − Ŷ)",
                         hovertemplate="%{x} · residuo %{y:+.3f} pp<extra></extra>"))
    fig.add_hline(y=0,line_color=NAVY,line_width=1)
    base_layout(fig,"Residuos del modelo")
    fig.update_xaxes(title="Mes",nticks=10)
    fig.update_yaxes(title="Error de estimación (puntos porcentuales)")
    return fig


def fitted_chart(data):
    fig=go.Figure()
    fig.add_trace(go.Scatter(x=data["fecha"],y=data["Y_inflacion_mensual_pct"],mode="lines+markers",
                             line=dict(color=RED,width=2),marker=dict(size=3),name="Inflación observada"))
    fig.add_trace(go.Scatter(x=data["fecha"],y=data["Y_ajustada_pct"],mode="lines",
                             line=dict(color=TEAL,width=3),name="Inflación estimada"))
    base_layout(fig,"Inflación observada frente a estimada")
    fig.update_yaxes(title="Inflación mensual (%)")
    fig.update_xaxes(title="Mes",nticks=10)
    return fig


t1,t2,t3,t4=st.tabs(["📊 Gráficas", "📋 Resultados MCO", "🧪 Sensibilidad", "📚 Metodología y datos"])
with t1:
    d1,d2=st.columns([1.12,1],gap="large")
    with d1: st.plotly_chart(scatter_chart(m.data,m),use_container_width=True,config={"displaylogo":False})
    with d2: st.plotly_chart(evolution_chart(m.data),use_container_width=True,config={"displaylogo":False})
    c1,c2=st.columns(2,gap="large")
    with c1: st.plotly_chart(fitted_chart(m.data),use_container_width=True,config={"displaylogo":False})
    with c2: st.plotly_chart(residual_chart(m.data),use_container_width=True,config={"displaylogo":False})
    st.caption("Pasa el cursor sobre las observaciones. Los puntos destacados corresponden a marzo y abril de 2020 cuando están dentro de la muestra. Las gráficas pueden descargarse desde el menú de Plotly.")

with t2:
    st.subheader("Coeficientes y pruebas")
    results=pd.DataFrame({
        "Parámetro":["Constante a", "Pendiente b"],
        "Coeficiente":[m.intercept, m.slope],
        "Error estándar":[m.se_intercept,m.se_slope],
        "Estadístico t":[m.t_intercept,m.t_slope],
        "Valor p":[m.p_intercept,m.p_slope],
    })
    st.dataframe(results.style.format({"Coeficiente":"{:.5f}","Error estándar":"{:.5f}",
                                        "Estadístico t":"{:.3f}","Valor p":"{:.5f}"}),
                 use_container_width=True,hide_index=True)
    q1,q2,q3=st.columns(3)
    q1.metric("R² ajustado", f"{m.adj_r2:.4f}")
    q2.metric("RMSE",f"{m.rmse:.4f} pp")
    q3.metric("Intervalo 95% b",f"[{m.ci_slope[0]:+.3f}, {m.ci_slope[1]:+.3f}]")
    st.info(description(m))
    st.markdown("**Significancia al 5%:** " +
                ("p < 0.05, por lo que se rechaza la hipótesis de pendiente cero **bajo este método de inferencia**."
                 if m.p_slope < 0.05 else
                 "p ≥ 0.05: no hay evidencia suficiente para rechazar la hipótesis de pendiente cero **bajo este método de inferencia**."))
    st.caption("La regresión se estima por mínimos cuadrados ordinarios en todos los casos. Cambiar a HC3 o HAC solo modifica errores estándar, t, p e intervalos; no la recta ni el R².")
    st.subheader("Probador de escenarios hipotéticos")
    x_try=st.slider("Supongamos que la variación del FIX fue (%)",min_value=-15.0,max_value=25.0,value=5.0,step=.5)
    st.write(f"Para X = {x_try:+.1f}%, la inflación mensual ajustada sería **{m.intercept+m.slope*x_try:.3f}%** bajo el modelo seleccionado. No es pronóstico causal.")
    st.download_button("⬇️ Descargar observaciones y residuos (CSV)",
                       data=m.data.to_csv(index=False).encode("utf-8-sig"),
                       file_name="macrolab_serie_y_estimacion.csv",mime="text/csv")
    summary="\n".join([
        "MacroLab – regresión MCO, FIX e INPC (México)",
        f"Muestra: {start} a {end}, n={m.n}, rezago económico X={lag}, exclusión 2020={excl}",
        f"Covarianza: {covariance}",model_text(m),
        f"Pendiente: {m.slope:.8f}",f"SE(b): {m.se_slope:.8f}",
        f"t(b): {m.t_slope:.6f}",f"p(b): {m.p_slope:.8f}",
        f"R²: {m.r2:.8f}",f"RMSE: {m.rmse:.8f}",
        "Datos: compilación histórica previa; completar verificación directa de FIX 2024–2025.",
        "INEGI https://www.inegi.org.mx/temas/inpc/",
        "Banxico https://www.banxico.org.mx/SieInternet/consultarDirectorioInternetAction.do?accion=consultarCuadro&idCuadro=CF86",
    ])
    st.download_button("⬇️ Descargar resumen de la regresión (TXT)",summary.encode("utf-8"),
                       file_name="macrolab_resultados.txt",mime="text/plain")

with t3:
    st.subheader("¿Cambian los resultados si retiramos dos meses extraordinarios?")
    st.write("Se comparan dos regresiones simples de la misma ventana y el mismo rezago: con todos los meses y sin marzo/abril de 2020. Los datos nunca se eliminan permanentemente.")
    try:
        full=regress(sample(raw,start,end,lag,False),covariance,lag)
        subset=regress(sample(raw,start,end,lag,True),covariance,lag)
        comp=pd.DataFrame({
            "Muestra":["Completa","Sin mar.–abr. 2020"],
            "Meses":[full.n,subset.n],
            "b₁":[full.slope,subset.slope],
            "R²":[full.r2,subset.r2],
            "p de b₁":[full.p_slope,subset.p_slope],
        })
        st.dataframe(comp.style.format({"b₁":"{:+.4f}","R²":"{:.4f}","p de b₁":"{:.4f}"}),
                     hide_index=True,use_container_width=True)
        fig=go.Figure(go.Bar(x=["Completa","Sin mar.–abr. 2020"],
                             y=[full.slope,subset.slope],marker_color=[RED,TEAL],
                             text=[f"{full.slope:+.4f}",f"{subset.slope:+.4f}"],textposition="outside"))
        base_layout(fig,"Pendiente en cada muestra",height=340)
        fig.update_yaxes(title="Pendiente (pp por 1% del FIX)")
        st.plotly_chart(fig,use_container_width=True,config={"displaylogo":False})
        st.warning("Que cambie el signo al excluir meses no demuestra un efecto causal. Esta comparación diagnostica la sensibilidad de la regresión a observaciones extremas.")
    except Exception as exc:
        st.warning(f"No es posible comparar estas muestras con la configuración actual: {exc}")

with t4:
    st.subheader("Método reproducible")
    st.markdown("""
**1. Fuentes y niveles.** Se parte de valores mensuales del tipo de cambio FIX promedio (pesos por dólar) y del Índice Nacional de Precios al Consumidor general (índice). La base integrada incluye diciembre de 2019 para poder calcular enero de 2020. Son 73 niveles mensuales y 72 tasas de variación para 2020–2025.

**2. Transformaciones.** Se calcula `100 × (valor_t / valor_(t−1) − 1)` por separado para FIX (X) e INPC (Y). Luego, si se selecciona un rezago económico, se relaciona la inflación del mes t con la variación del FIX del mes t−L.

**3. Mínimos cuadrados ordinarios (MCO).** Se estima `Y_t = a + b × X_t + error_t` con una sola variable explicativa. La pendiente b representa puntos porcentuales de inflación mensual estimada por un 1% adicional de variación del FIX.

**4. Incertidumbre estadística.** La opción clásica calcula la prueba t suponiendo los errores ordinarios del modelo. HC3 ajusta la inferencia ante posible heterocedasticidad; HAC (2 rezagos) permite una dependencia temporal de corto alcance en los errores. Dos rezagos en HAC es una elección operativa de hasta dos meses de correlación residual posible; no equivale a retrasar X dos meses. Probar distintos rezagos de HAC puede complementar el diagnóstico.

**5. Alcance.** La asociación no identifica causalidad, no estima el traspaso acumulado del tipo de cambio a los precios y no controla otros determinantes de la inflación. Una pendiente pequeña o negativa puede reflejar condiciones específicas de la muestra.
""")
    st.subheader("Datos y comprobaciones")
    st.write(f"**Niveles cargados:** {len(raw)} · **Desde:** {raw.fecha.iloc[0]} · **Hasta:** {raw.fecha.iloc[-1]} · **Sin huecos ni fechas duplicadas:** verificado al abrir el CSV.")
    st.dataframe(raw,use_container_width=True,hide_index=True,height=280)
    st.download_button("⬇️ Descargar niveles originales cargados",raw.to_csv(index=False).encode("utf-8-sig"),
                       "macrolab_niveles.csv","text/csv")
    st.markdown("**Ligas de consulta:** [INEGI – INPC general](https://www.inegi.org.mx/temas/inpc/) · [Banco de México – SIE, cuadro CF86](https://www.banxico.org.mx/SieInternet/consultarDirectorioInternetAction.do?accion=consultarCuadro&idCuadro=CF86).")
    st.caption("La base integrada proviene del material preparado previamente para este proyecto (consulta informada: 19-11-2026). No se ha acreditado una descarga directa completa ni cotejo independiente de 2024–2025. Antes de una entrega académica definitiva, confrontar y documentar las 73 observaciones con los portales oficiales.")

st.divider()
st.caption("MacroLab · Instrumento educativo de análisis econométrico · Resultado descriptivo, no causal · 2026")
