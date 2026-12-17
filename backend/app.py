

import streamlit as st
import pandas as pd
import plotly.express as px
import os

# ---------------- PAGE CONFIG ----------------

st.set_page_config(
    page_title="EdgeCare-AI",
    page_icon="⚙️",
    layout="wide"
)

st.title("⚙️ EdgeCare-AI")
st.subheader("AI-Based Industrial Equipment Health Monitoring")
st.caption("Predictive Maintenance | Motor & Pump Monitoring")

# ---------------- DATA PATHS ----------------

DATA_PATHS = {
    "Motor": "src/data/motor/motor_sensor_data.csv",
    "Pump": "src/data/pump/pump_sensor_data.csv"
}

FAILURE_PATHS = {
    "Motor": "src/data/motor/motor_failure_data.csv",
    "Pump": "src/data/pump/pump_failure_data.csv"
}

# ---------------- LOAD DATA ----------------

@st.cache_data
def load_data(path):
    if os.path.exists(path):
        return pd.read_csv(path)
    return pd.DataFrame()


def get_column(df, keywords):
    for col in df.columns:
        name = col.lower().replace("_", " ").strip()
        if any(word in name for word in keywords):
            return col
    return None


def combine_data(sensor, failure):
    if sensor.empty:
        return sensor

    if failure.empty:
        return sensor

    keys = ["equipment_id", "machine_id", "motor_id",
            "pump_id", "id"]

    common = [
        c for c in sensor.columns
        if c.lower() in keys and c in failure.columns
    ]

    if common:
        return sensor.merge(
            failure,
            on=common,
            how="left",
            suffixes=("", "_failure")
        )

    if len(sensor) == len(failure):
        extra = failure[
            [c for c in failure.columns if c not in sensor.columns]
        ]
        return pd.concat(
            [sensor.reset_index(drop=True),
             extra.reset_index(drop=True)],
            axis=1
        )

    return sensor


# ---------------- SIDEBAR ----------------

st.sidebar.title("Dashboard Settings")

equipment = st.sidebar.selectbox(
    "Select Equipment",
    ["Motor", "Pump"]
)

sensor_data = load_data(DATA_PATHS[equipment])
failure_data = load_data(FAILURE_PATHS[equipment])

df = combine_data(sensor_data, failure_data)

if df.empty:
    st.error(
        f"{equipment} dataset not found. "
        "Please check your CSV file paths."
    )
    st.stop()

# ---------------- COLUMN DETECTION ----------------

temperature_col = get_column(df, ["temperature"])
vibration_col = get_column(df, ["vibration"])
rpm_col = get_column(df, ["rpm", "rotational speed"])
pressure_col = get_column(df, ["pressure"])
flow_col = get_column(df, ["flow rate", "flow"])
current_col = get_column(df, ["current"])
voltage_col = get_column(df, ["voltage"])
power_col = get_column(df, ["power"])
status_col = get_column(df, [
    "failure status", "failure", "machine status",
    "health status", "is failure"
])

# ---------------- STATUS ANALYSIS ----------------

def get_status(value):
    if pd.isna(value):
        return "Unknown"

    value = str(value).strip().lower()

    if value in ["1", "true", "yes", "failure",
                 "failed", "critical", "fault"]:
        return "Critical"

    if value in ["warning", "abnormal", "risk"]:
        return "Warning"

    if value in ["0", "false", "no", "normal",
                 "healthy", "running"]:
        return "Normal"

    return str(value).title()


if status_col:
    df["Display Status"] = df[status_col].apply(get_status)
else:
    df["Display Status"] = "Not Available"

# ---------------- TOP METRICS ----------------

st.markdown("### Equipment Overview")

total = len(df)

if status_col:
    critical = (df["Display Status"] == "Critical").sum()
    warning = (df["Display Status"] == "Warning").sum()
    normal = (df["Display Status"] == "Normal").sum()
else:
    critical = warning = normal = 0

c1, c2, c3, c4 = st.columns(4)

c1.metric("Total Records", total)
c2.metric("Normal", int(normal))
c3.metric("Warning", int(warning))
c4.metric("Critical", int(critical))

st.divider()

# ---------------- SENSOR METRICS ----------------

st.markdown("### Sensor Monitoring")

sensor_columns = {
    "Temperature": temperature_col,
    "Vibration": vibration_col,
    "RPM": rpm_col,
    "Pressure": pressure_col,
    "Flow Rate": flow_col,
    "Current": current_col,
    "Voltage": voltage_col,
    "Power": power_col
}

available = {
    name: col for name, col in sensor_columns.items()
    if col is not None
}

if available:
    metric_columns = st.columns(min(len(available), 4))

    for i, (name, col) in enumerate(available.items()):
        values = pd.to_numeric(df[col], errors="coerce")
        metric_columns[i % len(metric_columns)].metric(
            name,
            f"{values.dropna().iloc[-1]:.2f}"
            if not values.dropna().empty else "N/A"
        )
else:
    st.info("No recognized sensor columns found.")

st.divider()

# ---------------- EQUIPMENT STATUS ----------------

st.markdown("### Equipment Health Analysis")

if status_col:
    status_counts = df["Display Status"].value_counts().reset_index()
    status_counts.columns = ["Status", "Count"]

    fig = px.pie(
        status_counts,
        names="Status",
        values="Count",
        hole=0.45,
        title="Equipment Status Distribution"
    )

    st.plotly_chart(fig, use_container_width=True)
else:
    st.info("Failure status column is not available in this dataset.")

# ---------------- SENSOR GRAPHS ----------------

st.markdown("### Sensor Data Visualization")

if available:
    selected_sensor = st.selectbox(
        "Choose Sensor",
        list(available.keys())
    )

    selected_col = available[selected_sensor]

    chart_df = df[[selected_col]].copy()
    chart_df[selected_col] = pd.to_numeric(
        chart_df[selected_col], errors="coerce"
    )
    chart_df = chart_df.dropna()

    if not chart_df.empty:
        chart_df["Record"] = range(1, len(chart_df) + 1)

        fig = px.line(
            chart_df,
            x="Record",
            y=selected_col,
            title=f"{selected_sensor} Trend Analysis",
            markers=True
        )

        st.plotly_chart(fig, use_container_width=True)

# ---------------- MAINTENANCE ALERTS ----------------

st.markdown("### Maintenance Alerts")

if status_col:
    alerts = df[df["Display Status"].isin(
        ["Critical", "Warning"]
    )]

    if not alerts.empty:
        st.warning(
            f"{len(alerts)} records require attention."
        )

        display_cols = [
            c for c in [
                "equipment_id", "machine_id", "motor_id",
                "pump_id", "Display Status"
            ] if c in df.columns
        ]

        if not display_cols:
            display_cols = ["Display Status"]

        st.dataframe(
            alerts[display_cols].tail(20),
            use_container_width=True
        )
    else:
        st.success("No warning or critical records found.")
else:
    st.info("Maintenance alerts require a failure/status column.")

# ---------------- RAW DATA ----------------

with st.expander("View Complete Sensor Dataset"):
    st.dataframe(df, use_container_width=True)

# ---------------- DOWNLOAD ----------------

csv = df.to_csv(index=False).encode("utf-8")

st.download_button(
    label="Download Equipment Report",
    data=csv,
    file_name=f"{equipment.lower()}_equipment_report.csv",
    mime="text/csv"
)

# ---------------- FOOTER ----------------

st.divider()

st.caption(
    "EdgeCare-AI | Intelligent Industrial Predictive "
    "Maintenance System"
)
