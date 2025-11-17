"""
Roadmap Visualization Tool - Streamlit Web Interface

A web application for creating interactive Gantt charts from Excel, CSV, or Markdown files.
"""

import streamlit as st
import pandas as pd
from pathlib import Path
import tempfile
import os

from src.parser.parser_factory import ParserFactory
from src.processor.data_processor import DataProcessor
from src.visualizer.gantt_chart import GanttVisualizer


# Page configuration
st.set_page_config(
    page_title="Roadmap Visualizer",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)


def main():
    """Main application function."""
    st.title("📊 Roadmap Visualization Tool")
    st.markdown(
        """
        Upload your project data (Excel, CSV, or Markdown) to generate an interactive Gantt chart.
        """
    )

    # Sidebar configuration
    with st.sidebar:
        st.header("⚙️ Configuration")
        sort_option = st.selectbox(
            "Sort tasks by:", options=["Start Date", "Task ID"], index=0
        )
        chart_title = st.text_input("Chart Title:", value="Project Roadmap")

        st.markdown("---")
        st.header("📋 Requirements")
        st.markdown(
            """
            **Required columns:**
            - ID
            - Name
            - Start (date)
            - End (date)

            **Optional columns:**
            - Cost
            - PersonDays
            - Description
            - AcceptanceCriteria
            """
        )

    # File uploader
    st.header("1️⃣ Upload Data File")
    uploaded_file = st.file_uploader(
        "Choose a file",
        type=["xlsx", "csv", "md"],
        help="Upload an Excel (.xlsx), CSV (.csv), or Markdown (.md) file with task data",
    )

    # Validate file size (10MB limit)
    MAX_FILE_SIZE_MB = 10
    if uploaded_file is not None:
        file_size_mb = uploaded_file.size / (1024 * 1024)
        if file_size_mb > MAX_FILE_SIZE_MB:
            st.error(
                f"❌ File size ({file_size_mb:.2f} MB) exceeds the maximum allowed size of {MAX_FILE_SIZE_MB} MB. Please upload a smaller file."
            )
            return

    if uploaded_file is None:
        st.info("👆 Please upload a file to get started.")
        return

    # Process the uploaded file
    try:
        with st.spinner("Processing file..."):
            # Save uploaded file temporarily
            with tempfile.NamedTemporaryFile(
                delete=False, suffix=Path(uploaded_file.name).suffix
            ) as tmp_file:
                tmp_file.write(uploaded_file.getvalue())
                tmp_file_path = tmp_file.name

            try:
                # Parse file
                parser = ParserFactory.get_parser(tmp_file_path)
                df_raw = parser.parse(tmp_file_path)

                st.success(f"✅ Successfully parsed {len(df_raw)} tasks from file.")

                # Process data
                processor = DataProcessor()
                df_processed = processor.process(df_raw)

                # Display data preview
                st.header("2️⃣ Data Preview")
                st.dataframe(df_processed, use_container_width=True)

                # Generate visualization
                st.header("3️⃣ Gantt Chart")
                visualizer = GanttVisualizer()

                sort_by = "Start" if sort_option == "Start Date" else "ID"
                fig = visualizer.create_chart(
                    df_processed, sort_by=sort_by, title=chart_title
                )

                # Display chart
                st.plotly_chart(fig, use_container_width=True)

                # Export option
                st.header("4️⃣ Export")
                col1, col2 = st.columns([1, 3])

                with col1:
                    if st.button("📥 Download Chart as HTML", use_container_width=True):
                        # Export to temporary file
                        with tempfile.NamedTemporaryFile(
                            delete=False, suffix=".html", mode="w"
                        ) as html_file:
                            html_path = html_file.name

                        visualizer.export_html(fig, html_path)

                        # Read and provide download
                        with open(html_path, "r") as f:
                            html_content = f.read()

                        st.download_button(
                            label="💾 Save HTML File",
                            data=html_content,
                            file_name="roadmap_gantt_chart.html",
                            mime="text/html",
                            use_container_width=True,
                        )

                        # Cleanup
                        os.unlink(html_path)

                with col2:
                    st.info(
                        "Click the button to download the chart as a standalone HTML file that can be opened in any browser."
                    )

            finally:
                # Cleanup temporary file
                if os.path.exists(tmp_file_path):
                    os.unlink(tmp_file_path)

    except ValueError as e:
        st.error(f"❌ **Validation Error:** {str(e)}")
        st.info(
            """
            **Tips:**
            - Ensure your file contains all required columns: ID, Name, Start, End
            - Check that dates are in a recognizable format (e.g., YYYY-MM-DD, MM/DD/YYYY)
            - Verify that Start dates come before End dates
            - Make sure numeric fields (Cost, PersonDays) contain only numbers
            """
        )
    except Exception as e:
        st.error(f"❌ **Error:** {str(e)}")
        st.info(
            """
            **Troubleshooting:**
            - Check that your file is not corrupted
            - Verify the file format matches its extension
            - Ensure the file contains data (not empty)
            """
        )


if __name__ == "__main__":
    main()
