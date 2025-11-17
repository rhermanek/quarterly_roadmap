"""Abstract base class for file parsers."""

from abc import ABC, abstractmethod
from typing import List
import pandas as pd


class FileParser(ABC):
    """Base class for all file parsers."""

    REQUIRED_COLUMNS = ["ID", "Name", "Start", "End"]
    OPTIONAL_COLUMNS = ["Cost", "PD", "Description", "Acceptance Criteria"]

    @abstractmethod
    def parse(self, file_path: str) -> pd.DataFrame:
        """Parse the file and return a DataFrame.

        Args:
            file_path: Path to the file to parse

        Returns:
            DataFrame containing the parsed task data

        Raises:
            ValueError: If file cannot be parsed or is invalid
        """
        pass

    def validate(self, df: pd.DataFrame) -> None:
        """Validate that DataFrame contains required columns.

        Args:
            df: DataFrame to validate

        Raises:
            ValueError: If required columns are missing
        """
        missing_columns = [col for col in self.REQUIRED_COLUMNS if col not in df.columns]
        if missing_columns:
            raise ValueError(
                f"Missing required columns: {', '.join(missing_columns)}"
            )

    def _ensure_optional_columns(self, df: pd.DataFrame) -> pd.DataFrame:
        """Add missing optional columns with NaN values.

        Args:
            df: DataFrame to process

        Returns:
            DataFrame with all optional columns present
        """
        for col in self.OPTIONAL_COLUMNS:
            if col not in df.columns:
                df[col] = pd.NA
        return df

    def _filter_rows_with_name(self, df: pd.DataFrame) -> pd.DataFrame:
        """Filter out rows where Name column is empty or null.

        This handles the use case where IDs are auto-populated but Names
        are manually entered. Only rows with names are considered valid.

        Args:
            df: DataFrame to filter

        Returns:
            DataFrame containing only rows with non-empty Name values
        """
        if "Name" not in df.columns:
            return df
        
        # Filter out rows where Name is null, empty string, or just whitespace
        df = df[df["Name"].notna()]
        df = df[df["Name"].astype(str).str.strip() != ""]
        
        return df
