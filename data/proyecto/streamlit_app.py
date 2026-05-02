import streamlit as st
import pandas as pd
import os
import json
from streamlit_autorefresh import st_autorefresh
import altair as alt

st.set_page_config(page_title="Mini SIEM", layout="wide")
st.title("🛡️ Mini SIEM – Dashboard en Tiempo Real")

JSON_PATH = "/opt/spark/data/proyecto/output/logs_clean"

refresh_seconds = st.sidebar.slider("Auto-refresh (segundos)", 5, 60, 10)
st_autorefresh(interval=refresh_seconds * 1000, key="refresh")

def load_logs():
    if not os.path.exists(JSON_PATH):
        return pd.DataFrame()

    rows = []
    for file in os.listdir(JSON_PATH):
        if file.endswith(".json"):
            with open(os.path.join(JSON_PATH, file), "r") as f:
                for line in f:
                    try:
                        rows.append(json.loads(line))
                    except:
                        pass

    return pd.DataFrame(rows)

df = load_logs()

if df.empty:
    st.info("Aún no hay datos procesados por Spark Streaming.")
    st.stop()

df = df.sort_values("timestamp", ascending=False)

df = df.rename(columns={
    "src_ip": "ip",
    "event_type": "event"
})

tabs = st.tabs(["📜 Logs", "🚨 Alertas", "📊 Estadísticas"])

# ============================================================
# TAB 1 — LOGS
# ============================================================
with tabs[0]:
    st.subheader("📜 Logs recientes")
    st.dataframe(df.head(500), use_container_width=True)

# ============================================================
# TAB 2 — ALERTAS
# ============================================================
with tabs[1]:
    st.subheader("🚨 Alertas detectadas")
    alerts = df[
        (df["severity"].str.upper() == "HIGH") |
        (df["prediction"] == 1) |
        (df["is_attack_event"] == 1)
    ]
    st.dataframe(alerts.head(200), use_container_width=True)

# ============================================================
# TAB 3 — ESTADÍSTICAS (AQUÍ AGREGO TODO)
# ============================================================
with tabs[2]:
    st.subheader("📊 Estadísticas del tráfico")

    col1, col2, col3 = st.columns(3)
    col1.metric("Total de logs", len(df))
    col2.metric("Eventos únicos", df["event"].nunique())
    col3.metric("IPs únicas", df["ip"].nunique())

    # ============================
    # 1) Logs por tipo de evento
    # ============================
    st.markdown("### 🔎 Logs por tipo de evento")
    df_event = df["event"].value_counts().reset_index()
    df_event.columns = ["Evento", "Cantidad"]

    st.altair_chart(
        alt.Chart(df_event).mark_bar().encode(
            x="Cantidad:Q",
            y=alt.Y("Evento:N", sort='-x'),
            color="Evento:N"
        ),
        use_container_width=True
    )

    # ============================
    # 2) Logs por severidad
    # ============================
    st.markdown("### ⚠️ Logs por severidad")
    df_sev = df["severity"].value_counts().reset_index()
    df_sev.columns = ["Severidad", "Cantidad"]

    st.altair_chart(
        alt.Chart(df_sev).mark_bar().encode(
            x="Cantidad:Q",
            y=alt.Y("Severidad:N", sort='-x'),
            color="Severidad:N"
        ),
        use_container_width=True
    )

    # ============================
    # 3) Logs por IP origen
    # ============================
    st.markdown("### 🖥️ Logs por IP origen (Top 20)")
    df_ip = df["ip"].fillna("UNKNOWN").value_counts().reset_index()
    df_ip.columns = ["IP", "Cantidad"]

    st.altair_chart(
        alt.Chart(df_ip.head(20)).mark_bar().encode(
            x="Cantidad:Q",
            y=alt.Y("IP:N", sort='-x'),
            color="IP:N"
        ),
        use_container_width=True
    )

    # ============================
    # 4) Logs por país
    # ============================
    if "country" in df.columns:
        st.markdown("### 🌍 Logs por país")
        df_country = df["country"].fillna("UNKNOWN").value_counts().reset_index()
        df_country.columns = ["País", "Cantidad"]

        st.altair_chart(
            alt.Chart(df_country).mark_bar().encode(
                x="Cantidad:Q",
                y=alt.Y("País:N", sort='-x'),
                color="País:N"
            ),
            use_container_width=True
        )

    # ============================
    # 5) Logs por hora del día
    # ============================
    if "hour_of_day" in df.columns:
        st.markdown("### ⏰ Actividad por hora del día")
        df_hour = df["hour_of_day"].value_counts().reset_index()
        df_hour.columns = ["Hora", "Cantidad"]

        st.altair_chart(
            alt.Chart(df_hour).mark_line(point=True).encode(
                x="Hora:Q",
                y="Cantidad:Q"
            ),
            use_container_width=True
        )

    # ============================
    # 6) Heatmap hora vs severidad
    # ============================
    if "hour_of_day" in df.columns:
        st.markdown("### 🔥 Heatmap: Hora del día vs Severidad")

        df_heat = df.groupby(["hour_of_day", "severity"]).size().reset_index(name="count")

        st.altair_chart(
            alt.Chart(df_heat).mark_rect().encode(
                x="hour_of_day:O",
                y="severity:N",
                color="count:Q"
            ),
            use_container_width=True
        )
