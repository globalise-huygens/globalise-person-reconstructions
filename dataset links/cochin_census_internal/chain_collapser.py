#!/usr/bin/env python
# coding: utf-8

import pandas as pd
from collections import defaultdict


def build_chain_graph(links_df):
    """
    Build a directed graph from the links dataframe.
    Returns a dictionary mapping each URI to the URI(s) it links to.
    """
    graph = defaultdict(list)
    
    for _, row in links_df.iterrows():
        from_uri = row['URI_from']
        to_uri = row['URI_to']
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


def collapse_chains(links_df):
    """
    Collapse all URI chains so each URI maps directly to its final canonical URI.
    
    Args:
        links_df: DataFrame with columns URI_from, URI_to
        
    Returns:
        DataFrame with columns old_value, new_value for SQL import
    """
    print("Building chain graph...")
    graph = build_chain_graph(links_df)
    
    print("Finding all unique URIs...")
    all_from_uris = set(links_df['URI_from'].unique())
    all_to_uris = set(links_df['URI_to'].unique())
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


def analyze_chains(links_df, collapsed_df):
    """
    Analyze the chain structure to show statistics.
    """
    graph = build_chain_graph(links_df)
    
    # Find chain lengths
    chain_lengths = []
    all_from_uris = set(links_df['URI_from'].unique())
    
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


def main(input_file='census_links_all.csv', output_file='census_collapsed_mapping.csv'):
    """
    Main function to collapse census link chains.
    
    Args:
        input_file: CSV file with consecutive year links (URI_from, URI_to columns)
        output_file: CSV file for SQL import (old_value, new_value columns)
    """
    print("=" * 60)
    print("CENSUS LINK CHAIN COLLAPSER")
    print("=" * 60)
    
    # Load the links
    print(f"\nLoading links from {input_file}...")
    links_df = pd.read_csv(input_file)
    
    print(f"Loaded {len(links_df)} links")
    
    # Check required columns
    required_cols = ['URI_from', 'URI_to']
    if not all(col in links_df.columns for col in required_cols):
        raise ValueError(f"Input file must have columns: {required_cols}")
    
    # Show sample
    print("\nSample of input links:")
    print(links_df[['year_from', 'year_to', 'URI_from', 'URI_to', 
                     'appellation_from', 'appellation_to']].head(10))
    
    # Collapse the chains
    collapsed_df = collapse_chains(links_df)
    
    # Analyze the results
    analyze_chains(links_df, collapsed_df)
    
    # Save the result
    print(f"\nSaving collapsed mappings to {output_file}...")
    collapsed_df.to_csv(output_file, index=False)
    
    print("\n" + "=" * 60)
    print("COMPLETE!")
    print("=" * 60)
    print(f"\nYou can now use {output_file} with your SQL script.")
    print("This file maps all URIs in chains to their final canonical URI.")
    
    # Show example chains
    print("\n" + "=" * 60)
    print("EXAMPLE CHAINS (showing first 5)")
    print("=" * 60)
    
    graph = build_chain_graph(links_df)
    shown = 0
    
    for uri in list(links_df['URI_from'].unique())[:5]:
        chain = [uri]
        current = uri
        visited = set()
        
        while current in graph and graph[current] and current not in visited:
            visited.add(current)
            current = graph[current][0]
            chain.append(current)
        
        if len(chain) > 1:
            print(f"\nChain {shown + 1}:")
            print(" → ".join(chain))
            shown += 1
            
            if shown >= 5:
                break
    
    return collapsed_df


if __name__ == "__main__":
    # Run the chain collapser
    result = main(
        input_file='census_links_all.csv',
        output_file='census_collapsed_mapping.csv'
    )
