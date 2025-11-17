"""Excel file parser implementation."""

import pandas as pd
from src.parser.base import FileParser


class ExcelParser(FileParser):
    """Parser for Excel (.xlsx) files."""

    def parse(self, file_path: str) -> pd.DataFrame:
        """Parse Excel file and return DataFrame.

        Args:
            file_path: Path to the Excel file

        Returns:
            DataFrame containing the parsed task data

        Raises:
            ValueError: If file cannot be read or is empty
        """
        try:
            df = pd.read_excel(file_path, engine="openpyxl")
        except Exception as e:
            raise ValueError(f"Failed to read Excel file: {str(e)}")

        if df.empty:
            raise ValueError("Excel file contains no data")

        self.validate(df)
        df = self._ensure_optional_columns(df)
        return df
