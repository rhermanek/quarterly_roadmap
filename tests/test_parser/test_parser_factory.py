"""Tests for ParserFactory."""

import pytest
from src.parser.parser_factory import ParserFactory
from src.parser.excel_parser import ExcelParser
from src.parser.csv_parser import CSVParser
from src.parser.markdown_parser import MarkdownParser


def test_get_parser_excel():
    """Test factory returns ExcelParser for .xlsx files."""
    parser = ParserFactory.get_parser("test.xlsx")
    assert isinstance(parser, ExcelParser)


def test_get_parser_csv():
    """Test factory returns CSVParser for .csv files."""
    parser = ParserFactory.get_parser("test.csv")
    assert isinstance(parser, CSVParser)


def test_get_parser_markdown():
    """Test factory returns MarkdownParser for .md files."""
    parser = ParserFactory.get_parser("test.md")
    assert isinstance(parser, MarkdownParser)


def test_get_parser_unsupported():
    """Test factory raises error for unsupported file types."""
    with pytest.raises(ValueError) as exc_info:
        ParserFactory.get_parser("test.txt")

    assert "Unsupported file type" in str(exc_info.value)
    assert ".txt" in str(exc_info.value)


def test_get_parser_case_insensitive():
    """Test factory handles uppercase extensions."""
    parser = ParserFactory.get_parser("test.XLSX")
    assert isinstance(parser, ExcelParser)
