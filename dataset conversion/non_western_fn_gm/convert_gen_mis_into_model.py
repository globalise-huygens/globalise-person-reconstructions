#!/usr/bin/env python
# coding: utf-8

# In[16]:


import os
import pandas as pd
from typing import Dict, Any, Optional, List, Set
import rdflib
from mitosheet import to_int_series
import sys

# Get the parent directory
parent_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))

# Add the parent directory to sys.path
sys.path.append(parent_dir)

import globalise_persons as gp
import globalise_refs as grefs

global zotero_source
zotero_source = "https://www.zotero.org/groups/4678659/items/WZRPG2FA"


# This dataset largely follows the GLOBALISE person template, so we can take the convert_template_to_df() function as a base to transform this data. However, the data does not have specific types for the appellations, activities etc. As such, the following rules were followed to assign type:
# 
# - All appellations were just assigned the normal 'name' type. Although there are definitely regnal names etc. among them, it was difficult to identify without revisiting the source.
# - If the activity appears in the 'ruler' subtree of the GLOBALISE Occupation Thesaurus, the activityType 'Governing a polity' was chosen. Otherwise, it has defaulted to 'occupation'.
# - Status was not given a type.
# - Identity was not given a type.
# - All events were given the 'patient' argument.

# In[13]:


def main():
    #set db
    db = os.path.abspath(os.path.join(os.path.dirname(__file__), '../../globPersons.db'))
    
    #import relevant dataframes
    df_observations = pd.read_csv("source_material/GLOBALISE - Non-Western people described in the General Missive footnotes - observations.csv")
    df_people = pd.read_csv("source_material/GLOBALISE - Non-Western people described in the General Missive footnotes - people.csv")
    
    #clean the observations sheet
    df_observations = clean_observations(df_observations)
    
    heerser_uri_list = extract_uris_from_ttl_rdflib('source_material/pp_subtree_heerser.ttl')
    
    #loop through URI's
    x = gp.PersonList(convert_df_to_peoplelist(df_observations, df_people, heerser_uri_list))
    
    x.update_db(db)
    x.to_csv()


# As with any dataset imported from a CSV, there is some cleaning of NaN values to do. Additionally, all date values are years, that can be converted to INT to make sure they are not accidentally floats or strings.

# In[35]:


def clean_observations(df_observations):
    # Fill NaN values in in df_observations with -1
    df_observations.fillna({'Otherperson': '-1'}, inplace=True)
    df_observations.fillna({'PP link': '-1'}, inplace=True)
    df_observations.fillna({'Location': '-1'}, inplace=True)
    df_observations.fillna({'Earliest Startdate': '-1'}, inplace=True)
    df_observations.fillna({'Latest Startdate': '-1'}, inplace=True)
    df_observations.fillna({'Earliest Enddate': '-1'}, inplace=True)
    df_observations.fillna({'Latest Enddate': '-1'}, inplace=True)
    df_observations.fillna({'Earliest Startdate': '-1'}, inplace=True)
    df_observations.fillna({'Annotationdate': '-1'}, inplace=True)
    df_observations.fillna({'Earliest Startdate': '-1'}, inplace=True)
    df_observations.fillna({'Employer': '-1'}, inplace=True)

    # Changed dtype of date columns to int
    df_observations['Earliest Startdate'] = to_int_series(df_observations['Earliest Startdate'])
    df_observations['Latest Startdate'] = to_int_series(df_observations['Latest Startdate'])
    df_observations['Earliest Enddate'] = to_int_series(df_observations['Earliest Enddate'])
    df_observations['Latest Enddate'] = to_int_series(df_observations['Latest Enddate'])
    df_observations['Annotationdate'] = to_int_series(df_observations['Annotationdate'])
    
    #change datatype to str
    df_observations['Earliest Startdate'] = df_observations['Earliest Startdate'].astype('str')
    df_observations['Latest Startdate'] = df_observations['Latest Startdate'].astype('str')
    df_observations['Earliest Enddate'] = df_observations['Earliest Enddate'].astype('str')
    df_observations['Latest Enddate'] = df_observations['Latest Enddate'].astype('str')
    df_observations['Annotationdate'] = df_observations['Annotationdate'].astype('str')
    
    return df_observations


# In[37]:


def convert_df_to_peoplelist(input_df, df_id, heerser_uri_list):
    
    people = []
    
    person_uris = list(set(df_id['URI'].tolist()))
    for uri in person_uris:
        
        appellations = []
        activeAs = []
        statuses = []
        identities = []
        events = []
        locationRelations = []
        relationships = []
        
        #filter to the details of a single person
        temp_df = input_df[input_df['Person URI'] == uri]
        
        #go through every row and process it depending on its indicated trait table
        for index, row in temp_df.iterrows():
            # match case
            match row['Trait-table']:
                # pattern 1
                case "extraAppellation":
                    appellations.append(gp.Appellation(
                        observation_id = row['Observation_ID'],
                        reconstruction_id = row['Person URI'],
                        observation_source = row['Source'],
                        location_in_observation_source = row['Place in Source'],
                        appellation = row['Observation'],
                        annotationDate = row['Annotationdate'],
                        startDate_min = row['Earliest Startdate'],
                        startDate_max = row['Latest Startdate'],
                        endDate_min = row['Earliest Enddate'],
                        endDate_max = row['Latest Enddate'],
                        appellationType = grefs.pp_uri_name,
                        reconstruction_source = zotero_source,
                        location_in_reconstruction_source = row['Observation_ID']))
                    
                    
                case "appellation":
                    appellations.append(gp.Appellation(
                        observation_id = row['Observation_ID'],
                        reconstruction_id = row['Person URI'],
                        observation_source = row['Source'],
                        location_in_observation_source = row['Place in Source'],
                        appellation = grefs.pp_uri_name,
                        annotationDate = row['Annotationdate'],
                        startDate_min = row['Earliest Startdate'],
                        startDate_max = row['Latest Startdate'],
                        endDate_min = row['Earliest Enddate'],
                        endDate_max = row['Latest Enddate'],
                        appellationType = grefs.pp_uri_name,
                        reconstruction_source = zotero_source,
                        location_in_reconstruction_source = row['Observation_ID']))
                    
                # pattern 2
                case "activeAs":
                    if row['PP link'] in heerser_uri_list:
                            activeAs.append(gp.ActiveAs(
                            observation_id = row['Observation_ID'],
                            reconstruction_id = row['Person URI'],
                            observation_source = row['Source'],
                            location_in_observation_source = row['Place in Source'],
                            activity = row['PP link'],
                            original_label = row['Observation'],
                            annotationDate = row['Annotationdate'],
                            startDate_min = row['Earliest Startdate'],
                            startDate_max = row['Latest Startdate'],
                            endDate_min = row['Earliest Enddate'],
                            endDate_max = row['Latest Enddate'],
                            activityType = grefs.pp_uri_governing_polity,
                            reconstruction_source = zotero_source,
                            location_in_reconstruction_source = row['Observation_ID'],
                            employer = row['Employer'],
                            location = row['Location']
                        ))
                    else:
                        activeAs.append(gp.ActiveAs(
                            observation_id = row['Observation_ID'],
                            reconstruction_id = row['Person URI'],
                            observation_source = row['Source'],
                            location_in_observation_source = row['Place in Source'],
                            activity = row['PP link'],
                            original_label = row['Observation'],
                            annotationDate = row['Annotationdate'],
                            startDate_min = row['Earliest Startdate'],
                            startDate_max = row['Latest Startdate'],
                            endDate_min = row['Earliest Enddate'],
                            endDate_max = row['Latest Enddate'],
                            activityType = grefs.pp_uri_occupation,
                            reconstruction_source = zotero_source,
                            location_in_reconstruction_source = row['Observation_ID'],
                            employer = row['Employer'],
                            location = row['Location']
                        ))
                # pattern 3
                case "status":
                    statuses.append(gp.Status(
                        observation_id = row['Observation_ID'],
                        reconstruction_id = row['Person URI'],
                        observation_source = row['Source'],
                        location_in_observation_source = row['Place in Source'],
                        status = row['PP link'],
                        original_label = row['Observation'],
                        annotationDate = row['Annotationdate'],
                        startDate_min = row['Earliest Startdate'],
                        startDate_max = row['Latest Startdate'],
                        endDate_min = row['Earliest Enddate'],
                        endDate_max = row['Latest Enddate'],
                        reconstruction_source = zotero_source,
                        location_in_reconstruction_source = row['Observation_ID'],
                        location = row['Location']
                    ))
                case "identity":
                    identities.append(gp.Identity(
                        observation_id = row['Observation_ID'],
                        reconstruction_id = row['Person URI'],
                        observation_source = row['Source'],
                        location_in_observation_source = row['Place in Source'],
                        identity = row['PP link'],
                        original_label = row['Observation'],
                        annotationDate = row['Annotationdate'],
                        startDate_min = row['Earliest Startdate'],
                        startDate_max = row['Latest Startdate'],
                        endDate_min = row['Earliest Enddate'],
                        endDate_max = row['Latest Enddate'],
                        reconstruction_source = zotero_source,
                        location_in_reconstruction_source = row['Observation_ID'],
                        location = row['Location']
                    ))
                case "event":
                    events.append(gp.Event(
                        observation_id = row['Observation_ID'],
                        reconstruction_id = row['Person URI'],
                        observation_source = row['Source'],
                        location_in_observation_source = row['Place in Source'],
                        event = row['PP link'],
                        original_label = row['Observation'],
                        annotationDate = row['Annotationdate'],
                        startDate_min = row['Earliest Startdate'],
                        startDate_max = row['Latest Startdate'],
                        endDate_min = row['Earliest Enddate'],
                        endDate_max = row['Latest Enddate'],
                        argument = grefs.wiki_argument_patient,
                        reconstruction_source = zotero_source,
                        location_in_reconstruction_source = row['Observation_ID'],
                        location = row['Location']

                    ))
                case "locationRelation":
                    locationRelations.append(gp.Location_Relation(
                        observation_id = row['Observation_ID'],
                        reconstruction_id = row['Person URI'],
                        observation_source = row['Source'],
                        location_in_observation_source = row['Place in Source'],
                        locationRelation = row['PP link'],
                        original_label = row['Observation'],
                        annotationDate = row['Annotationdate'],
                        startDate_min = row['Earliest Startdate'],
                        startDate_max = row['Latest Startdate'],
                        endDate_min = row['Earliest Enddate'],
                        endDate_max = row['Latest Enddate'],
                        reconstruction_source = zotero_source,
                        location_in_reconstruction_source = row['Observation_ID'],
                        location = row['Location']
                    ))
                    
                case "relationship":
                    relationships.append(gp.Relation(
                        observation_id = row['Observation_ID'],
                        reconstruction_id = row['Person URI'],
                        observation_source = row['Source'],
                        location_in_observation_source = row['Place in Source'],
                        relation = row['PP link'],
                        original_label = row['Observation'],
                        annotationDate = row['Annotationdate'],
                        startDate_min = row['Earliest Startdate'],
                        startDate_max = row['Latest Startdate'],
                        endDate_min = row['Earliest Enddate'],
                        endDate_max = row['Latest Enddate'],
                        reconstruction_source = zotero_source,
                        location_in_reconstruction_source = row['Observation_ID'],
                        otherPerson = row['Otherperson']
                    ))
                # if none of the above:
                case _:
                    print(f"person with uri {uri} has a row with no valid trait table")
                    
        #now add the person
        people.append(gp.Person(URI = uri,
                                  appellations = appellations,
                                  active_as = activeAs,
                                  identities = identities,
                                  statuses = statuses,
                                  relations = relationships,
                                  location_relations = locationRelations,
                                  events = events))
        
    return people             


# In[3]:


def extract_uris_from_ttl_rdflib(file_path: str) -> List[str]:
    """
    Extract URIs from a TTL file using rdflib for proper RDF parsing.
    This method is more accurate and handles RDF semantics correctly.
    Requires: pip install rdflib
    """
    uris = set()
    
    try:
        # Create a new graph
        graph = rdflib.Graph()
        
        # Parse the TTL file
        graph.parse(file_path, format='turtle')
        
        # Extract all subjects, predicates, and objects that are URIs
        for subject, predicate, obj in graph:
            if isinstance(subject, rdflib.URIRef):
                uris.add(str(subject))
            if isinstance(predicate, rdflib.URIRef):
                uris.add(str(predicate))
            if isinstance(obj, rdflib.URIRef):
                uris.add(str(obj))
    
    except FileNotFoundError:
        print(f"File {file_path} not found.")
        return []
    except Exception as e:
        print(f"Error parsing TTL file: {e}")
        return []
    
    return sorted(list(uris))


# In[3]:


if __name__ == '__main__':
    main()

