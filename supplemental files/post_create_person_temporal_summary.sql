-- Optimized version using subqueries instead of CTEs and UNION ALL
CREATE VIEW IF NOT EXISTS person_temporal_summary AS
SELECT 
    p.URI,
    p.comment AS person_comment,
    
    -- Earliest annotation date across all tables
    (SELECT MIN(annotationDate) FROM (
        SELECT annotationDate FROM activeAs WHERE URI = p.URI AND annotationDate IS NOT NULL
        UNION ALL
        SELECT annotationDate FROM appellations WHERE URI = p.URI AND annotationDate IS NOT NULL
        UNION ALL
        SELECT annotationDate FROM identities WHERE URI = p.URI AND annotationDate IS NOT NULL
        UNION ALL
        SELECT annotationDate FROM statuses WHERE URI = p.URI AND annotationDate IS NOT NULL
        UNION ALL
        SELECT annotationDate FROM locationRelations WHERE URI = p.URI AND annotationDate IS NOT NULL
        UNION ALL
        SELECT annotationDate FROM relations WHERE URI = p.URI AND annotationDate IS NOT NULL
        UNION ALL
        SELECT annotationDate FROM events WHERE URI = p.URI AND annotationDate IS NOT NULL
    )) AS earliest_annotation_date,
    
    -- Latest annotation date across all tables
    (SELECT MAX(annotationDate) FROM (
        SELECT annotationDate FROM activeAs WHERE URI = p.URI AND annotationDate IS NOT NULL
        UNION ALL
        SELECT annotationDate FROM appellations WHERE URI = p.URI AND annotationDate IS NOT NULL
        UNION ALL
        SELECT annotationDate FROM identities WHERE URI = p.URI AND annotationDate IS NOT NULL
        UNION ALL
        SELECT annotationDate FROM statuses WHERE URI = p.URI AND annotationDate IS NOT NULL
        UNION ALL
        SELECT annotationDate FROM locationRelations WHERE URI = p.URI AND annotationDate IS NOT NULL
        UNION ALL
        SELECT annotationDate FROM relations WHERE URI = p.URI AND annotationDate IS NOT NULL
        UNION ALL
        SELECT annotationDate FROM events WHERE URI = p.URI AND annotationDate IS NOT NULL
    )) AS latest_annotation_date,
    
    -- Earliest start date from the 4 specified tables
    (SELECT MIN(effectiveStartDate) FROM (
        SELECT effectiveStartDate FROM activeAs_with_ranges WHERE URI = p.URI AND effectiveStartDate IS NOT NULL
        UNION ALL
        SELECT effectiveStartDate FROM identities_with_ranges WHERE URI = p.URI AND effectiveStartDate IS NOT NULL
        UNION ALL
        SELECT effectiveStartDate FROM locationRelations_with_ranges WHERE URI = p.URI AND effectiveStartDate IS NOT NULL
        UNION ALL
        SELECT effectiveStartDate FROM relations_with_ranges WHERE URI = p.URI AND effectiveStartDate IS NOT NULL
    )) AS earliest_start_date,
    
    -- Latest end date from the 4 specified tables
    (SELECT MAX(effectiveEndDate) FROM (
        SELECT effectiveEndDate FROM activeAs_with_ranges WHERE URI = p.URI AND effectiveEndDate IS NOT NULL
        UNION ALL
        SELECT effectiveEndDate FROM identities_with_ranges WHERE URI = p.URI AND effectiveEndDate IS NOT NULL
        UNION ALL
        SELECT effectiveEndDate FROM locationRelations_with_ranges WHERE URI = p.URI AND effectiveEndDate IS NOT NULL
        UNION ALL
        SELECT effectiveEndDate FROM relations_with_ranges WHERE URI = p.URI AND effectiveEndDate IS NOT NULL
    )) AS latest_end_date

FROM persons p
ORDER BY p.URI;