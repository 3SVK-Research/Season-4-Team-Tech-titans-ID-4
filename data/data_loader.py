
"""
Equipment Health - Dataset Loader

Handles:
- CSV dataset loading
- Data validation
- Missing value handling
- Data preprocessing
- Dataset information
"""

from pathlib import Path

import numpy as np
import pandas as pd


class DataLoader:

    def __init__(self, data_directory="data/sample"):
        self.data_directory = Path(data_directory)

    # ----------------------------------
    # LOAD DATASET
    # ----------------------------------

    def load_csv(self, filename):

        file_path = self.data_directory / filename

        if not file_path.exists():
            raise FileNotFoundError(
                f"Dataset not found: {file_path}"
            )

        try:
            data = pd.read_csv(file_path)

            if data.empty:
                raise ValueError("Dataset is empty.")

            return data

        except pd.errors.ParserError as error:
            raise ValueError(
                f"Unable to parse CSV file: {error}"
            ) from error

    # ----------------------------------
    # LOAD DATASET FROM FULL PATH
    # ----------------------------------

    def load_dataset(self, file_path):

        path = Path(file_path)

        if not path.exists():
            raise FileNotFoundError(
                f"Dataset not found: {path}"
            )

        data = pd.read_csv(path)

        if data.empty:
            raise ValueError("Dataset is empty.")

        return data

    # ----------------------------------
    # CLEAN DATASET
    # ----------------------------------

    def clean_data(self, data):

        if not isinstance(data, pd.DataFrame):
            raise TypeError(
                "Input must be a pandas DataFrame."
            )

        cleaned_data = data.copy()

        cleaned_data.replace(
            [np.inf, -np.inf],
            np.nan,
            inplace=True
        )

        numeric_columns = cleaned_data.select_dtypes(
            include=["number"]
        ).columns

        categorical_columns = cleaned_data.select_dtypes(
            exclude=["number"]
        ).columns

        for column in numeric_columns:

            median_value = cleaned_data[column].median()

            cleaned_data[column] = (
                cleaned_data[column].fillna(median_value)
            )

        for column in categorical_columns:

            mode_values = cleaned_data[column].mode()

            if not mode_values.empty:
                cleaned_data[column] = (
                    cleaned_data[column].fillna(mode_values[0])
                )

            else:
                cleaned_data[column] = (
                    cleaned_data[column].fillna("Unknown")
                )

        return cleaned_data

    # ----------------------------------
    # REMOVE DUPLICATES
    # ----------------------------------

    def remove_duplicates(self, data):

        return data.drop_duplicates().reset_index(drop=True)

    # ----------------------------------
    # DATASET INFORMATION
    # ----------------------------------

    def get_dataset_info(self, data):

        return {
            "rows": int(data.shape[0]),
            "columns": int(data.shape[1]),
            "column_names": data.columns.tolist(),
            "missing_values": int(
                data.isnull().sum().sum()
            ),
            "duplicate_rows": int(
                data.duplicated().sum()
            ),
            "memory_usage_mb": round(
                data.memory_usage(deep=True).sum()
                / (1024 * 1024),
                2
            )
        }

    # ----------------------------------
    # PREPROCESS DATASET
    # ----------------------------------

    def preprocess_data(self, data):

        cleaned_data = self.clean_data(data)

        cleaned_data = self.remove_duplicates(
            cleaned_data
        )

        return cleaned_data

    # ----------------------------------
    # CHECK REQUIRED COLUMNS
    # ----------------------------------

    def validate_columns(self, data, required_columns):

        missing_columns = [
            column
            for column in required_columns
            if column not in data.columns
        ]

        if missing_columns:

            raise ValueError(
                "Missing required columns: "
                + ", ".join(missing_columns)
            )

        return True
