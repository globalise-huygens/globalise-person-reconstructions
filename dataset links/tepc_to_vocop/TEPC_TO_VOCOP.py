#!/usr/bin/env python
# coding: utf-8

# query to get ref data from vocop:
# ```
# SELECT activeAs.URI, appellations.appellation, activeAs.startDate, activeAs.endDate, activeAs.annotationDate 
# FROM activeAs 
# JOIN appellations ON appellations.URI = activeAs.URI
# WHERE activeAs.reconstruction_source = 'https://www.zotero.org/groups/4678659/items/3y86c5r6' 
#   AND appellations.reconstruction_source = 'https://www.zotero.org/groups/4678659/items/3y86c5r6'
#   AND appellations.appellationType = 'https://digitaalerfgoed.poolparty.biz/globalise/238ca80d-45f8-474b-a541-a28494ca576b'
#   AND activeAs.URI IN
#   (
#   select distinct(uri) from statuses where location = 'GLOB_479'
#   );
# ```

# In[1]:


import pandas as pd
from nameparser import HumanName
from rapidfuzz import fuzz, process
from tqdm import tqdm
import sqlite3


# In[2]:


db_path = "globPersons.db"
# Connect to SQLite database
conn = sqlite3.connect(db_path)

# main query, using a placeholder for observation_source
main_query_template = """
SELECT activeAs.URI, appellations.appellation, activeAs.startDate, activeAs.endDate, activeAs.annotationDate 
FROM activeAs 
JOIN appellations ON appellations.URI = activeAs.URI
WHERE activeAs.reconstruction_source = 'https://www.zotero.org/groups/4678659/items/3y86c5r6' 
  AND appellations.reconstruction_source = 'https://www.zotero.org/groups/4678659/items/3y86c5r6'
  AND appellations.appellationType = 'https://digitaalerfgoed.poolparty.biz/globalise/238ca80d-45f8-474b-a541-a28494ca576b'
  AND activeAs.URI IN
  (
  select distinct(uri) from statuses where location = 'GLOB_479'
  );
"""

df_vocop = pd.read_sql_query(main_query_template, conn)

    
# Close the connection
conn.close()


# In[5]:


def clean_year(year):
    output = year[:4]
    output = int(output)
    return output


# In[8]:


df_vocop['quick_year'] = df_vocop['annotationDate'].apply(clean_year)


# In[9]:


df_vocop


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


# In[15]:


def find_candidates(year):
    df = df_tepc
    
    year_end = year + 30
    
    df = df[(df['quick_year'] > year) & (df['quick_year'] < year_end)]
    
    return df


# In[18]:


def find_match(appellation, year, threshold=88):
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


# In[37]:


output = []

for _, row in df_vocop.iterrows():
    match = find_match(row['appellation'], row['quick_year'], threshold=88)

    # skip if no match found
    if match is None or match.empty:
        continue

    best = match.iloc[0]

    output.append([
        row['URI'],
        row['appellation'],
        row['quick_year'],
        row['endDate'],
        best['URI'],
        best['appellation'],
        best['quick_year'],
        best['similarity_score']
    ])

output_df = pd.DataFrame(
    output,
    columns=[
        'vocop_URI',
        'vocop_appellation',
        'vocop_quick_year',
        'vocop_citizen_date',
        'tepc_URI',
        'tepc_appellation',
        'tepc_quick_year',
        'similarity_score'
    ]
)


# In[40]:


output_df.to_csv('links_pre_check.csv')


# In[36]:


import mitosheet
mitosheet.sheet(output_df, analysis_to_replay="id-ccbkacjlfv")


# In[ ]:





# In[ ]:




