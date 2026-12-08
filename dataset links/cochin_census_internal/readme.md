# File description:

`pipeline`: an experiment using splink (moved to splink experiments folder)
`chain_collapser`: a file used to merge the results of multiple linkings after `census_linker.py`
`cochin_census_internal`: older file, not made reusable (deleted because it was not necessary)
`census_linker.py`: final file, reusable pipeline


# Census Record Linking Pipeline

A comprehensive pipeline for linking person records across multiple census years and consolidating them into a single canonical representation in your database.

## Overview

This pipeline solves the problem of tracking individuals across multiple census observations (1700-1775). It uses fuzzy name matching combined with demographic constraints to identify the same person appearing in different years, then creates a mapping to merge all instances into a single canonical record.

## Problem Statement

Historical census data often contains the same person recorded multiple times across different years. Each observation gets a unique URI, but they represent the same individual. This pipeline:

1. **Identifies matches** between consecutive census years using name similarity and demographic data
2. **Chains links** across multiple years (e.g., 1700 → 1715 → 1725 → 1740)
3. **Collapses chains** so all URIs for the same person point to one canonical URI
4. **Updates the database** to consolidate all records

## Pipeline Components

### 1. `cochin_census_internal.py`
Links person records between consecutive census years.

**Input:** SQLite database (`globPersons.db`)  
**Output:** `census_links_all.csv` - pairs of linked URIs across consecutive years

**What it does:**
- Loads census data from all years (1700, 1715, 1725, 1740, 1745, 1755, 1760, 1765, 1775)
- Compares records from each year to the next year
- Uses fuzzy name matching (RapidFuzz) with similarity threshold
- Applies knockout criteria:
  - Gender must match (if both present)
  - Ethnicity must match (if both present)
  - Both names must have multiple parts (contain spaces)
- Creates links between matching records

### 2. `chain_collapser.py`
Collapses multi-year chains into direct mappings to canonical URIs.

**Input:** `census_links_all.csv`  
**Output:** `census_collapsed_mapping.csv` - old URI to canonical URI mappings

**What it does:**
- Follows chains of links to their endpoint
- Creates direct mappings from all intermediate URIs to the final canonical URI
- Analyzes chain structure and provides statistics

**Example transformation:**
```
Input (consecutive links):
1700_PersonA → 1715_PersonB
1715_PersonB → 1725_PersonC
1725_PersonC → 1740_PersonD

Output (collapsed mappings):
1700_PersonA → 1740_PersonD
1715_PersonB → 1740_PersonD
1725_PersonC → 1740_PersonD
```


## Usage

### Step 1: Link Census Records

Run the linking script to identify matches between consecutive years:

```bash
python cochin_census_internal.py
```

**Configuration options** (edit in the script):
```python
DB_PATH = "globPersons.db"  # Your database path
RECONSTRUCTION_SOURCE = 'https://www.zotero.org/groups/4678659/items/awd4ct6l'
OUTPUT_FILE = 'census_links_all.csv'
THRESHOLD = 88  # Similarity threshold (70-100, higher = stricter)
```

**Output:**
- `census_links_all.csv` containing:
  - `year_from` / `year_to` - Census years being linked
  - `URI_from` / `URI_to` - Matched person URIs
  - `appellation_from` / `appellation_to` - Person names
  - `similarity_score` - Match confidence (0-100)

**Expected output:**
```
==============================================================
CENSUS RECORD LINKING PIPELINE
==============================================================

[1/5] Loading census data from database...
Loaded 234 rows for observation_source: https://www.zotero.org/groups/...
...

[2/5] Renaming dataframes by year...
Available years: ['1700', '1715', '1725', '1740', '1745', '1755', '1760', '1765', '1775']

[3/5] Preprocessing dataframes...

[4/5] Linking consecutive census years...
  Comparing 1700 → 1715... Found 45 links
  Comparing 1715 → 1725... Found 52 links
  ...

[5/5] Combining results and saving...
==============================================================
RESULTS SUMMARY
==============================================================
Total links found: 387
Output saved to: census_links_all.csv
```

### Step 2: Collapse Chain Links

Run the chain collapser to create direct mappings:

```bash
python chain_collapser.py
```

**Output:**
- `census_collapsed_mapping.csv` containing:
  - `old_value` - Original person URI (from any year)
  - `new_value` - Canonical person URI (final year in chain)

**Expected output:**
```
==============================================================
CENSUS LINK CHAIN COLLAPSER
==============================================================

Loading links from census_links_all.csv...
Loaded 387 links

Building chain graph...
Finding all unique URIs...
Total unique URIs: 521
URIs that link to others: 387
URIs that are linked to: 387

Collapsing chains...
Total mappings created: 387

==============================================================
CHAIN ANALYSIS
==============================================================
Number of chains: 387
Average chain length: 2.3
Max chain length: 5
Min chain length: 1

Chain length distribution:
  Length 1: 145 chains
  Length 2: 128 chains
  Length 3: 82 chains
  Length 4: 24 chains
  Length 5: 8 chains
==============================================================

EXAMPLE CHAINS (showing first 5)
Chain 1:
urn:person:1700:001 → urn:person:1715:045 → urn:person:1725:089

Chain 2:
urn:person:1700:002 → urn:person:1715:046 → urn:person:1725:090 → urn:person:1740:156
...
```

## Configuration and Tuning

### Similarity Threshold

The `THRESHOLD` parameter in `cochin_census_internal.py` controls matching strictness:

- **70-80**: Lenient - more matches, more false positives
- **85-90**: Balanced - recommended default (88)
- **90-95**: Strict - fewer matches, higher confidence
- **95+**: Very strict - only very close name matches

Adjust based on your data quality and tolerance for false matches.

### Knockout Criteria

The `compare_knockout()` function applies hard constraints. Current rules:

1. **Gender must match** - if both records have gender, they must be identical
2. **Ethnicity must match** - if both records have ethnicity, they must be identical
3. **Multi-part names required** - both names must contain spaces (filters out single-name records)

Modify these in the `compare_knockout()` function to suit your needs.

## Output Files

### census_links_all.csv
```csv
year_from,year_to,URI_from,appellation_from,URI_to,appellation_to,similarity_score
1700,1715,urn:person:1700:001,Jan de Vries,urn:person:1715:045,Jan de Vries,95.0
1715,1725,urn:person:1715:045,Jan de Vries,urn:person:1725:089,Jan de Vrijs,88.5
```

### census_collapsed_mapping.csv
```csv
old_value,new_value
urn:person:1700:001,urn:person:1725:089
urn:person:1715:045,urn:person:1725:089
```