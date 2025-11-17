"""Parser factory for automatic parser selection."""

from pathlib import Path
from src.parser.base import FileParser
from src.parser.excel_parser import ExcelParser
from src.parser.csv_parser import CSVParser
from src.parser.markdown_parser import MarkdownParser


class ParserFactory:
    """Factory class for creating appropriate parsers based on file type."""

    PARSERS = {
        ".xlsx": ExcelParser,
        ".csv": CSVParser,
        ".md": MarkdownParser,
    }

    @classmethod
    def get_parser(cls, file_path: str) -> FileParser:
        """Get appropriate parser for the given file.

        Args:
            file_path: Path to the file

        Returns:
            Parser instance for the file type

        Raises:
            ValueError: If file type is not supported
        """
        suffix = Path(file_path).suffix.lower()

        if suffix not in cls.PARSERS:
            supported = ", ".join(cls.PARSERS.keys())
            raise ValueError(
                f"Unsupported file type: {suffix}. Supported types: {supported}"
            )

        return cls.PARSERS[suffix]()
