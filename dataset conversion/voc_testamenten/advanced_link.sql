WITH
-- Get the appellation and annotationDate for the selected URIs from the specified source
selected_appellations AS (
    SELECT URI, appellation, annotationDate
    FROM appellations
    WHERE reconstruction_source = 'https://www.zotero.org/groups/4678659/items/3hcasita'
    LIMIT 100
),

-- For each selected URI, prepare the start and end dates
target_dates AS (
    SELECT
        URI,
        annotationDate,
        CASE
            WHEN LENGTH(annotationDate) = 4 AND annotationDate NOT LIKE '%-%'
            THEN annotationDate || '-01-01'
            ELSE annotationDate
        END AS start_date,
        CASE
            WHEN LENGTH(annotationDate) = 4 AND annotationDate NOT LIKE '%-%'
            THEN annotationDate || '-12-31'
            ELSE annotationDate
        END AS end_date
    FROM selected_appellations
),

-- For each selected URI, find matching URIs based on appellation pattern
matching_uris AS (
    SELECT
        sa.URI AS original_URI,
        sa.appellation AS original_appellation,
        a.URI AS found_URI,
        a.appellation AS found_appellation,
        td.start_date,
        td.end_date
    FROM selected_appellations sa
    JOIN target_dates td ON sa.URI = td.URI
    JOIN appellations a ON a.appellation LIKE REPLACE(sa.appellation, '.', '%')
    WHERE a.URI != sa.URI  -- Exclude self-matches
)

-- For each matching URI, check temporal overlap with the original URI
SELECT
    m.original_URI,
    m.original_appellation,
    m.found_URI,
    m.found_appellation,
    pts.earliest_start_date,
    pts.latest_end_date,
    m.start_date AS original_start_date,
    m.end_date AS original_end_date
FROM matching_uris m
JOIN person_temporal_summary pts ON m.found_URI = pts.URI
WHERE pts.earliest_start_date <= m.end_date
  AND pts.latest_end_date >= m.start_date
ORDER BY m.original_URI, m.found_URI;
