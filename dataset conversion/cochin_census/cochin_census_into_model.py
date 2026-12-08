#!/usr/bin/env python
# coding: utf-8

# In[1]:


import sys
import os
from datetime import datetime  # For vali_date method


import pandas as pd
from fuzzywuzzy import fuzz
from tqdm.notebook import tqdm
import json
from rdflib import Graph

from identities_dict import identities_dict
from cochin_sources import ob_source_dict

# Get the parent directory
parent_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))

# Add the parent directory to sys.path
sys.path.append(parent_dir)

#change this to work remotely
import globalise_persons as gp
import globalise_refs as grefs


# We will set the necessary values, including the zotero link of the source:

# The main function loops through every census in the source_material/census_years folder and processes them using 'process_census_year'.

# In[2]:


def main():
    source_folder = 'source_material/census_years'
    db = os.path.abspath(os.path.join(os.path.dirname(__file__), '../../globPersons.db'))
    
    global poolparty_structure
    
    poolparty_structure = pd.read_csv('source_material/poolparty_structure.csv')
    poolparty_index = poolparty_structure.set_index(poolparty_structure.columns[0])
    poolparty_structure = poolparty_index.to_dict('index')
    
    global Cochin_ID
    Cochin_ID = 'GLOB_299'
    
    global social_identity_dict
    
    global zotero_reconstruction_source
    zotero_reconstruction_source = 'https://www.zotero.org/groups/4678659/items/AWD4CT6L'

    social_identity_dict = identities_dict
    
    for file_name in os.listdir(source_folder):
        if file_name.endswith('.csv'):
            file_path = os.path.join(source_folder, file_name)
            census_list = process_census_year(file_path, poolparty_structure)
            census_list.update_db(db)
            
    #now process the inferred people and the relationships
    inferred_df = pd.read_csv("source_material/inferred_from_relations.csv")
    
    inferred_people = process_inferred(inferred_df)
    
    inferred_people.update_db(db)
    


# For every person, we can extract the following details:
# - Their place of residence, namely GLOB_299 (Cochin)
# - A gender
# 
# For all people we also have an appellation, but it is not always a name:
# - If the name column is empty, you can use the title column.
# 
# For some years, which include a social identity, we can add an identity based on the combination of social identity and gender:
# - E.g. if the social identity is 'Europese man met Europese Vrouw' and the gender is male, the identity is 'European'
# 
# Most people also have at least one 'qualiteijt'
# - We need to deduce from the standardized qualiteijt if it is a status or activity

# Almost all values were standardized, but 1700 had two qualities too damaged to link them to anything definitively. As such, those two activities are not included.

# All inferred people are treated as deceased husbands of the observed.

# In order to make it easier to add 'infer from relations', the following step was taking in Excel:
# - A column named 'scan' was added, using INDEX(MATCH) on the OBSERVATION_ID to add the source scan to each row.
# 
# There is one inferred person without an appellation, they are added without any appellations because empty values are filled in with -1, then filtered out.
# 
# At the end, we make a person whose only trait is the inverse relationship with this new person. This will automatically be added the the person with the same URI generated earlier.
# 
# All inferred people are treated as deceased partners, informing the beingDead event and the end date of the relationship.

# In[7]:


def process_inferred(df):
    #takes dataframe, returns personlist
    
    df.fillna({
        'Name': '-1',
        'Social Status 1 Standardized': '-1'
        }, inplace=True)
    
    df.rename(columns={'Social Status 1': 'social_status_1'}, inplace=True)
    df.rename(columns={'OBSERVATION ID': 'OBSERVATION_ID'}, inplace=True)
    df.rename(columns={'Social Status 1 Standardized': 'social_status_1_standardized'}, inplace=True)
    
    people = []
    
    for item in df.itertuples():
        uri = f"infer_cochincensus_{item.OBSERVATION_ID}"
        year = str(item.OBSERVATION_ID)[0:4]  
        ob_source = ob_source_dict[year]
        place_ob_source = item.Scan
        
        other_person = f"cochincensus_{item.OBSERVATION_ID}"
                
        activities = []
        appellations = []
        identities = []
        status = []
        relationships = []
        events = []
        
        if item.Name != '-1':
            appellations.append(gp.Appellation(
                appellation = item.Name,
                appellationType = grefs.pp_uri_name,
                observation_id = item.OBSERVATION_ID,
                reconstruction_id = f"recon_{uri}",
                annotationDate = year,
                observation_source = ob_source,
                location_in_observation_source = place_ob_source,
                reconstruction_source = zotero_reconstruction_source,
                location_in_reconstruction_source = item.OBSERVATION_ID
            ))
        
        if item.social_status_1_standardized != '-1':
            trait, subtype = lookup_quality_type(item.social_status_1_standardized, item.social_status_1)
            
            if trait == 'activeAs':
                activities.append(gp.ActiveAs(
                    activity = item.social_status_1_standardized,
                    activityType = subtype,
                    original_label = item.social_status_1,
                    observation_id = item.OBSERVATION_ID,
                    reconstruction_id = f"recon_{uri}",
                    annotationDate = year,
                    observation_source = ob_source,
                    location_in_observation_source = place_ob_source,
                    reconstruction_source = zotero_reconstruction_source,
                    location_in_reconstruction_source = item.OBSERVATION_ID
            ))
                
            elif trait == 'identity':
                identities.append(gp.Identity(
                    identity = item.social_status_1_standardized,
                    identityType = subtype,
                    original_label = item.social_status_1,
                    observation_id = item.OBSERVATION_ID,
                    reconstruction_id = f"recon_{uri}",
                    annotationDate = year,
                    observation_source = ob_source,
                    location_in_observation_source = place_ob_source,
                    reconstruction_source = zotero_reconstruction_source,
                    location_in_reconstruction_source = item.OBSERVATION_ID
            ))
                
            elif trait == 'status':
                status.append(gp.Status(
                    status = item.social_status_1_standardized,
                    statusType = subtype,
                    original_label = item.social_status_1,
                    observation_id = item.OBSERVATION_ID,
                    reconstruction_id = f"recon_{uri}",
                    annotationDate = year,
                    observation_source = ob_source,
                    location = Cochin_ID,
                    location_in_observation_source = place_ob_source,
                    reconstruction_source = zotero_reconstruction_source,
                    location_in_reconstruction_source = item.OBSERVATION_ID
            ))
            
        relationships.append(gp.Relation(
            relation = grefs.agrelon_uri_has_spouse,
            otherPerson = other_person,
            endDate_max = year,
            observation_id = item.OBSERVATION_ID,
            reconstruction_id = f"recon_{uri}",
            annotationDate = year,
            observation_source = ob_source,
            location_in_observation_source = place_ob_source,
            reconstruction_source = zotero_reconstruction_source,
            location_in_reconstruction_source = item.OBSERVATION_ID
        ))
        
        events.append(gp.Event(
            event = grefs.wiki_uri_being_dead,
            argument = grefs.wiki_argument_patient,
            startDate_max = year,
            
            observation_id = item.OBSERVATION_ID,
            reconstruction_id = f"recon_{uri}",
            annotationDate = year,
            observation_source = ob_source,
            location_in_observation_source = place_ob_source,
            reconstruction_source = zotero_reconstruction_source,
            location_in_reconstruction_source = item.OBSERVATION_ID
        ))
        
        people.append(gp.Person(
            URI = uri,
            active_as = activities,
            appellations = appellations,
            identities = identities,
            statuses = status,
            relations = relationships,
            events = events
        ))
        
        people.append(gp.Person(
            URI = other_person,
            relations = [gp.Relation(
            relation = grefs.agrelon_uri_has_spouse,
            otherPerson = uri,
            endDate_max = year,
            observation_id = item.OBSERVATION_ID,
            reconstruction_id = f"recon_{uri}",
            annotationDate = year,
            observation_source = ob_source,
            location_in_observation_source = place_ob_source,
            reconstruction_source = zotero_reconstruction_source,
            location_in_reconstruction_source = item.OBSERVATION_ID)]
        ))
        
    output = gp.PersonList(people)    
        
    return output


# In[15]:


def process_census_year(file_path, poolparty_structure):
    #takes a file path to a census year csv, returns a globpersons person list of that year
    df = pd.read_csv(file_path)
    df = clean_df(df)
    
    structured_info = []
    for row in df.itertuples():
        structured_info.append(structure_row(row))
        
    #continue turning into peoplelist
    people = []
    
    for item in structured_info:
        uri = f"cochincensus_{item['uri']}"
        
        appellations = []
        identities = []
        locrels = []   
        activities = []
        status = []
        
        appellations.append(gp.Appellation(
            appellation = item['appellation'],
            appellationType = item['appellationType'],
            observation_id = f"ob_{uri}",
            reconstruction_id = f"recon_{uri}",
            annotationDate = item['date'],
            observation_source = item['ob_source'],
            location_in_observation_source = item['ob_loc'],
            reconstruction_source = zotero_reconstruction_source,
            location_in_reconstruction_source = item['uri']
        ))
        
        
    
    #add gender
        identities.append(gp.Identity(
            identity = item['gender_uri'],
            identityType = grefs.pp_uri_assigned_gender,
            original_label = item['gender'],
            observation_id = f"ob_{uri}",
            reconstruction_id = f"recon_{uri}",
            annotationDate = item['date'],
            observation_source = item['ob_source'],
            location_in_observation_source = item['ob_loc'],
            reconstruction_source = zotero_reconstruction_source,
            location_in_reconstruction_source = item['uri']
        ))
        
    #add social identity, if there is one
        if item['identity'] != '-1':
            identities.append(gp.Identity(
                identity = item['identity'],
                identityType = grefs.pp_uri_ethnicity,
                original_label = item['identity_og_label'],
                observation_id = f"ob_{uri}",
                reconstruction_id = f"recon_{uri}",
                annotationDate = item['date'],
                observation_source = item['ob_source'],
                location_in_observation_source = item['ob_loc'],
                reconstruction_source = zotero_reconstruction_source,
                location_in_reconstruction_source = item['uri']
            ))
    
    #process social statuses
        for q in item['qualities']:
            match q['Quality_trait']:
                case 'status':
                    status.append(gp.Status(
                        status = q['Quality_uri'],
                        statusType = q['Quality_type'],
                        original_label = q['Quality_og_label'],
                        location = Cochin_ID,
                        observation_id = f"ob_{uri}",
                        reconstruction_id = f"recon_{uri}",
                        annotationDate = item['date'],
                        observation_source = item['ob_source'],
                        location_in_observation_source = item['ob_loc'],
                        reconstruction_source = zotero_reconstruction_source,
                        location_in_reconstruction_source = item['uri']
                    ))
                    
                case 'activeAs':
                    activities.append(gp.ActiveAs(
                        activity = q['Quality_uri'],
                        activityType = q['Quality_type'],
                        original_label = q['Quality_og_label'],
                        observation_id = f"ob_{uri}",
                        reconstruction_id = f"recon_{uri}",
                        annotationDate = item['date'],
                        observation_source = item['ob_source'],
                        location_in_observation_source = item['ob_loc'],
                        reconstruction_source = zotero_reconstruction_source,
                        location_in_reconstruction_source = item['uri']
                    ))
                    
                case 'ethrel':
                    identities.append(gp.Identity(
                        identity = q['Quality_uri'],
                        identityType = grefs.pp_uri_ethnicity,
                        original_label = q['Quality_og_label'],
                        observation_id = f"ob_{uri}",
                        reconstruction_id = f"recon_{uri}",
                        annotationDate = item['date'],
                        observation_source = item['ob_source'],
                        location_in_observation_source = item['ob_loc'],
                        reconstruction_source = zotero_reconstruction_source,
                        location_in_reconstruction_source = item['uri']
                    ))
    
    
    #add residency location to relation        
        locrels.append(gp.LocationRelation(
            locationRelation = grefs.pp_uri_place_of_residence,
            original_label = 'Place of Residence',
            location = item['place of residence'],
            observation_id = f"ob_{uri}",
            reconstruction_id = f"recon_{uri}",
            annotationDate = item['date'],
            observation_source = item['ob_source'],
            location_in_observation_source = item['ob_loc'],
            reconstruction_source = zotero_reconstruction_source,
            location_in_reconstruction_source = item['uri']
        ))
        
        people.append(gp.Person(
            URI = f"uri_{uri}",
            active_as = activities,
            appellations = appellations,
            identities = identities,
            statuses = status,
            location_relations = locrels
        ))
    
    x = gp.PersonList(people)
    
    return x


# In[18]:


def structure_row(row):
    #takes a df row tuple, outputs a dictionary
    output = {}
    
    output['uri'] = row.ID
    output['ob_source'] = ob_source_dict[str(row.year_of_census)]
    output['date'] = str(row.year_of_census)
    output['ob_loc'] = row.source_scan
    
    #find the appellation
    if row.Name != '-1':
        output['appellation'] = row.Name
        output['appellationType'] = grefs.pp_uri_name
    else:
        output['appellation'] = row.Title
        output['appellationType'] = grefs.pp_uri_description
        
    #structure the qualities as a list of dicts to loop through
    qualities = []
    
    #quality 1
    if row.social_status_1 != '-1':
        trait, subtype = lookup_quality_type(row.social_status_1_normal, row.social_status_1)
        
        quality = {}
        quality['Quality_og_label'] = row.social_status_1
        quality['Quality_uri'] = row.social_status_1_normal
        quality['Quality_type'] = subtype
        quality['Quality_trait'] = trait
        qualities.append(quality)
    
    #quality 2
    if row.social_status_2 != '-1':
        trait, subtype = lookup_quality_type(row.social_status_2_normal, row.social_status_2)
        
        quality = {}
        quality['Quality_og_label'] = row.social_status_2
        quality['Quality_uri'] = row.social_status_2_normal
        quality['Quality_type'] = subtype
        quality['Quality_trait'] = trait
        qualities.append(quality)
    
    #quality 3
    if row.social_status_3 != '-1':
        trait, subtype = lookup_quality_type(row.social_status_3_normal, row.social_status_3)
        
        quality = {}
        quality['Quality_og_label'] = row.social_status_3
        quality['Quality_uri'] = row.social_status_3_normal
        quality['Quality_type'] = subtype
        quality['Quality_trait'] = trait
        qualities.append(quality)
        
    output['qualities'] = qualities
    
    #place of residence
    output['place of residence'] = row.place_of_residence
    
    #gender
    output['gender'] = row.inferred_gender
    if row.inferred_gender == 'male':
        output['gender_uri'] = grefs.pp_uri_man
    else:
        output['gender_uri'] = grefs.pp_uri_woman
    
    #identity
    output['identity_og_label'] = row.social_identity
    output['identity'] = return_identity(row.inferred_gender, row.social_identity)
    
    return output


# The return identity function is very specific for the dataset and needs to be updated if additional values are added for social_identity. Specifically, the social identity dict needs to be updated. All identities from this function are treated as ethnicities by the main functions.

# In[5]:


def return_identity(gender, social_identity):
    if social_identity == '-1':
        output = '-1'
    else:
        output = social_identity_dict[social_identity][gender]
    return output


# We have created an easy way to classify the linked traits by making a CSV through:
# - exporting the status, occupations and identity subtrees of the GLOBALISE thesaurus
# - deleting everything except column A, B and C
# - deleting empty rows in column A
# - applying column B and C to all empty cells beneath it untill the next non empy cell comes
#     
# This results in a dataframe looking like:
# 
# | URI                                                                 | Type   | Subtype               |
# |----------------------------------------------------------------------|--------|---------------------|
# | https://digitaalerfgoed.poolparty.biz/globalise/1fe98665-06ad-4101-9564-c03d16b62406 | status | burgerlijk status  |
# | https://digitaalerfgoed.poolparty.biz/globalise/06559e60-ed5d-40eb-8693-5fd891d74de0 | status | burgerlijk status  |
# | https://digitaalerfgoed.poolparty.biz/globalise/f5f74f84-5ed3-491e-95b4-f1744388bb09 | status | rechterlijke status|
# 
# 

# In[19]:


def lookup_quality_type(pp_uri, label):
    #takes a poolparty uri, returns the trait type (activity, status, identity) and the subtype
    try:
        info = poolparty_structure[pp_uri]
    except KeyError:
        print(label)
        print(pp_uri)
        raise KeyError
    
    
    match info['subtype']:
        case 'Beroepen':
            subtype = grefs.pp_uri_occupation
            
        case 'burgerlijk status':
            subtype = grefs.pp_uri_burgerlijk_status
            
        case 'compagnie-status':
            subtype = grefs.pp_uri_company_status
            
        case 'juridische status':
            subtype = grefs.pp_uri_juridisch_status
            
        case 'politieke status':
            subtype = grefs.pp_uri_political_status
            
        case 'rechterlijke status':
            subtype = grefs.pp_uri_rechterlijk_status
            
        case 'vrijheidsstatus':
            subtype = grefs.pp_uri_freedom_status
            
        case 'https://digitaalerfgoed.poolparty.biz/globalise/8350c460-ad49-40c8-9e9e-987fb30ff176':        
            subtype = grefs.pp_uri_ethnicity
        
        case _:
            print(label)
            print(pp_uri)
    
    return info['trait'], subtype


# Columns that might include empty values are:
# - Name
# - Title
# - social statuses

# In[7]:


def clean_df(df):
    df.fillna({
    'Name': '-1',
    'Title': '-1',
    'Social Identity': '-1',
    'Social Status 1': '-1',
    'Social Status 1 Standardized': '-1',
    'Social Status 2': '-1',
    'Social Status 2 Standardized': '-1',
    'Social Status 3': '-1',
    'Social Status 3 Standardized': '-1'
    }, inplace=True)
    
    # Renamed columns year_of_census
    df.rename(columns={'Year of Census': 'year_of_census'}, inplace=True)

    # Renamed columns social_status_1
    df.rename(columns={'Social Status 1': 'social_status_1'}, inplace=True)

    # Renamed columns social_status_1_normal
    df.rename(columns={'Social Status 1 Standardized': 'social_status_1_normal'}, inplace=True)

    # Renamed columns social_status_2
    df.rename(columns={'Social Status 2': 'social_status_2'}, inplace=True)

    # Renamed columns social_status_2_normalized
    df.rename(columns={'Social Status 2 Standardized': 'social_status_2_normal'}, inplace=True)

    # Renamed columns social_status_3
    df.rename(columns={'Social Status 3': 'social_status_3'}, inplace=True)

    # Renamed columns social_status_3_normalized
    df.rename(columns={'Social Status 3 Standardized': 'social_status_3_normal'}, inplace=True)

    # Renamed columns social_identity
    df.rename(columns={'Social Identity': 'social_identity'}, inplace=True)

    # Renamed columns inferred_gender
    df.rename(columns={'Inferred Gender': 'inferred_gender'}, inplace=True)
    df.rename(columns={'Inferred gender': 'inferred_gender'}, inplace=True)

    # Renamed columns place_of_residence
    df.rename(columns={'Place of Residence': 'place_of_residence'}, inplace=True)

    # Renamed columns inventory_no
    df.rename(columns={'Source Inventory Number': 'inventory_no'}, inplace=True)

    # Renamed columns source_scan
    df.rename(columns={'Source Scan': 'source_scan'}, inplace=True)


    return df


# In[ ]:


if __name__ == "__main__":
    main()


# In[ ]:




