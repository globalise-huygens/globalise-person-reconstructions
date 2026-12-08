#!/usr/bin/env python
# coding: utf-8

# In[1]:


import pandas as pd
from tqdm import tqdm
from mitosheet.public.v3 import *


# In[2]:


def main():
    
    print('starting linking of locations')
    #read in the necessary files
    print('reading files')
    df_voc_places = pd.read_csv('source_material/voc_places.csv')
    df_voc_places_standardized = pd.read_csv('source_material/voc_places_standardized.csv')
    
    df_locationRelations = pd.read_csv('locationRelations.csv')
    df_locationRelations.drop(['Unnamed: 0'], axis=1, inplace=True)

    # Filled NaN values in 1 columns in df_voc_places
    df_voc_places.fillna({'place_standardized_id': '-1'}, inplace=True)

    # Changed place_standardized_id to dtype int
    df_voc_places['place_standardized_id'] = df_voc_places['place_standardized_id'].fillna(0).astype('int')
    
    #make unique uri's for non-disambiguated places
    df_voc_places['place_id_uri'] = df_voc_places['place_id'].apply(gen_uri_loc)
    
    print('generating dictionaries')
    #generate a dictionary that links the codes used by the 'voc_places_standardized' sheet to the URI's
    standard_uri_dict = gen_uri_standard_dict(df_voc_places_standardized)
    
    #generate a dict that links a place ID either to our self generated URI or to a code from voc_places_standardized
    linking_dict = create_dict(df_voc_places, standard_uri_dict)
    
    #generate a dict that links an URI to a prefLabel
    standard_name_dict = gen_standard_name_dict(df_voc_places_standardized)
    
    #generates a df that can be imported as reference data in the location table
    reference_data = create_reference_data(df_voc_places, standard_name_dict)
    
    print('linking places')
    #link places to uri
    link_places(df_locationRelations, linking_dict)
    
    #export linked version of the dataframe
    df_locationRelations.to_csv('linked_locationRelations.csv')
    
    #export reference data to csv
    reference_data.to_csv('reference_locations_vocopvarenden.csv')


# In[3]:


def gen_uri_loc(place_id):
    if place_id != -1 and type(place_id) != float:
        return 'vocoploc' + str(place_id)
    
    else:
        return -1


# In[4]:


def gen_uri_standard_dict(df):
    output = {}
    for index, row in df.iterrows():
        output[df.loc[index, 'place_standardized_id']] = df.loc[index, 'authority_file_uri']
        
    return output


# In[5]:


def create_dict(df, standard_uri_dict):
    output = {}
    for index, row in df.iterrows():
        place_id_cell = df.loc[index, 'place_id']
        place_id_uri_cell = df.loc[index, 'place_id_uri']
        standard_id_cell = df.loc[index, 'place_standardized_id']
        if standard_id_cell != -1:
            output[place_id_cell] = standard_uri_dict[standard_id_cell]
        else:
            output[place_id_cell] = place_id_uri_cell
            
    return output


# In[6]:


def gen_standard_name_dict(df):
    output = {}
    for index, row in df.iterrows():
        name_cell = df.loc[index, 'place_standardized']
        uri_cell = df.loc[index, 'authority_file_uri']
        
        output[uri_cell] = name_cell
        
    return output


# In[7]:


def create_reference_data(df_voc_places, standard_name_dict):
    output = []
    
    df = df_voc_places
    
    df = df[df['place_standardized_id'] == -1]
    
    for key in standard_name_dict.keys():
        output.append([key, standard_name_dict[key], 1])
        
    for index, row in df.iterrows():
        output.append([df.loc[index, 'place_id_uri'], df.loc[index, 'place_original'], 0])
        
    output_df = pd.DataFrame(output, columns=['URI', 'prefLabel', 'linked'])
    
    return output_df


# In[8]:


def link_places(df, linking_dict):
    for index, row in tqdm(df.iterrows()):
        place_id = df.loc[index, 'Location']
        if place_id == 0:
            df.loc[index, 'Location'] = '-1' #set to 'onbekend'
        else:
            place_uri = linking_dict[place_id]
            df.loc[index, 'Location'] = place_uri


# In[9]:


if __name__ == '__main__':
    main()

