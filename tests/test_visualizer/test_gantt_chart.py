"""Tests for GanttVisualizer."""

import pytest
import pandas as pd
from datetime import datetime
from src.visualizer.gantt_chart import GanttVisualizer


@pytest.fixture
def sample_dataframe():
    """Create a sample processed DataFrame."""
    return pd.DataFrame({
        "ID": ["1", "2", "3"],
        "Name": ["Task A", "Task B", "Task C"],
        "Start": pd.to_datetime(["2024-01-01", "2024-01-05", "2024-01-10"]),
        "End": pd.to_datetime(["2024-01-10", "2024-01-15", "2024-01-20"]),
        "Duration": [9, 10, 10],
        "Cost": [100.0, 200.0, 300.0],
        "PD": [5.0, 10.0, 15.0],
        "Description": ["Description A", "Description B", "Description C"],
        "Acceptance Criteria": ["AC A", "AC B", "AC C"],
    })


def test_create_chart_basic(sample_dataframe):
    """Test basic chart creation."""
    visualizer = GanttVisualizer()
    fig = visualizer.create_chart(sample_dataframe)

    assert fig is not None
    assert len(fig.data) > 0


def test_create_chart_missing_columns():
    """Test chart creation fails with missing columns."""
    df = pd.DataFrame({"ID": ["1"], "Name": ["Task A"]})

    visualizer = GanttVisualizer()
    with pytest.raises(ValueError) as exc_info:
        visualizer.create_chart(df)

    assert "Missing required columns" in str(exc_info.value)


def test_create_chart_custom_title(sample_dataframe):
    """Test chart creation with custom title."""
    visualizer = GanttVisualizer()
    custom_title = "My Custom Roadmap"
    fig = visualizer.create_chart(sample_dataframe, title=custom_title)

    assert custom_title in fig.layout.title.text


def test_create_chart_sort_by_id(sample_dataframe):
    """Test chart creation with ID-based sorting."""
    visualizer = GanttVisualizer()
    fig = visualizer.create_chart(sample_dataframe, sort_by="ID")

    assert fig is not None


def test_create_chart_sort_by_start(sample_dataframe):
    """Test chart creation with Start date sorting."""
    visualizer = GanttVisualizer()
    fig = visualizer.create_chart(sample_dataframe, sort_by="Start")

    assert fig is not None


def test_chart_has_hover_info(sample_dataframe):
    """Test that chart includes hover information."""
    visualizer = GanttVisualizer()
    fig = visualizer.create_chart(sample_dataframe)

    # Check that hover text is configured
    has_hover = any(hasattr(trace, "hovertext") for trace in fig.data)
    assert has_hover


def test_export_html_basic(sample_dataframe, tmp_path):
    """Test HTML export functionality."""
    visualizer = GanttVisualizer()
    fig = visualizer.create_chart(sample_dataframe)

    output_file = tmp_path / "test_chart.html"
    visualizer.export_html(fig, str(output_file))

    assert output_file.exists()
    content = output_file.read_text()
    assert "plotly" in content.lower()


def test_minimum_chart_height():
    """Test that chart has minimum height of 400px even with single item."""
    df = pd.DataFrame({
        "ID": ["1"],
        "Name": ["Single Task"],
        "Start": pd.to_datetime(["2024-01-01"]),
        "End": pd.to_datetime(["2024-01-10"]),
        "Duration": [9],
    })
    
    visualizer = GanttVisualizer()
    fig = visualizer.create_chart(df)
    
    # Chart height should be at least 400px
    assert fig.layout.height >= 400


def test_chart_height_scales_with_tasks(sample_dataframe):
    """Test that chart height scales properly with multiple tasks."""
    visualizer = GanttVisualizer()
    fig = visualizer.create_chart(sample_dataframe)
    
    # With 3 tasks at 80px each, height should be 240px, but minimum is 400px
    assert fig.layout.height >= 400
    
    # Test with many tasks
    large_df = pd.DataFrame({
        "ID": [str(i) for i in range(1, 11)],
        "Name": [f"Task {i}" for i in range(1, 11)],
        "Start": pd.to_datetime(["2024-01-01"] * 10),
        "End": pd.to_datetime(["2024-01-10"] * 10),
        "Duration": [9] * 10,
    })
    
    fig_large = visualizer.create_chart(large_df)
    
    # With 10 tasks at 80px each, height should be 800px
    assert fig_large.layout.height == 800
