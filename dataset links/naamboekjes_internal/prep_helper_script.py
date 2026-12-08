import pandas as pd
import sqlite3
import sys
from pathlib import Path

def prepare_evaluation_data(csv_path, db_path, output_path="evaluation_data.csv"):
    """
    Prepare evaluation data by joining CSV with database queries.
    Performs all SQL queries once and saves enriched data for Streamlit app.
    """
    
    print(f"Loading CSV from {csv_path}...")
    df = pd.read_csv(csv_path)
    print(f"Loaded {len(df)} records")
    
    print(f"\nConnecting to database {db_path}...")
    conn = sqlite3.connect(db_path)
    
    # Prepare columns for additional data
    df['original_label_from'] = ''
    df['location_from'] = ''
    df['original_label_to'] = ''
    df['location_to'] = ''
    df['evaluation'] = ''
    df['notes'] = ''
    
    print("\nQuerying database for entity details...")
    
    # Query for each record
    for idx, row in df.iterrows():
        if (idx + 1) % 10 == 0:
            print(f"Processing record {idx + 1}/{len(df)}...", end='\r')
        
        # Query for 'from' entity
        try:
            query_from = """
            SELECT original_label, original_location_description 
            FROM activeAs 
            WHERE uri = ? AND annotationDate = ?
            """
            result_from = pd.read_sql_query(
                query_from, 
                conn, 
                params=(row['URI_from'], row['year_from'])
            )
            
            if not result_from.empty:
                # Concatenate multiple results if they exist
                df.at[idx, 'original_label_from'] = ' | '.join(result_from['original_label'].astype(str))
                df.at[idx, 'location_from'] = ' | '.join(result_from['original_location_description'].astype(str))
        except Exception as e:
            print(f"\nError querying URI_from {row['URI_from']}: {e}")
            df.at[idx, 'original_label_from'] = 'ERROR'
            df.at[idx, 'location_from'] = str(e)
        
        # Query for 'to' entity
        try:
            query_to = """
            SELECT original_label, original_location_description 
            FROM activeAs 
            WHERE uri = ? AND annotationDate = ?
            """
            result_to = pd.read_sql_query(
                query_to, 
                conn, 
                params=(row['URI_to'], row['year_to'])
            )
            
            if not result_to.empty:
                # Concatenate multiple results if they exist
                df.at[idx, 'original_label_to'] = ' | '.join(result_to['original_label'].astype(str))
                df.at[idx, 'location_to'] = ' | '.join(result_to['original_location_description'].astype(str))
        except Exception as e:
            print(f"\nError querying URI_to {row['URI_to']}: {e}")
            df.at[idx, 'original_label_to'] = 'ERROR'
            df.at[idx, 'location_to'] = str(e)
    
    conn.close()
    print(f"\nProcessing record {len(df)}/{len(df)}... Done!")
    
    # Save enriched data
    print(f"\nSaving enriched data to {output_path}...")
    df.to_csv(output_path, index=False)
    print(f"✓ Saved {len(df)} records with additional entity details")
    
    # Print summary
    print("\n" + "="*50)
    print("SUMMARY")
    print("="*50)
    print(f"Total records: {len(df)}")
    print(f"Records with 'from' details: {(df['original_label_from'] != '').sum()}")
    print(f"Records with 'to' details: {(df['original_label_to'] != '').sum()}")
    print(f"Records with errors: {((df['original_label_from'] == 'ERROR') | (df['original_label_to'] == 'ERROR')).sum()}")
    print("\nOutput columns:")
    for col in df.columns:
        print(f"  - {col}")
    print("="*50)
    
    return df

if __name__ == "__main__":
    if len(sys.argv) < 3:
        print("Usage: python prepare_data.py <csv_file> <database_file> [output_file]")
        print("\nExample:")
        print("  python prepare_data.py links.csv globPersons.db evaluation_data.csv")
        sys.exit(1)
    
    csv_path = sys.argv[1]
    db_path = sys.argv[2]
    output_path = sys.argv[3] if len(sys.argv) > 3 else "evaluation_data.csv"
    
    # Check if files exist
    if not Path(csv_path).exists():
        print(f"Error: CSV file '{csv_path}' not found")
        sys.exit(1)
    
    if not Path(db_path).exists():
        print(f"Error: Database file '{db_path}' not found")
        sys.exit(1)
    
    # Run preparation
    prepare_evaluation_data(csv_path, db_path, output_path)
    
    print(f"\n✓ Done! Use '{output_path}' with the Streamlit app.")
