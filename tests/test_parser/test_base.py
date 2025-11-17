"""Tests for FileParser base class."""

import pytest
import pandas as pd
from src.parser.base import FileParser


class MockParser(FileParser):
    """Mock parser for testing base class."""

    def parse(self, file_path: str) -> pd.DataFrame:
        return pd.DataFrame(
            {"ID": ["1", "2"], "Name": ["Task A", "Task B"], "Start": ["2024-01-01", "2024-01-02"], "End": ["2024-01-10", "2024-01-15"]}
        )


def test_validate_success():
    """Test validation passes with all required columns."""
    parser = MockParser()
    df = pd.DataFrame(
        {"ID": ["1"], "Name": ["Task"], "Start": ["2024-01-01"], "End": ["2024-01-10"]}
    )
    parser.validate(df)  # Should not raise


def test_validate_missing_columns():
    """Test validation fails with missing required columns."""
    parser = MockParser()
    df = pd.DataFrame({"ID": ["1"], "Name": ["Task"]})

    with pytest.raises(ValueError) as exc_info:
        parser.validate(df)

    assert "Missing required columns: Start, End" in str(exc_info.value)


def test_ensure_optional_columns():
    """Test that optional columns are added if missing."""
    parser = MockParser()
    df = pd.DataFrame(
        {"ID": ["1"], "Name": ["Task"], "Start": ["2024-01-01"], "End": ["2024-01-10"]}
    )

    df = parser._ensure_optional_columns(df)

    assert "Cost" in df.columns
    assert "PD" in df.columns
    assert "Description" in df.columns
    assert "Acceptance Criteria" in df.columns
    assert pd.isna(df["Cost"].iloc[0])


def test_filter_rows_with_name():
    """Test that rows without names are filtered out."""
    parser = MockParser()
    df = pd.DataFrame({
        "ID": ["1", "2", "3", "4"],
        "Name": ["Task A", "", "Task C", None],
        "Start": ["2024-01-01", "2024-01-05", "2024-01-10", "2024-01-15"],
        "End": ["2024-01-10", "2024-01-15", "2024-01-20", "2024-01-25"],
    })

    df = parser._filter_rows_with_name(df)

    assert len(df) == 2
    assert "Task A" in df["Name"].values
    assert "Task C" in df["Name"].values


def test_filter_rows_with_whitespace_names():
    """Test that rows with only whitespace names are filtered out."""
    parser = MockParser()
    df = pd.DataFrame({
        "ID": ["1", "2", "3"],
        "Name": ["Task A", "   ", "Task C"],
        "Start": ["2024-01-01", "2024-01-05", "2024-01-10"],
        "End": ["2024-01-10", "2024-01-15", "2024-01-20"],
    })

    df = parser._filter_rows_with_name(df)

    assert len(df) == 2
    assert "Task A" in df["Name"].values
    assert "Task C" in df["Name"].values
    assert "   " not in df["Name"].values
