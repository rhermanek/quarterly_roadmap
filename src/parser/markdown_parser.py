"""Markdown file parser implementation."""

import re
import pandas as pd
import yaml
from io import StringIO
from src.parser.base import FileParser


class MarkdownParser(FileParser):
    """Parser for Markdown files with YAML frontmatter and tables."""

    def parse(self, file_path: str) -> pd.DataFrame:
        """Parse Markdown file and return DataFrame.

        Expects Markdown file with optional YAML frontmatter and a table.

        Args:
            file_path: Path to the Markdown file

        Returns:
            DataFrame containing the parsed task data

        Raises:
            ValueError: If file cannot be read or contains no valid table
        """
        try:
            with open(file_path, "r", encoding="utf-8") as f:
                content = f.read()
        except Exception as e:
            raise ValueError(f"Failed to read Markdown file: {str(e)}")

        # Remove YAML frontmatter if present
        if content.startswith("---"):
            parts = content.split("---", 2)
            if len(parts) >= 3:
                content = parts[2].strip()

        # Extract markdown table
        df = self._parse_markdown_table(content)

        if df.empty:
            raise ValueError("Markdown file contains no valid table data")

        # Filter out rows with empty names (auto-populated IDs without manual names)
        df = self._filter_rows_with_name(df)
        
        if df.empty:
            raise ValueError("Markdown file contains no valid rows with names")

        self.validate(df)
        df = self._ensure_optional_columns(df)
        return df

    def _parse_markdown_table(self, content: str) -> pd.DataFrame:
        """Extract and parse markdown table from content.

        Args:
            content: Markdown content

        Returns:
            DataFrame parsed from the table

        Raises:
            ValueError: If no valid table found
        """
        # Find table lines (lines with |)
        lines = content.split("\n")
        table_lines = []
        in_table = False

        for line in lines:
            if "|" in line:
                in_table = True
                table_lines.append(line.strip())
            elif in_table and line.strip() == "":
                break

        if not table_lines:
            raise ValueError("No markdown table found in file")

        # Remove separator line (the line with dashes)
        filtered_lines = []
        for line in table_lines:
            if not re.match(r"^\|[\s\-:|\s]+\|$", line):
                filtered_lines.append(line)

        # Convert to CSV-like format and parse
        csv_content = "\n".join(filtered_lines).replace("|", ",")
        csv_content = "\n".join([line.strip(",") for line in csv_content.split("\n")])

        try:
            df = pd.read_csv(StringIO(csv_content))
            # Clean column names (remove whitespace)
            df.columns = df.columns.str.strip()
            return df
        except Exception as e:
            raise ValueError(f"Failed to parse markdown table: {str(e)}")
