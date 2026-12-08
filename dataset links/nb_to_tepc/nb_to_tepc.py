#!/usr/bin/env python
# coding: utf-8

# In[1]:


import pandas as pd
from rapidfuzz import fuzz, process


# naamboekjesdata

# In[2]:


import sqlite3

db_path = "globPersons.db"

# Connect to SQLite database
conn = sqlite3.connect(db_path)

years = ['1730', '1738', '1751', '1760', '1779']

reconstruction_source = 'https://www.zotero.org/groups/4678659/items/4gpl45z4'
# Dictionary to hold DataFrames for each observation_source
dataframes_nb = {}

# main query, using a placeholder for observation_source
main_query_template = """
select uri, 
appellation, 
annotationDate 
from appellations 
where uri in 
(select distinct(uri) 
from activeAs 
where location = 'GLOB_479' 
and reconstruction_source = 'https://www.zotero.org/groups/4678659/items/4gpl45z4') 
and annotationDate = ?
"""

for year in years:
    df = pd.read_sql_query(main_query_template, conn, params=(year,))
    dataframes_nb[year] = df
    print(f"Loaded {len(df)} rows for observation_source: {year}")
    
# Close the connection
conn.close()


# In[3]:


dataframes_nb['1751']


# laad TEPC

# In[4]:


def clean_year(year):
    output = year[:4]
    output = int(output)
    return output


# In[5]:


clean_year('1900-21-22')


# In[6]:


import sqlite3

db_path = "globPersons.db"

# Connect to SQLite database
conn = sqlite3.connect(db_path)

# main query, using a placeholder for observation_source
main_query_template = """
select uri, 
appellation, 
annotationDate 
from appellations 
where reconstruction_source = 'https://www.zotero.org/groups/4678659/items/h433upw7'
and uri not in 
(select uri 
from statuses 
where reconstruction_source = 'https://www.zotero.org/groups/4678659/items/h433upw7');
"""

# Loop over each source and run the query

df_tepc = pd.read_sql_query(main_query_template, conn)

# Close the connection
conn.close()

# Now 'dataframes' is a dictionary with keys = observation_source, values = corresponding DataFrames
df_tepc['quick_year'] = df_tepc['annotationDate'].apply(clean_year)


# In[7]:


df_tepc


# In[ ]:





# In[8]:


def find_candidates(year):
    df = df_tepc
    
    year_start = int(year) - 5
    year_end = int(year) + 5
    
    df = df[(df['quick_year'] > year_start) & (df['quick_year'] < year_end)]
    
    return df


# In[9]:


find_candidates(1751)


# In[10]:


def find_match(appellation, year, threshold=70):
    df_candidates = find_candidates(year)

    if df_candidates.empty:
        return None

    # Reset index so RapidFuzz indices match iloc indices
    df_candidates = df_candidates.reset_index(drop=True)

    matches = process.extract(
        appellation,
        df_candidates['appellation'],
        scorer=fuzz.WRatio,
        limit=1,
        score_cutoff=threshold
    )

    if not matches:
        return None

    # matches: [(string, score, index)]
    best_match = matches[0]
    row_index = best_match[2]
    score = best_match[1]

    row = df_candidates.iloc[[row_index]].copy()
    row['similarity_score'] = score

    return row


# In[20]:


def main():
    output = []

    for year in years:
        df = dataframes_nb[year]

        # Check that required columns exist
        required_cols = ["URI", "appellation", "annotationDate"]
        for col in required_cols:
            if col not in df.columns:
                raise KeyError(f"Column '{col}' missing in dataframe for year {year}. Available columns: {df.columns.tolist()}")

        for _, row in df.iterrows():

            m = find_match(row.appellation, row.annotationDate, threshold=87)

            if m is not None:
                match_row = m.iloc[0]

                output.append([
                    row.URI,
                    row.appellation,
                    row.annotationDate,
                    match_row.URI,
                    match_row.appellation,
                    match_row.annotationDate,
                    match_row.similarity_score
                ])

    return pd.DataFrame(
        output,
        columns=[
            "source_URI",
            "source_appellation",
            "source_annotationDate",
            "match_URI",
            "match_appellation",
            "match_annotationDate",
            "similarity_score"
        ]
    )


# In[22]:


main().to_csv('nb_to_tepc.csv')


# In[ ]:




