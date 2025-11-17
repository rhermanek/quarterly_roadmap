"""Generate sample Excel file for testing."""

import pandas as pd
from pathlib import Path

# Define sample data
data = {
    "ID": [
        "PROJ-001",
        "PROJ-002",
        "PROJ-003",
        "PROJ-004",
        "PROJ-005",
        "PROJ-006",
        "PROJ-007",
        "PROJ-008",
        "PROJ-009",
        "PROJ-010",
    ],
    "Name": [
        "Project Planning",
        "Requirements Gathering",
        "Design Phase",
        "Development Sprint 1",
        "Development Sprint 2",
        "Testing Phase",
        "User Acceptance Testing",
        "Deployment Preparation",
        "Production Deployment",
        "Post-Launch Support",
    ],
    "Start": [
        "2024-01-01",
        "08.01.2024",  # Swiss format
        "2024-02-01",
        "01.03.2024",  # Swiss format
        "2024-03-22",
        "12.04.2024",  # Swiss format
        "2024-05-01",
        "2024-05-16",
        "2024-05-24",
        "2024-05-25",
    ],
    "End": [
        "2024-01-15",
        "31.01.2024",  # Swiss format
        "2024-02-28",
        "21.03.2024",  # Swiss format
        "2024-04-11",
        "30.04.2024",  # Swiss format
        "2024-05-15",
        "2024-05-23",
        "2024-05-24",
        "2024-06-30",
    ],
    "Cost": [5000, 8000, 12000, 15000, 15000, 10000, 5000, 3000, 2000, 8000],
    "PD": [10, 15, 20, 30, 30, 20, 10, 5, 2, 15],
    "Description": [
        "Define project scope and objectives",
        "Collect and document all requirements",
        "Create system architecture and UI designs",
        "Implement core features",
        "Implement additional features",
        "Comprehensive testing and bug fixes",
        "Stakeholder UAT",
        "Prepare production environment",
        "Deploy to production",
        "Monitor and support production system",
    ],
    "Acceptance Criteria": [
        "Project charter approved by stakeholders",
        "Requirements document signed off",
        "Design review completed and approved",
        "Sprint demo accepted",
        "Sprint demo accepted",
        "All critical bugs resolved",
        "UAT sign-off received",
        "Deployment checklist completed",
        "System live and stable",
        "No major incidents reported",
    ],
}

# Create DataFrame
df = pd.DataFrame(data)

# Save to Excel with sheet name "Roadmap_items"
output_path = Path(__file__).parent / "sample.xlsx"
with pd.ExcelWriter(output_path, engine="openpyxl") as writer:
    df.to_excel(writer, sheet_name="Roadmap_items", index=False)

print(f"✅ Sample Excel file created: {output_path}")
