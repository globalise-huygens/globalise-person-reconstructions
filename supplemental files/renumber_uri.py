import csv
import sys

if len(sys.argv) != 4:
    print("Usage: python renumber_uris.py input.csv output.csv uri_mapping.csv")
    sys.exit(1)

input_file = sys.argv[1]
output_file = sys.argv[2]
mapping_file = sys.argv[3]

uri_map = {}
next_id = 1

with open(input_file, "r", encoding="utf-8", newline="") as infile, \
     open(output_file, "w", encoding="utf-8", newline="") as outfile:

    reader = csv.DictReader(infile)
    writer = csv.DictWriter(outfile, fieldnames=reader.fieldnames)

    writer.writeheader()

    for row in reader:
        old_uri = row["URI"]

        if old_uri not in uri_map:
            uri_map[old_uri] = f"Person_{next_id}"
            next_id += 1

        row["URI"] = uri_map[old_uri]
        writer.writerow(row)

with open(mapping_file, "w", encoding="utf-8", newline="") as mapfile:
    writer = csv.writer(mapfile)
    writer.writerow(["old_uri", "new_uri"])

    for old_uri, new_uri in uri_map.items():
        writer.writerow([old_uri, new_uri])

print(f"Processed {len(uri_map)} unique URIs.")
print(f"Updated CSV: {output_file}")
print(f"URI mapping: {mapping_file}")