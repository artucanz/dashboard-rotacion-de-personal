import pandas as pd
import matplotlib.pyplot as plt
import streamlit as st

# -----------------------------
# CARGAR DATOS
# -----------------------------
df = pd.read_excel("Base_Datos_Empleados.xlsx")

# Convertir fechas
df["FechaIngreso"] = pd.to_datetime(df["FechaIngreso"])
df["FechaSalida"] = pd.to_datetime(df["FechaSalida"], errors='coerce')

# -----------------------------
# CALCULAR RIESGO
# -----------------------------
def calcular_riesgo(row):
    if row["Faltas"] > 5 or row["Antiguedad"] < 2:
        return "Alto"
    elif row["Faltas"] >= 3:
        return "Medio"
    else:
        return "Bajo"

df["Riesgo"] = df.apply(calcular_riesgo, axis=1)

# -----------------------------
# CREAR DASHBOARD
# -----------------------------
st.title("📊 Dashboard de Rotación de Personal")

# KPIs
total_empleados = len(df)
rotacion_total = df["Rotacion"].sum()
porcentaje_rotacion = (rotacion_total / total_empleados) * 100

col1, col2, col3 = st.columns(3)
col1.metric("Total empleados", total_empleados)
col2.metric("Total rotación", rotacion_total)
col3.metric("% Rotación", f"{porcentaje_rotacion:.2f}%")

# -----------------------------
# FILTROS
# -----------------------------
st.sidebar.header("Filtros")

area = st.sidebar.selectbox("Selecciona Área", ["Todas"] + list(df["Area"].unique()))

if area != "Todas":
    df_filtrado = df[df["Area"] == area]
else:
    df_filtrado = df

# -----------------------------
# GRAFICA ROTACIÓN MENSUAL
# -----------------------------
st.subheader("📈 Rotación mensual")

df_rot = df_filtrado[df_filtrado["Rotacion"] == 1].copy()
df_rot["Mes"] = df_rot["FechaSalida"].dt.to_period("M")

rotacion_mensual = df_rot.groupby("Mes").size()

fig1 = plt.figure()
rotacion_mensual.plot(kind="bar")
plt.title("Rotación por mes")
st.pyplot(fig1)

# -----------------------------
# RANKING POR AREA
# -----------------------------
st.subheader("📊 Rotación por área")

ranking = df.groupby("Area")["Rotacion"].sum().sort_values(ascending=False)

fig2 = plt.figure()
ranking.plot(kind="bar")
plt.title("Rotación por área")
st.pyplot(fig2)

# -----------------------------
# RIESGO POR EMPLEADO
# -----------------------------
st.subheader("🚦 Empleados con riesgo")

riesgo_filtro = st.selectbox("Filtrar por riesgo", ["Todos", "Alto", "Medio", "Bajo"])

if riesgo_filtro != "Todos":
    df_riesgo = df_filtrado[df_filtrado["Riesgo"] == riesgo_filtro]
else:
    df_riesgo = df_filtrado

st.dataframe(df_riesgo)

# -----------------------------
# ALERTA DE RIESGO ALTO
# -----------------------------
st.subheader("⚠️ Empleados en riesgo alto")

alto_riesgo = df[df["Riesgo"] == "Alto"]

st.write(alto_riesgo)

# -----------------------------
# DESCARGA DE DATOS
# -----------------------------
st.download_button(
    label="📥 Descargar datos filtrados",
    data=df_filtrado.to_csv(index=False),
    file_name="empleados_filtrados.csv",
    mime="text/csv"
)