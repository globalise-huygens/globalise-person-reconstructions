#!/usr/bin/env python
# coding: utf-8

import pandas as pd
from nameparser import HumanName
from rapidfuzz import fuzz, process
from tqdm import tqdm
import sqlite3

BEING_DEAD_EVENT = 'https://github.com/globalise-huygens/nlp-event-detection/wiki#beingdead'


def fetch_vocop_data(current_year, start_year=None, db_path='globPersons.db'):
    """
    Fetch reference data from VOCOP database for a given year range.
    
    Parameters:
    -----------
    current_year : int
        The current/end year for filtering
    start_year : int, optional
        Optional start year. If provided, retrieves records where the date range
        overlaps with [start_year, current_year]. If None, retrieves records where
        current_year falls between the record's startDate and endDate.
    db_path : str
        Path to the SQLite database (default: 'globPersons.db')
    
    Returns:
    --------
    pd.DataFrame
        DataFrame with columns: appellation, URI, startDate, endDate, annotationDate
    """
    
    if start_year is None:
        # Current year must be between startDate and endDate
        query = """
        SELECT appellations.appellation, activeAs.URI, activeAs.startDate, 
               activeAs.endDate, activeAs.annotationDate 
        FROM activeAs 
        JOIN appellations ON appellations.URI = activeAs.URI
        WHERE activeAs.reconstruction_source = 'https://www.zotero.org/groups/4678659/items/3y86c5r6' 
          AND activeAs.activity = 'https://digitaalerfgoed.poolparty.biz/globalise/8a5461f8-15be-4966-9449-5dd83958e4a4'
          AND appellations.reconstruction_source = 'https://www.zotero.org/groups/4678659/items/3y86c5r6'
          AND appellations.appellationType = 'https://digitaalerfgoed.poolparty.biz/globalise/238ca80d-45f8-474b-a541-a28494ca576b'
          AND activeAs.startDate <= ?
          AND activeAs.endDate >= ?
        """
        params = (current_year, current_year)
    else:
        # Date ranges must overlap with [start_year, current_year]
        query = """
        SELECT appellations.appellation, activeAs.URI, activeAs.startDate, 
               activeAs.endDate, activeAs.annotationDate 
        FROM activeAs 
        JOIN appellations ON appellations.URI = activeAs.URI
        WHERE activeAs.reconstruction_source = 'https://www.zotero.org/groups/4678659/items/3y86c5r6' 
          AND activeAs.activity = 'https://digitaalerfgoed.poolparty.biz/globalise/8a5461f8-15be-4966-9449-5dd83958e4a4'
          AND appellations.reconstruction_source = 'https://www.zotero.org/groups/4678659/items/3y86c5r6'
          AND appellations.appellationType = 'https://digitaalerfgoed.poolparty.biz/globalise/238ca80d-45f8-474b-a541-a28494ca576b'
          AND activeAs.startDate <= ?
          AND activeAs.endDate >= ?
        """
        params = (current_year, start_year)
    
    try:
        # Connect to database
        conn = sqlite3.connect(db_path)
        
        # Execute query with parameters
        df = pd.read_sql_query(query, conn, params=params)
        
        # Close connection
        conn.close()
        
        # Convert date columns - they are stored as ISO date strings, extract years
        if not df.empty:
            df['startDate'] = pd.to_datetime(df['startDate'], errors='coerce').dt.year
            df['endDate'] = pd.to_datetime(df['endDate'], errors='coerce').dt.year
            df['annotationDate'] = pd.to_datetime(df['annotationDate'], errors='coerce').dt.year
        
        return df
    
    except sqlite3.Error as e:
        print(f"Database error: {e}")
        return pd.DataFrame()
    except Exception as e:
        print(f"Error: {e}")
        return pd.DataFrame()


def fetch_all_vocop_data(df, db_path='globPersons.db'):
    """
    Fetch all relevant VOCOP data in one query based on the date ranges in the dataframe.
    
    Parameters:
    -----------
    df : pd.DataFrame
        DataFrame containing rows with annotationDate and startDate
    db_path : str
        Path to the SQLite database
    
    Returns:
    --------
    pd.DataFrame
        DataFrame with all relevant VOCOP candidates
    """
    # Convert date columns to numeric, handling any non-numeric values
    if 'startDate' in df.columns:
        start_dates = pd.to_numeric(df['startDate'], errors='coerce')
        min_date = start_dates.min()
    else:
        min_date = pd.to_numeric(df['annotationDate'], errors='coerce').min()
    
    max_date = pd.to_numeric(df['annotationDate'], errors='coerce').max()
    
    # Fetch all candidates that overlap with this range, including death events
    query = """
    SELECT appellations.appellation, activeAs.URI, activeAs.startDate,
           activeAs.endDate, activeAs.annotationDate, ev.event
    FROM activeAs
    JOIN appellations ON appellations.URI = activeAs.URI
    LEFT JOIN (
        SELECT uri, event
        FROM events
        WHERE reconstruction_source = 'https://www.zotero.org/groups/4678659/items/3y86c5r6'
          AND event = ?
    ) AS ev ON ev.uri = activeAs.URI
    WHERE activeAs.reconstruction_source = 'https://www.zotero.org/groups/4678659/items/3y86c5r6'
      AND activeAs.activity = 'https://digitaalerfgoed.poolparty.biz/globalise/8a5461f8-15be-4966-9449-5dd83958e4a4'
      AND appellations.reconstruction_source = 'https://www.zotero.org/groups/4678659/items/3y86c5r6'
      AND appellations.appellationType = 'https://digitaalerfgoed.poolparty.biz/globalise/238ca80d-45f8-474b-a541-a28494ca576b'
      AND activeAs.startDate <= ?
      AND activeAs.endDate >= ?
    """

    try:
        conn = sqlite3.connect(db_path)
        candidates_df = pd.read_sql_query(query, conn,
                                          params=(BEING_DEAD_EVENT, int(max_date), int(min_date)))
        conn.close()

        # Convert date columns - they are stored as ISO date strings like '1700-05-05'
        if not candidates_df.empty:
            # Extract year from date strings
            candidates_df['startDate'] = pd.to_datetime(candidates_df['startDate'], errors='coerce').dt.year
            candidates_df['endDate'] = pd.to_datetime(candidates_df['endDate'], errors='coerce').dt.year
            candidates_df['annotationDate'] = pd.to_datetime(candidates_df['annotationDate'], errors='coerce').dt.year
            # Flag deceased persons so they can be excluded from candidate matching
            candidates_df['is_dead'] = (
                candidates_df['event'].notna() &
                (candidates_df['event'] == BEING_DEAD_EVENT)
            )

        return candidates_df
    except sqlite3.Error as e:
        print(f"Database error: {e}")
        return pd.DataFrame()
    except Exception as e:
        print(f"Error: {e}")
        return pd.DataFrame()


def filter_candidates_by_date(candidates_df, current_date, start_date=None):
    """
    Filter candidates based on date range.
    
    Parameters:
    -----------
    candidates_df : pd.DataFrame
        All VOCOP candidates
    current_date : int
        The current/end year for filtering
    start_date : int, optional
        Optional start year for filtering
    
    Returns:
    --------
    pd.DataFrame
        Filtered candidates
    """
    if start_date is None:
        # Current year must be between startDate and endDate
        mask = (candidates_df['startDate'] <= current_date) & (candidates_df['endDate'] >= current_date)
    else:
        # Date ranges must overlap with [start_date, current_date]
        mask = (candidates_df['startDate'] <= current_date) & (candidates_df['endDate'] >= start_date)

    # Exclude deceased persons from the candidate pool
    if 'is_dead' in candidates_df.columns:
        mask = mask & ~candidates_df['is_dead']

    return candidates_df[mask]


def find_match_vectorized(appellation, current_date, start_date, candidates_df, debug=False):
    """
    Find the best matching appellation from pre-loaded VOCOP data.
    
    Parameters:
    -----------
    appellation : str
        The appellation to match
    current_date : int or str
        The current/end year for filtering
    start_date : int or str
        Start year for filtering
    candidates_df : pd.DataFrame
        Pre-loaded VOCOP candidates
    debug : bool
        Print debug information
    
    Returns:
    --------
    tuple or None
        (matched_appellation, matched_uri, score) if match found, else None
    """
    # Convert dates to numeric
    current_date = pd.to_numeric(current_date, errors='coerce')
    start_date = pd.to_numeric(start_date, errors='coerce') if start_date is not None else None
    
    if debug:
        print(f"\nDEBUG: Looking for '{appellation}'")
        print(f"  Current date: {current_date}, Start date: {start_date}")
        print(f"  Total candidates before filtering: {len(candidates_df)}")
    
    # Filter candidates based on dates
    filtered = filter_candidates_by_date(candidates_df, current_date, start_date)
    
    if debug:
        print(f"  Candidates after date filtering: {len(filtered)}")
        if len(filtered) > 0:
            print(f"  Sample candidates: {filtered['appellation'].head(3).tolist()}")
    
    if filtered.empty:
        return None, None, None
    
    # Get unique appellations for matching
    unique_candidates = filtered['appellation'].unique().tolist()
    
    match = process.extractOne(
        appellation,
        unique_candidates,
        scorer=fuzz.token_sort_ratio,
        score_cutoff=86
    )
    
    if debug:
        if match:
            print(f"  MATCH FOUND: '{match[0]}' (score: {match[1]})")
        else:
            print(f"  NO MATCH (tried {len(unique_candidates)} unique candidates)")
    
    if match:
        matched_appellation, score = match[0], match[1]
        # Get the URI for this match (take first if multiple)
        matched_uri = filtered[filtered['appellation'] == matched_appellation].iloc[0]['URI']
        return matched_appellation, matched_uri, score
    
    return None, None, None


def process_year_dataframe(df, year, db_path='globPersons.db'):
    """
    Process a single year's dataframe and return matches.
    
    Parameters:
    -----------
    df : pd.DataFrame
        The dataframe to process
    year : str
        The year being processed (for display purposes)
    db_path : str
        Path to the SQLite database
    
    Returns:
    --------
    pd.DataFrame
        DataFrame with columns: URI, appellation, matched_appellation, matched_URI, score
    """
    print(f"Fetching all VOCOP candidates for {year}...")
    # Fetch all candidates once
    candidates_df = fetch_all_vocop_data(df, db_path)
    
    if candidates_df.empty:
        print(f"Warning: No candidates found for {year}")
        return pd.DataFrame({
            'URI': df['URI'],
            'appellation': df['appellation'],
            'matched_appellation': None,
            'matched_URI': None,
            'score': None
        })
    
    print(f"Found {len(candidates_df)} candidate records. Starting matching...")
    print(f"Candidate date range: {candidates_df['startDate'].min()} to {candidates_df['endDate'].max()}")
    
    results = []
    
    # Debug first 3 rows
    for i, (_, row) in enumerate(df.iterrows()):
        debug = (i < 3)  # Debug first 3 rows
        
        matched_appellation, matched_uri, score = find_match_vectorized(
            row['appellation'], 
            row['annotationDate'], 
            row['startDate'],
            candidates_df,
            debug=debug
        )
        
        results.append({
            'URI': row['URI'],
            'appellation': row['appellation'],
            'matched_appellation': matched_appellation,
            'matched_URI': matched_uri,
            'score': score
        })
        
        # After debugging first 3, continue with progress bar
        if i == 2:
            print("\nContinuing with remaining rows...")
            break
    
    # Process remaining rows with progress bar
    for _, row in tqdm(df.iloc[3:].iterrows(), total=len(df)-3, desc=f"Processing {year}"):
        matched_appellation, matched_uri, score = find_match_vectorized(
            row['appellation'], 
            row['annotationDate'], 
            row['startDate'],
            candidates_df,
            debug=False
        )
        
        results.append({
            'URI': row['URI'],
            'appellation': row['appellation'],
            'matched_appellation': matched_appellation,
            'matched_URI': matched_uri,
            'score': score
        })
    
    return pd.DataFrame(results)


def load_nb_dataframes(db_path='globPersons.db'):
    """
    Load all NB dataframes from the database.
    
    Parameters:
    -----------
    db_path : str
        Path to the SQLite database
    
    Returns:
    --------
    dict
        Dictionary of dataframes keyed by year
    """
    conn = sqlite3.connect(db_path)
    years = ['1730', '1738', '1751', '1760', '1779']
    reconstruction_source = 'https://www.zotero.org/groups/4678659/items/4gpl45z4'
    
    dataframes_nb = {}
    
    main_query_template = """
    SELECT appellations.uri, 
    appellation, 
    appellations.annotationDate,
    activeAs.startDate
    FROM appellations 
    JOIN activeAs ON activeAs.URI = appellations.URI
    WHERE appellations.uri IN 
        (SELECT DISTINCT(uri) 
         FROM activeAs 
         WHERE reconstruction_source = ?)
    AND appellations.annotationDate = ?
    """
    
    print("Loading NB dataframes...")
    for year in tqdm(years, desc="Loading years"):
        df = pd.read_sql_query(main_query_template, conn, params=(reconstruction_source, year))
        dataframes_nb[year] = df
    
    conn.close()
    return dataframes_nb

from collections import defaultdict
import glob


def build_chain_graph_from_matches(df):
    """
    Build graph from match results: URI -> matched_URI
    """
    graph = defaultdict(list)

    for _, row in df.iterrows():
        if pd.notna(row['matched_URI']):
            graph[row['URI']].append(row['matched_URI'])

    return graph


def find_chain_end(uri, graph, visited=None):
    if visited is None:
        visited = set()

    if uri in visited:
        return uri

    visited.add(uri)

    if uri not in graph or not graph[uri]:
        return uri

    return find_chain_end(graph[uri][0], graph, visited)


def collapse_match_chains(df):
    """
    Collapse URI → matched_URI chains to final canonical URI
    """
    print("\nCollapsing chains across all years...")

    graph = build_chain_graph_from_matches(df)

    mappings = []

    for uri in df['URI'].unique():
        final_uri = find_chain_end(uri, graph)

        if uri != final_uri:
            mappings.append({
                'old_value': uri,
                'new_value': final_uri
            })

    result_df = pd.DataFrame(mappings)

    print(f"Total collapsed mappings: {len(result_df)}")
    return result_df


def merge_and_collapse_outputs(output_pattern="matches_*.csv",
                               merged_output="vocop_merged.csv"):
    """
    Merge all yearly outputs and collapse chains
    """
    print("\nMerging all yearly CSV outputs...")

    files = glob.glob(output_pattern)

    if not files:
        print("No match files found.")
        return

    print(f"Found {len(files)} files")

    dfs = []
    for f in files:
        df = pd.read_csv(f)
        df['source_file'] = f  # optional traceability
        dfs.append(df)

    merged_df = pd.concat(dfs, ignore_index=True)

    print(f"Total merged rows: {len(merged_df)}")

    # Collapse chains
    collapsed_df = collapse_match_chains(merged_df)

    # Save
    collapsed_df.to_csv(merged_output, index=False)

    print(f"\nSaved merged collapsed mapping → {merged_output}")

    return collapsed_df



def main():
    """
    Main function to process all NB dataframes and save results to CSV files.
    """
    # Load all dataframes
    dataframes_nb = load_nb_dataframes()
    
    print(f"\nProcessing {len(dataframes_nb)} dataframes...")
    
    # Process each dataframe
    for year, df in dataframes_nb.items():
        print(f"\n{'='*50}")
        print(f"Processing year: {year} ({len(df)} rows)")
        print(f"{'='*50}")
        
        # Process the dataframe
        output_df = process_year_dataframe(df, year)
        
        # Save to CSV
        output_filename = f"matches_{year}.csv"
        output_df.to_csv(output_filename, index=False)
        
        # Print summary statistics
        matches = output_df['matched_URI'].notna().sum()
        print(f"\nResults for {year}:")
        print(f"  Total rows: {len(output_df)}")
        print(f"  Matches found: {matches}")
        print(f"  No match: {len(output_df) - matches}")
        if matches > 0:
            print(f"  Average score: {output_df['score'].mean():.2f}")
        print(f"  Saved to: {output_filename}")
    
        # After all yearly CSVs are written
        print(f"\n{'='*50}")
        print("Merging and collapsing all outputs...")
        print(f"{'='*50}")

        merge_and_collapse_outputs()

    print(f"\n{'='*50}")
    print("All processing complete!")
    print(f"{'='*50}")


if __name__ == "__main__":
    main()
