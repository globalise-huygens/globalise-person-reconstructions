#!/usr/bin/env python
# coding: utf-8

# In[1]:


import sys
import os
import re
import pandas as pd
from typing import Dict, Any, Optional

import globalise_persons as gp
import globalise_refs as grefs


# In[2]:


def main():
    #source_folder = 'source_material'
    #db = os.path.abspath(os.path.join(os.path.dirname(__file__), '../../globPersons.db'))
    

    df = pd.read_csv("GLOBALISE - Company Personel Dataset.csv")
    #df_id = pd.read_csv("GLOBALISE - Company Personel Dataset.csv", id=['URI'], names=['Shorthand'], header=None)

    #clean the df
    df = clean_df(df)

    #build a linkset for the shorthand
    #shorthand_linkset = build_shorthand_linkset(df_id)

    #convert the dataframe to a peoplelist
    x = gp.PersonList(convert_df_to_peoplelist(df))

    #update the database with said peoplelist
    x.to_csv()
        
    print('ingested all template based datasets in source material folder')


# In[3]:


replacement_dict = {
    "name" : grefs.pp_uri_name,
    "occupation": grefs.pp_uri_occupation
}


# In[4]:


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


# In[24]:


def clean_df(df):
    fill_values = {
        'otherPerson': '-1',
        'PP Link': '-1',
        'Location': '-1',
        'Startdate': -1,
        'Enddate': -1,
        'Employer': '-1',
        'Type': '-1',
        'Trait-table': '-1',
        'Annotationdate': '-1',
        'Earliest Startdate': -1,
        'Latest Startdate': -1,
        'Earliest Enddate': -1,
        'Latest Enddate': -1
    }

    df = df.copy()
    df.fillna(fill_values, inplace=True)

    def clean_date(value):
        # Unknown date: use integer -1
        if pd.isna(value):
            return -1

        # Handle string versions of the sentinel
        if str(value).strip() == '-1':
            return -1

        # Numeric years such as 1701.0 -> "1701"
        if isinstance(value, float) and value.is_integer():
            return str(int(value))

        # Integers such as 1701 -> "1701"
        if isinstance(value, int):
            return str(value)

        value = str(value).strip()

        # Convert DD-MM-YYYY to ISO YYYY-MM-DD
        if len(value) == 10 and value[2] == '-' and value[5] == '-':
            try:
                return pd.to_datetime(value, format='%d-%m-%Y').strftime('%Y-%m-%d')
            except ValueError:
                pass

        # Already ISO or otherwise leave it for the model validator
        return value

    date_columns = [
        'Earliest Startdate',
        'Latest Startdate',
        'Earliest Enddate',
        'Latest Enddate'
    ]

    for column in date_columns:
        df[column] = df[column].apply(clean_date)

    df['Annotationdate'] = df['Annotationdate'].astype(str)

    output = replace_column_values(
        df,
        'Trait-table',
        replacement_dict
    )

    return output

    def clean_date(value):
        if value == '-1':
            return value
        if isinstance(value, float) and value.is_integer():
            return str(int(value))  # Convert 1701.0 → '1701'
        return str(value)  # Keep string-like dates like '01-05-1701' untouched

    df['Earliest Startdate'] = df['Earliest Startdate'].apply(clean_date)
    df['Latest Startdate'] = df['Latest Startdate'].apply(clean_date)
    df['Earliest Enddate'] = df['Earliest Enddate'].apply(clean_date)
    df['Latest Enddate'] = df['Latest Enddate'].apply(clean_date)

    df['Annotationdate'] = df['Annotationdate'].astype(str)
    #df['Place in ReconstructionSource'] = df['Place in ReconstructionSource'].astype(str)

    output = replace_column_values(df, 'Trait-table', replacement_dict)

    return output


# In[6]:


def build_shorthand_linkset(df_id):
    output = {}
    for index, row in df_id.iterrows():
        output[row["shorthand"]] = row["id"]
        
    return output


# In[29]:


def convert_df_to_peoplelist(input_df):

    people = []

    person_uris = list(set(input_df['Person URI'].tolist()))

    for uri in person_uris:

        appellations = []
        activeAs = []
        statuses = []
        identities = []
        events = []
        locationRelations = []
        relationships = []

        # filter to the details of a single person
        temp_df = input_df[input_df['Person URI'] == uri]

        recon_source = 'https://www.zotero.org/groups/4678659/items/5RCMYF27'

        # go through every row
        for index, row in temp_df.iterrows():

            # ---------------------------------------------------------
            # NORMALIZE DATES
            # ---------------------------------------------------------

            def normalize_date(value):
                # Missing value
                if pd.isna(value):
                    return "-1"

                # Convert everything to string for checking
                value = str(value).strip()

                # Unknown date
                if value in ('-1', '', 'nan', 'NaN', 'None'):
                    return "-1"

                # Excel/pandas year such as 1701.0 -> 1701
                if value.endswith('.0'):
                    value = value[:-2]

                # Convert DD-MM-YYYY -> YYYY-MM-DD
                if len(value) == 10 and value[2] == '-' and value[5] == '-':
                    try:
                        return pd.to_datetime(
                            value,
                            format='%d-%m-%Y'
                        ).strftime('%Y-%m-%d')
                    except ValueError:
                        pass

                # Validate against the allowed ISO 8601 shapes directly
                # (yyyy, yyyy-mm, or yyyy-mm-dd). We deliberately avoid
                # pd.to_datetime() here: for bare numeric-looking strings
                # like "1640" it tries to interpret them as timestamps
                # and can raise an OutOfBoundsDatetime/OverflowError
                # instead of just recognizing a plain year.
                iso_pattern = r'^\d{4}(-\d{2}(-\d{2})?)?$'
                if not re.match(iso_pattern, value):
                    raise ValueError(
                        f"Invalid date '{value}' "
                        f"for person {uri}, row {index}"
                    )

                # For yyyy-mm-dd, do a lightweight sanity check that the
                # date actually exists (e.g. catches '1701-02-30').
                if len(value) == 10:
                    try:
                        pd.to_datetime(value, format='%Y-%m-%d')
                    except ValueError:
                        raise ValueError(
                            f"Invalid date '{value}' "
                            f"for person {uri}, row {index}"
                        )

                return value

            estart = normalize_date(row['Earliest Startdate'])
            lstart = normalize_date(row['Latest Startdate'])
            eend = normalize_date(row['Earliest Enddate'])
            lend = normalize_date(row['Latest Enddate'])

            # ---------------------------------------------------------
            # MATCH TRAIT TABLE
            # ---------------------------------------------------------

            match row['Trait-table']:

                case "extraAppelation":
                    appellations.append(
                        gp.Appellation(
                            appellation=row['Observation'],
                            startDate_min=estart,
                            startDate_max=lstart,
                            endDate_min=eend,
                            endDate_max=lend,
                            appellationType=row['Type'],
                            reconstruction_source=recon_source,
                            reconstruction_id=row['Person URI'],
                            location_in_reconstruction_source=row['Observation_ID']
                        )
                    )

                case "appellation":
                    appellations.append(
                        gp.Appellation(
                            appellation=row['Observation'],
                            startDate_min=estart,
                            startDate_max=lstart,
                            endDate_min=eend,
                            endDate_max=lend,
                            appellationType=row['Type'],
                            reconstruction_source=recon_source,
                            reconstruction_id=row['Person URI'],
                            location_in_reconstruction_source=row['Observation_ID']
                        )
                    )

                case "activeAs":
                    activeAs.append(
                        gp.ActiveAs(
                            activity=row['PP Link'],
                            original_label=row['Observation'],
                            startDate_min=estart,
                            startDate_max=lstart,
                            endDate_min=eend,
                            endDate_max=lend,
                            activityType=row['Type'],
                            reconstruction_source=recon_source,
                            reconstruction_id=row['Person URI'],
                            location_in_reconstruction_source=row['Observation_ID'],
                            employer=row['Employer'],
                            location=row['Location']
                        )
                    )

                case "status":
                    statuses.append(
                        gp.Status(
                            status=row['PP Link'],
                            original_label=row['Observation'],
                            startDate_min=estart,
                            startDate_max=lstart,
                            endDate_min=eend,
                            endDate_max=lend,
                            statusType=row['Type'],
                            reconstruction_source=recon_source,
                            reconstruction_id=row['Person URI'],
                            location_in_reconstruction_source=row['Observation_ID'],
                            location=row['Location']
                        )
                    )

                case "identity":
                    identities.append(
                        gp.Identity(
                            identity=row['PP Link'],
                            original_label=row['Observation'],
                            startDate_min=estart,
                            startDate_max=lstart,
                            endDate_min=eend,
                            endDate_max=lend,
                            identityType=row['Type'],
                            reconstruction_source=recon_source,
                            reconstruction_id=row['Person URI'],
                            location_in_reconstruction_source=row['Observation_ID'],
                            location=row['Location']
                        )
                    )

                case "event":
                    events.append(
                        gp.Event(
                            event=row['PP Link'],
                            original_label=row['Observation'],
                            startDate_min=estart,
                            startDate_max=lstart,
                            endDate_min=eend,
                            endDate_max=lend,
                            argument=row['Type'],
                            reconstruction_source=recon_source,
                            reconstruction_id=row['Person URI'],
                            location_in_reconstruction_source=row['Observation_ID'],
                            location=row['Location']
                        )
                    )

                case "locationRelation":
                    locationRelations.append(
                        gp.Location_Relation(
                            locationRelation=row['PP Link'],
                            original_label=row['Observation'],
                            startDate_min=estart,
                            startDate_max=lstart,
                            endDate_min=eend,
                            endDate_max=lend,
                            reconstruction_source=recon_source,
                            reconstruction_id=row['Person URI'],
                            location_in_reconstruction_source=row['Observation_ID'],
                            location=row['Location']
                        )
                    )

                case "relationship":
                    relationships.append(
                        gp.Relationship(
                            relation=row['PP Link'],
                            original_label=row['Observation'],
                            startDate_min=estart,
                            startDate_max=lstart,
                            endDate_min=eend,
                            endDate_max=lend,
                            reconstruction_source=recon_source,
                            reconstruction_id=row['Person URI'],
                            location_in_reconstruction_source=row['Observation_ID'],
                            location=row['Location'],
                            otherPerson=row['otherPerson']
                        )
                    )

                case _:
                    print(
                        f"person with uri {uri} has a row "
                        f"with no valid trait table"
                    )

        people.append(
            gp.Person(
                URI=uri,
                appellations=appellations,
                active_as=activeAs,
                identities=identities,
                statuses=statuses,
                relations=relationships,
                location_relations=locationRelations,
                events=events
            )
        )

    return people


# In[30]:


main()


# In[ ]:




