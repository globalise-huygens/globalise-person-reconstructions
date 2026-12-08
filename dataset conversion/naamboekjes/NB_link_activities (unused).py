from rdflib import Graph
import pandas as pd
from tqdm import tqdm
import os
import sys
import json
from mitosheet.public.v3 import *

# Get the parent directory
parent_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))

# Add the parent directory to sys.path
sys.path.append(parent_dir)

import globalise_persons as gp

def load_config(config_path='config.json'):
    """Load configuration from JSON file"""
    try:
        with open(config_path, 'r') as f:
            config = json.load(f)
        return config
    except FileNotFoundError:
        print(f"Warning: Config file '{config_path}' not found")
        return {}
    except json.JSONDecodeError:
        print(f"Warning: Invalid JSON in config file '{config_path}'")
        return {}

def main():
    # Load configuration
    config = load_config()
    dont_process = config.get('dont_process', [])
    
    if dont_process:
        print(f"Loaded {len(dont_process)} items to exclude from processing")
    else:
        print("No 'dont_process' list found in config or config file missing")

    # Create reference list
    linking_list = gp.import_linking_list("source_material/occupation_linkin_list_voc.csv")
    linking_list_2 = gp.import_linking_list("source_material/non_general_labels_naamboekjes.csv")

    occ_refs = linking_list_2 | linking_list

    df = pd.read_csv('activities.csv')

    # Check if 'Unnamed: 0' column exists before dropping
    if 'Unnamed: 0' in df.columns:
        df.drop(['Unnamed: 0'], axis=1, inplace=True)

    # Add 'Activity' column if it doesn't exist
    if 'Activity' not in df.columns:
        df['Activity'] = None

    # Track rows to delete
    rows_to_delete = []

    for index, row in tqdm(df.iterrows()):
        original_label = df.loc[index, 'Activity']
        
        # Check if original_label is not null/NaN and not '-1'
        if pd.notna(original_label) and str(original_label) != '-1':
            original_label_str = str(original_label)
            
            # Check if it's already a linked URI
            if original_label_str.startswith('https://digitaalerfgoed.poolparty.biz'):
                # Already linked, just copy to Activity column
                df.loc[index, 'Activity'] = original_label_str
                
                # Check if this already-linked activity should be excluded
                if original_label_str in dont_process:
                    rows_to_delete.append(index)
                    print(f"Marking row {index} for deletion - Already linked Activity '{original_label_str}' is in dont_process list")
            else:
                # Not linked yet, process as before
                function = original_label_str.lower()
                
                # Check if function exists in occ_refs
                if function in occ_refs:
                    uri = occ_refs[function]
                    df.loc[index, 'Activity'] = uri
                    
                    # Check if this activity should be excluded
                    if uri in dont_process:
                        rows_to_delete.append(index)
                        print(f"Marking row {index} for deletion - Activity '{uri}' is in dont_process list")
                else:
                    # Log missing functions or handle them as needed
                    print(f"Warning: Function '{function}' not found in reference dictionary")

    # Delete rows that have activities in the dont_process list
    if rows_to_delete:
        print(f"Deleting {len(rows_to_delete)} rows with activities in dont_process list")
        df.drop(rows_to_delete, inplace=True)
        df.reset_index(drop=True, inplace=True)  # Reset index after deletion
    else:
        print("No rows found with activities in dont_process list")
    
    # Save the dataframe inside the main function
    df.to_csv('linked_activities.csv', index=False)
    print(f"Final dataframe saved with {len(df)} rows")

def check_links(column, link_dict):
    """Check which links in the column are missing from the dictionary"""
    output = []
    for link in column:
        if pd.notna(link):  # Check for NaN values
            try:
                link_dict[str(link).lower()]
            except KeyError:
                output.append(link)
            
    return output

if __name__ == '__main__':
    main()