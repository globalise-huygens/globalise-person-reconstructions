#!/usr/bin/env python
# coding: utf-8

import pandas as pd
from collections import defaultdict


def detect_columns(df):
    """
    Detect which column format the CSV uses.
    Returns tuple of (from_col, to_col)
    """
    columns = df.columns.tolist()
    
    # Check for census linking format
    if 'URI_from' in columns and 'URI_to' in columns:
        return 'URI_from', 'URI_to'
    
    # Check for direct mapping format
    if 'old_value' in columns and 'new_value' in columns:
        return 'old_value', 'new_value'
    
    raise ValueError(
        f"Could not detect column format. Found columns: {columns}\n"
        "Expected either ['URI_from', 'URI_to'] or ['old_value', 'new_value']"
    )


def build_chain_graph(links_df, from_col, to_col):
    """
    Build a directed graph from the links dataframe.
    Returns a dictionary mapping each URI to the URI(s) it links to.
    """
    graph = defaultdict(list)
    
    for _, row in links_df.iterrows():
        from_uri = row[from_col]
        to_uri = row[to_col]
        graph[from_uri].append(to_uri)
    
    return graph


def find_chain_end(uri, graph, visited=None):
    """
    Follow a URI chain to its end (the most recent URI).
    Returns the final URI in the chain.
    """
    if visited is None:
        visited = set()
    
    # Prevent infinite loops
    if uri in visited:
        return uri
    
    visited.add(uri)
    
    # If this URI doesn't link to anything, it's the end
    if uri not in graph or not graph[uri]:
        return uri
    
    # If it links to multiple URIs (shouldn't happen with our logic, but handle it)
    if len(graph[uri]) > 1:
        print(f"Warning: URI {uri} has multiple targets: {graph[uri]}")
        # Take the first one
        next_uri = graph[uri][0]
    else:
        next_uri = graph[uri][0]
    
    # Recursively follow the chain
    return find_chain_end(next_uri, graph, visited)


def collapse_chains(links_df, from_col, to_col):
    """
    Collapse all URI chains so each URI maps directly to its final canonical URI.
    
    Args:
        links_df: DataFrame with link columns
        from_col: Name of the "from" column
        to_col: Name of the "to" column
        
    Returns:
        DataFrame with columns old_value, new_value for SQL import
    """
    print("Building chain graph...")
    graph = build_chain_graph(links_df, from_col, to_col)
    
    print("Finding all unique URIs...")
    all_from_uris = set(links_df[from_col].unique())
    all_to_uris = set(links_df[to_col].unique())
    all_uris = all_from_uris | all_to_uris
    
    print(f"Total unique URIs: {len(all_uris)}")
    print(f"URIs that link to others: {len(all_from_uris)}")
    print(f"URIs that are linked to: {len(all_to_uris)}")
    
    print("\nCollapsing chains...")
    mappings = []
    
    # For each URI that appears as a source, find its final destination
    for uri in all_from_uris:
        final_uri = find_chain_end(uri, graph)
        
        # Only create a mapping if the URI actually changes
        if uri != final_uri:
            mappings.append({
                'old_value': uri,
                'new_value': final_uri
            })
    
    result_df = pd.DataFrame(mappings)
    
    print(f"\nTotal mappings created: {len(result_df)}")
    
    return result_df


def analyze_chains(links_df, collapsed_df, from_col, to_col):
    """
    Analyze the chain structure to show statistics.
    """
    graph = build_chain_graph(links_df, from_col, to_col)
    
    # Find chain lengths
    chain_lengths = []
    all_from_uris = set(links_df[from_col].unique())
    
    for uri in all_from_uris:
        length = 0
        current = uri
        visited = set()
        
        while current in graph and graph[current] and current not in visited:
            visited.add(current)
            current = graph[current][0]
            length += 1
        
        chain_lengths.append(length)
    
    print("\n" + "=" * 60)
    print("CHAIN ANALYSIS")
    print("=" * 60)
    print(f"Number of chains: {len(chain_lengths)}")
    
    if chain_lengths:
        print(f"Average chain length: {sum(chain_lengths) / len(chain_lengths):.2f}")
        print(f"Max chain length: {max(chain_lengths)}")
        print(f"Min chain length: {min(chain_lengths)}")
        
        # Show distribution
        from collections import Counter
        length_dist = Counter(chain_lengths)
        print("\nChain length distribution:")
        for length in sorted(length_dist.keys()):
            print(f"  Length {length}: {length_dist[length]} chains")
    
    print("=" * 60)


def show_example_chains(links_df, from_col, to_col, num_examples=5):
    """
    Display example chains for inspection.
    """
    print("\n" + "=" * 60)
    print(f"EXAMPLE CHAINS (showing first {num_examples})")
    print("=" * 60)
    
    graph = build_chain_graph(links_df, from_col, to_col)
    shown = 0
    
    for uri in list(links_df[from_col].unique()):
        if shown >= num_examples:
            break
            
        chain = [uri]
        current = uri
        visited = set()
        
        while current in graph and graph[current] and current not in visited:
            visited.add(current)
            current = graph[current][0]
            chain.append(current)
        
        if len(chain) > 1:
            print(f"\nChain {shown + 1} (length {len(chain)}):")
            for i, uri_in_chain in enumerate(chain):
                if i < len(chain) - 1:
                    print(f"  {uri_in_chain}")
                    print("    ↓")
                else:
                    print(f"  {uri_in_chain} (canonical)")
            shown += 1


def main(input_file, output_file=None, show_examples=True):
    """
    Main function to collapse link chains.
    
    Args:
        input_file: CSV file with link pairs
        output_file: CSV file for SQL import (auto-generated if None)
        show_examples: Whether to show example chains
    """
    print("=" * 60)
    print("LINK CHAIN COLLAPSER")
    print("=" * 60)
    
    # Auto-generate output filename if not provided
    if output_file is None:
        if input_file.endswith('.csv'):
            output_file = input_file.replace('.csv', '_collapsed.csv')
        else:
            output_file = input_file + '_collapsed.csv'
    
    # Load the links
    print(f"\nLoading links from {input_file}...")
    links_df = pd.read_csv(input_file)
    
    print(f"Loaded {len(links_df)} links")
    
    # Detect column format
    print("\nDetecting column format...")
    from_col, to_col = detect_columns(links_df)
    print(f"Using columns: '{from_col}' → '{to_col}'")
    
    # Show sample
    print("\nSample of input links:")
    display_cols = [from_col, to_col]
    # Add other columns if they exist
    for col in ['year_from', 'year_to', 'appellation_from', 'appellation_to', 'similarity_score']:
        if col in links_df.columns:
            display_cols.append(col)
    
    print(links_df[display_cols].head(10))
    
    # Collapse the chains
    collapsed_df = collapse_chains(links_df, from_col, to_col)
    
    # Analyze the results
    analyze_chains(links_df, collapsed_df, from_col, to_col)
    
    # Show example chains
    if show_examples and len(collapsed_df) > 0:
        show_example_chains(links_df, from_col, to_col)
    
    # Save the result
    print(f"\nSaving collapsed mappings to {output_file}...")
    collapsed_df.to_csv(output_file, index=False)
    
    print("\n" + "=" * 60)
    print("COMPLETE!")
    print("=" * 60)
    print(f"\nOutput file: {output_file}")
    print(f"Total mappings: {len(collapsed_df)}")
    print("\nYou can now use this file with your SQL script.")
    print("This file maps all URIs in chains to their final canonical URI.")
    
    return collapsed_df


if __name__ == "__main__":
    import sys
    
    # Check for command line arguments
    if len(sys.argv) > 1:
        input_file = sys.argv[1]
        output_file = sys.argv[2] if len(sys.argv) > 2 else None
    else:
        # Default files
        input_file = 'census_links_all.csv'
        output_file = 'census_collapsed_mapping.csv'
    
    print(f"Input file: {input_file}")
    if output_file:
        print(f"Output file: {output_file}")
    
    # Run the chain collapser
    result = main(input_file, output_file)
