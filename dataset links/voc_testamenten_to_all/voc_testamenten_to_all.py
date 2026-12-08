import sqlite3
import pandas as pd
from tqdm import tqdm

def main():
    output_csv = "testamenten_link.csv"

    # Read the input CSV
    voc_testamenten_appellations = pd.read_csv('voc_testamenten_appellations.csv')

    # Open a connection to the SQLite database
    conn = sqlite3.connect('your_database.db')  # Replace with your database path

    # Create or clear the output CSV file and write headers
    with open(output_csv, 'w') as f:
        f.write('original_URI,original_appellation,original_annotationDate,found_URI,found_appellation,earliest_start_date,latest_end_date\n')

    # Process each row with tqdm progress bar
    for row in tqdm(voc_testamenten_appellations.itertuples(), total=len(voc_testamenten_appellations), desc="Processing rows"):
        output = query_row(conn, row.URI, row.Appellation, row.AnnotationDate)
        # Append results to CSV after every query
        output.to_csv(output_csv, mode='a', header=False, index=False)

    print(f"All results saved to {output_csv}")

def query_row(conn, uri, appellation, annotationDate):
    # Prepare start and end dates
    if len(str(annotationDate)) == 4 and '-' not in str(annotationDate):
        start_date = f"{annotationDate}-01-01"
        end_date = f"{annotationDate}-12-31"
    else:
        start_date = annotationDate
        end_date = annotationDate

    # Query to find matching URIs
    query = f"""
    WITH target_dates AS (
        SELECT
            '{start_date}' AS start_date,
            '{end_date}' AS end_date
    )
    SELECT
        '{uri}' AS original_URI,
        '{appellation}' AS original_appellation,
        '{annotationDate}' AS original_annotationDate,
        a.URI AS found_URI,
        a.appellation AS found_appellation,
        pts.earliest_start_date,
        pts.latest_end_date
    FROM appellations a
    JOIN person_temporal_summary pts ON a.URI = pts.URI
    WHERE a.appellation LIKE REPLACE('{appellation}', '.', '%')
      AND a.URI != '{uri}'
      AND pts.earliest_start_date <= '{end_date}'
      AND pts.latest_end_date >= '{start_date}'
    """

    # Execute the query
    df = pd.read_sql_query(query, conn)
    return df

if __name__ == "__main__":
    main()
