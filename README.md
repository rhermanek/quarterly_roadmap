# 📊 Roadmap Visualization Tool

A web-based tool for creating interactive Gantt charts from structured data files (Excel, CSV, or Markdown).

## ✨ Features

- 📁 **Multiple File Formats**: Support for Excel (.xlsx), CSV (.csv), and Markdown (.md) files
- 📊 **Interactive Charts**: Generate dynamic Gantt charts with Plotly
- 🖱️ **Hover Tooltips**: View detailed task information on hover
- 💾 **HTML Export**: Download standalone HTML files
- ✅ **Data Validation**: Comprehensive error checking and user-friendly messages
- 🎨 **Customizable**: Sort by date or ID, custom chart titles

## 🚀 Quick Start

### Prerequisites

- Python 3.14.0 or newer (recommended)
- pip package manager

### Installation

1. Clone or download this repository:

```bash
git clone <repository-url>
cd roadmap
```

2. Create a virtual environment (recommended):

```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install dependencies:

```bash
pip install -r requirements.txt
```

4. Generate sample Excel file (optional):

```bash
python samples/generate_excel.py
```

### Running the Application

Start the Streamlit web application:

```bash
streamlit run app.py
```

The application will open automatically in your default browser at `http://localhost:8501`.

## 📋 File Format Requirements

### Required Columns

Your data file must contain these columns:

- **ID**: Unique task identifier (string)
- **Name**: Task name (string) - **Note**: Rows with empty or missing names will be automatically excluded
- **Start**: Start date (YYYY-MM-DD or DD.MM.YYYY or common date formats)
- **End**: End date (YYYY-MM-DD or DD.MM.YYYY or common date formats)

### Optional Columns

- **Cost**: Estimated cost (number)
- **PD**: Effort estimate in person-days (number)
- **Description**: Detailed task description (text)
- **Acceptance Criteria**: Success criteria (text)

### Example Files

Sample files are provided in the `samples/` directory:

- `sample.xlsx` - Excel format (generate with `python samples/generate_excel.py`)
- `sample.csv` - CSV format
- `sample.md` - Markdown format with YAML frontmatter

## 📖 Usage Guide

1. **Upload File**: Click "Browse files" and select your data file
2. **View Preview**: Review the parsed task data in the table
3. **Customize**: Use the sidebar to:
   - Sort tasks by Start Date or Task ID
   - Set a custom chart title
4. **View Chart**: Interact with the Gantt chart (zoom, pan, hover)
5. **Export**: Download the chart as a standalone HTML file

## 🧪 Development

### Running Tests

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=src --cov-report=html

# Run specific test file
pytest tests/test_parser/test_base.py
```

### Code Formatting

```bash
# Format code with Black
black src/ tests/ app.py

# Check code style with Flake8
flake8 src/ tests/ app.py
```

### Project Structure

```
roadmap/
├── app.py                  # Main Streamlit application
├── src/
│   ├── parser/             # File parsing modules
│   │   ├── base.py
│   │   ├── excel_parser.py
│   │   ├── csv_parser.py
│   │   ├── markdown_parser.py
│   │   └── parser_factory.py
│   ├── processor/          # Data processing modules
│   │   └── data_processor.py
│   └── visualizer/         # Visualization modules
│       └── gantt_chart.py
├── tests/                  # Unit tests
├── samples/                # Sample data files
├── docs/                   # Documentation
├── requirements.txt        # Python dependencies
├── pytest.ini              # Pytest configuration
└── pyproject.toml          # Project configuration
```

## 🔧 Configuration Files

- **requirements.txt**: Python package dependencies
- **pytest.ini**: Test configuration
- **pyproject.toml**: Black and project metadata
- **.flake8**: Code style configuration
- **.gitignore**: Git ignore patterns

## 📝 File Format Examples

### CSV Format

```csv
ID,Name,Start,End,Cost,PD,Description,Acceptance Criteria
PROJ-001,Project Planning,2024-01-01,2024-01-15,5000,10,Define scope,Charter approved
```

### Markdown Format

```markdown
---
title: My Project Roadmap
---

| ID | Name | Start | End | Cost | PD | Description | Acceptance Criteria |
|----|------|-------|-----|------|------------|-------------|-------------------|
| PROJ-001 | Project Planning | 2024-01-01 | 2024-01-15 | 5000 | 10 | Define scope | Charter approved |
```

### Excel Format

Create an Excel file with columns as the first row and data in subsequent rows. If using multiple sheets, name the sheet containing roadmap data as "Roadmap_items".

**Note**: Rows with empty or missing task names will be automatically filtered out during import. This is useful when IDs are auto-populated but names need to be manually entered - only complete rows with names will be imported.

## ⚠️ Common Issues

### "Missing required columns" Error

**Solution**: Ensure your file has columns named exactly: `ID`, `Name`, `Start`, `End`

### Date Parsing Errors

**Solution**: Use ISO 8601 format (YYYY-MM-DD), Swiss German format (DD.MM.YYYY), or other common formats like MM/DD/YYYY

### "Start date is after End date" Error

**Solution**: Verify that all Start dates occur before their corresponding End dates

### Large File Issues

**Solution**: The app limits files to 10MB. For larger datasets, consider splitting the data.

## 🤝 Contributing

1. Follow PEP 8 style guidelines
2. Use Black for code formatting
3. Write tests for new features
4. Update documentation as needed

## 📄 License

[Specify your license here]

## 🙋 Support

For issues or questions:
- Check the troubleshooting section in the app
- Review sample files in `samples/`
- Check error messages for specific guidance

## 🎯 Roadmap

Future enhancements:
- [ ] Support for task dependencies
- [ ] Multiple chart types (timeline, kanban)
- [ ] Export to PDF
- [ ] Custom color schemes
- [ ] Resource allocation views
