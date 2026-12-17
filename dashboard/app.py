"""
Equipment Health – AI & Cloud-Based IoT Predictive Maintenance
Main Streamlit Application
"""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime

from src.database import Database
from src.sensor_simulator import SensorSimulator
from src.health_monitor import HealthMonitor
from src.alert_system import AlertSystem
from src.data_loader import DataLoader
from src.ml_pipeline import MLPipeline


# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="Equipment Health Monitoring",
    page_icon="⚙️",
    layout="wide",
    initial_sidebar_state="expanded"
)


# --------------------------------------------------
# INITIALIZE SESSION STATE
# --------------------------------------------------

if "database" not in st.session_state:
    st.session_state.database = Database()

if "simulator" not in st.session_state:
    st.session_state.simulator = SensorSimulator()

if "health_monitor" not in st.session_state:
    st.session_state.health_monitor = HealthMonitor()

if "alert_system" not in st.session_state:
    st.session_state.alert_system = AlertSystem()

if "equipment_data" not in st.session_state:
    st.session_state.equipment_data = []

if "sensor_history" not in st.session_state:
    st.session_state.sensor_history = pd.DataFrame()


# --------------------------------------------------
# CUSTOM CSS
# --------------------------------------------------

st.markdown("""
<style>
.main {
    background-color: #f5f7fb;
}

[data-testid="stMetric"] {
    background-color: white;
    padding: 15px;
    border-radius: 10px;
    border: 1px solid #e6eaf0;
}

h1, h2, h3 {
    color: #183153;
}
</style>
""", unsafe_allow_html=True)


# --------------------------------------------------
# SIDEBAR
# --------------------------------------------------

st.sidebar.title("⚙️ Equipment Health")

st.sidebar.caption(
    "AI & Cloud-Based IoT Predictive Maintenance"
)

page = st.sidebar.radio(
    "Navigation",
    [
        "Dashboard",
        "Equipment Management",
        "Live Monitoring",
        "AI Predictions",
        "Maintenance Alerts",
        "Maintenance History",
        "System Settings",
        "About Project"
    ]
)


# --------------------------------------------------
# HELPER FUNCTION
# --------------------------------------------------

def get_sensor_data():

    if st.session_state.sensor_history.empty:
        return pd.DataFrame()

    return st.session_state.sensor_history


# --------------------------------------------------
# DASHBOARD
# --------------------------------------------------

if page == "Dashboard":

    st.title("📊 Equipment Health Dashboard")

    st.write(
        "Monitor industrial equipment condition "
        "using IoT sensor data and predictive analytics."
    )

    col1, col2, col3, col4 = st.columns(4)

    history = get_sensor_data()

    total_equipment = len(st.session_state.equipment_data)

    if not history.empty and "health_status" in history.columns:
        healthy = (history["health_status"] == "Healthy").sum()
        warning = (history["health_status"] == "Warning").sum()
        critical = (history["health_status"] == "Critical").sum()
    else:
        healthy = 0
        warning = 0
        critical = 0

    col1.metric("Total Equipment", total_equipment)
    col2.metric("Healthy", int(healthy))
    col3.metric("Warning", int(warning))
    col4.metric("Critical", int(critical))

    st.divider()

    st.subheader("Equipment Sensor Overview")

    if not history.empty:

        numeric_columns = history.select_dtypes(
            include="number"
        ).columns.tolist()

        if numeric_columns:

            selected_sensor = st.selectbox(
                "Select Sensor",
                numeric_columns
            )

            fig = px.line(
                history,
                y=selected_sensor,
                title=f"{selected_sensor} Trend"
            )

            st.plotly_chart(fig, use_container_width=True)

        st.dataframe(history.tail(10), use_container_width=True)

    else:
        st.info(
            "No sensor readings available. "
            "Go to Live Monitoring and generate readings."
        )


# --------------------------------------------------
# EQUIPMENT MANAGEMENT
# --------------------------------------------------

elif page == "Equipment Management":

    st.title("🏭 Equipment Management")

    equipment_name = st.text_input(
        "Equipment Name",
        placeholder="Enter equipment name"
    )

    equipment_type = st.selectbox(
        "Equipment Type",
        ["Motor", "Pump", "Compressor", "Generator", "Fan", "Other"]
    )

    location = st.text_input(
        "Equipment Location",
        placeholder="Enter location"
    )

    if st.button("Add Equipment"):

        if equipment_name.strip():

            equipment = {
                "equipment_id": f"EQ-{len(st.session_state.equipment_data) + 1:03d}",
                "equipment_name": equipment_name,
                "equipment_type": equipment_type,
                "location": location,
                "created_at": datetime.now().isoformat()
            }

            st.session_state.equipment_data.append(equipment)

            st.success("Equipment added successfully!")

        else:
            st.warning("Please enter equipment name.")

    st.subheader("Registered Equipment")

    if st.session_state.equipment_data:
        st.dataframe(
            pd.DataFrame(st.session_state.equipment_data),
            use_container_width=True
        )
    else:
        st.info("No equipment registered yet.")


# --------------------------------------------------
# LIVE MONITORING
# --------------------------------------------------

elif page == "Live Monitoring":

    st.title("📡 Live Sensor Monitoring")

    equipment_list = st.session_state.equipment_data

    if not equipment_list:

        st.warning("Please add equipment first.")

    else:

        equipment_options = {
            item["equipment_id"]: item["equipment_name"]
            for item in equipment_list
        }

        equipment_id = st.selectbox(
            "Select Equipment",
            list(equipment_options.keys()),
            format_func=lambda x: equipment_options[x]
        )

        if st.button("Generate Sensor Reading"):

            try:

                reading = (
                    st.session_state.simulator
                    .generate_equipment_reading(equipment_id)
                )

                if not isinstance(reading, dict):
                    raise ValueError("Sensor simulator must return a dictionary.")

                reading["equipment_id"] = equipment_id
                reading["timestamp"] = datetime.now().isoformat()

                health_result = (
                    st.session_state.health_monitor
                    .analyze_equipment(reading)
                )

                if isinstance(health_result, dict):
                    reading.update(health_result)

                st.session_state.sensor_history = pd.concat(
                    [
                        st.session_state.sensor_history,
                        pd.DataFrame([reading])
                    ],
                    ignore_index=True
                )

                st.success("New sensor reading generated!")

                st.json(reading)

            except Exception as error:
                st.error(f"Monitoring error: {error}")

        history = get_sensor_data()

        if not history.empty:
            st.subheader("Recent Sensor Readings")
            st.dataframe(history.tail(20), use_container_width=True)


# --------------------------------------------------
# AI PREDICTIONS
# --------------------------------------------------

elif page == "AI Predictions":

    st.title("🤖 AI Predictive Maintenance")

    st.write(
        "Use the trained machine learning pipeline "
        "to estimate equipment failure risk."
    )

    if st.button("Run AI Prediction"):

        try:

            pipeline = MLPipeline()

            result = pipeline.predict()

            st.subheader("Prediction Result")
            st.write(result)

        except Exception as error:

            st.error(
                f"Prediction unavailable: {error}"
            )

    st.info(
        "AI predictions require a trained model and "
        "sensor features matching the model's training data."
    )


# --------------------------------------------------
# MAINTENANCE ALERTS
# --------------------------------------------------

elif page == "Maintenance Alerts":

    st.title("🚨 Maintenance Alerts")

    history = get_sensor_data()

    if not history.empty:

        if "health_status" in history.columns:

            alerts = history[
                history["health_status"].isin(
                    ["Warning", "Critical"]
                )
            ]

            if not alerts.empty:

                st.dataframe(
                    alerts,
                    use_container_width=True
                )

            else:
                st.success("No maintenance alerts.")

        else:
            st.info("Health status is not available.")

    else:
        st.info("No sensor readings available.")


# --------------------------------------------------
# MAINTENANCE HISTORY
# --------------------------------------------------

elif page == "Maintenance History":

    st.title("🛠️ Maintenance History")

    history = get_sensor_data()

    if not history.empty:

        st.dataframe(
            history,
            use_container_width=True
        )

        csv_data = history.to_csv(index=False).encode("utf-8")

        st.download_button(
            label="Download Maintenance Report",
            data=csv_data,
            file_name="equipment_maintenance_report.csv",
            mime="text/csv"
        )

    else:
        st.info("No maintenance history available.")


# --------------------------------------------------
# SYSTEM SETTINGS
# --------------------------------------------------

elif page == "System Settings":

    st.title("⚙️ System Settings")

    st.write("Application configuration")

    st.text_input(
        "Application Name",
        value="Equipment Health Monitoring",
        disabled=True
    )

    st.text_input(
        "Monitoring Platform",
        value="Streamlit Cloud",
        disabled=True
    )

    st.success("Application settings loaded.")


# --------------------------------------------------
# ABOUT PROJECT
# --------------------------------------------------

elif page == "About Project":

    st.title("ℹ️ About Equipment Health")

    st.subheader(
        "AI & Cloud-Based IoT Predictive Maintenance"
    )

    st.write("""
    Equipment Health is an industrial equipment monitoring
    platform designed to support predictive maintenance.

    Key Features:

    - IoT sensor data monitoring
    - Equipment health analysis
    - Machine learning-based failure prediction
    - Maintenance alerts
    - Sensor trend visualization
    - Downloadable monitoring reports

    The platform aims to identify abnormal equipment
    conditions and support timely maintenance decisions.
    """)

    st.caption(
        "Academic Project | B.Tech Electronics and Communication Engineering"
    )


# --------------------------------------------------
# FOOTER
# --------------------------------------------------

st.sidebar.divider()

st.sidebar.caption(
    "Equipment Health Monitoring System"
)

st.sidebar.caption(
    "AI + IoT + Predictive Maintenance"
)
