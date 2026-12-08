#!/usr/bin/env python
# coding: utf-8

# In[1]:


import sys
import os

# Get the parent directory
parent_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))

# Add the parent directory to sys.path
sys.path.append(parent_dir)

import pandas as pd
from tqdm import tqdm
from typing import Dict, Any, Optional
import globalise_persons as gp
import globalise_refs as grefs


# In[3]:


zotero_source = 'https://www.zotero.org/groups/4678659/items/3Y86C5R6'


# In[4]:


import logging

logging.basicConfig(
    filename="app.log",
    encoding="utf-8",
    filemode="a",
    format="{asctime} - {levelname} - {message}",
    style="{",
    datefmt="%Y-%m-%d %H:%M",
)


# Examining this dataset, we can tell we're missing a number of fields: namely, the temporal dimension of these names as far as they are known.

# In[5]:


#Make a shorter CSV for testing purposes
longdf = pd.read_csv('source_material/voc_person_contracts.csv')
# Changed person_cluster_row to dtype int
longdf['person_cluster_row'] = longdf['person_cluster_row'].fillna(0).astype('int')

# Changed person_cluster_id to dtype int
longdf['person_cluster_id'] = longdf['person_cluster_id'].fillna(0).astype('int')

from mitosheet.public.v3 import *; register_analysis("id-vejiruxivq");
# Filled NaN values in 1 columns in contractdf
longdf.fillna({'rank': 'na'}, inplace=True)
longdf['place_id'] = longdf['place_id'].fillna(0).astype('int')

longdf['disambiguated_person'] = longdf['disambiguated_person'].fillna(0).astype('int')

longdf['date_begin_contract'] = longdf['date_begin_contract'].fillna('-1')
longdf['date_end_contract'] = longdf['date_end_contract'].fillna('-1')

contractdf = longdf
#contractdf = longdf.head(1000)


# In[ ]:





# In[6]:


from mitosheet.public.v3 import *; register_analysis("id-rgvgphlcze");
# Changed disambiguated_person to dtype int
contractdf['disambiguated_person'] = contractdf['disambiguated_person'].fillna(0).astype('int')


# Based on the file above, the best candidate for 'firstAnnotation' would be 'date_begin_contract', the best candidate for 'lastAnnotation' would be 'date_end_contract'.

# In[7]:


def findinfo(vocop_id, frame): #takes ID and a DF as input, outputs a dictionary with person info
    frame = frame[frame['vocop_id'] == vocop_id]
    d = frame.to_dict(orient='records')
    return d[0]    


# In[8]:


def create_uri(vocop_id, infodict):
    #create an uri that tells us if a person is in here yet and also keeps the vocop-connection intact for now
    #check if person has a cluster
    if infodict['disambiguated_person'] == 1:
        uri = 'vocop_cluster_' + str(infodict['person_cluster_id'])
    else:
        uri = 'vocop_' + str(infodict['vocop_id'])
    return uri


# In[13]:


def gothroughall(peoplelist, frame):
    people = []
    indicators_of_endcontract = ['Woman', 'Deserted', 'Missing', 'Dismissal', 'Repatriated', 'Unfit to work', 'Repatriated']
    indicators_of_death = ['Murdered', 'Death penalty', 'Deceased']
    #loop through list of people
    for person in tqdm(peoplelist):
        infodict = findinfo(person, frame)
        uri = create_uri(person, infodict)
        observation_uri = f"vocop_obs_{infodict['vocop_id']}"
        
        if infodict['disambiguated_person'] == 1:
            recon_id = infodict['person_cluster_id']
            external_refs = [gp.ExternalReference(
                URI = uri,
                reconstruction_id = recon_id,
                external_db_name = zotero_source,
                external_id = recon_id,
                external_id_type = grefs.ref_type_cluster
            )]
            
        else:
            recon_id = None
            external_refs = []
             
        #add names
        appellations = []
        #add original name
        if type(infodict['full_name']) == str:
            try:
                appellations.append(gp.Appellation(
                    appellation = infodict['full_name'], #app_str
                    annotationDate = infodict['date_begin_contract'],
                    appellationType = grefs.pp_uri_name,
                    reconstruction_source = zotero_source,
                    reconstruction_id = recon_id,
                    location_in_reconstruction_source = infodict['vocop_id'],
                    observation_source = infodict['scan_permalink'],
                    observation_id = observation_uri))

            except ValueError:
                logging.warning(f'No annotation date for appellation of {uri}')

        #add normalized name
        if type(infodict['full_name_normalized']) == str:
            try:
                appellations.append(gp.Appellation(
                    appellation = infodict['full_name_normalized'], #app_str
                    annotationDate = infodict['date_begin_contract'],
                    appellationType = grefs.pp_uri_normalized_name,
                    reconstruction_source = zotero_source,
                    reconstruction_id = recon_id,
                    location_in_reconstruction_source = infodict['vocop_id'],
                    observation_source = infodict['scan_permalink'],
                    observation_id = observation_uri))
                
            except ValueError:
                logging.warning(f'No annotation date for full_name_normalized of {uri}')
                        
        # add place of origin  
        location_relations = []
        if type(infodict['place_id']) != float:
            try:
                location_relations.append(gp.LocationRelation(
                    locationRelation = grefs.pp_uri_place_of_origin,
                    annotationDate = infodict['date_begin_contract'],
                    location = infodict['place_id'],
                    location_original = infodict['place_of_origin'],
                    original_label = 'place_of_origin',
                    reconstruction_source = zotero_source,
                    reconstruction_id = recon_id,
                    location_in_reconstruction_source = infodict['vocop_id'],
                    observation_source = infodict['scan_permalink'],
                    observation_id = observation_uri))
                
            except ValueError:
                logging.warning(f'No annotation date for place of origin of {uri}')
                
                      
        # add profession
        activities = []
        
        except_ranks = ['(unknown)', '(other)', '(all occupations)', 'na']
        
        if infodict['rank'] not in except_ranks:

            try:
                activities.append(gp.ActiveAs(
                    activity = infodict['rank'], #gets replaced by a subsequent script, which is why this deviates from the norm
                    activityType = grefs.pp_uri_occupation,
                    employer = grefs.org_uri_VOC,
                    annotationDate = infodict['date_begin_contract'],
                    startDate = infodict['date_begin_contract'],
                    original_label = infodict['rank'],
                    reconstruction_source = zotero_source,
                    reconstruction_id = recon_id,
                    location_in_reconstruction_source = infodict['vocop_id'],
                    observation_source = infodict['scan_permalink'],
                    observation_id = observation_uri))

            except ValueError:
                logging.warning(f'No annotation date for function of {uri}')

            try:
                activities.append(gp.ActiveAs(
                    activity = grefs.pp_uri_contractual_employee, #gets replaced by a subsequent script, which is why this deviates from the norm
                    activityType = grefs.pp_uri_occupation,
                    employer = grefs.org_uri_VOC,
                    annotationDate = infodict['date_begin_contract'],
                    startDate = infodict['date_begin_contract'],
                    endDate = infodict['date_end_contract'],
                    original_label = infodict['rank'],
                    reconstruction_source = zotero_source,
                    reconstruction_id = recon_id,
                    location_in_reconstruction_source = infodict['vocop_id'],
                    observation_source = infodict['scan_permalink'],
                    observation_id = observation_uri))

            except ValueError:
                logging.warning('could not add ' + str(infodict['date_begin_contract']) + ' or ' + str(infodict['date_end_contract']))
            
        #add gender if known
        identifiedAs = []
        if infodict['reason_end_contract'] == 'Woman':
            #add gender assigned at birth
            try:
                identifiedAs.append(gp.Identity(
                    identity = grefs.pp_uri_woman,
                    identityType = grefs.pp_uri_assigned_gender,
                    annotationDate = infodict['date_end_contract'],
                    original_label = 'Woman',
                    reconstruction_source = zotero_source,
                    reconstruction_id = recon_id,
                    location_in_reconstruction_source = infodict['vocop_id'],
                    observation_source = infodict['scan_permalink'],
                    observation_id = observation_uri))
                    

                identifiedAs.append(gp.Identity(
                    identity = grefs.pp_uri_man,
                    identityType = grefs.pp_uri_expressed_gender,
                    annotationDate = infodict['date_end_contract'],
                    reconstruction_source = zotero_source,
                    reconstruction_id = recon_id,
                    location_in_reconstruction_source = infodict['vocop_id'],
                    observation_source = infodict['scan_permalink'],
                    observation_id = observation_uri))

            except ValueError:
                logging.warning(f'No annotation date for identity woman of {uri}')
        
        #add free citizenship if known
        status = []
        try:
            if infodict['reason_end_contract'] == 'Free citizen':
                status.append(gp.Status(
                    status = grefs.pp_uri_free_person,
                    annotationDate = infodict['date_end_contract'],
                    startDate = infodict['date_end_contract'],
                    original_label = 'Free citizen',
                    reconstruction_source = zotero_source,
                    reconstruction_id = recon_id,
                    location_in_reconstruction_source = infodict['vocop_id'],
                    observation_source = infodict['scan_permalink'],
                    location = infodict['location_end_contract'],
                    location_original = infodict['location_end_contract'],
                    observation_id = observation_uri))

        except ValueError:
            logging.warning(f'Found a NaN in status of {uri}')

        #add new activeAs if known
        #if infodict['reason_end_contract'] == 'to regiment':
            ...
            
        #if infodict['reason_end_contract'] == 'To a private ship':
            ...
            
        #if infodict['reason_end_contract'] == 'To a man of war':
            ...
        
        #check if DOD is known and add it as an event
        events = []
        
        if infodict['reason_end_contract'] in indicators_of_death:
            try:
                events.append(gp.Event(
                    event = grefs.wiki_uri_being_dead,
                    argument = grefs.wiki_argument_patient,
                    annotationDate = infodict['date_end_contract'],
                    startDate = infodict['date_end_contract'],
                    original_label = infodict['reason_end_contract'],
                    reconstruction_source = zotero_source,
                    reconstruction_id = recon_id,
                    location_in_reconstruction_source = infodict['vocop_id'],
                    observation_source = infodict['scan_permalink'],
                    location = infodict['location_end_contract'],
                    location_original = infodict['location_end_contract'],
                    observation_id = observation_uri))
                     
            except TypeError:
                logging.warning(str(infodict['date_end_contract']) + ' cannot be added as DOD for URI ' + uri)
                
            except ValueError:
                logging.warning('could not add' + str(infodict['date_begin_contract']) + ' or ' + str(infodict['date_end_contract']))
                

        #add person to list
        people.append(gp.Person(URI = uri,
                                  appellations = appellations,
                                  active_as = activities,
                                  identities = identifiedAs,
                                  statuses = status,
                                  location_relations = location_relations,
                                    events = events,
                               external_references = external_refs))
        
          
        
                        
    return people


# In[ ]:





# In[ ]:





# In[14]:


list_of_id = contractdf['vocop_id'].values.tolist()
peoplelist = gp.PersonList(gothroughall(list_of_id, contractdf))


# In[ ]:





# In[15]:


#write it all into excel
peoplelist.to_csv()


# We'll also process some of the 'reasons for end of contract', namely:
# 
# Indications of date of death (include when creating person object):
# - Death
# - Murdered
# - Death penalty
# 
# Indications of end of employment (include when creating activeAs object):      
# QUESTION: We know this is an indication of the end of their employment by the VOC. However, should we add this to the initial activeAs? After all, that would imply they kept the originally mentioned function all the way to the end. Should it be a seperate activeAs, that has no function (or just 'employee') with the end and startdates from the contract?
# 
# For now, I've chosen to add a seperate activity to those with a contract with the VOC: ContractualEmployee
# 
# - Dismissal
# - Unfit to work
# - Repatriated
# - Deserted
# - Missing
# - Shipwrecked
# - Absent upon departure
# - Free citizen
# - To private ship
# - Woman
# 
# Indication of 'vrijburger' status (include as new datapoint, Status):
# - Free citizen
# 
# Indication of new activeAs (include as new datapoint, ActiveAs):
# - To man of war
# - To regiment
# 
# Wat is de historische context daarvan?
# 
# Indication of gender (include as new datapoint, identifiedAs):
# - Woman
# 
# Indication of performed gender (include as new datapoint, identifiedAs):
# - Woman

# In[ ]:


#update the database
#peoplelist.update_db('globPersons.db')

