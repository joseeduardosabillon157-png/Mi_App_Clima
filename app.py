import streamlit as st
import requests
import pandas as pd

# Configuración avanzada de la página (Ancho completo)
st.set_page_config(
    page_title="Dashboard Climático en la Nube",
    page_icon="⛈️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# --- MENÚ LATERAL CONFIGURACIÓN ---
st.sidebar.image("https://img.icons8.com/clouds/100/000000/weather.png", width=90)
st.sidebar.title("Configuración")

# Selector de unidades en la barra lateral
sistema_unidades = st.sidebar.radio("🌡️ Unidad de Medida:", ["Celsius (°C)", "Fahrenheit (°F)"])
unidad_temp = "celsius" if sistema_unidades == "Celsius (°C)" else "fahrenheit"
simbolo = "°C" if unidad_temp == "celsius" else "°F"

# Menú de navegación por si quieren ver el proyecto o la documentación
opcion = st.sidebar.selectbox(
    "📍 Navegación:",
    ["Dashboard Principal", "Documentación del Proyecto"]
)

# Diccionario de ciudades (Puedes cambiar el orden para elegir cuál sale primero)
ciudades = {
    "Tegucigalpa (Honduras)": {"lat": 14.0818, "lon": -87.2068},
    "San Pedro Sula (Honduras)": {"lat": 15.5042, "lon": -88.0250},
    "La Ceiba (Honduras)": {"lat": 15.7597, "lon": -86.7954},
    "Madrid (España)": {"lat": 40.4168, "lon": -3.7038},
    "Miami (EE.UU.)": {"lat": 25.7617, "lon": -80.1918}
}

# Función para traducir los códigos del estado del tiempo
def interpretar_codigo_clima(codigo):
    codigos = {
        0: "Cielo Despejado ☀️", 1: "Principalmente Despejado 🌤️", 2: "Parcialmente Nublado ⛅", 
        3: "Nublado ☁️", 45: "Niebla 🌫️", 51: "Llovizna Ligera 🌧️", 53: "Llovizna Moderada 🌧️", 
        61: "Lluvia Ligera 🌦️", 63: "Lluvia Moderada 🌧️", 65: "Lluvia Fuerte ⛈️",
        80: "Chubascos Ligeros 🌦️", 95: "Tormenta Eléctrica 🌩️"
    }
    return codigos.get(codigo, "Condiciones Variables 🌍")


# ==========================================
# VISTA 1: DASHBOARD PRINCIPAL (CARGA INMEDIATA)
# ==========================================
if opcion == "Dashboard Principal":
    # Título principal de la aplicación
    st.title("🚀 Dashboard Climatológico Interactivo en Tiempo Real")
    st.markdown("---")
    
    # Selector de ubicación gigante justo arriba de los datos
    ciudad_sel = st.selectbox("🎯 Selecciona la ubicación que deseas monitorear:", list(ciudades.keys()))
    lat = ciudades[ciudad_sel]["lat"]
    lon = ciudades[ciudad_sel]["lon"]
    
    # Llamado inmediato a la API de Open-Meteo
    url = f"https://api.open-meteo.com/v1/forecast?latitude={lat}&longitude={lon}&current=temperature_2m,relative_humidity_2m,apparent_temperature,is_day,weather_code,wind_speed_10m&hourly=temperature_2m,relative_humidity_2m&temperature_unit={unidad_temp}"
    
    try:
        res = requests.get(url)
        if res.status_code == 200:
            data = res.json()
            actual = data["current"]
            hourly_data = data["hourly"]
            
            # --- AQUÍ EMPIEZA TODO EL CONTENIDO QUE MARCASTE EN ROJO ---
            st.subheader(f"📍 Estado Actual: {ciudad_sel}")
            
            # Bloque llamativo con el estado del cielo
            estado_cielo = interpretar_codigo_clima(actual["weather_code"])
            st.info(f"**Condición Atmosférica:** {estado_cielo} | **Coordenadas:** Lat {lat}, Lon {lon}")
            
            # Tarjetas de datos en pantalla completa (Métricas)
            col1, col2, col3, col4 = st.columns(4)
            col1.metric(label="🌡️ Temperatura Real", value=f"{actual['temperature_2m']} {simbolo}")
            col2.metric(label="🔥 Sensación Térmica", value=f"{actual['apparent_temperature']} {simbolo}")
            col3.metric(label="💧 Humedad Relativa", value=f"{actual['relative_humidity_2m']} %")
            col4.metric(label="💨 Velocidad del Viento", value=f"{actual['wind_speed_10m']} km/h")
            
            st.markdown("---")
            
            # --- GRÁFICOS INTERACTIVOS (Llenando el espacio visual) ---
            st.subheader("📊 Análisis y Tendencia para las Próximas Horas")
            
            # Procesando datos para el gráfico
            df = pd.DataFrame({
                "Hora": hourly_data["time"][:15], # Próximas 15 horas
                "Temperatura": hourly_data["temperature_2m"][:15],
                "Humedad (%)": hourly_data["relative_humidity_2m"][:15]
            })
            df["Hora"] = pd.to_datetime(df["Hora"]).dt.strftime('%H:%M')
            
            # Pestañas interactivas para cambiar de gráfico
            tab1, tab2, tab3 = st.tabs(["📉 Curva de Temperatura", "💧 Distribución de Humedad", "📋 Tabla de Datos Crudos"])
            
            with tab1:
                st.line_chart(df.set_index("Hora")["Temperatura"])
            with tab2:
                st.area_chart(df.set_index("Hora")["Humedad (%)"])
            with tab3:
                st.dataframe(df, use_container_width=True)
                
        else:
            st.error("Error al conectar con la API pública de Open-Meteo.")
            
    except Exception as e:
        st.error(f"Error de conexión: {e}")

# ==========================================
# VISTA 2: DOCUMENTACIÓN (POR SI ACASO)
# ==========================================
elif opcion == "Documentación del Proyecto":
    st.title("📝 Información de la Asignatura")
    st.write("**Asignatura:** Computación en la Nube")
    st.write("**Objetivo:** Desarrollar una aplicación en Streamlit que consuma una API pública de meteorología.")
    st.success("Desplegado con éxito en Streamlit Community Cloud.")