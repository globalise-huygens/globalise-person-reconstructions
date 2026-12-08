SELECT URI, appellation, annotationDate FROM appellations
WHERE appellation LIKE REPLACE(
    (SELECT appellation FROM appellations
    WHERE reconstruction_source = 'https://www.zotero.org/groups/4678659/items/3hcasita'
    LIMIT 1),
    '.', '%');



SELECT appellation, annotationDate FROM appellations
    WHERE reconstruction_source = 'https://www.zotero.org/groups/4678659/items/3hcasita'
    LIMIT 1;

SELECT URI, appellation, annotationDate FROM appellations
WHERE appellation LIKE REPLACE(
    (SELECT appellation FROM appellations WHERE URI = 'voc_testamenten_2'),
    '.', '%');

SELECT * FROM person_temporal_summary WHERE URI IN
    (SELECT DISTINCT(URI) FROM appellations
    WHERE appellation LIKE REPLACE(
        (SELECT appellation FROM appellations WHERE URI = 'voc_testamenten_2'),
        '.', '%')) AND earliest_start_date <= 1768 AND latest_end_date >= 1768;


WITH target_date AS (
    SELECT annotationDate,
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
    FROM appellations 
    WHERE URI = 'voc_testamenten_2'
)
SELECT * FROM person_temporal_summary WHERE URI IN
    (SELECT DISTINCT(URI) FROM appellations
    WHERE appellation LIKE REPLACE(
        (SELECT appellation FROM appellations WHERE URI = 'voc_testamenten_2'),
        '.', '%')) 
AND earliest_start_date <= (SELECT end_date FROM target_date)
AND latest_end_date >= (SELECT start_date FROM target_date);