"""Data processor for task data validation and transformation."""

import pandas as pd
from typing import Set


class DataProcessor:
    """Process and validate task data from parsed files."""

    REQUIRED_COLUMNS = ["ID", "Name", "Start", "End"]
    NUMERIC_COLUMNS = ["Cost", "PD"]

    def process(self, df: pd.DataFrame) -> pd.DataFrame:
        """Process raw parsed data into visualization-ready format.

        Args:
            df: Raw DataFrame from parser

        Returns:
            Processed DataFrame with validated and transformed data

        Raises:
            ValueError: If data validation fails
        """
        df = df.copy()

        # Validate required columns have values
        self._validate_required_fields(df)

        # Check for duplicate IDs
        self._check_duplicate_ids(df)

        # Normalize data types
        df = self._normalize_types(df)

        # Parse and validate dates
        df = self._parse_dates(df)

        # Validate date logic
        self._validate_date_logic(df)

        # Calculate duration
        df = self._calculate_duration(df)

        # Validate numeric fields
        self._validate_numeric_fields(df)

        return df

    def _validate_required_fields(self, df: pd.DataFrame) -> None:
        """Validate required fields are not null.

        Args:
            df: DataFrame to validate

        Raises:
            ValueError: If any required field contains null values
        """
        for col in self.REQUIRED_COLUMNS:
            null_rows = df[df[col].isna()]
            if not null_rows.empty:
                row_indices = null_rows.index.tolist()
                raise ValueError(
                    f"Required field '{col}' has null values in rows: {row_indices}"
                )

    def _check_duplicate_ids(self, df: pd.DataFrame) -> None:
        """Check for duplicate task IDs.

        Args:
            df: DataFrame to check

        Raises:
            ValueError: If duplicate IDs are found
        """
        duplicates = df[df["ID"].duplicated(keep=False)]["ID"].unique()
        if len(duplicates) > 0:
            raise ValueError(f"Duplicate task IDs found: {', '.join(map(str, duplicates))}")

    def _normalize_types(self, df: pd.DataFrame) -> pd.DataFrame:
        """Normalize data types for all columns.

        Args:
            df: DataFrame to normalize

        Returns:
            DataFrame with normalized types
        """
        # Convert ID and Name to string
        df["ID"] = df["ID"].astype(str)
        df["Name"] = df["Name"].astype(str)

        # Convert description fields to string (handle NaN)
        for col in ["Description", "Acceptance Criteria"]:
            if col in df.columns:
                df[col] = df[col].fillna("").astype(str)

        return df

    def _parse_dates(self, df: pd.DataFrame) -> pd.DataFrame:
        """Parse Start and End dates to datetime objects.

        Args:
            df: DataFrame to process

        Returns:
            DataFrame with parsed dates

        Raises:
            ValueError: If date parsing fails
        """
        for col in ["Start", "End"]:
            try:
                # Use format='mixed' with dayfirst=True to handle mixed date formats
                # This supports ISO 8601 (YYYY-MM-DD) and Swiss German format (DD.MM.YYYY)
                df[col] = pd.to_datetime(df[col], format='mixed', dayfirst=True)
            except Exception as e:
                raise ValueError(f"Failed to parse dates in column '{col}': {str(e)}")

        return df

    def _validate_date_logic(self, df: pd.DataFrame) -> None:
        """Validate that Start dates are before End dates.

        Args:
            df: DataFrame to validate

        Raises:
            ValueError: If any Start date is after its End date
        """
        invalid_dates = df[df["Start"] > df["End"]]
        if not invalid_dates.empty:
            task_ids = invalid_dates["ID"].tolist()
            raise ValueError(
                f"Start date is after End date for tasks: {', '.join(task_ids)}"
            )

    def _calculate_duration(self, df: pd.DataFrame) -> pd.DataFrame:
        """Calculate task duration in days.

        Args:
            df: DataFrame to process

        Returns:
            DataFrame with Duration column added
        """
        df["Duration"] = (df["End"] - df["Start"]).dt.days
        return df

    def _validate_numeric_fields(self, df: pd.DataFrame) -> None:
        """Validate numeric fields contain valid numbers.

        Args:
            df: DataFrame to validate

        Raises:
            ValueError: If numeric fields contain non-numeric values
        """
        for col in self.NUMERIC_COLUMNS:
            if col in df.columns:
                # Try to convert to numeric, coerce errors
                numeric_values = pd.to_numeric(df[col], errors="coerce")
                # Check for non-null values that became NaN during conversion
                invalid_mask = df[col].notna() & numeric_values.isna()
                if invalid_mask.any():
                    invalid_rows = df[invalid_mask].index.tolist()
                    raise ValueError(
                        f"Non-numeric values in '{col}' at rows: {invalid_rows}"
                    )
                # Update with numeric values
                df[col] = numeric_values
