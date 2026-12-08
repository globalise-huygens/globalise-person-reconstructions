#!/usr/bin/env python
# coding: utf-8

# In[1]:


import pandas as pd
from rapidfuzz import fuzz, process


# In[2]:


import sqlite3

db_path = "globPersons.db"

# Connect to SQLite database
conn = sqlite3.connect(db_path)

# get all distinct observation_source values for your reconstruction_source
reconstruction_source = 'https://www.zotero.org/groups/4678659/items/4gpl45z4'
sources_query = f"""
SELECT DISTINCT(annotationDate) 
FROM appellations 
WHERE reconstruction_source = ?
"""
sources = pd.read_sql_query(sources_query, conn, params=(reconstruction_source,))
sources_list = sources['annotationDate'].tolist()

# Dictionary to hold DataFrames for each observation_source
dataframes = {}

# main query, using a placeholder for observation_source
main_query_template = """
select uri, 
appellation, 
annotationDate 
from appellations 
where reconstruction_source = 'https://www.zotero.org/groups/4678659/items/4gpl45z4'
and annotationDate = ?
"""

# Loop over each source and run the query
for annotationDate in sources_list:
    df = pd.read_sql_query(main_query_template, conn, params=(annotationDate,))
    dataframes[annotationDate] = df
    print(f"Loaded {len(df)} rows for observation_source: {annotationDate}")

# Close the connection
conn.close()

# Now 'dataframes' is a dictionary with keys = observation_source, values = corresponding DataFrames


# In[3]:


dataframes['1751'].head(5)


# In[4]:


def find_match(row, next_year):
    candidates = best_candidate(row.appellation, next_year)
    
    if candidates is not None:
        for _, c in candidates.iterrows():
            if compare_knockout(row, c):
                return row.URI, c.URI, c.similarity_score
    return None


# In[5]:


def compare_knockout(l, r):
    # use knockout criteria only
    # they won't change identities
    #if l.ethnicity and r.ethnicity:
    #    if l.ethnicity != r.ethnicity:
    #        return False  # not a match
        
    #if l.gender and r.gender:
    #    if l.gender != r.gender:
    #        return False  # not a match
        
    #if not ' ' in l.appellation or not ' ' in r.appellation:
    #    return False

    # If we passed all checks
    return True


# In[6]:


def best_candidate(appellation, next_year, threshold=70):
    # 1. Filter by date
    candidates = dataframes[str(next_year)]

    if candidates.empty:
        return None  # no candidates at all

    matches = process.extract(
            appellation,
            candidates['appellation'],
            scorer=fuzz.WRatio,
            limit=5,
            score_cutoff=threshold
        )

    if not matches:
        return None
    
    # 3. Extract indices and scores
    top_indices = [match[2] for match in matches]
    scores = [match[1] for match in matches]

    # 4. Select the rows and add a 'similarity_score' column
    top_rows = candidates.iloc[top_indices].copy()
    top_rows['similarity_score'] = scores

    # 5. Sort by similarity score descending (best match first)
    top_rows = top_rows.sort_values(by='similarity_score', ascending=False)

    return top_rows


# In[24]:


def compare_years(year_from, year_to, threshold=88, benchmark_against=None):
    """
    Compare all rows from year_from to candidates in year_to using best_candidate_rows_sorted 
    and knockout criteria. Returns a DataFrame with matches, similarity scores, and appellations.
    
    If benchmark_against is provided, adds a 'change' column showing:
    - 'new': links that appear with threshold but not with benchmark_against
    - 'removed': links that appear with benchmark_against but not with threshold
    - 'unchanged': links that appear with both thresholds
    """
    def get_matches(thresh):
        """Helper function to get matches for a given threshold."""
        matches = []
        for _, row in dataframes[str(year_from)].iterrows():
            candidates = best_candidate(row.appellation, year_to, threshold=thresh)
            if candidates is not None:
                for _, c in candidates.iterrows():
                    if compare_knockout(row, c):
                        matches.append({
                            'URI_from': row.URI,
                            'appellation_from': row.appellation,
                            'URI_to': c.URI,
                            'appellation_to': c.appellation,
                            'similarity_score': c.similarity_score
                        })
                        break  # stop at first knockout-passing match
        return pd.DataFrame(matches)
    
    # Get matches with current threshold
    current_matches = get_matches(threshold)
    
    # If no benchmark provided, return current matches as before
    if benchmark_against is None:
        return current_matches
    
    # Get matches with benchmark threshold
    benchmark_matches = get_matches(benchmark_against)
    
    # Create sets of link pairs for comparison
    current_links = set(zip(current_matches.URI_from, current_matches.URI_to)) if not current_matches.empty else set()
    benchmark_links = set(zip(benchmark_matches.URI_from, benchmark_matches.URI_to)) if not benchmark_matches.empty else set()
    
    # Identify changes
    new_links = current_links - benchmark_links
    removed_links = benchmark_links - current_links
    unchanged_links = current_links & benchmark_links
    
    # Add change column to current matches
    if not current_matches.empty:
        current_matches['change'] = current_matches.apply(
            lambda row: 'new' if (row.URI_from, row.URI_to) in new_links else 'unchanged',
            axis=1
        )
    
    # Add removed links from benchmark
    if removed_links:
        removed_df = benchmark_matches[
            benchmark_matches.apply(lambda row: (row.URI_from, row.URI_to) in removed_links, axis=1)
        ].copy()
        removed_df['change'] = 'removed'
        current_matches = pd.concat([current_matches, removed_df], ignore_index=True)
    
    # Sort by change type for easier viewing (new, unchanged, removed)
    if not current_matches.empty:
        change_order = {'new': 0, 'unchanged': 1, 'removed': 2}
        current_matches['_sort'] = current_matches['change'].map(change_order)
        current_matches = current_matches.sort_values('_sort').drop('_sort', axis=1).reset_index(drop=True)
    
    return current_matches


# In[ ]:




