#!/usr/bin/env python
# coding: utf-8

# In[1]:


import sys
import os
import pandas as pd

# Get the parent directory
parent_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))

# Add the parent directory to sys.path
sys.path.append(parent_dir)

import globalise_persons as gp
import globalise_refs as grefs


# In[2]:


def main():
    #df = pd.read_excel('source/GLOBALISE- Polities Dataset.xlsx', sheet_name='Sheet 5 Rulers')
    df = pd.read_csv('source/rulers.csv', encoding='UTF_8')
    appellation_df = pd.read_csv('source/ruler_appellations.csv', encoding='UTF_8')
    dynasty_df = pd.read_excel('source/GLOBALISE- Polities Dataset.xlsx', sheet_name='Sheet 3 Rulerships')

    df.fillna({'Birth_Date_Earliest': '-1'}, inplace=True)
    df.fillna({'Birth_Date_Latest': '-1'}, inplace=True)
    df.fillna({'Death_Date_Earliest': '-1'}, inplace=True)
    df.fillna({'Death_Date_Latest': '-1'}, inplace=True)
    df.fillna({'Rulership_ID': '-1'}, inplace=True)
    df.fillna({'Reign_Start_Date_Earliest': '-1'}, inplace=True)
    df.fillna({'Reign_Start_Date_Latest': '-1'}, inplace=True)
    df.fillna({'Reign_End_Date_Earliest': '-1'}, inplace=True)
    df.fillna({'Reign_End_Date_Latest': '-1'}, inplace=True)

    dynasty_df.fillna({'Rulership_Type': '-1'}, inplace=True)
    
    # Changed Birth_Date_Earliest to dtype int
    df['Birth_Date_Earliest'] = df['Birth_Date_Earliest'].fillna(0).astype('int')

    # Changed Birth_Date_Latest to dtype int
    df['Birth_Date_Latest'] = df['Birth_Date_Latest'].fillna(0).astype('int')

    # Changed Reign_Start_Date_Earliest to dtype int
    df['Reign_Start_Date_Earliest'] = df['Reign_Start_Date_Earliest'].fillna(0).astype('int')

    # Changed Reign_Start_Date_Latest to dtype int
    df['Reign_Start_Date_Latest'] = df['Reign_Start_Date_Latest'].fillna(0).astype('int')
    
        # Changed Birth_Date_Earliest to dtype int
    df['Birth_Date_Earliest'] = df['Birth_Date_Earliest'].fillna(0).astype('str')

    # Changed Birth_Date_Latest to dtype int
    df['Birth_Date_Latest'] = df['Birth_Date_Latest'].fillna(0).astype('str')

    # Changed Reign_Start_Date_Earliest to dtype int
    df['Reign_Start_Date_Earliest'] = df['Reign_Start_Date_Earliest'].fillna(0).astype('str')

    # Changed Reign_Start_Date_Latest to dtype int
    df['Reign_Start_Date_Latest'] = df['Reign_Start_Date_Latest'].fillna(0).astype('str')
    
    df['Reign_End_Date_Earliest'] = df['Reign_End_Date_Earliest'].fillna(0).astype('int')
    df['Reign_End_Date_Earliest'] = df['Reign_End_Date_Earliest'].fillna(0).astype('str')
    
    df['Reign_End_Date_Latest'] = df['Reign_End_Date_Latest'].fillna(0).astype('int')
    df['Reign_End_Date_Latest'] = df['Reign_End_Date_Latest'].fillna(0).astype('str')
    
    df['Death_Date_Earliest'] = df['Death_Date_Earliest'].fillna(0).astype('int')
    df['Death_Date_Latest'] = df['Death_Date_Latest'].fillna(0).astype('int')

    # Changed Death_Date_Earliest, Death_Date_Latest to dtype str
    df['Death_Date_Earliest'] = df['Death_Date_Earliest'].astype('str')
    df['Death_Date_Latest'] = df['Death_Date_Latest'].astype('str')
    
    
    #make a list of all rulerships of type dynasty
    global dynastic_list
    dynasty_df = dynasty_df[dynasty_df['Rulership_Type'].apply(lambda val: all(val != s for s in ['-1', 'Office']))]
    dynastic_list = dynasty_df['Rulership_ID'].to_list()
    
    global zotero_source
    zotero_source = 'https://www.zotero.org/groups/4678659/items/HFLT7PYI'
    
    global unknown_values
    unknown_values = ['-1', 'unknown', 'Uknown']
    
    ruler_list = list(df['Ruler_ID'].unique())
    
    output = []
    
    for ruler in ruler_list:
        output.append(process_ruler(ruler, df, appellation_df, dynasty_df))
            
    person_list = gp.PersonList(output)
    
    db = os.path.abspath(os.path.join(os.path.dirname(__file__), '../../globPersons.db'))
    person_list.update_db(db)


# In[3]:


def find_names(ruler_id, appellation_df):
    #takes a ruler id, returns a dict of their names, with names as keys and their types as values
    df = appellation_df[appellation_df['Ruler_ID'] == ruler_id]
    output = {}
    
    # Values to replace with None
    none_values = {'unknown', 'Unknown', 'present', 'uknown'}
    
    for index, row in df.iterrows():
        name = row['Name']
        # Skip if name is one of the values to be treated as None
        if name in none_values:
            continue
            
        if row['Name_Type'] == 'Posthumous Name':
            nametype = grefs.pp_uri_posthumous_name
            
        elif row['Name_Type'] == 'Regnal Name':
            nametype = grefs.pp_uri_regnal_name
            
        elif row['Alt_Pref'] == 'Pref':
            nametype = grefs.pp_uri_prefered_name
            
        else:
            nametype = grefs.pp_uri_name
        
        output[name] = nametype
    return output

def find_gender(ruler_id, ruler_df):
    df = ruler_df[ruler_df['Ruler_ID'] == ruler_id]
    
    # Values to replace with None
    none_values = {'unknown', 'Unknown', 'present', 'uknown'}
    
    for index, row in df.iterrows():
        gender = row['Gender']
        
        # Return None if gender is one of the specified values
        if gender in none_values:
            return None
                
    if gender == 'M':
        return grefs.pp_uri_man
    
    if gender == 'W':
        return grefs.pp_uri_woman
    
    else:
        return None

def find_birth_event(ruler_id, ruler_df):
    df = ruler_df[ruler_df['Ruler_ID'] == ruler_id]
    
    # Values to replace with None
    none_values = {'unknown', 'Unknown', 'present', 'uknown'}
    
    DOB_E = None
    DOB_L = None
    
    for index, row in df.iterrows():
        if row['Birth_Date_Earliest'] not in none_values:
            DOB_E = row['Birth_Date_Earliest']
        if row['Birth_Date_Latest'] not in none_values:
            DOB_L = row['Birth_Date_Latest']
    
    if DOB_E or DOB_L:
        return DOB_E, DOB_L        
    
    else:
        return None

def find_death_event(ruler_id, ruler_df):
    df = ruler_df[ruler_df['Ruler_ID'] == ruler_id]
    
    # Values to replace with None
    none_values = {'unknown', 'Unknown', 'present', 'uknown'}
    
    DOD_E = None
    DOD_L = None
    
    for index, row in df.iterrows():
        if row['Death_Date_Earliest'] not in none_values:
            DOD_E = row['Death_Date_Earliest']
        if row['Death_Date_Latest'] not in none_values:
            DOD_L = row['Death_Date_Latest']
    
    if DOD_E or DOD_L:
        return DOD_E, DOD_L 
    
    else:
        return None

def find_rulership(ruler_id, ruler_df):
    df = ruler_df[ruler_df['Ruler_ID'] == ruler_id]
    
    # Values to replace with None
    none_values = {'unknown', 'Unknown', 'present', 'uknown'}
    
    rulership = None
    
    for index, row in df.iterrows():
        if row['Rulership_ID'] not in none_values:
            rulership = row['Rulership_ID']
            
    return rulership


# In[4]:


def process_date_span(span):
    """
    Process a date span and return a dictionary with normalized values.
    
    Args:
        span: Tuple of (earliest_date, latest_date)
    
    Returns:
        dict: Contains 'normalized' (single date if same), 'earliest', 'latest'
    """
    try:        
        if span[0] == span[1]:
            return {
                'normalized': str(span[0]),
                'earliest': None,
                'latest': None
            }
        else:
            return {
                'normalized': None,
                'earliest': str(span[0]),
                'latest': str(span[1])
            }
        
    except TypeError:
        print(span)


# In[5]:


def get_reigns(ruler_id, ruler_df):
    df = ruler_df[ruler_df['Ruler_ID'] == ruler_id]
    output = []
    
    # Values to replace with None
    none_values = {'unknown', 'Unknown', 'present', 'uknown'}
    
    for index, row in df.iterrows():
        rulertype = row['Ruler_Function/Role']
        
        # Convert date values to None if they match the specified values
        reign_start_earliest = '-1' if row['Reign_Start_Date_Earliest'] in none_values else row['Reign_Start_Date_Earliest']
        reign_start_latest = '-1' if row['Reign_Start_Date_Latest'] in none_values else row['Reign_Start_Date_Latest']
        reign_end_earliest = '-1' if row['Reign_End_Date_Earliest'] in none_values else row['Reign_End_Date_Earliest']
        reign_end_latest = '-1' if row['Reign_End_Date_Latest'] in none_values else row['Reign_End_Date_Latest']
        
        reign_start = [reign_start_earliest, reign_start_latest]
        reign_end = [reign_end_earliest, reign_end_latest]
        polity = row['Polity_ID']
        
        output.append({
            "rulertype": rulertype,
            "reign_start_e": str(reign_start_earliest),
            "reign_start_l": str(reign_start_latest),
            "reign_end_e": str(reign_end_earliest),
            "reign_end_l": str(reign_end_latest),
            "polity": polity
        })
        
    return output


# In[6]:


def get_posthumous_name_dates(ruler_id, ruler_df):
    x = find_death_event(ruler_id, ruler_df)
    
    
def get_regnal_name_dates(ruler_id, ruler_df):
    df = ruler_df[ruler_df['Ruler_ID'] == ruler_id]
    for index, row in df.iterrows():
        reign_start = (row['Reign_Start_Date_Earliest'], row['Reign_Start_Date_Latest'])

    return reign_start


# In[7]:


def dynasty_check(dynasty_id):
    if dynasty_id in dynastic_list:
        return True
    else:
        return False


# In[8]:


def process_ruler(ruler_id, ruler_df, appellation_df, dynasty_df):
    URI = f"polities_uri_{ruler_id}"
    
    recon_id = f"reconstruction_{ruler_id}"
    
    appellations = []

    activity_uris =  {
    "ruler": "https://digitaalerfgoed.poolparty.biz/globalise/4da2278c-b9d9-4aba-a751-d407648ae039",
    "stadholder": "https://digitaalerfgoed.poolparty.biz/globalise/729aa364-55b1-49c9-b3c0-04d215cba0e2",
    "grand pensionary": "https://digitaalerfgoed.poolparty.biz/globalise/88052903-658f-4375-b032-dfb653b088f8",
    "governor general": "https://digitaalerfgoed.poolparty.biz/globalise/b6dbdc7a-c9ad-4e38-9882-8e0ba4b2ac2f",
    "acting governor-general": "https://digitaalerfgoed.poolparty.biz/globalise/b6dbdc7a-c9ad-4e38-9882-8e0ba4b2ac2f",
    "regent": "https://digitaalerfgoed.poolparty.biz/globalise/f87d46e3-a062-4832-94a2-221d0936fa97",
    "co-regent": "https://digitaalerfgoed.poolparty.biz/globalise/5a126e50-82c2-47f3-8759-4e208d3dddec",
    '-1': '-1'
    }

    
    names = find_names(ruler_id, appellation_df)
    for a in names.keys():       
        
        if names[a] == grefs.pp_uri_posthumous_name:
            death_date_e, death_date_l = find_death_event(ruler_id, ruler_df)
            #death_info = process_date_span(death_date)
            
            appellations.append(gp.Appellation(
                appellation = a,
                appellationType = names[a],
                #startDate = death_info['normalized'],
                startDate_min = death_date_e,
                startDate_max = death_date_l,
                reconstruction_id = recon_id,
                reconstruction_source = zotero_source,
                location_in_reconstruction_source = ruler_id))
            
        elif names[a] == grefs.pp_uri_regnal_name:
            start_date_e, start_date_l = get_regnal_name_dates(ruler_id, ruler_df)
            #reign_info = process_date_span(start_date)
                
            appellations.append(gp.Appellation(
                appellation = a,
                appellationType = names[a],
                #startDate = reign_info['normalized'],
                startDate_min = start_date_e,
                startDate_max = start_date_l,
                reconstruction_id = recon_id,
                reconstruction_source = zotero_source,
                location_in_reconstruction_source = ruler_id))
                
        else:        
            appellations.append(gp.Appellation(
                appellation = a,
                appellationType = names[a],
                reconstruction_id = recon_id,
                reconstruction_source = zotero_source,
                location_in_reconstruction_source = ruler_id))
    
    #identities
    identities = []
    
    gender = find_gender(ruler_id, ruler_df)

    if gender == grefs.pp_uri_man:
        original_gender = 'M'
    
    elif gender == grefs.pp_uri_woman:
        original_gender = 'W'
    else:
        original_gender = ''

    if gender:
        identities.append(gp.Identity(
            original_label = original_gender,
            identity = gender,
            identityType = grefs.pp_uri_assigned_gender,
            reconstruction_id = recon_id,
            reconstruction_source = zotero_source,
            location_in_reconstruction_source = ruler_id
        ))
        
    rulership = find_rulership(ruler_id, ruler_df)
    if dynasty_check(rulership):
        identities.append(gp.Identity(
            identity = rulership,
            identityType = grefs.pp_uri_part_of_dynasty,
            reconstruction_id = recon_id,
            reconstruction_source = zotero_source,
            location_in_reconstruction_source = ruler_id
        )
                         )
        
    #events
    events = []
    
    if find_birth_event(ruler_id, ruler_df):
        dob = find_birth_event(ruler_id, ruler_df)
        
        if dob:
            #dob_info = normalize_span(dob)
            
            events.append(gp.Event(
                event = grefs.wiki_uri_being_born,
                argument = grefs.wiki_argument_patient,
                #startDate = dob_info['normalized'],
                startDate_min = dob[0],
                startDate_max = dob[1],
                #endDate = dob_info['normalized'],
                endDate_min = dob[0],
                endDate_max = dob[1],
                reconstruction_id = recon_id,
                reconstruction_source = zotero_source,
                location_in_reconstruction_source = ruler_id
            ))
            
    if find_death_event(ruler_id, ruler_df):
        dod = find_death_event(ruler_id, ruler_df)
        
        if dod:
            #dod_info = normalize_span(dod)
            
            events.append(gp.Event(
                event = grefs.wiki_uri_being_dead,
                argument = grefs.wiki_argument_patient,
                #startDate = dod_info['normalized'],
                startDate_min = dod[0],
                startDate_max = dod[1],
                #endDate = dod_info['normalized'],
                endDate_min = dod[0],
                endDate_max = dod[1],
                reconstruction_id = recon_id,
                reconstruction_source = zotero_source,
                location_in_reconstruction_source = ruler_id
            ))
            
    #activities
    activities = []
    
    reigns = get_reigns(ruler_id, ruler_df)
    
    for r in reigns:
        #start_info = process_date_span(r['reign_start'])
        #end_info = process_date_span(r['reign_end'])
        
        activities.append(gp.ActiveAs(
                original_label = r['rulertype'],
                activity = activity_uris[r['rulertype'].lower()],
                activityType = grefs.pp_uri_governing_polity,
                location = r['polity'],
                employer = r['polity'],
                #startDate = start_info['normalized'],
                startDate_min = r['reign_start_e'],
                startDate_max = r['reign_start_l'],
                #endDate = end_info['normalized'],
                endDate_min = r['reign_end_e'],
                endDate_max = r['reign_end_l'],           
                reconstruction_id = recon_id,
                reconstruction_source = zotero_source,
                location_in_reconstruction_source = ruler_id,
                comment = "location refers to a polity"
        ))
        
    external_references = [gp.ExternalReference(
        URI = URI,
        reconstruction_id = recon_id,
        external_db_name = zotero_source,
        external_id = ruler_id,
        external_id_type = "string"
    )]
        
    return gp.Person(URI = URI,
                    active_as = activities,
                    appellations = appellations,
                    identities = identities,
                    events = events,
                    external_references = external_references)


# In[9]:


if __name__ == "__main__":
    main()

