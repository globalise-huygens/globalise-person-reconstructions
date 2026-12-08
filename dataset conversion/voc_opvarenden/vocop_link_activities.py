#!/usr/bin/env python
# coding: utf-8

# In[2]:


from rdflib import Graph
import pandas as pd
from tqdm import tqdm
import os
import sys

# Get the parent directory
parent_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))

# Add the parent directory to sys.path
sys.path.append(parent_dir)

import globalise_persons as gp


# In[3]:


def create_ttl_dict(ttl_file):
    #create a dataframe from the .ttl file
    g = Graph()
    g.parse(ttl_file)
    
    q = """
    PREFIX skos: <http://www.w3.org/2004/02/skos/core#>

    SELECT ?uri ?label
    WHERE {
      ?uri skos:inScheme <https://digitaalerfgoed.poolparty.biz/globalise/225cef07-5b8e-4a8b-a141-2471a0cffce8> ;
           ?property ?label .
      FILTER (?property IN (skos:prefLabel, skos:altLabel, skos:hiddenLabel))
      FILTER (lang(?label) = "en")
    }

    """
    
    qres = g.query(q)
    
    res_dict = {}
    
    #df = pd.DataFrame(qres, columns=['URIRef', 'Literal'])
    for uri, literal in qres:
        res_dict[str(literal).lower()] = str(uri)
    
    return res_dict


# In[4]:


def create_ttl_dict_inverse(ttl_file):
    #create a dataframe from the .ttl file
    g = Graph()
    g.parse(ttl_file)
    
    q = """
       PREFIX skos: <http://www.w3.org/2004/02/skos/core#>

    SELECT ?uri ?prefLabel
    WHERE {
      ?uri a skos:Concept .
      ?uri skos:prefLabel ?prefLabel .
    }
    ORDER BY ?uri


    """
    
    qres = g.query(q)
    
    res_dict = {}
    
    #df = pd.DataFrame(qres, columns=['URIRef', 'Literal'])
    for uri, literal in qres:
        res_dict[str(uri)] = str(literal).lower()
    
    return res_dict


# In[5]:


occ_dict = create_ttl_dict('source_material/pp_scheme_beroepen.ttl')

linking_list = gp.import_linking_list("source_material/incorrect_labels_vocop.csv")

occ_dict = occ_dict | linking_list


# In[6]:


def check_links(column, link_dict):
    output = []
    for link in column:
        try:
            link_dict[link.lower()]
        except KeyError:
            output.append(link)
            
    return output


# In[7]:


df = pd.read_csv('activities.csv')

from mitosheet.public.v3 import *
df.drop(['Unnamed: 0'], axis=1, inplace=True)


# In[8]:


used_uris = []

for index, row in tqdm(df.iterrows()):
    function = df.loc[index, 'Original Label']
    function = function.lower()
    
    if df.loc[index, 'Original Label'] != '-1':
        uri = occ_dict[function]
        df.loc[index, 'Activity'] = uri
            
#create functions ref data here


# In[9]:


uri_dict = create_ttl_dict_inverse('source_material/pp_scheme_beroepen.ttl')


# In[10]:


def create_reference_data(used_uris, uri_dict):
    output = []
    
    for uri in used_uris:
        output.append([uri, uri_dict[uri], 1])
        
    output_df = pd.DataFrame(output, columns=['URI', 'prefLabel', 'linked'])
    
    return output_df


# In[11]:


#create ref data
#ref_data = create_reference_data(used_uris, uri_dict)


# In[12]:


df.to_csv('linked_activities.csv')


# In[13]:


#ref_data.to_csv('reference_activities_vocopvarenden.csv', sep=',', index=False)


# In[ ]:




