"""Tests for ExcelParser."""

import pytest
import pandas as pd
from pathlib import Path
from src.parser.excel_parser import ExcelParser


def test_parse_with_roadmap_items_sheet(tmp_path):
    """Test that parser reads from Roadmap_items sheet when it exists."""
    # Create a test Excel file with multiple sheets
    excel_file = tmp_path / "test_multiple_sheets.xlsx"
    
    # Create data for different sheets
    roadmap_data = pd.DataFrame({
        "ID": ["1", "2"],
        "Name": ["Task A", "Task B"],
        "Start": ["2024-01-01", "2024-01-05"],
        "End": ["2024-01-10", "2024-01-15"],
    })
    
    other_data = pd.DataFrame({
        "ID": ["999"],
        "Name": ["Wrong Task"],
        "Start": ["2024-01-01"],
        "End": ["2024-01-10"],
    })
    
    # Write multiple sheets
    with pd.ExcelWriter(excel_file, engine="openpyxl") as writer:
        other_data.to_excel(writer, sheet_name="OtherSheet", index=False)
        roadmap_data.to_excel(writer, sheet_name="Roadmap_items", index=False)
    
    # Parse and verify it reads from Roadmap_items
    parser = ExcelParser()
    df = parser.parse(str(excel_file))
    
    assert len(df) == 2
    # IDs come as strings after parsing
    assert str(df["ID"].iloc[0]) == "1"
    assert df["Name"].iloc[0] == "Task A"


def test_parse_without_roadmap_items_sheet(tmp_path):
    """Test that parser reads from first sheet when Roadmap_items doesn't exist."""
    excel_file = tmp_path / "test_single_sheet.xlsx"
    
    # Create data without Roadmap_items sheet
    data = pd.DataFrame({
        "ID": ["1", "2"],
        "Name": ["Task A", "Task B"],
        "Start": ["2024-01-01", "2024-01-05"],
        "End": ["2024-01-10", "2024-01-15"],
    })
    
    data.to_excel(excel_file, sheet_name="Sheet1", index=False, engine="openpyxl")
    
    # Parse and verify it reads from first sheet
    parser = ExcelParser()
    df = parser.parse(str(excel_file))
    
    assert len(df) == 2
    # IDs come as strings after parsing
    assert str(df["ID"].iloc[0]) == "1"


def test_parse_sample_excel():
    """Test parsing the actual sample Excel file."""
    sample_path = Path(__file__).parent.parent.parent / "samples" / "sample.xlsx"
    
    if not sample_path.exists():
        pytest.skip("Sample Excel file not found")
    
    parser = ExcelParser()
    df = parser.parse(str(sample_path))
    
    # Verify it has data
    assert len(df) > 0
    
    # Verify required columns
    assert "ID" in df.columns
    assert "Name" in df.columns
    assert "Start" in df.columns
    assert "End" in df.columns
    
    # Verify new optional columns
    assert "PD" in df.columns
    assert "Acceptance Criteria" in df.columns


def test_filter_rows_without_names(tmp_path):
    """Test that parser filters out rows with empty names."""
    excel_file = tmp_path / "test_empty_names.xlsx"
    
    # Create data with some rows having empty names (auto-populated IDs)
    data = pd.DataFrame({
        "ID": ["1", "2", "3", "4", "5"],
        "Name": ["Task A", "", "Task C", None, "   "],  # Empty, None, and whitespace
        "Start": ["2024-01-01", "2024-01-05", "2024-01-10", "2024-01-15", "2024-01-20"],
        "End": ["2024-01-10", "2024-01-15", "2024-01-20", "2024-01-25", "2024-01-30"],
    })
    
    data.to_excel(excel_file, sheet_name="Roadmap_items", index=False, engine="openpyxl")
    
    # Parse and verify only rows with names are included
    parser = ExcelParser()
    df = parser.parse(str(excel_file))
    
    # Should only have 2 rows (Task A and Task C)
    assert len(df) == 2
    assert "Task A" in df["Name"].values
    assert "Task C" in df["Name"].values
    assert "" not in df["Name"].values


def test_all_rows_without_names_raises_error(tmp_path):
    """Test that parser raises error when all rows have empty names."""
    excel_file = tmp_path / "test_all_empty_names.xlsx"
    
    # Create data where all rows have empty names
    data = pd.DataFrame({
        "ID": ["1", "2", "3"],
        "Name": ["", None, "   "],  # All empty
        "Start": ["2024-01-01", "2024-01-05", "2024-01-10"],
        "End": ["2024-01-10", "2024-01-15", "2024-01-20"],
    })
    
    data.to_excel(excel_file, sheet_name="Roadmap_items", index=False, engine="openpyxl")
    
    # Parse should raise an error
    parser = ExcelParser()
    with pytest.raises(ValueError) as exc_info:
        parser.parse(str(excel_file))
    
    assert "no valid rows with names" in str(exc_info.value)
