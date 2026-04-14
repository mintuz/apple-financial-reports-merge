# Apple Proceeds Accountant

This repository contains a script to merge Apple financial report CSVs into a single CSV that can be given to your accountant.

## Requirements

- Python 3

## Usage

Run the script from the folder that contains the Apple financial report CSVs:

```bash
python3 merge_csvs.py .
```

Or run it against any folder that contains the report CSVs:

```bash
python3 merge_csvs.py "/path/to/report-folder"
```

## Output

The script writes `merged_financial_reports.csv` into the target folder.

The merged file:

- keeps the original CSV files untouched
- combines all CSV rows into one file
- adds a `Report Month` column
- sorts rows by report month
- appends a final row with `Total proceeds paid to account`

## Custom Output Name

```bash
python3 merge_csvs.py "/path/to/report-folder" --output custom_name.csv
```

## Test

Run the test with:

```bash
python3 -m unittest test_merge_csvs.py
```
