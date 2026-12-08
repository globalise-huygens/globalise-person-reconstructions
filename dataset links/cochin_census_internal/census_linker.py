#!/usr/bin/env python
# coding: utf-8

import pandas as pd
from rapidfuzz import fuzz, process
import sqlite3
from nameparser import HumanName


BEING_DEAD_EVENT = 'https://github.com/globalise-huygens/nlp-event-detection/wiki#beingdead'


def load_relations(db_path, reconstruction_source):
    """
    Load all known relationships between persons from the database.

    Each row in the `relations` table links two distinct persons (uri,
    otherPerson).  Because related persons are by definition *different*
    individuals, we use this set to veto any proposed merge between them.

    We collect relations across *all* observation sources that belong to this
    reconstruction so that cross-year relations are also captured.

    Returns
    -------
    set of frozenset({uri_a, uri_b})
        A symmetric pair-set for O(1) membership testing.
    """
    conn = sqlite3.connect(db_path)

    sources_query = """
    SELECT DISTINCT observation_source
    FROM appellations
    WHERE reconstruction_source = ?
    """
    sources = pd.read_sql_query(sources_query, conn, params=(reconstruction_source,))
    sources_list = sources['observation_source'].tolist()

    if not sources_list:
        conn.close()
        return set()

    placeholders = ','.join('?' * len(sources_list))
    relations_query = f"""
    SELECT uri, otherPerson
    FROM relations
    WHERE observation_source IN ({placeholders})
    """
    try:
        df = pd.read_sql_query(relations_query, conn, params=sources_list)
    except Exception as e:
        print(f"  [warn] Could not load relations table: {e}")
        conn.close()
        return set()

    conn.close()

    relation_pairs = set()
    for _, row in df.iterrows():
        if pd.notna(row['URI']) and pd.notna(row['otherPerson']):
            relation_pairs.add(frozenset({row['URI'], row['otherPerson']}))

    print(f"Loaded {len(relation_pairs)} distinct relation pairs from the database.")
    return relation_pairs


def load_census_data(db_path, reconstruction_source):
    """Load all census data from the database."""
    conn = sqlite3.connect(db_path)
    
    # Get all distinct observation sources
    sources_query = """
    SELECT DISTINCT(observation_source) 
    FROM appellations 
    WHERE reconstruction_source = ?
    """
    sources = pd.read_sql_query(sources_query, conn, params=(reconstruction_source,))
    sources_list = sources['observation_source'].tolist()
    
    # Main query template — includes a LEFT JOIN on events to flag deceased persons
    main_query_template = """
    SELECT 
        p.uri,
        p.appellation,
        p.annotationDate,
        p.gender,
        p.ethnicity,
        o.occupation_list,
        s.status,
        ev.event
    FROM (
        SELECT 
            a.uri,
            a.appellation,
            a.annotationDate,
            g.identity AS gender,
            e.identity AS ethnicity
        FROM appellations a
        LEFT JOIN identities g
            ON a.uri = g.uri
            AND g.identityType = 'https://digitaalerfgoed.poolparty.biz/globalise/bfd9751f-b665-48bc-99e6-6a9b89e22e85'
        LEFT JOIN identities e
            ON a.uri = e.uri
            AND e.identityType = 'https://digitaalerfgoed.poolparty.biz/globalise/8350c460-ad49-40c8-9e9e-987fb30ff176'
        WHERE a.observation_source = ?
    ) AS p
    LEFT JOIN (
        SELECT
            URI AS person_id,
            GROUP_CONCAT(activity, '|') AS occupation_list
        FROM activeAs
        WHERE observation_source = ?
        GROUP BY URI
    ) AS o
        ON p.uri = o.person_id
    LEFT JOIN (
        SELECT
            uri, status
        FROM statuses
        WHERE observation_source = ?
    ) AS s
        ON s.uri = p.uri
    LEFT JOIN (
        SELECT
            uri,
            event
        FROM events
        WHERE observation_source = ?
          AND event = ?
    ) AS ev
        ON ev.uri = p.uri;
    """
    
    # Load data for each source
    dataframes = {}
    for source in sources_list:
        df = pd.read_sql_query(
            main_query_template,
            conn,
            params=(source, source, source, source, BEING_DEAD_EVENT)
        )
        dataframes[source] = df
        print(f"Loaded {len(df)} rows for observation_source: {source}")
    
    conn.close()
    return dataframes


def rename_dataframes_by_year(dataframes):
    """Rename dataframe keys from URLs to years."""
    year_mapping = {
        'https://www.zotero.org/groups/4678659/items/q8uhyee5': '1700',
        'https://www.zotero.org/groups/4678659/items/v39njnba': '1715',
        'https://www.zotero.org/groups/4678659/items/rdtw6j5n': '1725',
        'https://www.zotero.org/groups/4678659/items/uucbv7xu': '1740',
        'https://www.zotero.org/groups/4678659/items/urdptxad': '1745',
        'https://www.zotero.org/groups/4678659/items/2dfbskfv': '1755',
        'https://www.zotero.org/groups/4678659/items/qby4i5wp': '1760',
        'https://www.zotero.org/groups/4678659/items/xu6ymlhw': '1765',
        'https://www.zotero.org/groups/4678659/items/8g6ugnn5': '1775',
    }
    
    renamed = {}
    for url, year in year_mapping.items():
        if url in dataframes:
            renamed[year] = dataframes[url]
    
    return renamed


def parse_name(name):
    """Parse a name into first and last name components."""
    if pd.isna(name) or name is None or name == '':
        return None, None
    
    parsed = HumanName(name)
    first_name = parsed.first or None
    last_name = parsed.last or None
    
    return first_name, last_name


def to_list(val):
    """Convert string with '|' separators to Python lists."""
    if pd.isna(val) or val is None or val == '':
        return []
    if isinstance(val, list):
        return val
    return str(val).split('|')


def _normalise_gender(val):
    """Return the gender string, or None if absent/null."""
    if val is None:
        return None
    if isinstance(val, float) and pd.isna(val):
        return None
    s = str(val).strip()
    return s if s else None


def preprocess_dataframes(dataframes):
    """Preprocess all dataframes with name parsing and occupation lists."""
    for year in dataframes.keys():
        df = dataframes[year].copy()
        df['source_dataset'] = year
        df['occupation_list'] = df['occupation_list'].apply(to_list)

        # Normalise gender so that missing values are consistently None
        df['gender'] = df['gender'].apply(_normalise_gender)

        # Boolean flag: True when this person is recorded as dead in this census
        df['is_dead'] = df['event'].notna() & (df['event'] == BEING_DEAD_EVENT)

        dead_count = df['is_dead'].sum()
        print(f"  [debug] {year}: {dead_count}/{len(df)} records flagged as dead")
        if dead_count == 0:
            # Show a sample of raw event values to check whether the column is
            # populated at all — helps detect a failed JOIN or mismatched URI
            sample = df['event'].dropna().unique()[:10]
            if len(sample) == 0:
                print(f"  [debug] {year}: 'event' column is entirely NULL -- "
                      f"check the events table exists and the JOIN is correct")
            else:
                print(f"  [debug] {year}: event values present but none matched BEING_DEAD_EVENT:")
                for v in sample:
                    print(f"           got:      '{v}'")
                print(f"           expected: '{BEING_DEAD_EVENT}'")

        # Parse names into first and last
        df[['first_name', 'last_name']] = df['appellation'].apply(
            lambda x: pd.Series(parse_name(x))
        )
        
        dataframes[year] = df
    
    return dataframes


def compare_knockout(l, r, relation_pairs=None):
    """Apply knockout criteria to determine if two records could be the same person.

    Gender logic
    ------------
    Only the following situations allow a merge:
      - Exactly one side has a gender value (the other is absent/unknown)
      - Both sides carry the *same* gender value

    Any other combination — most importantly two *different* known genders —
    rejects the pair.  This prevents appellations such as
    'vrouw van Hendrik Notemans' (female) from being merged with
    'Hendrik Notemans' (male).

    Relations logic
    ---------------
    If the two URIs appear together in the `relations` table they are, by
    definition, distinct individuals and must never be merged.  This catches
    cases where gender is unknown or identical on both sides — e.g. a widower
    and his deceased wife who share similar name strings.
    """
    # Ethnicity must match if both are present
    if l.ethnicity and r.ethnicity:
        if l.ethnicity != r.ethnicity:
            return False

    # Gender: reject only when both values are known and they differ
    g_l = _normalise_gender(l.gender)
    g_r = _normalise_gender(r.gender)
    if g_l is not None and g_r is not None and g_l != g_r:
        return False

    # Relations: two persons that are explicitly related are never the same person
    if relation_pairs is not None:
        if frozenset({l.uri, r.uri}) in relation_pairs:
            return False

    # Both names must have spaces (multi-part names)
    if ' ' not in l.appellation or ' ' not in r.appellation:
        return False

    return True


def best_candidate(appellation, next_year_df, threshold=70):
    """Find best matching candidates in the next year's data."""
    candidates = next_year_df
    
    if candidates.empty:
        return None
    
    matches = process.extract(
        appellation,
        candidates['appellation'],
        scorer=fuzz.WRatio,
        limit=5,
        score_cutoff=threshold
    )
    
    if not matches:
        return None
    
    # Extract indices and scores
    top_indices = [match[2] for match in matches]
    scores = [match[1] for match in matches]
    
    # Select the rows and add similarity score
    top_rows = candidates.iloc[top_indices].copy()
    top_rows['similarity_score'] = scores
    
    # Sort by similarity score descending
    top_rows = top_rows.sort_values(by='similarity_score', ascending=False)
    
    return top_rows


def compare_years(df_from, df_to, year_from, year_to, threshold=88, relation_pairs=None):
    """
    Compare all rows from year_from to candidates in year_to.

    Records in df_to that are flagged as deceased (is_dead == True) are excluded
    from the candidate pool: within a single internally-consistent source, a
    person recorded as dead cannot be the same individual as someone appearing
    in an earlier census.

    Pairs whose URIs appear together in `relation_pairs` are also vetoed:
    related persons are by definition distinct individuals.

    Returns a DataFrame with matches, similarity scores, and appellations.
    """
    matches = []

    # Remove deceased persons from the candidate pool before any comparisons
    dead_in_to = df_to[df_to['is_dead']]
    living_df_to = df_to[~df_to['is_dead']]

    print(f"    [debug] {year_from}->{year_to}: "
          f"{len(df_to)} candidates total, "
          f"{len(dead_in_to)} dead (excluded), "
          f"{len(living_df_to)} remaining")
    if not dead_in_to.empty:
        print(f"    [debug] Dead appellations excluded from {year_to}:")
        for appellation in dead_in_to['appellation'].tolist():
            print(f"             - {appellation}")

    for _, row in df_from.iterrows():
        candidates = best_candidate(row.appellation, living_df_to, threshold=threshold)
        if candidates is not None:
            for _, c in candidates.iterrows():
                if compare_knockout(row, c, relation_pairs=relation_pairs):
                    matches.append({
                        'year_from': year_from,
                        'year_to': year_to,
                        'URI_from': row.uri,
                        'appellation_from': row.appellation,
                        'URI_to': c.uri,
                        'appellation_to': c.appellation,
                        'similarity_score': c.similarity_score
                    })
                    break  # Stop at first knockout-passing match

    return pd.DataFrame(matches)


def main(db_path, reconstruction_source, output_file='census_links_all.csv', threshold=88):
    """
    Main function to link all consecutive census years.
    
    Args:
        db_path: Path to SQLite database
        reconstruction_source: Source URL for reconstruction
        output_file: Path for output CSV file
        threshold: Similarity threshold for matching (default 88)
    """
    print("=" * 60)
    print("CENSUS RECORD LINKING PIPELINE")
    print("=" * 60)
    
    # Step 1: Load data
    print("\n[1/5] Loading census data from database...")
    dataframes = load_census_data(db_path, reconstruction_source)

    # Step 1b: Load relation pairs (persons that are related are never the same)
    print("\n[1b/5] Loading relation pairs from database...")
    relation_pairs = load_relations(db_path, reconstruction_source)
    
    # Step 2: Rename by year
    print("\n[2/5] Renaming dataframes by year...")
    dataframes = rename_dataframes_by_year(dataframes)
    print(f"Available years: {sorted(dataframes.keys())}")
    
    # Step 3: Preprocess
    print("\n[3/5] Preprocessing dataframes...")
    dataframes = preprocess_dataframes(dataframes)
    
    # Step 4: Link consecutive years
    print("\n[4/5] Linking consecutive census years...")
    all_links = []
    years = sorted([int(y) for y in dataframes.keys()])
    
    for i in range(len(years) - 1):
        year_from = str(years[i])
        year_to = str(years[i + 1])
        
        print(f"  Comparing {year_from} → {year_to}...", end=' ')
        
        links = compare_years(
            dataframes[year_from],
            dataframes[year_to],
            year_from,
            year_to,
            threshold=threshold,
            relation_pairs=relation_pairs
        )
        
        print(f"Found {len(links)} links")
        all_links.append(links)
    
    # Step 5: Combine and save
    print("\n[5/5] Combining results and saving...")
    if all_links:
        combined_links = pd.concat(all_links, ignore_index=True)
        combined_links.to_csv(output_file, index=False)
        
        print(f"\n{'=' * 60}")
        print(f"RESULTS SUMMARY")
        print(f"{'=' * 60}")
        print(f"Total links found: {len(combined_links)}")
        print(f"Output saved to: {output_file}")
        print(f"\nLinks by year transition:")
        print(combined_links.groupby(['year_from', 'year_to']).size())
        print(f"\n{'=' * 60}")
        
        return combined_links
    else:
        print("No links found!")
        return pd.DataFrame()


if __name__ == "__main__":
    # Configuration
    DB_PATH = "globPersons.db"
    RECONSTRUCTION_SOURCE = 'https://www.zotero.org/groups/4678659/items/awd4ct6l'
    OUTPUT_FILE = 'census_links_all.csv'
    THRESHOLD = 88  # Adjust this to make matching more/less strict
    
    # Run the pipeline
    result = main(DB_PATH, RECONSTRUCTION_SOURCE, OUTPUT_FILE, THRESHOLD)