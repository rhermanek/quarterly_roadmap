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
            # Try to read the Excel file to get available sheets
            excel_file = pd.ExcelFile(file_path, engine="openpyxl")
            
            # Check if "Roadmap_items" sheet exists
            if "Roadmap_items" in excel_file.sheet_names:
                df = pd.read_excel(excel_file, sheet_name="Roadmap_items")
            else:
                # Default behavior: read first sheet
                df = pd.read_excel(excel_file)
        except Exception as e:
            raise ValueError(f"Failed to read Excel file: {str(e)}")

        if df.empty:
            raise ValueError("Excel file contains no data")

        # Filter out rows with empty names (auto-populated IDs without manual names)
        df = self._filter_rows_with_name(df)
        
        if df.empty:
            raise ValueError("Excel file contains no valid rows with names")

        self.validate(df)
        df = self._ensure_optional_columns(df)
        return df
