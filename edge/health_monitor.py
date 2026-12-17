
"""
Equipment Health - Health Monitoring Module

Features:
- Sensor threshold monitoring
- Equipment health score calculation
- Healthy, Warning and Critical classification
- Sensor abnormality detection
"""

from pathlib import Path
import yaml


class HealthMonitor:

    def __init__(self, threshold_file="thresholds.yaml"):

        self.threshold_file = Path(threshold_file)
        self.thresholds = self.load_thresholds()

    # ----------------------------------
    # LOAD THRESHOLDS
    # ----------------------------------

    def load_thresholds(self):

        if not self.threshold_file.exists():
            raise FileNotFoundError(
                f"Threshold file not found: {self.threshold_file}"
            )

        with open(
            self.threshold_file,
            "r",
            encoding="utf-8"
        ) as file:

            thresholds = yaml.safe_load(file)

        if not isinstance(thresholds, dict):
            raise ValueError(
                "Invalid threshold configuration."
            )

        return thresholds

    # ----------------------------------
    # CHECK INDIVIDUAL SENSOR
    # ----------------------------------

    def check_sensor(self, sensor_name, value):

        if sensor_name not in self.thresholds:
            return "Unknown"

        limits = self.thresholds[sensor_name]

        healthy = limits["healthy"]
        warning = limits["warning"]
        critical = limits["critical"]

        if value < critical["min"] or value > critical["max"]:
            return "Critical"

        if value < warning["min"] or value > warning["max"]:
            return "Warning"

        if (
            healthy["min"] <= value <= healthy["max"]
        ):
            return "Healthy"

        if (
            warning["min"] <= value <= warning["max"]
        ):
            return "Warning"

        return "Critical"

    # ----------------------------------
    # CALCULATE HEALTH SCORE
    # ----------------------------------

    def calculate_health_score(self, sensor_statuses):

        if not sensor_statuses:
            return 0.0

        scores = {
            "Healthy": 100,
            "Warning": 60,
            "Critical": 20,
            "Unknown": 50
        }

        values = [
            scores.get(status, 50)
            for status in sensor_statuses.values()
        ]

        return round(
            sum(values) / len(values),
            2
        )

    # ----------------------------------
    # DETERMINE OVERALL HEALTH STATUS
    # ----------------------------------

    def determine_health_status(self, health_score, sensor_statuses):

        if "Critical" in sensor_statuses.values():
            return "Critical"

        if health_score >= 80:
            return "Healthy"

        if health_score >= 50:
            return "Warning"

        return "Critical"

    # ----------------------------------
    # ANALYZE EQUIPMENT
    # ----------------------------------

    def analyze_equipment(self, reading):

        sensor_names = [
            "temperature",
            "vibration",
            "rpm",
            "pressure",
            "humidity"
        ]

        sensor_statuses = {}

        for sensor in sensor_names:

            if sensor not in reading:
                continue

            sensor_statuses[sensor] = self.check_sensor(
                sensor,
                float(reading[sensor])
            )

        if not sensor_statuses:
            raise ValueError(
                "No valid sensor readings available."
            )

        health_score = self.calculate_health_score(
            sensor_statuses
        )

        health_status = self.determine_health_status(
            health_score,
            sensor_statuses
        )

        return {
            "sensor_statuses": sensor_statuses,
            "health_score": health_score,
            "health_status": health_status
        }

    # ----------------------------------
    # GET HEALTH SUMMARY
    # ----------------------------------

    def get_health_summary(self, reading):

        result = self.analyze_equipment(reading)

        return {
            "equipment_id": reading.get("equipment_id"),
            "health_status": result["health_status"],
            "health_score": result["health_score"],
            "sensor_statuses": result["sensor_statuses"]
        }
