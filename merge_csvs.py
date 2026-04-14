import argparse
import csv
import re
from datetime import datetime
from decimal import Decimal
from pathlib import Path


CANONICAL_HEADER = [
    "Country or Region (Currency)",
    "Units Sold",
    "Earned",
    "Pre-Tax Subtotal",
    "Input Tax",
    "Adjustments",
    "Withholding Tax",
    "Total Owed",
    "Exchange Rate",
    "Proceeds",
    "Bank Account Currency",
]


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Merge Apple financial report CSVs into one file."
    )
    parser.add_argument(
        "folder",
        nargs="?",
        default=".",
        help="Folder containing the financial report CSVs.",
    )
    parser.add_argument(
        "--output",
        default="merged_financial_reports.csv",
        help="Name of the merged CSV file to write.",
    )
    return parser.parse_args()


def report_date_and_label(title: str, fallback: str) -> tuple[datetime, str]:
    match = re.search(r"\(([^)]+)\)", title)
    if not match:
        return datetime.max, fallback
    label = match.group(1)
    return datetime.strptime(label, "%B, %Y"), label


def trim_trailing_empty_cell(row: list[str]) -> list[str]:
    if row and row[-1] == "":
        return row[:-1]
    return row


def merge_reports(folder: Path, output_name: str) -> tuple[Path, int, Decimal]:
    output_path = folder / output_name
    report_files = sorted(
        path for path in folder.glob("*.csv") if path.name != output_name
    )

    report_entries: list[tuple[datetime, list[list[str]]]] = []
    total_proceeds = Decimal("0")

    for path in report_files:
        with path.open(newline="", encoding="utf-8-sig") as handle:
            all_rows = list(csv.reader(handle))

        if len(all_rows) < 4:
            continue

        report_date, report_label = report_date_and_label(
            all_rows[0][0] if all_rows[0] else "", path.stem
        )
        raw_header = trim_trailing_empty_cell(all_rows[2])
        normalized_rows: list[list[str]] = []

        for row in all_rows[3:]:
            trimmed_row = trim_trailing_empty_cell(row)
            if not any(cell.strip() for cell in trimmed_row):
                break
            if len(trimmed_row) != len(raw_header):
                continue

            row_map = dict(zip(raw_header, trimmed_row))
            normalized_row = [row_map.get(column, "") for column in CANONICAL_HEADER]
            total_proceeds += Decimal(normalized_row[9])
            normalized_rows.append([report_label] + normalized_row)

        report_entries.append((report_date, normalized_rows))

    report_entries.sort(key=lambda item: item[0])
    merged_rows = [row for _, rows in report_entries for row in rows]

    with output_path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(["Report Month", *CANONICAL_HEADER])
        writer.writerows(merged_rows)

        total_row = [""] * 12
        total_row[0] = "Total proceeds in GBP"
        total_row[10] = f"{total_proceeds:.2f}"
        total_row[11] = "GBP"
        writer.writerow(total_row)

    return output_path, len(merged_rows), total_proceeds


def main() -> None:
    args = parse_args()
    output_path, row_count, total_proceeds = merge_reports(
        Path(args.folder), args.output
    )
    print(f"Created {output_path} with {row_count} data rows")
    print(f"Total proceeds in GBP: {total_proceeds:.2f}")


if __name__ == "__main__":
    main()
