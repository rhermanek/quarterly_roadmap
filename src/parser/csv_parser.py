"""CSV file parser implementation."""

import pandas as pd
from src.parser.base import FileParser


class CSVParser(FileParser):
    """Parser for CSV files."""

    def parse(self, file_path: str) -> pd.DataFrame:
        """Parse CSV file and return DataFrame.

        Args:
            file_path: Path to the CSV file

        Returns:
            DataFrame containing the parsed task data

        Raises:
            ValueError: If file cannot be read or is empty
        """
        try:
            df = pd.read_csv(file_path)
        except Exception as e:
            raise ValueError(f"Failed to read CSV file: {str(e)}")

        if df.empty:
            raise ValueError("CSV file contains no data")

        # Filter out rows with empty names (auto-populated IDs without manual names)
        df = self._filter_rows_with_name(df)
        
        if df.empty:
            raise ValueError("CSV file contains no valid rows with names")

        self.validate(df)
        df = self._ensure_optional_columns(df)
        return df
