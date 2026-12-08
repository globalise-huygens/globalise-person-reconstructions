#!/usr/bin/env python
# coding: utf-8

# In[1]:


import sys
import os
import pandas as pd
from typing import Dict, Any, Optional

# Get the parent directory
parent_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))

# Add the parent directory to sys.path
sys.path.append(parent_dir)

import globalise_persons as gp
import globalise_refs as grefs


# In[48]:


def main():
    source_folder = 'source_material'
    db = os.path.abspath(os.path.join(os.path.dirname(__file__), '../../globPersons.db'))
    
    #read the df and the df_id sheets
    df = pd.read_csv('source_material/Madison Japanese People.csv', encoding='UTF-8')
    df_id = pd.read_csv('source_material/df_id.csv', names=['id', 'shorthand'], header=None, encoding='UTF-8')

    #clean the df
    df = clean_df(df)

    #build a linkset for the shorthand
    shorthand_linkset = build_shorthand_linkset(df_id)

    #convert the dataframe to a peoplelist
    x = gp.PersonList(convert_df_to_peoplelist(df, df_id))

    #update the database with said peoplelist
    #x.update_db(db)
    x.to_csv()
        
    print('ingested all template based datasets in source material folder')


# In[19]:


replacement_dict = {
    "name" : grefs.pp_uri_name,
    "occupation": grefs.pp_uri_occupation
}


# In[20]:


def replace_column_values(df: pd.DataFrame, 
                         column: str, 
                         replacement_dict: Dict[Any, Any], 
                         inplace: bool = False,
                         missing_action: str = 'keep') -> Optional[pd.DataFrame]:
    """
    Replace values in a pandas DataFrame column based on a dictionary mapping.
    
    Parameters:
    -----------
    df : pd.DataFrame
        The DataFrame to modify
    column : str
        Name of the column to replace values in
    replacement_dict : Dict[Any, Any]
        Dictionary mapping old values to new values
    inplace : bool, default False
        If True, modify the DataFrame in place. If False, return a copy.
    missing_action : str, default 'keep'
        How to handle values not in the replacement dictionary:
        - 'keep': Keep original values (default)
        - 'nan': Replace with NaN
        - 'error': Raise an error
    
    Returns:
    --------
    pd.DataFrame or None
        Modified DataFrame if inplace=False, None if inplace=True
        
    Raises:
    -------
    ValueError
        If column doesn't exist or missing_action is 'error' and unmapped values exist
    """
    
    # Check if column exists
    if column not in df.columns:
        raise ValueError(f"Column '{column}' not found in DataFrame")
    
    # Work on copy unless inplace=True
    if inplace:
        target_df = df
    else:
        target_df = df.copy()
    
    # Handle different missing_action options
    if missing_action == 'keep':
        # Use pandas .map() with default to original value
        target_df[column] = target_df[column].map(replacement_dict).fillna(target_df[column])
    elif missing_action == 'nan':
        # Use pandas .map() which returns NaN for unmapped values
        target_df[column] = target_df[column].map(replacement_dict)
    elif missing_action == 'error':
        # Check if all values can be mapped
        unmapped_values = set(target_df[column].dropna().unique()) - set(replacement_dict.keys())
        if unmapped_values:
            raise ValueError(f"Unmapped values found in column '{column}': {unmapped_values}")
        target_df[column] = target_df[column].map(replacement_dict)
    else:
        raise ValueError("missing_action must be 'keep', 'nan', or 'error'")
    
    if not inplace:
        return target_df


# In[25]:


def clean_df(df):
    fill_values = {
        'otherPerson': '-1',
        'PP Link': '-1',
        'Location': '-1',
        'Startdate': '-1',
        'Enddate': '-1',
        'Employer': '-1',
        'Type': '-1',
        'Trait-table': '-1'
    }
    df.fillna(fill_values, inplace=True)

    def clean_date(value):
        if value == '-1':
            return value
        if isinstance(value, float) and value.is_integer():
            return str(int(value))  # Convert 1701.0 → '1701'
        return str(value)  # Keep string-like dates like '01-05-1701' untouched

    df['Startdate'] = df['Startdate'].apply(clean_date)
    df['Enddate'] = df['Enddate'].apply(clean_date)
    
    df['annotationDate'] = df['annotationDate'].astype(int)
    df['annotationDate'] = df['annotationDate'].astype(str)
    df['place_in_source'] = df['place_in_source'].astype(str)
    

    output = replace_column_values(df, 'Trait-table', replacement_dict)

    return output


# In[22]:


def build_shorthand_linkset(df_id):
    output = {}
    for index, row in df_id.iterrows():
        output[row["shorthand"]] = row["id"]
        
    return output


# In[44]:


def convert_df_to_peoplelist(input_df, df_id):
    
    people = []
    
    reconstructionSource = 'https://www.zotero.org/groups/4678659/items/WNPDHNKI'
    
    person_uris = list(set(df_id['id'].tolist()))
    for uri in person_uris:
        
        observation_uri = f"obs_{uri}"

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
                        appellation = row['Observation'],
                        annotationDate = row['annotationDate'],
                        startDate = row['Startdate'],
                        endDate = row['Enddate'],
                        appellationType = row['Type'],
                        reconstruction_source = reconstructionSource,
                        observation_id = observation_uri,
                        reconstruction_id = uri,
                        location_in_reconstruction_source = row['Observation_ID'],
                        observation_source=row['observation_source'],
                        location_in_observation_source=row['place_in_source']))
                    
                    
                case "appellation":
                    appellations.append(gp.Appellation(
                        appellation = row['Observation'],
                        annotationDate = row['annotationDate'],
                        startDate = row['Startdate'],
                        endDate = row['Enddate'],
                        appellationType = row['Type'],
                        reconstruction_source = reconstructionSource,
                        reconstruction_id = uri,
                        observation_id = observation_uri,
                        location_in_reconstruction_source = row['Observation_ID'],
                        observation_source=row['observation_source'],
                        location_in_observation_source=row['place_in_source']))
                    
                # pattern 2
                case "activeAs":
                    activeAs.append(gp.ActiveAs(
                        activity = row['PP Link'],
                        activityType = grefs.pp_uri_occupation,
                        original_label = row['Observation'],
                        annotationDate = row['annotationDate'],
                        startDate = row['Startdate'],
                        endDate = row['Enddate'],
                        reconstruction_source = reconstructionSource,
                        reconstruction_id = uri,
                        observation_id = observation_uri,
                        location_in_reconstruction_source = row['Observation_ID'],
                        employer = row['Employer'],
                        location = row['Location'],
                        observation_source=row['observation_source'],
                        location_in_observation_source=row['place_in_source']
                    ))
                # pattern 3
                case "status":
                    statuses.append(gp.Status(
                        status = row['PP Link'],
                        original_label = row['Observation'],
                        annotationDate = row['annotationDate'],
                        startDate = row['Startdate'],
                        endDate = row['Enddate'],
                        statusType = row['Type'],
                        reconstruction_source = reconstructionSource,
                        reconstruction_id = uri,
                        observation_id = observation_uri,
                        location_in_reconstruction_source = row['Observation_ID'],
                        location = row['Location'],
                        observation_source=row['observation_source'],
                        location_in_observation_source=row['place_in_source']
                    ))
                case "identity":
                    identities.append(gp.Identity(
                        identity = row['PP Link'],
                        original_label = row['Observation'],
                        annotationDate = row['annotationDate'],
                        startDate = row['Startdate'],
                        endDate = row['Enddate'],
                        identityType = row['Type'],
                        reconstruction_source = reconstructionSource,
                        reconstruction_id = uri,
                        observation_id = observation_uri,
                        location_in_reconstruction_source = row['Observation_ID'],
                        location = row['Location'],
                        observation_source=row['observation_source'],
                        location_in_observation_source=row['place_in_source']
                    ))
                case "event":
                    events.append(gp.Event(
                        event = row['Type'],
                        original_label = row['Observation'],
                        annotationDate = row['annotationDate'],
                        startDate = row['Startdate'],
                        endDate = row['Enddate'],
                        argument = grefs.wiki_argument_patient,
                        reconstruction_source = reconstructionSource,
                        reconstruction_id = uri,
                        observation_id = observation_uri,
                        location_in_reconstruction_source = row['Observation_ID'],
                        location = row['Location'],
                        observation_source=row['observation_source'],
                        location_in_observation_source=row['place_in_source']

                    ))
                case "locationRelation":
                    locationRelations.append(gp.Location_Relation(
                        locationRelation = row['PP Link'],
                        original_label = row['Observation'],
                        annotationDate = row['annotationDate'],
                        startDate = row['Startdate'],
                        endDate = row['Enddate'],
                        reconstruction_source = reconstructionSource,
                        reconstruction_id = uri,
                        observation_id = observation_uri,
                        location_in_reconstruction_source = row['Observation_ID'],
                        location = row['Location'],
                        observation_source=row['observation_source'],
                        location_in_observation_source=row['place_in_source']
                    ))
                    
                case "relationship":
                    relationships.append(gp.Relation(
                        relation = row['Type'],
                        original_label = row['Observation'],
                        annotationDate = row['annotationDate'],
                        startDate = row['Startdate'],
                        endDate = row['Enddate'],
                        reconstruction_source = reconstructionSource,
                        reconstruction_id = uri,
                        observation_id = observation_uri,
                        location_in_reconstruction_source = row['Observation_ID'],
                        otherPerson = row['otherPerson'],
                        observation_source=row['observation_source'],
                        location_in_observation_source=row['place_in_source']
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


# In[49]:


if __name__ == '__main__':
    main()


# In[ ]:




