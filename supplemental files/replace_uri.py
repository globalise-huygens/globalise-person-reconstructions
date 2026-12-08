import csv
import argparse
import sys

parser = argparse.ArgumentParser(
    description="Replace old URIs with new URIs in specified CSV columns."
)

parser.add_argument("input_csv")
parser.add_argument("output_csv")

parser.add_argument(
    "--mapping",
    default="uri_mapping.csv",
    help="URI mapping CSV (default: uri_mapping.csv)"
)

parser.add_argument(
    "--columns",
    nargs="+",
    required=True,
    help="One or more column names to update"
)

parser.add_argument(
    "--ignore-case",
    action="store_true",
    help="Match URIs case-insensitively"
)

args = parser.parse_args()

# Load mapping
uri_map = {}

with open(args.mapping, "r", encoding="utf-8", newline="") as f:
    reader = csv.DictReader(f)

    required = {"old_uri", "new_uri"}
    if not required.issubset(reader.fieldnames):
        sys.exit(
            "Mapping file must contain columns: old_uri,new_uri"
        )

    for row in reader:
        old_uri = row["old_uri"]

        if args.ignore_case:
            old_uri = old_uri.lower()

        uri_map[old_uri] = row["new_uri"]

# Process input CSV
replacements = 0

with open(args.input_csv, "r", encoding="utf-8", newline="") as infile, \
     open(args.output_csv, "w", encoding="utf-8", newline="") as outfile:

    reader = csv.DictReader(infile)

    missing_columns = [
        c for c in args.columns
        if c not in reader.fieldnames
    ]

    if missing_columns:
        sys.exit(
            f"Columns not found in CSV: {', '.join(missing_columns)}"
        )

    writer = csv.DictWriter(outfile, fieldnames=reader.fieldnames)
    writer.writeheader()

    for row in reader:
        for col in args.columns:
            value = row[col]

            lookup_value = value.lower() if args.ignore_case else value

            if lookup_value in uri_map:
                row[col] = uri_map[lookup_value]
                replacements += 1

        writer.writerow(row)

print(f"Done.")
print(f"Replacements made: {replacements}")
print(f"Output written to: {args.output_csv}")