#!/usr/bin/env python3

import csv
import argparse
from collections import defaultdict
from tqdm import tqdm


def load_source_priority(filepath):
    with open(filepath, 'r', encoding='utf-8') as f:
        return [line.strip() for line in f if line.strip()]


def load_appellations(filepath):
    appellations = defaultdict(list)

    with open(filepath, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            uri = row.get('URI')
            appellation = row.get('appellation')
            source = row.get('reconstruction_source')

            if uri and appellation:
                appellations[uri].append({
                    'appellation': appellation,
                    'source': source
                })

    return appellations


def choose_best_appellation(apps, source_priority):
    if not apps:
        return None

    # 1. match by priority order
    for preferred_source in source_priority:
        for app in apps:
            if app['source'] == preferred_source:
                return app['appellation']

    # 2. fallback
    return apps[0]['appellation']


def process_persons(persons_file, appellations_map, source_priority, output_file):
    with open(persons_file, 'r', encoding='utf-8') as infile:
        reader = csv.DictReader(infile)
        fieldnames = reader.fieldnames or []

        label_missing = 'rdfs:label' not in fieldnames
        if label_missing:
            fieldnames.append('rdfs:label')

        rows = list(reader)

    # Ensure all rows have the new column if it was missing
    if label_missing:
        for row in rows:
            row['rdfs:label'] = ''

    updated_count = 0

    for row in tqdm(rows, desc="Processing persons", unit="row"):
        label = (row.get('rdfs:label') or '').strip()
        uri = row.get('URI')

        if not label and uri:
            apps = appellations_map.get(uri, [])
            best = choose_best_appellation(apps, source_priority)
            if best:
                row['rdfs:label'] = best
                updated_count += 1

    with open(output_file, 'w', encoding='utf-8', newline='') as outfile:
        writer = csv.DictWriter(outfile, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)

    print(f"\nDone. Updated {updated_count} labels.")
    print(f"Output written to {output_file}")


def main():
    parser = argparse.ArgumentParser(description="Fill missing rdfs:label values from appellations.")
    parser.add_argument('--persons', default='persons.csv')
    parser.add_argument('--appellations', default='appellations.csv')
    parser.add_argument('--priority', default='source_priority.txt')
    parser.add_argument('--output', default='persons_updated.csv')

    args = parser.parse_args()

    source_priority = load_source_priority(args.priority)
    appellations_map = load_appellations(args.appellations)

    process_persons(
        args.persons,
        appellations_map,
        source_priority,
        args.output
    )


if __name__ == "__main__":
    main()