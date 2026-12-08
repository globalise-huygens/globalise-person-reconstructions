#!/usr/bin/env python
# coding: utf-8

# In[1]:


import sys
import os

# Get the parent directory
parent_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))

# Add the parent directory to sys.path
sys.path.append(parent_dir)

#change this to work remotely
import globalise_persons as gp
import globalise_refs as grefs

import pandas as pd
from fuzzywuzzy import fuzz
from tqdm.notebook import tqdm
import json
from rdflib import Graph

from mitosheet.public.v3 import *


# In[6]:


#define values here
uri_prefix = 'TEPC_MOOC8'
dataset_location = 'GLOB_479' #cape of good hope
name_uri = grefs.pp_uri_name
source = 'https://www.zotero.org/groups/4678659/items/H433UPW7'
observation_source_uri = 'https://www.zotero.org/groups/4678659/items/4M4YSCB8'
being_dead_uri = grefs.wiki_uri_being_dead
deceased_label = 'deceased'
foafknows = grefs.foaf_uri_knows
enslaved_by_uri = grefs.pp_uri_relation_owned_by
enslaved_status = grefs.pp_uri_status_enslaved
enslaver_of_uri = grefs.pp_uri_relation_owns
freedom_status = grefs.pp_uri_freedom_status
toponym_refers_to = grefs.pp_uri_toponym_refers_to


# for clean up, we need to do the following:
# <ol>
# <li>fill the NaN values in Document Date, Enslaved By and Toponym with '-1'</li>
# <li>remove rows:</li>
#     <ul>
# <li>that do not have an appellation in them (Unknown Name column == True)</li>
# <li>that do not have a document date (Document date column == '-1')</li>
#     </ul>
#     </ol>
#   
# the result is that some of the links in the Enslaved By column, which refered to unnamed people, do not work any more. We will need to check these against the remaining ID's before we add them.  

# In[3]:


def main():
    df = pd.read_csv('source/Overview of people in the TEPC Inventories (1673-1844).csv')
    toponym_map = pd.read_csv('source/toponym_mapping.csv')
    global toponym_dict
    toponym_dict = dict(zip(toponym_map['Toponym'], toponym_map['Places ID']))
    
    #datasheet cleanup
    # Filled NaN values in 1 columns in df
    df.fillna({'Enslaved By': '-1'}, inplace=True)

    # Filled NaN values in 1 columns in df
    df.fillna({'Toponym': '-1'}, inplace=True)

    # Filled NaN values in 1 columns in df
    df.fillna({'Document date': '-1'}, inplace=True)

    # Filtered Document date
    df = df[df['Document date'] != '-1']

    # Filtered Unknown Name
    df = df[df['Is this person unnamed?'] == False]

    id_list = df.Person_Observation_ID.values.tolist()
    
    people = []
    
    for person_id in id_list:
        people.append(process_person(person_id, df, id_list))
    
    #make list into a list object
    list_of_people = gp.PersonList(people)
    
    #export to csv
    list_of_people.to_csv()
    
    #ingest into database
    db = os.path.abspath(os.path.join(os.path.dirname(__file__), '../../globPersons.db'))
    list_of_people.update_db(db)


# In[4]:


def find_info(identifier, frame): #takes ID and a DF as input, outputs a dictionary with person info
    frame = frame[frame['Person_Observation_ID'] == identifier]
    d = frame.to_dict(orient='records')
    return d[0]


# In[5]:


def find_partner(source, role, frame):
    if role == 'enslaved':
        return None
    
    if role == 'deceased':
        frame = frame[frame['Source'] == source]
        frame = frame[frame['Role'] == 'undefined partner of deceased']
        d = frame.to_dict(orient='records')
        
    if role == 'undefined partner of deceased':
        frame = frame[frame['Source'] == source]
        frame = frame[frame['Role'] == 'deceased']
        d = frame.to_dict(orient='records')
        
    try:
        return d[0]['Person_Observation_ID']
    except IndexError:
        return None


# In[6]:


def return_enslaved(source, frame, idlist):
    #met check of ze er nog in zitten
    frame = frame[frame['Source'] == source]
    frame = frame[frame['Role'] == 'enslaved']
    ids = frame['Person_Observation_ID'].unique()
    ids = ids.tolist()
    
    output = []
    
    for i in ids:
        if i in idlist:
            output.append(i)
    
    return output
    
    
def return_enslavers(enslavedby, idlist):
    if ';' in enslavedby:
        ids = enslavedby.split(';')
    else:
        ids = [enslavedby]

    output = []
    for i in ids:
        if int(i) in idlist:
            output.append(i)

    return output


# In[7]:


def process_person(person_id, df, id_list):
    #returns a Person object
    
    info = find_info(person_id, df)
    
    uri = uri_prefix + str(person_id)
    date = info['Document date']
    location_in_source = info['Source']
    
    appellations = []
    
    appellations.append(gp.Appellation(appellation = str(info['Person Name / Description']),
                                       appellationType = name_uri,
                                       toponym = toponym_dict[info['Toponym'].lower()],
                                       observation_id = 'ob_'+location_in_source,
                                       annotationDate = date,
                                       reconstruction_source = source,
                                       location_in_reconstruction_source = str(info['Person_Observation_ID']),
                                       observation_source = observation_source_uri,
                                       location_in_observation_source = location_in_source)) #location
    
    events = []
    
    events.append(gp.Event(original_label = deceased_label,
                           event = being_dead_uri,
                           argument = grefs.wiki_argument_patient,
                           observation_id = 'ob_'+location_in_source,
                           annotationDate = date,
                           reconstruction_source = source,
                           location_in_reconstruction_source = str(info['Person_Observation_ID']),
                           observation_source = observation_source_uri,
                           location_in_observation_source = location_in_source))
    
    
    #see if there was a partner
    relationships = []
    status = []
    
    partner_id = find_partner(info['Source'], info['Role'], df)
    
    if partner_id:
        relationships.append(gp.Relation(
                            original_label = 'partner',
                            relation = foafknows,
                            otherPerson = uri_prefix+str(partner_id),
                            observation_id = 'ob_'+location_in_source,
                            annotationDate = date,
                            reconstruction_source = source,
                            location_in_reconstruction_source = str(info['Person_Observation_ID']),
                            observation_source = observation_source_uri,
                            location_in_observation_source = location_in_source))

        
    if info['Enslaved By'] == '-1':
        #look for those they enslaved
        enslaved = return_enslaved(info['Source'], df, id_list)
        for e in enslaved:
            relationships.append(gp.Relation(
                            relation = enslaver_of_uri,
                            otherPerson = uri_prefix+str(e),
                            observation_id = 'ob_'+location_in_source,
                            annotationDate = date,
                            reconstruction_source = source,
                            location_in_reconstruction_source = str(info['Person_Observation_ID']),
                            observation_source = observation_source_uri,
                            location_in_observation_source = location_in_source))
        
    elif info['Enslaved By'] != '-1':
        #add status of enslaved
        status.append(gp.Status(status = enslaved_status,
                                original_label = 'Enslaved',
                                statusType = freedom_status,
                                location = dataset_location,
                            observation_id = 'ob_'+location_in_source,
                            annotationDate = date,
                            reconstruction_source = source,
                            location_in_reconstruction_source = str(info['Person_Observation_ID']),
                            observation_source = observation_source_uri,
                            location_in_observation_source = location_in_source))
        
        
        #add enslavers
        enslavers = return_enslavers(info['Enslaved By'], id_list)
        
        for e in enslavers:
            relationships.append(gp.Relation(
                            original_label = 'Enslaved By',
                            relation = enslaved_by_uri,
                            otherPerson = uri_prefix+str(e),
                            observation_id = 'ob_'+location_in_source,
                            annotationDate = date,
                            reconstruction_source = source,
                            location_in_reconstruction_source = str(info['Person_Observation_ID']),
                            observation_source = observation_source_uri,
                            location_in_observation_source = location_in_source
            ))
                                 
    return gp.Person(URI = uri,
                    appellations = appellations,
                    statuses = status,
                    relations = relationships,
                    events = events)        


# In[8]:


if __name__ == "__main__":
    main()

