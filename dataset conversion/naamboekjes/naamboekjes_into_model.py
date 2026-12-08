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
import globalise_persons as gp
import globalise_refs as grefs


# In[2]:


zotero_source = 'https://www.zotero.org/groups/4678659/items/4GPL45Z4'


# In[4]:


import json

# Load config data
with open('source_material/config.json', 'r', encoding='utf-8') as file:
    config_data = json.load(file)

# Access the variables
exceptions = config_data["exceptions"]
organisation_dict = config_data["organisation_dict"]
dont_process = config_data["dont_process"]
separators = config_data["separators"]


# In[ ]:





# Not all information in the naamboekjes dataset needs to be processed by us, for example because it explains where someone is coming from, rather than give actual information about their function. These labels are included in the dont_process list

# The excel file needed a fair amount of 'cleaning'

# In[5]:


import sys

if len(sys.argv) < 2:
    print("Please provide the sheet name as the first command line argument.")
    sys.exit(1)

sheet = sys.argv[1]
print(f'Using sheet: {sheet}')


# We need a dictionary to link the functions. We'll use a combination of files here: the general 'occupation linking list', and a file called 'non general labels naamboekjes'. The second has labels that we can link in the context of the naamboekjes, but not in other contexts. An example is 'van de artillerie', which can be linked to the military artillery occupations here, but not in general. All occupations which were titular or provisional (see [documentation of the naamboekjes](https://datasets.iisg.amsterdam/dataset.xhtml?persistentId=hdl:10622/DITM0Z) have also been included in that list.
# 
# This list also includes 'batanices', an error originally in the naamboekjes, which the transcription viewer shows should be linked to 'botanicus'.

# In[7]:


function_dict = gp.import_linking_list('source_material/occupation_linkin_list_voc.csv')
non_general_dict = gp.import_linking_list('source_material/non_general_labels_naamboekjes.csv')

function_dict = function_dict | non_general_dict


# In[8]:


df = pd.read_csv(f"source_material/{sheet}.csv")
places_linkset = pd.read_excel('source_material/GLOBALISE - Namebooks of the Dutch East India Company (1730-1794).xlsx', sheet_name="Sheet 9 Location disambiguation")

from mitosheet.public.v3 import *; register_analysis("id-xxbczzbony");
# Filled NaN values in Location, Function, Functiongroup, metadatafunction and year column with 0 or -1
df.fillna({'Location': 0}, inplace=True)
df.fillna({'Function': 0}, inplace=True)
df.fillna({'Functiongroup': 0}, inplace=True)
df.fillna({'Metadatafunction': 0}, inplace=True)
df.fillna({'Year': '-1'}, inplace=True)

#filter out years that contain a *
df['Year'] = df['Year'].apply(lambda x: '-1' if pd.notnull(x) and '*' in str(x) else x)

#make sure the years are integers
df['Year'] = to_int_series(df['Year'])

df['ROWID'] = df.index


# The main function loops through every unique ID, then for every row with that ID:
# 
# - adds the appellation (might have to change this, as it would result in a lot of duplicate appellations
# - adds the metadatafunction if found
# - adds the functiongroup if found
# - adds the function if found
# 
# It enriches those by:
# - adding a startyear based on the year column
# - adding a location based on the location column if there is one, or based on the 'organisation' column if not
# - adding an employer based on the organisation column
# - adding a annotation date based on the source title

# In[9]:


#list of people should go through row-id's, not people id's: it won't work if you do that

#P. changed this, so it does not work

list_of_people = df['ROWID'].to_list()


# In[10]:


def add_org(org_label):
    #place holder for adding proper organisation IDs later
    
    return org_label


# In[11]:


# vb of dict:
# {'ID': 1, 
#'Appellation': 'De Heer Meyert Johan van Idsinga', 
#    'Function': nan, 
#        'Functiongroup': 'Gouverneur en Directeur.', 
#            'Metadatafunction': 'POLITIQUE BEDIENDENS.', 
#                'Year': '1756', 
#                    'Location': 0, 
#                        'Organisation': "In 't Gouvernement Amboina.", 
#                            'Naamboek': '1760buiten.zip', 
#                                'Source': '1760-0058.xml'}



def main(list_of_people, df):
    output = []
    
    for person_id in tqdm(list_of_people):
        rows_list = []
        
        rows = df[df['ROWID'] == person_id]
        for index, row in rows.iterrows():
            row_dict = row.to_dict()
            rows_list.append(row_dict)
            
            uri = str(rows_list[0]['ID'])
            
            appellations = []
            activities = []
            identities = []
            
            
            for row in rows_list:
                #some years contain * or nothing, which aren't valid years. I'll replace them
                #print(row['Year'])
                
                if '*' in str(row['Year']):
                    year = '-1'
                elif row['Year'] == 0:
                    year = '-1'
                else:
                    year = str(row['Year'])
                
                #the sheets were renamed, so we need to slice the last four characters off to get the year now
                source_year = sheet[-4:]
                
                #add their name
                appellations.append(gp.Appellation(
                    appellation = row['Appellation'],
                    appellationType = grefs.pp_uri_name,
                    annotationDate = source_year,
                    reconstruction_source = zotero_source,
                    location_in_reconstruction_source = row['ID'],
                    observation_id = row['ID'],
                    observation_source = row['Source'],
                    location_in_observation_source = row['Scan in Source']))
                
                if row['Gender'] == 'Male':
                    #the only possible value in this dataset is Male, or blank
                    identities.append(gp.Identity(
                        identity = grefs.pp_uri_man,
                        identityType = grefs.pp_uri_assigned_gender,
                        original_label = 'Male',
                        annotationDate = source_year,
                        reconstruction_source = zotero_source,
                        location_in_reconstruction_source = row['ID'],
                        observation_id = row['ID'],
                        observation_source = row['Source'],
                        location_in_observation_source = row['Scan in Source']))
                
                
                if row['Functiongroup'] != 0 and row['Functiongroup'] not in dont_process:
                    #add their functiongroup
                    activities.append(gp.ActiveAs(
                        activity = row['Functiongroup'],
                        activityType = grefs.pp_uri_function_group,
                        original_label = row['Functiongroup'],
                        annotationDate = source_year,
                        startDate = int(row['Year']),
                        reconstruction_source = zotero_source,
                        location_in_reconstruction_source = row['ID'],
                        observation_id = row['ID'],
                        observation_source = row['Source'],
                        location_in_observation_source = row['Scan in Source'],
                        employer = add_org(row['Organisation']),
                        location = add_location(row)))

                    
                if row['Function'] != 0 and row['Function'] not in dont_process:
                    #add their function
                    activities.append(gp.ActiveAs(
                        activity = row['Function'],
                        activityType = grefs.pp_uri_occupation,
                        original_label = row['Function'],
                        annotationDate = source_year,
                        startDate = int(row['Year']),
                        reconstruction_source = zotero_source,
                        location_in_reconstruction_source = row['ID'],
                        observation_id = row['ID'],
                        observation_source = row['Source'],
                        location_in_observation_source = row['Scan in Source'],
                        employer = add_org(row['Organisation']),
                        location = add_location(row)))
        
            #add their metadatafunction
                if row['Metadatafunction'] != 0 and row['Metadatafunction'] not in dont_process:
                    activities.append(gp.ActiveAs(
                        activity = row['Metadatafunction'],
                        activityType = grefs.pp_uri_metadata_function,
                        original_label = row['Metadatafunction'],
                        annotationDate = source_year,
                        startDate = int(row['Year']),
                        reconstruction_source = zotero_source,
                        location_in_reconstruction_source = row['ID'],
                        observation_id = row['ID'],
                        observation_source = row['Source'],
                        location_in_observation_source = row['Scan in Source'],
                        employer = add_org(row['Organisation']),
                        location = add_location(row)))
            
            output.append(gp.Person(URI = uri,
                                     appellations = appellations,
                                     active_as = activities,
                                     identities = identities))
        
        
    return output


# In[12]:


def link_place_to_id(place):
    place = place.strip('.')
    #print(place)
    places = places_linkset
    places = places[places['Location'] == place]
    
    try:
        result = places['glob_id'].to_list()
        return result
            
    except IndexError:
        return None


# In[13]:


def gen_function_dict(excel_name):
    df = pd.read_excel(excel_name)
    


# In[14]:


def link_organisation(string):
    string = string.strip('.')
    if string in organisation_dict:
        return organisation_dict[string]
    else:
        print(f'Could not find {string} in the organisation_dict')
        new_value = input(f'Please provide the value for {string}: ')
        organisation_dict[string] = new_value
        return new_value
    
def add_location(row):
    #row_dict = test_row.iloc[0].to_dict()
    row_dict = row
    if row_dict['Location'] != 0:
        return row_dict['Location']
    else:
        return link_organisation(row_dict['Organisation'])


# Here we call on th emain function

# In[15]:


list_of_people = df['ROWID'].to_list()

output = main(list_of_people, df)


# The we make it into a people list

# In[16]:


peoplelist = gp.PersonList(output)


# The we call the atomize method on every activity for every person, followed by the same for locations

# In[17]:


peoplelist.split_list_values(attribute_name = "active_as", 
                        field_name = "activity",
                        separators = separators,
                        unused_remains = dont_process,
                        exceptions = exceptions)


# In[18]:


peoplelist.split_list_values(attribute_name = "active_as", 
                        field_name = "location",
                        separators = separators,
                        unused_remains = dont_process,
                        exceptions = exceptions)


# In[19]:


#peoplelist.link_list_values(mapping = function_dict,
#                            attribute_name = "active_as",
#                            field_name = "activity")


# In[24]:


#peoplelist.to_csv()


# In[25]:


#db = os.path.abspath(os.path.join(os.path.dirname(__file__), '../../globPersons.db'))


# Then we export the peoplelist

# In[ ]:


#peoplelist.update_db(db)

peoplelist.to_csv()