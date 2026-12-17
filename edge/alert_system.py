
"""
Equipment Health - Maintenance Alert System

Features:
- Warning alerts
- Critical alerts
- Equipment condition notifications
- Alert history
- Alert filtering
"""

from datetime import datetime


class AlertSystem:

    def __init__(self):

        self.alert_history = []

    # ----------------------------------
    # GENERATE ALERT
    # ----------------------------------

    def generate_alert(self, equipment_id, health_result):

        if not isinstance(health_result, dict):
            raise TypeError(
                "Health result must be a dictionary."
            )

        health_status = health_result.get(
            "health_status",
            "Unknown"
        )

        health_score = health_result.get(
            "health_score",
            0
        )

        if health_status == "Critical":

            severity = "Critical"

            message = (
                "Critical equipment condition detected. "
                "Immediate maintenance inspection required."
            )

        elif health_status == "Warning":

            severity = "Warning"

            message = (
                "Equipment condition is deteriorating. "
                "Schedule maintenance inspection."
            )

        elif health_status == "Healthy":

            return None

        else:

            severity = "Information"

            message = (
                "Equipment health status is unavailable. "
                "Check sensor readings."
            )

        alert = {
            "alert_id": f"ALT-{len(self.alert_history) + 1:04d}",
            "equipment_id": equipment_id,
            "severity": severity,
            "message": message,
            "health_score": float(health_score),
            "timestamp": datetime.now().isoformat(),
            "status": "Open"
        }

        self.alert_history.append(alert)

        return alert

    # ----------------------------------
    # PROCESS EQUIPMENT READING
    # ----------------------------------

    def process_reading(self, reading, health_result):

        equipment_id = reading.get(
            "equipment_id",
            "Unknown"
        )

        return self.generate_alert(
            equipment_id,
            health_result
        )

    # ----------------------------------
    # GET ALL ALERTS
    # ----------------------------------

    def get_all_alerts(self):

        return self.alert_history.copy()

    # ----------------------------------
    # FILTER ALERTS
    # ----------------------------------

    def get_alerts_by_severity(self, severity):

        return [
            alert
            for alert in self.alert_history
            if alert["severity"].lower() == severity.lower()
        ]

    # ----------------------------------
    # GET OPEN ALERTS
    # ----------------------------------

    def get_open_alerts(self):

        return [
            alert
            for alert in self.alert_history
            if alert["status"] == "Open"
        ]

    # ----------------------------------
    # RESOLVE ALERT
    # ----------------------------------

    def resolve_alert(self, alert_id):

        for alert in self.alert_history:

            if alert["alert_id"] == alert_id:

                alert["status"] = "Resolved"
                alert["resolved_at"] = (
                    datetime.now().isoformat()
                )

                return True

        return False

    # ----------------------------------
    # ALERT SUMMARY
    # ----------------------------------

    def get_alert_summary(self):

        total = len(self.alert_history)

        critical = sum(
            alert["severity"] == "Critical"
            for alert in self.alert_history
        )

        warning = sum(
            alert["severity"] == "Warning"
            for alert in self.alert_history
        )

        open_alerts = len(self.get_open_alerts())

        return {
            "total_alerts": total,
            "critical_alerts": critical,
            "warning_alerts": warning,
            "open_alerts": open_alerts,
            "resolved_alerts": total - open_alerts
        }

    # ----------------------------------
    # CLEAR ALERT HISTORY
    # ----------------------------------

    def clear_alert_history(self):

        self.alert_history.clear()
