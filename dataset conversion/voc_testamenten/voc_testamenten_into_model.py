#!/usr/bin/env python
# coding: utf-8

# # VOC Testamenten into GLOBALISE person data model
# 
# ## Source Overview
# **Transforms Dataset:**
# #VOC Testamenten dataset (NT00214_OITSCANS.csv) - Contains testament records from VOC (Dutch East India Company) personnel with personal information including names, dates, and archive references
# 
# ## External Dependencies
# 
# **Python Packages:**   
# - `pandas` - Data manipulation and analysis
# - `datetime` - Date and time manipulation for validation
# - `sys`, `os` - System and operating system interface
# 
# **Dataset Files:**    
# - `source_material/NT00214_OITSCANS.csv` - Main input dataset containing VOC testament records with columns:
# 
# **Other Files:**    
# - `globalise_persons.py` - Person data model classes and database utilities
# - `globalise_refs.py` - Reference URIs and controlled vocabulary terms
#  
# **Database connections:**     
# - `globPersons.db` - SQLite database for storing person records (located at `../../globPersons.db` relative to script)

# In[ ]:


import sys
import os
from datetime import datetime  # For vali_date method
import pandas as pd

# Get the parent directory
parent_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))

# Add the parent directory to sys.path
sys.path.append(parent_dir)

#change this to work remotely
import globalise_persons as gp
import globalise_refs as grefs


# ## Collected information
# 
# The following information is collected for every person in the dataset:
# 
# - an appellation, constructed from the prs_voornamen + prs_tussenvoegsel (if it exists) + prs_achternaam, as seen in the 'construct_appellation' function.
# - The observation_source, e.g. vwz_scan
# - the status of 'testamenteur'
# - The annotationDate, from the 'year' column
# 
# Additionally, we will also add
# - An external identifier, based on prs_id

# ## Step-by-step transformation
# 
# The transformation process follows these steps:
# 1. Load and clean the CSV dataset, replacing empty values with '-1'
# 2. Filter out records where the person is listed as 'ONBEKEND' (unknown)
# 3. For each valid record, extract person information and create structured data objects
# 4. Generate unique URIs for persons, observations, and reconstructions
# 5. Create appellation objects from name components
# 6. Add juridical status as 'testateur' (testator)
# 7. Include external references linking to original dataset identifiers
# 8. Store all processed persons in the GLOBALISE persons database

# ## URI generation strategy
# 
# URI's are generated as:
# 
# **Primary URI:** f"voc_testamenten_{row.prs_id}"    
# **Observation URI:** f"ob_voc_testamenten_{row.prs_id}"     
# **Reconstruction URI:** f"recon_voc_testamenten{row.prs_id}"     
# 
# It is possible that one person left multiple testaments, but this is not resolved in this dataset and as such cannot be reflected in the URI's we generate based on it.

# ## Notable Interpretation Choices

# ### Data cleaning
# The data has two major things that need to be taken into account. 
# 
# First, a number of cells have empty values that we will replace with '-1'.
# 
# Second, a number of testaments belong to 'ONBEKEND', who will be filtered out.
# 
# All datatypes seem to be set correctly.
# 
# An handful of dates was not compatible with our standards (e.g. they contained typo's, or dots, or a backslash indicating uncertainty about transcription). These were filtered out.

# In[9]:


def main():
    global zotero_reconstruction_source
    zotero_reconstruction_source = "https://www.zotero.org/groups/4678659/items/3HCASITA"
    
    df = pd.read_csv('source_material/NT00214_OITSCANS.csv')
    df = clean_dataframe(df)
    
    people = []
    
    for row in df.itertuples():
        try:
            processed_row = process_row(row)
        except ValueError:
            print(f"value error caused by {row.ove_datum}")
        
        if processed_row:
            people.append(processed_row)
            
    person_list = gp.PersonList(people)
    
    person_list.update_db('../../globPersons.db')
# In[7]:


def process_row(row):
    if row.ove_datum == '-1':
        return None
    
    #make lists
    appellations = []
    status = []
    external_refs = []
    
    #generate URI's
    person_uri = f"voc_testamenten_{row.prs_id}"
    observation_uri = f"ob_voc_testamenten_{row.prs_id}"
    reconstruction_uri = f"recon_voc_testamenten_{row.prs_id}"
    
    split_source = row.vwz_archivelink.split('/')
    ob_source = f"{split_source[1]}, inv. no. {split_source[2]}, Nationaal Archief, Den Haag, The Netherlands."
    
    if row.prs_achternaam != '-1' and row.prs_achternaam != 'ONBEKEND':
        appellation_string = construct_appellation(row.prs_voornamen, row.prs_tussenvoegsels, row.prs_achternaam)
        
        appellations.append(gp.Appellation(
            appellation = appellation_string,
            appellationType = grefs.pp_uri_name,
            observation_id = observation_uri,
            reconstruction_id = reconstruction_uri,
            annotationDate = row.ove_datum,
            observation_source = ob_source,
            location_in_observation_source = row.vwz_scan,
            reconstruction_source = zotero_reconstruction_source,
            location_in_reconstruction_source = row.prs_id
        ))
        
        status.append(gp.Status(
            status = grefs.pp_uri_testateur,
            original_label = 'testateur',
            statusType = grefs.pp_uri_juridisch_status,
            observation_id = observation_uri,
            reconstruction_id = reconstruction_uri,
            annotationDate = row.ove_datum,
            observation_source = ob_source,
            location_in_observation_source = row.vwz_scan,
            reconstruction_source = zotero_reconstruction_source,
            location_in_reconstruction_source = row.prs_id
        ))
        
        external_refs.append(gp.ExternalReference(
            URI = person_uri,
            reconstruction_id = reconstruction_uri,
            external_db_name = zotero_reconstruction_source,
            external_id = row.prs_UUID,
            external_id_type = 'UUID'
        ))
        
        return gp.Person(
            URI = person_uri,
            appellations = appellations,
            statuses = status,
            external_references = external_refs
        )


# In[4]:


def clean_dataframe(df):
    
    df.fillna({
    'prs_tussenvoegsels': '-1',
    'prs_initialen': '-1',
    'prs_voornamen': '-1',
    'ove_datum': '-1'
        }, inplace=True)
    
    return df


# In[5]:


def construct_appellation(voornaam, tussenvoegsel, achternaam):
    if voornaam == '-1':
        return achternaam
    elif tussenvoegsel == '-1':
        return f"{voornaam} {achternaam}"
    else:
        return f"{voornaam} {tussenvoegsel} {achternaam}"


# In[ ]:


if __name__ == '__main__':
    main()

