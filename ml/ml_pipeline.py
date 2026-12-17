
"""
Equipment Health - Machine Learning Pipeline

Features:
- Dataset preparation
- Random Forest model training
- Model evaluation
- Model saving and loading
- Equipment failure prediction
"""

from pathlib import Path
import joblib
import pandas as pd

from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix
)


class MLPipeline:

    def __init__(self, model_directory="models"):

        self.model_directory = Path(model_directory)
        self.model_directory.mkdir(
            parents=True,
            exist_ok=True
        )

        self.model_path = (
            self.model_directory / "equipment_failure_model.pkl"
        )

        self.model = None

        self.feature_columns = [
            "temperature",
            "vibration",
            "rpm",
            "pressure",
            "humidity"
        ]

    # ----------------------------------
    # PREPARE DATA
    # ----------------------------------

    def prepare_data(self, data, target_column):

        if not isinstance(data, pd.DataFrame):
            raise TypeError("Input must be a DataFrame.")

        required_columns = (
            self.feature_columns + [target_column]
        )

        missing_columns = [
            column for column in required_columns
            if column not in data.columns
        ]

        if missing_columns:
            raise ValueError(
                "Missing columns: "
                + ", ".join(missing_columns)
            )

        dataset = data[required_columns].copy()

        dataset = dataset.dropna()

        if dataset.empty:
            raise ValueError(
                "No valid training data available."
            )

        X = dataset[self.feature_columns]
        y = dataset[target_column]

        return X, y

    # ----------------------------------
    # TRAIN MODEL
    # ----------------------------------

    def train_model(
        self,
        data,
        target_column="failure"
    ):

        X, y = self.prepare_data(
            data,
            target_column
        )

        if y.nunique() < 2:
            raise ValueError(
                "Training requires at least two target classes."
            )

        stratify_target = (
            y if y.value_counts().min() >= 2 else None
        )

        X_train, X_test, y_train, y_test = train_test_split(
            X,
            y,
            test_size=0.2,
            random_state=42,
            stratify=stratify_target
        )

        self.model = RandomForestClassifier(
            n_estimators=150,
            max_depth=10,
            random_state=42,
            class_weight="balanced"
        )

        self.model.fit(X_train, y_train)

        predictions = self.model.predict(X_test)

        accuracy = accuracy_score(
            y_test,
            predictions
        )

        report = classification_report(
            y_test,
            predictions,
            output_dict=True,
            zero_division=0
        )

        matrix = confusion_matrix(
            y_test,
            predictions
        )

        self.save_model()

        return {
            "accuracy": float(accuracy),
            "classification_report": report,
            "confusion_matrix": matrix.tolist(),
            "training_samples": len(X_train),
            "testing_samples": len(X_test)
        }

    # ----------------------------------
    # SAVE MODEL
    # ----------------------------------

    def save_model(self):

        if self.model is None:
            raise ValueError(
                "No trained model available."
            )

        model_data = {
            "model": self.model,
            "feature_columns": self.feature_columns
        }

        joblib.dump(
            model_data,
            self.model_path
        )

    # ----------------------------------
    # LOAD MODEL
    # ----------------------------------

    def load_model(self):

        if not self.model_path.exists():
            raise FileNotFoundError(
                "Trained model file not found."
            )

        model_data = joblib.load(
            self.model_path
        )

        self.model = model_data["model"]
        self.feature_columns = model_data[
            "feature_columns"
        ]

        return self.model

    # ----------------------------------
    # PREDICT EQUIPMENT FAILURE
    # ----------------------------------

    def predict(self, sensor_data=None):

        if self.model is None:
            self.load_model()

        if sensor_data is None:
            raise ValueError(
                "Sensor data is required for prediction."
            )

        if isinstance(sensor_data, dict):
            input_data = pd.DataFrame(
                [sensor_data]
            )

        elif isinstance(sensor_data, pd.DataFrame):
            input_data = sensor_data.copy()

        else:
            raise TypeError(
                "Sensor data must be a dictionary or DataFrame."
            )

        input_data = input_data[self.feature_columns]

        prediction = self.model.predict(
            input_data
        )

        result = {
            "prediction": prediction.tolist(),
            "failure_probability": None
        }

        if hasattr(self.model, "predict_proba"):

            probabilities = self.model.predict_proba(
                input_data
            )

            result["class_probabilities"] = (
                probabilities.tolist()
            )

            classes = list(self.model.classes_)

            if 1 in classes:
                failure_index = classes.index(1)

                result["failure_probability"] = float(
                    probabilities[0][failure_index]
                )

        return result

    # ----------------------------------
    # FEATURE IMPORTANCE
    # ----------------------------------

    def get_feature_importance(self):

        if self.model is None:
            self.load_model()

        importance = pd.DataFrame({
            "feature": self.feature_columns,
            "importance": self.model.feature_importances_
        })

        return importance.sort_values(
            by="importance",
            ascending=False
        ).reset_index(drop=True)
