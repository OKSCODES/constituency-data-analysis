#!/usr/bin/env python3
"""
Constituency Profile Generator
MLRF Data Fellow Assignment

Usage examples:
    python src/profile_generator.py --constituency "Jowai"
    python src/profile_generator.py --id MH029
    python src/profile_generator.py --id MH029 --output reports/jowai_profile.txt

This script:
- Loads Meghalaya constituency-level data from CSV.
- Finds a constituency by name or ID.
- Generates a formatted profile.
- Benchmarks key indicators against state and regional averages.
- Prints a warning when constituency fund utilisation is below 60%.
- Can be imported as a module because the main logic is inside functions.
"""

import argparse
from pathlib import Path
from typing import Optional

import pandas as pd


# Default dataset path when script is run from the project root.
DEFAULT_DATA_PATH = r"C:\Users\oksit\MLRF_Assignment\data\sample_meghalaya_constituency_data.csv"


# Metrics used for benchmarking.
# Format: column_name -> display label
BENCHMARK_METRICS = {
    "Electorate_2023": "Electorate",
    "Literacy_Rate_Pct": "Literacy Rate (%)",
    "MGNREGS_Person_Days_FY2425": "MGNREGS Person-Days",
    "PM_Awas_Completion_Pct": "PM Awas Completion (%)",
    "JJM_Functional_Tap_Connections_Pct": "JJM Tap Coverage (%)",
    "PM_KISAN_Beneficiaries": "PM-KISAN Beneficiaries",
    "Road_Length_Km": "Road Length (km)",
    "Pucca_Road_Pct": "Pucca Road (%)",
    "Internet_4G_Coverage_Pct": "4G Coverage (%)",
    "Health_Sub_Centres": "Health Sub-Centres",
    "Primary_Health_Centres": "Primary Health Centres",
    "Community_Health_Centres": "Community Health Centres",
    "Govt_Primary_Schools": "Govt Primary Schools",
    "Govt_Secondary_Schools": "Govt Secondary Schools",
    "Constituency_Fund_Utilized_Pct": "Fund Utilisation (%)",
}


def load_data(data_path: str = DEFAULT_DATA_PATH) -> pd.DataFrame:
    """
    Load the constituency dataset.

    Parameters:
        data_path: Path to CSV dataset.

    Returns:
        Pandas DataFrame.
    """
    path = Path(data_path)

    if not path.exists():
        raise FileNotFoundError(
            f"Dataset not found at '{data_path}'. "
            "Place the CSV inside the data/ folder or pass --data with the correct path."
        )

    return pd.read_csv(path)


def find_constituency(
    df: pd.DataFrame,
    constituency_name: Optional[str] = None,
    constituency_id: Optional[str] = None,
) -> pd.Series:
    """
    Find a constituency either by name or constituency ID.

    Parameters:
        df: Dataset.
        constituency_name: Constituency name, e.g. "Jowai".
        constituency_id: Constituency ID, e.g. "MH029".

    Returns:
        A single row as a Pandas Series.

    Raises:
        ValueError when no matching constituency is found.
    """
    if constituency_id:
        match = df[df["Constituency_ID"].astype(str).str.lower() == constituency_id.lower()]
        search_label = f"ID '{constituency_id}'"
    elif constituency_name:
        match = df[
            df["Constituency_Name"]
            .astype(str)
            .str.lower()
            .str.strip()
            == constituency_name.lower().strip()
        ]
        search_label = f"name '{constituency_name}'"
    else:
        raise ValueError("Please provide either --constituency or --id.")

    if match.empty:
        available_examples = ", ".join(df["Constituency_Name"].head(8).tolist())
        raise ValueError(
            f"No constituency found for {search_label}.\n"
            f"Check spelling or ID. Example constituency names: {available_examples}"
        )

    return match.iloc[0]


def compare_to_average(value: float, average: float, tolerance_pct: float = 1.0) -> str:
    """
    Compare a value with an average.

    A small tolerance is used so values very close to the average are treated as 'at average'.

    Returns:
        Text label with arrow symbol.
    """
    if pd.isna(value) or pd.isna(average):
        return "N/A"

    tolerance = abs(average) * (tolerance_pct / 100)

    if value > average + tolerance:
        return "↑ above avg"
    elif value < average - tolerance:
        return "↓ below avg"
    else:
        return "≈ at avg"


def format_metric_line(label: str, value: float, state_avg: float, region_avg: float) -> str:
    """
    Format one benchmark metric line.
    """
    state_status = compare_to_average(value, state_avg)
    region_status = compare_to_average(value, region_avg)

    if isinstance(value, (int, float)):
        value_text = f"{value:,.2f}"
    else:
        value_text = str(value)

    return (
        f"{label:<32}: {value_text:<12} "
        f"| State: {state_status:<12} "
        f"| Region: {region_status}"
    )


def generate_profile(
    df: pd.DataFrame,
    constituency_name: Optional[str] = None,
    constituency_id: Optional[str] = None,
) -> str:
    """
    Generate a formatted constituency profile.

    This function is importable and reusable from another Python script.
    """
    row = find_constituency(df, constituency_name, constituency_id)
    region = row["Region"]

    # Calculate state averages for numeric metrics.
    state_avg = df[list(BENCHMARK_METRICS.keys())].mean(numeric_only=True)

    # Calculate regional averages for the selected constituency's region.
    regional_df = df[df["Region"] == region]
    region_avg = regional_df[list(BENCHMARK_METRICS.keys())].mean(numeric_only=True)

    lines = []

    lines.append("=" * 78)
    lines.append("CONSTITUENCY PROFILE")
    lines.append("=" * 78)

    # 1. Constituency snapshot
    lines.append("\n1. CONSTITUENCY SNAPSHOT")
    lines.append("-" * 78)
    lines.append(f"Constituency ID       : {row['Constituency_ID']}")
    lines.append(f"Constituency Name     : {row['Constituency_Name']}")
    lines.append(f"District              : {row['District']}")
    lines.append(f"Region                : {row['Region']}")
    lines.append(f"Electorate 2023       : {row['Electorate_2023']:,}")
    lines.append(f"Primary Occupation    : {row['Primary_Occupation']}")
    lines.append(f"Literacy Rate         : {row['Literacy_Rate_Pct']}%")

    # Fund utilisation warning
    fund_util = row["Constituency_Fund_Utilized_Pct"]
    if fund_util < 60:
        lines.append("\n⚠ WARNING: Constituency Development Fund utilisation is below 60%.")
        lines.append(f"Current Fund Utilisation: {fund_util}%")

    # 2. Scheme status
    lines.append("\n2. SCHEME STATUS")
    lines.append("-" * 78)
    scheme_cols = [
        "MGNREGS_Person_Days_FY2425",
        "PM_Awas_Completion_Pct",
        "JJM_Functional_Tap_Connections_Pct",
        "PM_KISAN_Beneficiaries",
    ]

    for col in scheme_cols:
        lines.append(
            format_metric_line(
                BENCHMARK_METRICS[col],
                row[col],
                state_avg[col],
                region_avg[col],
            )
        )

    # 3. Infrastructure
    lines.append("\n3. INFRASTRUCTURE")
    lines.append("-" * 78)
    infra_cols = [
        "Road_Length_Km",
        "Pucca_Road_Pct",
        "Internet_4G_Coverage_Pct",
        "Health_Sub_Centres",
        "Primary_Health_Centres",
        "Community_Health_Centres",
        "Govt_Primary_Schools",
        "Govt_Secondary_Schools",
    ]

    for col in infra_cols:
        lines.append(
            format_metric_line(
                BENCHMARK_METRICS[col],
                row[col],
                state_avg[col],
                region_avg[col],
            )
        )

    # 4. Additional benchmarking
    lines.append("\n4. ADDITIONAL BENCHMARKING")
    lines.append("-" * 78)
    additional_cols = [
        "Electorate_2023",
        "Literacy_Rate_Pct",
        "Constituency_Fund_Utilized_Pct",
    ]

    for col in additional_cols:
        lines.append(
            format_metric_line(
                BENCHMARK_METRICS[col],
                row[col],
                state_avg[col],
                region_avg[col],
            )
        )

    lines.append("\nLegend: ↑ above average | ↓ below average | ≈ at average")
    lines.append("=" * 78)

    return "\n".join(lines)


def save_profile(profile_text: str, output_path: str) -> None:
    """
    Save the generated profile to a text file.
    """
    path = Path(output_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(profile_text, encoding="utf-8")


def parse_arguments() -> argparse.Namespace:
    """
    Parse command-line arguments.
    """
    parser = argparse.ArgumentParser(
        description="Generate a formatted Meghalaya constituency profile."
    )

    search_group = parser.add_mutually_exclusive_group(required=True)
    search_group.add_argument(
        "--constituency",
        help='Constituency name, e.g. "Jowai"',
    )
    search_group.add_argument(
        "--id",
        help='Constituency ID, e.g. "MH029"',
    )

    parser.add_argument(
        "--data",
        default=DEFAULT_DATA_PATH,
        help=f"Path to dataset CSV. Default: {DEFAULT_DATA_PATH}",
    )

    parser.add_argument(
        "--output",
        help="Optional output text file path, e.g. reports/jowai_profile.txt",
    )

    return parser.parse_args()


def main() -> None:
    """
    CLI entry point.
    """
    args = parse_arguments()

    try:
        df = load_data(args.data)
        profile = generate_profile(
            df,
            constituency_name=args.constituency,
            constituency_id=args.id,
        )

        print(profile)

        if args.output:
            save_profile(profile, args.output)
            print(f"\nProfile saved to: {args.output}")

    except Exception as error:
        # Clear and informative terminal error for reviewers/users.
        print(f"\nERROR: {error}")
        raise SystemExit(1)


if __name__ == "__main__":
    main()
