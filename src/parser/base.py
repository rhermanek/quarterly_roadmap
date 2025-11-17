"""Abstract base class for file parsers."""

from abc import ABC, abstractmethod
from typing import List
import pandas as pd


class FileParser(ABC):
    """Base class for all file parsers."""

    REQUIRED_COLUMNS = ["ID", "Name", "Start", "End"]
    OPTIONAL_COLUMNS = ["Cost", "PersonDays", "Description", "AcceptanceCriteria"]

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
