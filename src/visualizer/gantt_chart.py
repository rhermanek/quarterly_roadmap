"""Gantt chart visualizer using Plotly."""

import pandas as pd
import plotly.figure_factory as ff
import plotly.graph_objects as go
from typing import Optional


class GanttVisualizer:
    """Generate interactive Gantt charts from task data."""

    def create_chart(
        self, df: pd.DataFrame, sort_by: str = "Start", title: str = "Project Roadmap"
    ) -> go.Figure:
        """Create an interactive Gantt chart from task data.

        Args:
            df: Processed DataFrame with task data
            sort_by: Column to sort tasks by ('Start' or 'ID')
            title: Chart title

        Returns:
            Plotly Figure object

        Raises:
            ValueError: If required columns are missing
        """
        required_cols = ["ID", "Name", "Start", "End"]
        missing = [col for col in required_cols if col not in df.columns]
        if missing:
            raise ValueError(f"Missing required columns: {', '.join(missing)}")

        # Sort dataframe
        df = df.sort_values(by=sort_by).reset_index(drop=True)

        # Identify same-day tasks (milestones)
        df_with_milestones = df.copy()
        df_with_milestones['is_milestone'] = df_with_milestones['Start'] == df_with_milestones['End']
        
        # For same-day tasks, extend the end date by 1 day to make them visible as bars
        # We'll add markers on top to indicate they're milestones
        for idx, row in df_with_milestones.iterrows():
            if row['is_milestone']:
                df_with_milestones.at[idx, 'End'] = row['End'] + pd.Timedelta(days=1)

        # Create tasks list for Plotly
        tasks = []
        for _, row in df_with_milestones.iterrows():
            task = dict(
                Task=row["Name"],
                Start=row["Start"],
                Finish=row["End"],
                Resource=row["ID"],
            )
            tasks.append(task)

        # Create base Gantt chart
        fig = ff.create_gantt(
            tasks,
            index_col="Resource",
            show_colorbar=False,  # Disable colorbar to remove visual clutter
            group_tasks=True,
            showgrid_x=True,
            showgrid_y=True,
            title=title,
        )

        # Customize layout
        fig = self._customize_layout(fig, df)

        # Add hover tooltips
        fig = self._add_hover_tooltips(fig, df)
        
        # Add milestone markers for same-day tasks
        fig = self._add_milestone_markers(fig, df_with_milestones)
        
        # Add full year timeline and quarter markers
        fig = self._add_timeline_enhancements(fig, df)

        return fig

    def _customize_layout(self, fig: go.Figure, df: pd.DataFrame) -> go.Figure:
        """Customize chart layout and styling.

        Args:
            fig: Plotly figure
            df: Task DataFrame

        Returns:
            Updated figure
        """
        # Calculate height with a minimum of 400px for readability
        calculated_height = len(df) * 80
        chart_height = max(400, calculated_height)  # Minimum 400px height
        
        fig.update_layout(
            xaxis_title="Timeline",
            yaxis_title="Tasks",
            font=dict(size=18, family="Arial, sans-serif", color="#000000"),  # Black text for readability
            title_font=dict(size=24, family="Arial, sans-serif", color="#1f77b4"),  # Bold title at 24px
            hovermode="closest",
            height=chart_height,  # 80px per task with minimum 400px
            plot_bgcolor="white",
            paper_bgcolor="white",
            margin=dict(l=150, r=50, t=80, b=80),  # Better margins for larger content
        )

        # Update x-axis with larger fonts and monthly tick marks
        fig.update_xaxes(
            showgrid=True,
            gridwidth=1,
            gridcolor="LightGray",
            tickformat="%b",  # Abbreviated month names (Jan, Feb, Mar, etc.)
            dtick="M1",  # Show tick for every month
            title_font=dict(size=16, color="#000000"),  # Dark color for axis title
            tickfont=dict(size=16, color="#000000"),  # Dark color for tick labels
            rangeselector=dict(visible=False),  # Disable range selector buttons
            rangeslider=dict(visible=False),  # Disable range slider
            fixedrange=True,  # Disable zoom and pan on x-axis
        )

        # Update y-axis with larger fonts
        fig.update_yaxes(
            showgrid=True, 
            gridwidth=1, 
            gridcolor="LightGray",
            title_font=dict(size=16, color="#000000"),  # Dark color for axis title
            tickfont=dict(size=16, weight="bold", color="#000000"),  # Dark, bold task labels
            fixedrange=True,  # Disable zoom and pan on y-axis
        )

        # Enhanced bar styling with shadows, borders, and better colors
        custom_colors = [
            "#1f77b4", "#ff7f0e", "#2ca02c", "#d62728", "#9467bd",
            "#8c564b", "#e377c2", "#7f7f7f", "#bcbd22", "#17becf"
        ]
        
        for i, trace in enumerate(fig.data):
            color = custom_colors[i % len(custom_colors)]
            trace.update(
                marker=dict(
                    color=color,
                    line=dict(color="#000000", width=2),  # 2px black borders for definition
                ),
                opacity=0.9,  # Slight transparency for depth
            )

        return fig

    def _add_hover_tooltips(self, fig: go.Figure, df: pd.DataFrame) -> go.Figure:
        """Add comprehensive hover tooltips to chart.

        Args:
            fig: Plotly figure
            df: Task DataFrame

        Returns:
            Updated figure with hover tooltips
        """
        # Build hover text for each task
        hover_texts = []
        for _, row in df.iterrows():
            hover_parts = [
                f"<b>{row['Name']}</b>",
                f"ID: {row['ID']}",
                f"Start: {row['Start'].strftime('%Y-%m-%d')}",
                f"End: {row['End'].strftime('%Y-%m-%d')}",
                f"Duration: {row.get('Duration', 'N/A')} days",
            ]

            # Add optional fields if present and not empty
            if "Cost" in row and pd.notna(row["Cost"]):
                hover_parts.append(f"Cost: ${row['Cost']:,.2f}")

            if "PersonDays" in row and pd.notna(row["PersonDays"]):
                hover_parts.append(f"Person Days: {row['PersonDays']}")

            if "Description" in row and row["Description"] and row["Description"] != "":
                desc = row["Description"][:100]  # Truncate long descriptions
                hover_parts.append(f"Description: {desc}")

            if (
                "AcceptanceCriteria" in row
                and row["AcceptanceCriteria"]
                and row["AcceptanceCriteria"] != ""
            ):
                ac = row["AcceptanceCriteria"][:100]
                hover_parts.append(f"Acceptance Criteria: {ac}")

            hover_texts.append("<br>".join(hover_parts))

        # Update hover text for all traces
        for i, trace in enumerate(fig.data):
            if i < len(hover_texts):
                trace.update(hovertext=hover_texts[i], hoverinfo="text")

        return fig

    def _add_milestone_markers(self, fig: go.Figure, df: pd.DataFrame) -> go.Figure:
        """Add diamond markers for same-day tasks (milestones).

        Args:
            fig: Plotly figure
            df: Task DataFrame with is_milestone column

        Returns:
            Updated figure with milestone markers
        """
        milestones = df[df['is_milestone']]
        
        if len(milestones) == 0:
            return fig
        
        # Get y-axis task positions (reverse order since tasks are plotted bottom to top)
        y_positions = list(range(len(df)))
        y_positions.reverse()
        
        # Add scatter trace for milestone markers
        milestone_x = []
        milestone_y = []
        milestone_text = []
        milestone_colors = []
        
        for idx, row in milestones.iterrows():
            # Find the y position for this task
            task_position = df.index.get_loc(idx)
            y_pos = y_positions[task_position]
            
            milestone_x.append(row['Start'])
            milestone_y.append(y_pos)
            milestone_text.append(f"<b>{row['Name']}</b><br>Milestone: {row['Start'].strftime('%Y-%m-%d')}")
            
            # Use the same color as the bar
            milestone_colors.append('#FFD700')  # Gold color for milestones
        
        # Add milestone marker trace
        fig.add_trace(go.Scatter(
            x=milestone_x,
            y=milestone_y,
            mode='markers',
            marker=dict(
                symbol='diamond',
                size=20,
                color='#FFD700',  # Gold color
                line=dict(color='#000000', width=2),
            ),
            hovertext=milestone_text,
            hoverinfo='text',
            name='Milestones',
            showlegend=False,
        ))

        return fig

    def _add_timeline_enhancements(self, fig: go.Figure, df: pd.DataFrame) -> go.Figure:
        """Add full year timeline range, quarter background bands, and quarter markers.

        Args:
            fig: Plotly figure
            df: Task DataFrame

        Returns:
            Updated figure with full year timeline, quarter backgrounds, and quarter markers
        """
        # Detect year range from task data
        min_year = df['Start'].min().year
        max_year = df['End'].max().year
        
        # Set x-axis range to full calendar year(s)
        fig.update_xaxes(
            range=[
                f"{min_year}-01-01",
                f"{max_year}-12-31"
            ]
        )
        
        # Define quarter colors (subtle, pastel tones)
        quarter_colors = {
            "Q1": "#E3F2FD",  # Light blue
            "Q2": "#E8F5E9",  # Light green
            "Q3": "#FFF9C4",  # Light yellow
            "Q4": "#FFEBEE",  # Light coral
        }
        
        # Add quarter background bands and markers for each year in the range
        for year in range(min_year, max_year + 1):
            quarters = [
                (f"{year}-01-01", f"{year}-03-31", "Q1", f"{year}-02-15"),  # (start, end, label, label position)
                (f"{year}-04-01", f"{year}-06-30", "Q2", f"{year}-05-15"),
                (f"{year}-07-01", f"{year}-09-30", "Q3", f"{year}-08-15"),
                (f"{year}-10-01", f"{year}-12-31", "Q4", f"{year}-11-15"),
            ]
            
            for start_date, end_date, label, label_date in quarters:
                # Add background color band for quarter
                fig.add_vrect(
                    x0=start_date,
                    x1=end_date,
                    fillcolor=quarter_colors[label],
                    opacity=0.3,
                    layer="below",
                    line_width=0,
                )
                
                # Add quarter label annotation with colored background
                fig.add_annotation(
                    x=label_date,
                    y=1.02,  # Slightly above the chart
                    text=label,
                    showarrow=False,
                    yref="paper",
                    xref="x",
                    font=dict(size=14, color="#000000", weight="bold"),
                    bgcolor=quarter_colors[label],  # Match quarter band color
                    bordercolor="#000000",
                    borderwidth=1,
                    borderpad=6,
                )
        
        return fig

    def export_html(self, fig: go.Figure, output_path: str) -> None:
        """Export chart as standalone HTML file.

        Args:
            fig: Plotly figure to export
            output_path: Path to save HTML file
        """
        fig.write_html(
            output_path,
            include_plotlyjs="cdn",
            config={"displayModeBar": True, "responsive": True},
        )
