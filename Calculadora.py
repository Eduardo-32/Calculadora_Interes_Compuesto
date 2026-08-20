from datetime import datetime
import json
import os
import requests
import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt

#================================================================
#1. Configuración de Página y Estilo
#================================================================
FAVICON_LANDMARK = "data:image/svg+xml,svg xmlns='http://www.w3.org/2000/svg' width='24' height='24' viewBox='0 0 24 24' fill='none' stroke='%2310b981' stroke-width='2' stroke-linecap='round' stroke-linejoin='round'><path d='M12 16v5'/><path d='M16 14.639V21'/><path d='M20 10.656V21'/><path d='m22 3-8.646 8.646a.5.5 0 0 1-.708 0L9.354 8.354a.5.5 0 0 0-.707 0L2 15'/><path d='M4 18.463V21'/><path d='M8 14.656V21'/></svg>"

st.set_page_config(
    page_title="Calculadora de Interés Compuesto",
    page_icon="icons8-financiero-64.png",
    layout="wide",
    initial_sidebar_state="expanded"
)

#================================================================
#2. Funcion para Obtener iconos SVG
#================================================================
def obtener_icono_svg(nombre: str, color="#ffffff", size=24) -> str:
    """Devuelve el icono SVG vectorial limpio segun el nombre del icono."""
    iconos = {
        "grafico_combinado": (
          f"""<svg width="{size}" height="{size}" viewBox="0 0 24 24" fill="none" stroke="{color}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M12 16v5"/><path d="M16 14.639V21"/><path d="M20 10.656V21"/><path d="m22 3-8.646 8.646a.5.5 0 0 1-.708 0L9.354 8.354a.5.5 0 0 0-.707 0L2 15"/><path d="M4 18.463V21"/><path d="M8 14.656V21"/></svg>"""
      ),
      "landmark": (
          f"""<svg width="{size}" height="{size}" viewBox="0 0 24 24" fill="none" stroke="{color}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M10 18v-7"/><path d="M11.119 2.205a2 2 0 0 1 1.762 0l7.84 3.846A.5.5 0 0 1 20.5 7h-17a.5.5 0 0 1-.22-.949z"/><path d="M14 18v-7"/><path d="M18 18v-7"/><path d="M3 22h18"/><path d="M6 18v-7"/></svg>"""
      ),
      "capital": (
          f"""<svg width="{size}" height="{size}" viewBox="0 0 24 24" fill="none" stroke="{color}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect x="2" y="7" width="20" height="14" rx="2" ry="2"></rect><path d="M16 21V5a2 2 0 0 0-2-2h-4a2 2 0 0 0-2 2v16"></path></svg>"""
      ),
      "crecimiento": (
          f"""<svg width="{size}" height="{size}" viewBox="0 0 24 24" fill="none" stroke="{color}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><polyline points="23 6 13.5 15.5 8.5 10.5 1 18"></polyline><polyline points="17 6 23 6 23 12"></polyline></svg>"""
      ),
    }
    return iconos.get(nombre, "")

#================================================================
#3. Funcion para Obtener Tasa de Cambio (Caché de 30 min)
#================================================================
CACHE_FILE = "tasas_actuales_cache.json"

def _guardar_tasas_reales(tasa_usd: float, tasa_eur: float, fecha:str):
    """Guarda la tasa actual obtenida de la API en un archivo local."""
    datos = {"usd": tasa_usd, "eur": tasa_eur, "fecha": fecha}
    try:
        with open(CACHE_FILE, "w", encoding="utf-8") as f:
            json.dump(datos, f, ensure_ascii=False, indent=2)
    except Exception:
        pass


def _cargar_ultima_tasas_reales():
    """Si no hay internet, lee la ultima tasa real que se descargo con exito."""
    if os.path.exists(CACHE_FILE):
        try:
            with open(CACHE_FILE, "r", encoding="utf-8") as f:
                datos = json.load(f)
                return (
                    datos["usd"],
                    datos["eur"],
                    f"Modo offline (última tasa BCV: {datos['fecha']})"
                )
        except Exception:
            pass
    return None, None, "Sin Conexión a internet"


@st.cache_data(ttl=1800)
def Obtener_Tasa_BCV():
    """Obtiene el valor actual en vivo del Dólar y Euro oficial vía DolarApi."""
    url_usd = "https://ve.dolarapi.com/v1/dolares/oficial"
    url_eur = "https://ve.dolarapi.com/v1/euros/oficial"

    try:
        res_usd = requests.get(url_usd, timeout=5)
        res_eur = requests.get(url_eur, timeout=5)

        if res_usd.status_code == 200 and res_eur.status_code ==200:
            data_usd = res_usd.json()
            data_eur = res_eur.json()

            tasa_usd = float(data_usd["promedio"])
            tasa_eur = float(data_eur["promedio"])
            raw_fecha = data_usd.get("fechaActualizacion") or data_usd.get(
                "fecha", ""
            )

            if raw_fecha:
                try:
                    fecha_dt = datetime.fromisoformat(raw_fecha.replace("Z", "+00:00"))
                    fecha_fmt = fecha_dt.strftime("%d/%m/%Y")
                except Exception:
                    partes = raw_fecha[:10].split("-")
                    fecha_fmt = (
                        f"{partes[2]}/{partes[1]}/{partes[0]}"
                        if len(partes) == 3 
                        else raw_fecha[:15]
                    )
            else:
                fecha_fmt = datetime.now(). strftime("%d/%m/%Y")

            _guardar_tasas_reales(tasa_usd, tasa_eur, fecha_fmt)

            return tasa_usd, tasa_eur, fecha_fmt
    except Exception:
        pass

    return _cargar_ultima_tasas_reales()

tasa_usd, tasa_eur, ultima_act = Obtener_Tasa_BCV()

if tasa_usd is None or tasa_eur is None:
    st.error(
        "⚠️ No se pudo obtener la tasa de cambio actual. Verifica tu conexión a internet."
    )
    st.stop()

#================================================================
#4. Encabezado y Fila de Métricas
#================================================================
icon_header = obtener_icono_svg("grafico_combinado", color="#ffffff", size=48)

st.markdown(
    f"""
    <div style="display: flex; align-items: center; gap: 12px; margin-bottom: 0px;">
        {icon_header}
        <h1 style="margin: 0; padding: 0; font-size: 2.2rem; font-weight: 700;">
            Calculadora de Interés Compuesto
        </h1>
    </div>
""",
    unsafe_allow_html=True,
)
st.caption("Proyección Financiera Ajustada a la Tasa de Cambio Oficial BCV en Tiempo Real")

#================================================================
#5. Parámetros en la Barra Lateral
#================================================================
wallet_svg = """   
<svg xmlns="http://www.w3.org/2000/svg" width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" style="flex-shrink: 0; margin-right: 10px;">
    <path d="M19 7V4a1 1 0 0 0-1-1H5a2 2 0 0 0 0 4h15a1 1 0 0 1 1 1v4h-3a2 2 0 0 0 0 4h3a1 1 0 0 0 1-1v-2a1 1 0 0 0-1-1"/>
    <path d="M3 5v14a2 2 0 0 0 2 2h15a1 1 0 0 0 1-1v-4"/>
</svg>
"""

st.sidebar.markdown(
    f"""
    <div style="display: flex; align-items: center; font-size: 18px; font-weight: bold; margin-bottom: 1rem;">
        {wallet_svg} Parámetros de Inversión
    </div>
    """,
    unsafe_allow_html=True,
)

moneda = st.sidebar.radio("Moneda de entrada:", ["Dólares (USD)", "Bolívares (VES)", "Euros (EUR)"])

if moneda == "Dólares (USD)":
    principal_usd = st.sidebar.number_input("Inversión Inicial", min_value=1.0, value=100.0, step=5.0)
    principal_ves = principal_usd * tasa_usd
    principal_eur = principal_ves / tasa_eur
    simbolo_moneda = "$"

    lbl_tasa = "Tasa de Cambio Oficial BCV"
    val_tasa = f"{tasa_usd:,.2f} VES/USD"
    dlt_tasa = f"Actualizado: {ultima_act}"

    val_cap = f"${principal_usd:,.2f}"
    dlt_cap = f"{principal_ves:,.2f} VES | {principal_eur:,.2f} EUR"

elif moneda == "Bolívares (VES)":
    principal_ves = st.sidebar.number_input("Inversión Inicial", min_value=1.0, value=1000.0, step=50.0)
    principal_usd = principal_ves / tasa_usd
    principal_eur = principal_ves / tasa_eur
    simbolo_moneda = "Bs."

    lbl_tasa = "Tasa de Cambio Oficial BCV"
    val_tasa = f"{tasa_usd:,.2f} VES/USD"
    dlt_tasa = f"{tasa_eur:,.2f} VES/EUR"

    val_cap = f"Bs. {principal_ves:,.2f}"
    dlt_cap = f"${principal_usd:,.2f} | €{principal_eur:,.2f}"

else: 
    principal_eur = st.sidebar.number_input("Inversión Inicial", min_value=1.0, value=100.0, step=5.0)
    principal_ves = principal_eur * tasa_eur
    principal_usd = principal_ves / tasa_usd
    simbolo_moneda = "€"

    lbl_tasa = "Tasa de Cambio Oficial BCV"
    val_tasa = f"{tasa_eur:,.2f} VES/EUR"
    dlt_tasa = f"Actualizado: {ultima_act}"

    val_cap = f"€{principal_eur:,.2f}"
    dlt_cap = f"{principal_ves:,.2f} VES | ${principal_usd:,.2f}"


#Selector de Frecuencia de Capitalizacion
frecuencia_label = st.sidebar.selectbox(
    "Frecuencia de Capitalización", ["Anual", "Mensual", "Diaria"]
)

tasa_anual = (
    st.sidebar.number_input(f"Tasa de Interés Anual (%)", min_value=0.5, value=5.0, step=0.5)/100
    )

#Mapeo de la frecuencia a numero de periodos por año (n)
frecuencias = {
    "Anual": 1,
    "Mensual": 12,
    "Diaria": 365
}
n_periodos = frecuencias[frecuencia_label]

años = st.sidebar.number_input("Plazo en Años", min_value=1, max_value=100, value=5)

#================================================================
#6. Cálculo del Interés Compuesto
#================================================================

data = []
for yr in range(años+1):
    if moneda == "Dólares (USD)":
        tot_main = principal_usd * ((1 + (tasa_anual / n_periodos)) ** (n_periodos * yr))
        int_main = tot_main - principal_usd
        tot_ves = tot_main * tasa_usd
        tot_eur = tot_ves / tasa_eur
        data.append({
        "Año": yr,
        "Capital USD": principal_usd,
        "Interés Ganado USD": int_main,
        "Monto Final USD": tot_main,
        "Monto Final VES": tot_ves,
        "Monto Final EUR": tot_eur
    })
    elif moneda == "Bolívares (VES)":
        tot_main = principal_ves * ((1 + (tasa_anual / n_periodos)) ** (n_periodos * yr))
        int_main = tot_main - principal_ves
        tot_usd = tot_main / tasa_usd
        tot_eur = tot_main / tasa_eur
        data.append({
        "Año": yr,
        "Capital VES": principal_ves,
        "Interés Ganado VES": int_main,
        "Monto Final VES": tot_main,
        "Monto Final USD": tot_usd,
        "Monto Final EUR": tot_eur
    })
    else:
        tot_main =principal_eur * ((1 + (tasa_anual / n_periodos)) ** (n_periodos * yr))
        int_main = tot_main - principal_eur
        tot_ves = tot_main * tasa_eur
        tot_usd = tot_ves / tasa_usd
        data.append({
        "Año": yr,
        "Capital EUR": principal_eur,
        "Interés Ganado EUR": int_main,
        "Monto Final EUR": tot_main,
        "Monto Final VES": tot_ves,
        "Monto Final USD": tot_usd
    })

df = pd.DataFrame(data)
if moneda == "Dólares (USD)":
    col_cap = "Capital USD"
    col_int = "Interés Ganado USD"
    col_tot = "Monto Final USD"
    fmt_dict = {
        col_cap: "{:,.2f} USD",
        col_int: "{:,.2f} USD",
        col_tot: "{:,.2f} USD",
        "Monto Final VES": "{:,.2f} VES",
        "Monto Final EUR": "{:,.2f} EUR"
    }
elif moneda == "Bolívares (VES)":
    col_cap = "Capital VES"
    col_int = "Interés Ganado VES"
    col_tot = "Monto Final VES"
    fmt_dict = {
        col_cap: "{:,.2f} VES",
        col_int: "{:,.2f} VES",
        col_tot: "{:,.2f} VES",
        "Monto Final USD": "{:,.2f} USD",
        "Monto Final EUR": "{:,.2f} EUR"
    }
else:
    col_cap = "Capital EUR"
    col_int = "Interés Ganado EUR"
    col_tot = "Monto Final EUR"
    fmt_dict = {
        col_cap: "{:,.2f} EUR",
        col_int: "{:,.2f} EUR",
        col_tot: "{:,.2f} EUR",
        "Monto Final VES": "{:,.2f} VES",
        "Monto Final USD": "{:,.2f} USD"
    }
final_total_main = df[col_tot].iloc[-1]
final_int_main = df[col_int].iloc[-1]

#================================================================
#7. Tarjetas de Métricas Usando Componentes HTML
#================================================================
st.markdown("---")

st.markdown(
    """
    <style>
    .metric-card {
        background-color: rgba(255, 255, 255, 0.03);
        border: 1px solid rgba(255, 255, 255, 0.08);
        border-radius: 12px;
        padding: 16px 12px;
        text-align: center;
        display: flex;
        flex-direction: column;
        justify-content: center;
        align-items: center;
        min-height: 125px;
        box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
        transition: transform 0.2s ease, border-color 0.2s ease;
    }
    .metric-card:hover {
        border-color: rgba(255, 255, 255, 0.25);
        transform: translateY(-2px);
    }
    .metric-label {
        font-size: 13px;
        opacity: 0.75;
        margin-bottom: 6px;
        font-weight: 500;
        text-transform: uppercase;
        letter-spacing: 0.5px;
    }
    .metric-value-single {
        font-size: 26px;
        font-weight: 700;
        color: #FFFFFF;
        line-height: 1.2;
    }
    .metric-value-dual {
        font-size: 18px;
        font-weight: 700;
        color: #FFFFFF;
        line-height: 1.3;
    }
    .metric-subtext {
        font-size: 12px;
        opacity: 0.6;
        margin-top: 6px;
        color: #38ef7d;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

col_rate, col_p, col_i, col_t = st.columns(4)

bank_svg = """
    <svg xmlns="http://www.w3.org/2000/svg" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.25" stroke-linecap="round" stroke-linejoin="round" style="display: inline-block; vertical-align: -2px; margin-right: 6px;">
    <path d="M10 18v-7"/>
    <path d="M11.119 2.205a2 2 0 0 1 1.762 0l7.84 3.846A.5.5 0 0 1 20.5 7h-17a.5.5 0 0 1-.22-.949z"/>
    <path d="M14 18v-7"/>
    <path d="M18 18v-7"/>
    <path d="M3 22h18"/>
    <path d="M6 18v-7"/>
</svg>
"""

banknote_svg = """
<svg xmlns="http://www.w3.org/2000/svg" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.25" stroke-linecap="round" stroke-linejoin="round" style="display: inline-block; vertical-align: -3px; margin-right: 6px; flex-shrink: 0;">
    <rect width="20" height="12" x="2" y="6" rx="2"/>
    <circle cx="12" cy="12" r="2"/>
    <path d="M6 12h.01M18 12h.01"/>
</svg>
"""

hand_coins_svg = """
<svg xmlns="http://www.w3.org/2000/svg" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.25" stroke-linecap="round" stroke-linejoin="round" style="display: inline-block; vertical-align: -4px; margin-right: 6px; flex-shrink: 0;">
    <path d="M11 15h2a2 2 0 1 0 0-4h-3c-.6 0-1.1.2-1.4.6L3 17"/>
    <path d="m7 21 1.6-1.4c.3-.4.8-.6 1.4-.6h4c1.1 0 2.1-.4 2.8-1.2l4.6-4.4a2 2 0 0 0-2.75-2.91l-4.2 3.9"/>
    <path d="m2 16 6 6"/>
    <circle cx="16" cy="9" r="2.9"/>
    <circle cx="6" cy="5" r="3"/>
</svg>
"""

piggy_bank_svg = """
<svg xmlns="http://www.w3.org/2000/svg" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.25" stroke-linecap="round" stroke-linejoin="round" style="flex-shrink: 0; margin-right: 10px;">
    <path d="M11 17h3v2a1 1 0 0 0 1 1h2a1 1 0 0 0 1-1v-3a3.16 3.16 0 0 0 2-2h1a1 1 0 0 0 1-1v-2a1 1 0 0 0-1-1h-1a5 5 0 0 0-2-4V3a4 4 0 0 0-3.2 1.6l-.3.4H11a6 6 0 0 0-6 6v1a5 5 0 0 0 2 4v3a1 1 0 0 0 1 1h2a1 1 0 0 0 1-1z"/>
    <path d="M16 10h.01"/>
    <path d="M2 8v1a2 2 0 0 0 2 2h1"/>
</svg>
"""

sim_USD = "USD"
sim_VES = "VES"
sim_EUR = "EUR"

with col_rate:
    if moneda == "Dólares (USD)":
        html_rate = f"""
            <div class="metric-card">
                <div class="metric-label">{bank_svg} Tasa BCV Oficial</div>
                <div class="metric-value-single">{tasa_usd:,.2f} VES/USD</div>
                <div class="metric-subtext">Actualizado: {ultima_act}</div>
            </div>
            """
    elif moneda == "Bolívares (VES)":
        html_rate = f"""
            <div class="metric-card">
                <div class="metric-label">{bank_svg} Tasas BCV Oficiales</div>
                <div class="metric-value-dual">{tasa_usd:,.2f} VES/USD</div>
                <div class="metric-value-dual">{tasa_eur:,.2f} VES/EUR</div>
                <div class="metric-subtext">Actualizado: {ultima_act}</div>
            </div>   
            """
    else:
        html_rate = f"""
            <div class="metric-card">
                <div class="metric-label">{bank_svg} Tasa BCV Oficial</div>
                <div class="metric-value-single">{tasa_eur:,.2f} VES/EUR</div>
                <div class="metric-subtext">Actualizado: {ultima_act}</div>
            </div>
            """
    st.markdown(html_rate, unsafe_allow_html=True)


with col_p:
    if moneda == "Dólares (USD)":
        sub_text = f"{principal_ves:,.2f}{sim_VES} | {principal_eur:,.2f}{sim_EUR}"
        main_text = f"{principal_usd:,.2f}{sim_USD}"
    elif moneda == "Bolívares (VES)":
        sub_text = f"{principal_usd:,.2f}{sim_USD} | {principal_eur:,.2f}{sim_EUR}"
        main_text = f"{principal_ves:,.2f}{sim_VES}"
    else:
        sub_text = f"{principal_ves:,.2f}{sim_VES} | {principal_usd:,.2f}{sim_USD}"
        main_text = f"{principal_eur:,.2f}{sim_EUR}"
    st.markdown(
        f"""
    <div class="metric-card">
        <div class="metric-label">{banknote_svg} Capital Inicial</div>
        <div class="metric-value-single">{main_text}</div>
        <div class="metric-subtext">{sub_text}</div>
    </div>
    """,
      unsafe_allow_html=True,
    )
        

with col_i:
    if moneda == "Dólares (USD)":
        sub_text = f"{final_int_main * tasa_usd:,.2f}{sim_VES} | {(final_int_main * tasa_usd) / tasa_eur:,.2f}{sim_EUR}"
        main_text = f"{final_int_main:,.2f}{sim_USD}"
    elif moneda == "Bolívares (VES)":
        sub_text = f"{final_int_main / tasa_usd:,.2f}{sim_USD} | {final_int_main / tasa_eur:,.2f}{sim_EUR}"
        main_text = f"{final_int_main:,.2f}{sim_VES}"
    else:
        sub_text = f"{final_int_main * tasa_eur:,.2f}{sim_VES} | {(final_int_main * tasa_eur) / tasa_usd:,.2f}{sim_USD}"
        main_text = f"{final_int_main:,.2f}{sim_EUR}"

    st.markdown(
        f"""
    <div class="metric-card">
        <div class="metric-label">{hand_coins_svg} Intereses Ganados</div>
        <div class="metric-value-single">{main_text}</div>
        <div class="metric-subtext">{sub_text}</div>
    </div>
    """,
      unsafe_allow_html=True,
    )

with col_t:
    if moneda == "Dólares (USD)":
        sub_text = f"{final_total_main * tasa_usd:,.2f}{sim_VES} | {(final_total_main * tasa_usd) / tasa_eur:,.2f}{sim_EUR}"
        main_text = f"{final_total_main:,.2f}{sim_USD}"
    elif moneda == "Bolívares (VES)":
        sub_text = f"{final_total_main / tasa_usd:,.2f}{sim_USD} | {final_total_main / tasa_eur:,.2f}{sim_EUR}"
        main_text = f"{final_total_main:,.2f}{sim_VES}"
    else:
        sub_text = f"{final_total_main * tasa_eur:,.2f}{sim_VES} | {(final_total_main * tasa_eur) / tasa_usd:,.2f}{sim_USD}"
        main_text = f"{final_total_main:,.2f}{sim_EUR}"

    st.markdown(
        f"""
    <div class="metric-card">
        <div class="metric-label">{piggy_bank_svg} Monto Final</div>
        <div class="metric-value-single">{main_text}</div>
        <div class="metric-subtext">{sub_text}</div>
    </div>
    """,
      unsafe_allow_html=True,
    )

st.markdown("---")

#================================================================
#8. Gráfico de Crecimiento (Matplotlib)
#================================================================
chart_icon_svg = """
<svg xmlns="http://www.w3.org/2000/svg" width="48" height="48" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" class="lucide lucide-chart-column-big-icon lucide-chart-column-big">
    <path d="M3 3v16a2 2 0 0 0 2 2h16"/><rect x="15" y="5" width="4" height="12" rx="1"/><rect x="7" y="8" width="4" height="9" rx="1"/>
</svg>
"""

st.markdown(
    f"""
    <div style="display: flex; align-items: center; font-size: 24px; font-weight: 700; margin-top: 1.5rem; margin-bottom: 1rem;">
        {chart_icon_svg} Crecimiento Proyectado del Capital
    </div>
    """,
    unsafe_allow_html=True,
)

fig, ax = plt.subplots(figsize=(10, 4.5))
fig.patch.set_facecolor("#0e1117")
ax.set_facecolor("#111827")

# Barras apiladas
ax.bar(
    df["Año"],
    df[col_cap],
    label=f"Capital Inicial ({simbolo_moneda})",
    color="#2a46e9",
    width=0.5,
)
ax.bar(
    df["Año"],
    df[col_int],
    bottom=df[col_cap],
    label=f"Interés Acumulado ({simbolo_moneda})",
    color="#10b943",
    width=0.5,
)

ax.tick_params(colors="#9ca3af", labelsize=9)
ax.spines["bottom"].set_color("#374151")
ax.spines["left"].set_color("#374151")
ax.spines["top"].set_visible(False)
ax.spines["right"].set_visible(False)
ax.grid(axis="y", linestyle="--", alpha=0.2, color="#9ca3af")
ax.legend(facecolor="#1f2937", edgecolor="#374151", labelcolor="#ffffff")

st.pyplot(fig)

# Tabla Desplegable
with st.expander("Ver desglose año a año en detalle", expanded=True):
    st.dataframe(
        df.style.format(fmt_dict),
        width="stretch",
        hide_index=True
    )
