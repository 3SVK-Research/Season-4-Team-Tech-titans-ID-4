
"""
Equipment Health - IoT Sensor Simulator

Simulates industrial equipment sensor readings:
- Temperature
- Vibration
- RPM
- Pressure
- Humidity

Also simulates gradual equipment degradation.
"""

import random
import numpy as np
from datetime import datetime


class SensorSimulator:

    def __init__(self):

        self.equipment_state = {}

        self.sensor_ranges = {
            "temperature": {
                "min": 25.0,
                "mean": 45.0,
                "max": 100.0
            },
            "vibration": {
                "min": 0.2,
                "mean": 1.5,
                "max": 12.0
            },
            "rpm": {
                "min": 500.0,
                "mean": 1500.0,
                "max": 3500.0
            },
            "pressure": {
                "min": 1.0,
                "mean": 4.0,
                "max": 12.0
            },
            "humidity": {
                "min": 20.0,
                "mean": 45.0,
                "max": 100.0
            }
        }

    # ----------------------------------
    # INITIALIZE EQUIPMENT
    # ----------------------------------

    def initialize_equipment(self, equipment_id):

        if equipment_id not in self.equipment_state:

            self.equipment_state[equipment_id] = {
                "degradation_factor": 0.0,
                "readings_count": 0,
                "operating_hours": 0.0
            }

    # ----------------------------------
    # UPDATE EQUIPMENT CONDITION
    # ----------------------------------

    def update_degradation(self, equipment_id):

        self.initialize_equipment(equipment_id)

        state = self.equipment_state[equipment_id]

        state["degradation_factor"] = min(
            1.0,
            state["degradation_factor"] + random.uniform(
                0.001,
                0.01
            )
        )

        state["readings_count"] += 1
        state["operating_hours"] += 0.1

        return state["degradation_factor"]

    # ----------------------------------
    # GENERATE SENSOR VALUE
    # ----------------------------------

    def generate_sensor_value(
        self,
        sensor_type,
        degradation_factor
    ):

        if sensor_type not in self.sensor_ranges:
            raise ValueError(
                f"Unknown sensor type: {sensor_type}"
            )

        sensor = self.sensor_ranges[sensor_type]

        if sensor_type == "temperature":

            value = (
                sensor["mean"]
                + degradation_factor * 35
                + np.random.normal(0, 2)
            )

        elif sensor_type == "vibration":

            value = (
                sensor["mean"]
                + (sensor["max"] - sensor["mean"])
                * degradation_factor
                + np.random.normal(0, 0.2)
            )

        elif sensor_type == "rpm":

            value = (
                sensor["mean"]
                - degradation_factor * 500
                + np.random.normal(0, 30)
            )

        elif sensor_type == "pressure":

            value = (
                sensor["mean"]
                - degradation_factor * 1.5
                + np.random.normal(0, 0.2)
            )

        else:

            value = (
                sensor["mean"]
                + degradation_factor * 25
                + np.random.normal(0, 3)
            )

        return float(
            np.clip(
                value,
                sensor["min"],
                sensor["max"]
            )
        )

    # ----------------------------------
    # GENERATE EQUIPMENT READING
    # ----------------------------------

    def generate_equipment_reading(self, equipment_id):

        degradation = self.update_degradation(
            equipment_id
        )

        reading = {
            "equipment_id": equipment_id,
            "timestamp": datetime.now().isoformat(),
            "temperature": self.generate_sensor_value(
                "temperature", degradation
            ),
            "vibration": self.generate_sensor_value(
                "vibration", degradation
            ),
            "rpm": self.generate_sensor_value(
                "rpm", degradation
            ),
            "pressure": self.generate_sensor_value(
                "pressure", degradation
            ),
            "humidity": self.generate_sensor_value(
                "humidity", degradation
            ),
            "degradation_factor": float(degradation),
            "operating_hours": float(
                self.equipment_state[equipment_id][
                    "operating_hours"
                ]
            )
        }

        return reading

    # ----------------------------------
    # RESET EQUIPMENT SIMULATION
    # ----------------------------------

    def reset_equipment(self, equipment_id):

        self.equipment_state[equipment_id] = {
            "degradation_factor": 0.0,
            "readings_count": 0,
            "operating_hours": 0.0
        }

    # ----------------------------------
    # GET EQUIPMENT SIMULATION STATUS
    # ----------------------------------

    def get_equipment_status(self, equipment_id):

        if equipment_id not in self.equipment_state:
            return None

        return self.equipment_state[equipment_id].copy()
