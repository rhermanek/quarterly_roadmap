"""Tests for DataProcessor."""

import pytest
import pandas as pd
from datetime import datetime
from src.processor.data_processor import DataProcessor


@pytest.fixture
def valid_dataframe():
    """Create a valid test DataFrame."""
    return pd.DataFrame({
        "ID": ["1", "2", "3"],
        "Name": ["Task A", "Task B", "Task C"],
        "Start": ["2024-01-01", "2024-01-05", "2024-01-10"],
        "End": ["2024-01-10", "2024-01-15", "2024-01-20"],
        "Cost": [100.0, 200.0, 300.0],
        "PD": [5.0, 10.0, 15.0],
        "Description": ["Desc A", "Desc B", "Desc C"],
        "Acceptance Criteria": ["AC A", "AC B", "AC C"],
    })


def test_process_valid_data(valid_dataframe):
    """Test processing valid data succeeds."""
    processor = DataProcessor()
    result = processor.process(valid_dataframe)

    assert len(result) == 3
    assert "Duration" in result.columns
    assert result["Duration"].iloc[0] == 9  # Jan 1 to Jan 10 = 9 days


def test_process_calculates_duration(valid_dataframe):
    """Test that duration is calculated correctly."""
    processor = DataProcessor()
    result = processor.process(valid_dataframe)

    assert result["Duration"].iloc[0] == 9
    assert result["Duration"].iloc[1] == 10
    assert result["Duration"].iloc[2] == 10


def test_validate_missing_required_field():
    """Test validation fails when required field is null."""
    df = pd.DataFrame({
        "ID": ["1", None, "3"],
        "Name": ["Task A", "Task B", "Task C"],
        "Start": ["2024-01-01", "2024-01-05", "2024-01-10"],
        "End": ["2024-01-10", "2024-01-15", "2024-01-20"],
    })

    processor = DataProcessor()
    with pytest.raises(ValueError) as exc_info:
        processor.process(df)

    assert "null values in rows" in str(exc_info.value)


def test_check_duplicate_ids():
    """Test detection of duplicate IDs."""
    df = pd.DataFrame({
        "ID": ["1", "2", "1"],
        "Name": ["Task A", "Task B", "Task C"],
        "Start": ["2024-01-01", "2024-01-05", "2024-01-10"],
        "End": ["2024-01-10", "2024-01-15", "2024-01-20"],
    })

    processor = DataProcessor()
    with pytest.raises(ValueError) as exc_info:
        processor.process(df)

    assert "Duplicate task IDs" in str(exc_info.value)
    assert "1" in str(exc_info.value)


def test_parse_dates_iso_format(valid_dataframe):
    """Test date parsing with ISO format."""
    processor = DataProcessor()
    result = processor.process(valid_dataframe)

    assert isinstance(result["Start"].iloc[0], pd.Timestamp)
    assert isinstance(result["End"].iloc[0], pd.Timestamp)


def test_parse_dates_invalid_format():
    """Test date parsing fails with invalid format."""
    df = pd.DataFrame({
        "ID": ["1"],
        "Name": ["Task A"],
        "Start": ["invalid-date"],
        "End": ["2024-01-10"],
    })

    processor = DataProcessor()
    with pytest.raises(ValueError) as exc_info:
        processor.process(df)

    assert "Failed to parse dates" in str(exc_info.value)


def test_validate_start_after_end():
    """Test validation fails when Start is after End."""
    df = pd.DataFrame({
        "ID": ["1"],
        "Name": ["Task A"],
        "Start": ["2024-01-20"],
        "End": ["2024-01-10"],
    })

    processor = DataProcessor()
    with pytest.raises(ValueError) as exc_info:
        processor.process(df)

    assert "Start date is after End date" in str(exc_info.value)


def test_validate_numeric_fields_valid(valid_dataframe):
    """Test numeric field validation with valid data."""
    processor = DataProcessor()
    result = processor.process(valid_dataframe)

    assert result["Cost"].dtype == float
    assert result["PD"].dtype == float


def test_validate_numeric_fields_invalid():
    """Test numeric field validation with invalid data."""
    df = pd.DataFrame({
        "ID": ["1"],
        "Name": ["Task A"],
        "Start": ["2024-01-01"],
        "End": ["2024-01-10"],
        "Cost": ["not-a-number"],
    })

    processor = DataProcessor()
    with pytest.raises(ValueError) as exc_info:
        processor.process(df)

    assert "Non-numeric values" in str(exc_info.value)


def test_normalize_types(valid_dataframe):
    """Test type normalization."""
    processor = DataProcessor()
    result = processor.process(valid_dataframe)

    assert result["ID"].dtype == object  # string
    assert result["Name"].dtype == object  # string
    assert result["Description"].dtype == object  # string


def test_parse_swiss_date_format():
    """Test date parsing with Swiss German format (DD.MM.YYYY)."""
    df = pd.DataFrame({
        "ID": ["1"],
        "Name": ["Task A"],
        "Start": ["17.11.2024"],  # Swiss format
        "End": ["30.11.2024"],  # Swiss format
    })

    processor = DataProcessor()
    result = processor.process(df)

    assert isinstance(result["Start"].iloc[0], pd.Timestamp)
    assert isinstance(result["End"].iloc[0], pd.Timestamp)
    assert result["Start"].iloc[0].day == 17
    assert result["Start"].iloc[0].month == 11
    assert result["Start"].iloc[0].year == 2024


def test_parse_mixed_date_formats():
    """Test date parsing with mixed formats in single file."""
    df = pd.DataFrame({
        "ID": ["1", "2", "3"],
        "Name": ["Task A", "Task B", "Task C"],
        "Start": ["2024-01-01", "08.02.2024", "2024-03-01"],  # ISO, Swiss, ISO
        "End": ["2024-01-10", "20.02.2024", "2024-03-15"],  # ISO, Swiss, ISO
    })

    processor = DataProcessor()
    result = processor.process(df)

    # All should be parsed successfully
    assert isinstance(result["Start"].iloc[0], pd.Timestamp)
    assert isinstance(result["Start"].iloc[1], pd.Timestamp)
    assert isinstance(result["Start"].iloc[2], pd.Timestamp)
    
    # Verify the Swiss format was parsed correctly
    assert result["Start"].iloc[1].day == 8
    assert result["Start"].iloc[1].month == 2
    assert result["Start"].iloc[1].year == 2024
