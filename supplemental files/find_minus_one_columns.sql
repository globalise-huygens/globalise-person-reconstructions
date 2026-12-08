-- Script to find all columns containing -1 values in your SQLite database
-- This creates a subquery to properly filter results

SELECT * FROM (
-- Check persons table
SELECT 'persons' as table_name, 'id' as column_name, COUNT(*) as count_minus_one 
FROM persons WHERE id = -1
UNION ALL
SELECT 'persons', 'URI', COUNT(*) FROM persons WHERE URI = '-1'
UNION ALL
SELECT 'persons', 'comment', COUNT(*) FROM persons WHERE comment = '-1'

-- Check activeAs table
UNION ALL
SELECT 'activeAs' as table_name, 'id' as column_name, COUNT(*) as count_minus_one 
FROM activeAs WHERE id = -1
UNION ALL
SELECT 'activeAs', 'URI', COUNT(*) FROM activeAs WHERE URI = '-1'
UNION ALL
SELECT 'activeAs', 'observation_id', COUNT(*) FROM activeAs WHERE observation_id = '-1'
UNION ALL
SELECT 'activeAs', 'reconstruction_id', COUNT(*) FROM activeAs WHERE reconstruction_id = '-1'
UNION ALL
SELECT 'activeAs', 'original_label', COUNT(*) FROM activeAs WHERE original_label = '-1'
UNION ALL
SELECT 'activeAs', 'activity', COUNT(*) FROM activeAs WHERE activity = '-1'
UNION ALL
SELECT 'activeAs', 'activityType', COUNT(*) FROM activeAs WHERE activityType = '-1'
UNION ALL
SELECT 'activeAs', 'employer', COUNT(*) FROM activeAs WHERE employer = '-1'
UNION ALL
SELECT 'activeAs', 'location', COUNT(*) FROM activeAs WHERE location = '-1'
UNION ALL
SELECT 'activeAs', 'annotationDate', COUNT(*) FROM activeAs WHERE annotationDate = '-1'
UNION ALL
SELECT 'activeAs', 'startDate', COUNT(*) FROM activeAs WHERE startDate = '-1'
UNION ALL
SELECT 'activeAs', 'endDate', COUNT(*) FROM activeAs WHERE endDate = '-1'
UNION ALL
SELECT 'activeAs', 'startDate_min', COUNT(*) FROM activeAs WHERE startDate_min = '-1'
UNION ALL
SELECT 'activeAs', 'startDate_max', COUNT(*) FROM activeAs WHERE startDate_max = '-1'
UNION ALL
SELECT 'activeAs', 'endDate_min', COUNT(*) FROM activeAs WHERE endDate_min = '-1'
UNION ALL
SELECT 'activeAs', 'endDate_max', COUNT(*) FROM activeAs WHERE endDate_max = '-1'
UNION ALL
SELECT 'activeAs', 'observation_source', COUNT(*) FROM activeAs WHERE observation_source = '-1'
UNION ALL
SELECT 'activeAs', 'location_in_observation_source', COUNT(*) FROM activeAs WHERE location_in_observation_source = '-1'
UNION ALL
SELECT 'activeAs', 'reconstruction_source', COUNT(*) FROM activeAs WHERE reconstruction_source = '-1'
UNION ALL
SELECT 'activeAs', 'location_in_reconstruction_source', COUNT(*) FROM activeAs WHERE location_in_reconstruction_source = '-1'
UNION ALL
SELECT 'activeAs', 'comment', COUNT(*) FROM activeAs WHERE comment = '-1'

-- Check appellations table (including the INT column)
UNION ALL
SELECT 'appellations', 'id', COUNT(*) FROM appellations WHERE id = -1
UNION ALL
SELECT 'appellations', 'URI', COUNT(*) FROM appellations WHERE URI = '-1'
UNION ALL
SELECT 'appellations', 'observation_id', COUNT(*) FROM appellations WHERE observation_id = '-1'
UNION ALL
SELECT 'appellations', 'reconstruction_id', COUNT(*) FROM appellations WHERE reconstruction_id = '-1'
UNION ALL
SELECT 'appellations', 'appellation', COUNT(*) FROM appellations WHERE appellation = '-1'
UNION ALL
SELECT 'appellations', 'appellationType', COUNT(*) FROM appellations WHERE appellationType = -1
UNION ALL
SELECT 'appellations', 'annotationDate', COUNT(*) FROM appellations WHERE annotationDate = '-1'
UNION ALL
SELECT 'appellations', 'startDate', COUNT(*) FROM appellations WHERE startDate = '-1'
UNION ALL
SELECT 'appellations', 'endDate', COUNT(*) FROM appellations WHERE endDate = '-1'
UNION ALL
SELECT 'appellations', 'startDate_min', COUNT(*) FROM appellations WHERE startDate_min = '-1'
UNION ALL
SELECT 'appellations', 'startDate_max', COUNT(*) FROM appellations WHERE startDate_max = '-1'
UNION ALL
SELECT 'appellations', 'endDate_min', COUNT(*) FROM appellations WHERE endDate_min = '-1'
UNION ALL
SELECT 'appellations', 'endDate_max', COUNT(*) FROM appellations WHERE endDate_max = '-1'
UNION ALL
SELECT 'appellations', 'toponym', COUNT(*) FROM appellations WHERE toponym = '-1'
UNION ALL
SELECT 'appellations', 'observation_source', COUNT(*) FROM appellations WHERE observation_source = '-1'
UNION ALL
SELECT 'appellations', 'location_in_observation_source', COUNT(*) FROM appellations WHERE location_in_observation_source = '-1'
UNION ALL
SELECT 'appellations', 'reconstruction_source', COUNT(*) FROM appellations WHERE reconstruction_source = '-1'
UNION ALL
SELECT 'appellations', 'location_in_reconstruction_source', COUNT(*) FROM appellations WHERE location_in_reconstruction_source = '-1'
UNION ALL
SELECT 'appellations', 'comment', COUNT(*) FROM appellations WHERE comment = '-1'

-- Check identities table
UNION ALL
SELECT 'identities', 'id', COUNT(*) FROM identities WHERE id = -1
UNION ALL
SELECT 'identities', 'URI', COUNT(*) FROM identities WHERE URI = '-1'
UNION ALL
SELECT 'identities', 'observation_id', COUNT(*) FROM identities WHERE observation_id = '-1'
UNION ALL
SELECT 'identities', 'reconstruction_id', COUNT(*) FROM identities WHERE reconstruction_id = '-1'
UNION ALL
SELECT 'identities', 'original_label', COUNT(*) FROM identities WHERE original_label = '-1'
UNION ALL
SELECT 'identities', 'identity', COUNT(*) FROM identities WHERE identity = '-1'
UNION ALL
SELECT 'identities', 'identityType', COUNT(*) FROM identities WHERE identityType = '-1'
UNION ALL
SELECT 'identities', 'location', COUNT(*) FROM identities WHERE location = '-1'
UNION ALL
SELECT 'identities', 'annotationDate', COUNT(*) FROM identities WHERE annotationDate = '-1'
UNION ALL
SELECT 'identities', 'startDate', COUNT(*) FROM identities WHERE startDate = '-1'
UNION ALL
SELECT 'identities', 'endDate', COUNT(*) FROM identities WHERE endDate = '-1'
UNION ALL
SELECT 'identities', 'startDate_min', COUNT(*) FROM identities WHERE startDate_min = '-1'
UNION ALL
SELECT 'identities', 'startDate_max', COUNT(*) FROM identities WHERE startDate_max = '-1'
UNION ALL
SELECT 'identities', 'endDate_min', COUNT(*) FROM identities WHERE endDate_min = '-1'
UNION ALL
SELECT 'identities', 'endDate_max', COUNT(*) FROM identities WHERE endDate_max = '-1'
UNION ALL
SELECT 'identities', 'observation_source', COUNT(*) FROM identities WHERE observation_source = '-1'
UNION ALL
SELECT 'identities', 'location_in_observation_source', COUNT(*) FROM identities WHERE location_in_observation_source = '-1'
UNION ALL
SELECT 'identities', 'reconstruction_source', COUNT(*) FROM identities WHERE reconstruction_source = '-1'
UNION ALL
SELECT 'identities', 'location_in_reconstruction_source', COUNT(*) FROM identities WHERE location_in_reconstruction_source = '-1'
UNION ALL
SELECT 'identities', 'comment', COUNT(*) FROM identities WHERE comment = '-1'

-- Check statuses table
UNION ALL
SELECT 'statuses', 'id', COUNT(*) FROM statuses WHERE id = -1
UNION ALL
SELECT 'statuses', 'URI', COUNT(*) FROM statuses WHERE URI = '-1'
UNION ALL
SELECT 'statuses', 'observation_id', COUNT(*) FROM statuses WHERE observation_id = '-1'
UNION ALL
SELECT 'statuses', 'reconstruction_id', COUNT(*) FROM statuses WHERE reconstruction_id = '-1'
UNION ALL
SELECT 'statuses', 'original_label', COUNT(*) FROM statuses WHERE original_label = '-1'
UNION ALL
SELECT 'statuses', 'status', COUNT(*) FROM statuses WHERE status = '-1'
UNION ALL
SELECT 'statuses', 'statusType', COUNT(*) FROM statuses WHERE statusType = '-1'
UNION ALL
SELECT 'statuses', 'location', COUNT(*) FROM statuses WHERE location = '-1'
UNION ALL
SELECT 'statuses', 'annotationDate', COUNT(*) FROM statuses WHERE annotationDate = '-1'
UNION ALL
SELECT 'statuses', 'startDate', COUNT(*) FROM statuses WHERE startDate = '-1'
UNION ALL
SELECT 'statuses', 'endDate', COUNT(*) FROM statuses WHERE endDate = '-1'
UNION ALL
SELECT 'statuses', 'startDate_min', COUNT(*) FROM statuses WHERE startDate_min = '-1'
UNION ALL
SELECT 'statuses', 'startDate_max', COUNT(*) FROM statuses WHERE startDate_max = '-1'
UNION ALL
SELECT 'statuses', 'endDate_min', COUNT(*) FROM statuses WHERE endDate_min = '-1'
UNION ALL
SELECT 'statuses', 'endDate_max', COUNT(*) FROM statuses WHERE endDate_max = '-1'
UNION ALL
SELECT 'statuses', 'observation_source', COUNT(*) FROM statuses WHERE observation_source = '-1'
UNION ALL
SELECT 'statuses', 'location_in_observation_source', COUNT(*) FROM statuses WHERE location_in_observation_source = '-1'
UNION ALL
SELECT 'statuses', 'reconstruction_source', COUNT(*) FROM statuses WHERE reconstruction_source = '-1'
UNION ALL
SELECT 'statuses', 'location_in_reconstruction_source', COUNT(*) FROM statuses WHERE location_in_reconstruction_source = '-1'
UNION ALL
SELECT 'statuses', 'comment', COUNT(*) FROM statuses WHERE comment = '-1'

-- Check locationRelations table
UNION ALL
SELECT 'locationRelations', 'id', COUNT(*) FROM locationRelations WHERE id = -1
UNION ALL
SELECT 'locationRelations', 'URI', COUNT(*) FROM locationRelations WHERE URI = '-1'
UNION ALL
SELECT 'locationRelations', 'observation_id', COUNT(*) FROM locationRelations WHERE observation_id = '-1'
UNION ALL
SELECT 'locationRelations', 'reconstruction_id', COUNT(*) FROM locationRelations WHERE reconstruction_id = '-1'
UNION ALL
SELECT 'locationRelations', 'original_label', COUNT(*) FROM locationRelations WHERE original_label = '-1'
UNION ALL
SELECT 'locationRelations', 'locationRelation', COUNT(*) FROM locationRelations WHERE locationRelation = '-1'
UNION ALL
SELECT 'locationRelations', 'location', COUNT(*) FROM locationRelations WHERE location = '-1'
UNION ALL
SELECT 'locationRelations', 'annotationDate', COUNT(*) FROM locationRelations WHERE annotationDate = '-1'
UNION ALL
SELECT 'locationRelations', 'startDate', COUNT(*) FROM locationRelations WHERE startDate = '-1'
UNION ALL
SELECT 'locationRelations', 'endDate', COUNT(*) FROM locationRelations WHERE endDate = '-1'
UNION ALL
SELECT 'locationRelations', 'startDate_min', COUNT(*) FROM locationRelations WHERE startDate_min = '-1'
UNION ALL
SELECT 'locationRelations', 'startDate_max', COUNT(*) FROM locationRelations WHERE startDate_max = '-1'
UNION ALL
SELECT 'locationRelations', 'endDate_min', COUNT(*) FROM locationRelations WHERE endDate_min = '-1'
UNION ALL
SELECT 'locationRelations', 'endDate_max', COUNT(*) FROM locationRelations WHERE endDate_max = '-1'
UNION ALL
SELECT 'locationRelations', 'observation_source', COUNT(*) FROM locationRelations WHERE observation_source = '-1'
UNION ALL
SELECT 'locationRelations', 'location_in_observation_source', COUNT(*) FROM locationRelations WHERE location_in_observation_source = '-1'
UNION ALL
SELECT 'locationRelations', 'reconstruction_source', COUNT(*) FROM locationRelations WHERE reconstruction_source = '-1'
UNION ALL
SELECT 'locationRelations', 'location_in_reconstruction_source', COUNT(*) FROM locationRelations WHERE location_in_reconstruction_source = '-1'
UNION ALL
SELECT 'locationRelations', 'comment', COUNT(*) FROM locationRelations WHERE comment = '-1'

-- Check relations table
UNION ALL
SELECT 'relations', 'id', COUNT(*) FROM relations WHERE id = -1
UNION ALL
SELECT 'relations', 'URI', COUNT(*) FROM relations WHERE URI = '-1'
UNION ALL
SELECT 'relations', 'observation_id', COUNT(*) FROM relations WHERE observation_id = '-1'
UNION ALL
SELECT 'relations', 'reconstruction_id', COUNT(*) FROM relations WHERE reconstruction_id = '-1'
UNION ALL
SELECT 'relations', 'original_label', COUNT(*) FROM relations WHERE original_label = '-1'
UNION ALL
SELECT 'relations', 'relation', COUNT(*) FROM relations WHERE relation = '-1'
UNION ALL
SELECT 'relations', 'otherPerson', COUNT(*) FROM relations WHERE otherPerson = '-1'
UNION ALL
SELECT 'relations', 'annotationDate', COUNT(*) FROM relations WHERE annotationDate = '-1'
UNION ALL
SELECT 'relations', 'startDate', COUNT(*) FROM relations WHERE startDate = '-1'
UNION ALL
SELECT 'relations', 'endDate', COUNT(*) FROM relations WHERE endDate = '-1'
UNION ALL
SELECT 'relations', 'startDate_min', COUNT(*) FROM relations WHERE startDate_min = '-1'
UNION ALL
SELECT 'relations', 'startDate_max', COUNT(*) FROM relations WHERE startDate_max = '-1'
UNION ALL
SELECT 'relations', 'endDate_min', COUNT(*) FROM relations WHERE endDate_min = '-1'
UNION ALL
SELECT 'relations', 'endDate_max', COUNT(*) FROM relations WHERE endDate_max = '-1'
UNION ALL
SELECT 'relations', 'observation_source', COUNT(*) FROM relations WHERE observation_source = '-1'
UNION ALL
SELECT 'relations', 'location_in_observation_source', COUNT(*) FROM relations WHERE location_in_observation_source = '-1'
UNION ALL
SELECT 'relations', 'reconstruction_source', COUNT(*) FROM relations WHERE reconstruction_source = '-1'
UNION ALL
SELECT 'relations', 'location_in_reconstruction_source', COUNT(*) FROM relations WHERE location_in_reconstruction_source = '-1'
UNION ALL
SELECT 'relations', 'comment', COUNT(*) FROM relations WHERE comment = '-1'

-- Check events table
UNION ALL
SELECT 'events', 'id', COUNT(*) FROM events WHERE id = -1
UNION ALL
SELECT 'events', 'URI', COUNT(*) FROM events WHERE URI = '-1'
UNION ALL
SELECT 'events', 'observation_id', COUNT(*) FROM events WHERE observation_id = '-1'
UNION ALL
SELECT 'events', 'reconstruction_id', COUNT(*) FROM events WHERE reconstruction_id = '-1'
UNION ALL
SELECT 'events', 'original_label', COUNT(*) FROM events WHERE original_label = '-1'
UNION ALL
SELECT 'events', 'event', COUNT(*) FROM events WHERE event = '-1'
UNION ALL
SELECT 'events', 'argument', COUNT(*) FROM events WHERE argument = '-1'
UNION ALL
SELECT 'events', 'location', COUNT(*) FROM events WHERE location = '-1'
UNION ALL
SELECT 'events', 'annotationDate', COUNT(*) FROM events WHERE annotationDate = '-1'
UNION ALL
SELECT 'events', 'startDate', COUNT(*) FROM events WHERE startDate = '-1'
UNION ALL
SELECT 'events', 'endDate', COUNT(*) FROM events WHERE endDate = '-1'
UNION ALL
SELECT 'events', 'startDate_min', COUNT(*) FROM events WHERE startDate_min = '-1'
UNION ALL
SELECT 'events', 'startDate_max', COUNT(*) FROM events WHERE startDate_max = '-1'
UNION ALL
SELECT 'events', 'endDate_min', COUNT(*) FROM events WHERE endDate_min = '-1'
UNION ALL
SELECT 'events', 'endDate_max', COUNT(*) FROM events WHERE endDate_max = '-1'
UNION ALL
SELECT 'events', 'observation_source', COUNT(*) FROM events WHERE observation_source = '-1'
UNION ALL
SELECT 'events', 'location_in_observation_source', COUNT(*) FROM events WHERE location_in_observation_source = '-1'
UNION ALL
SELECT 'events', 'reconstruction_source', COUNT(*) FROM events WHERE reconstruction_source = '-1'
UNION ALL
SELECT 'events', 'location_in_reconstruction_source', COUNT(*) FROM events WHERE location_in_reconstruction_source = '-1'
UNION ALL
SELECT 'events', 'comment', COUNT(*) FROM events WHERE comment = '-1'

-- Check externalReferences table
UNION ALL
SELECT 'externalReferences', 'id', COUNT(*) FROM externalReferences WHERE id = -1
UNION ALL
SELECT 'externalReferences', 'URI', COUNT(*) FROM externalReferences WHERE URI = '-1'
UNION ALL
SELECT 'externalReferences', 'reconstruction_id', COUNT(*) FROM externalReferences WHERE reconstruction_id = '-1'
UNION ALL
SELECT 'externalReferences', 'external_db_name', COUNT(*) FROM externalReferences WHERE external_db_name = '-1'
UNION ALL
SELECT 'externalReferences', 'external_id', COUNT(*) FROM externalReferences WHERE external_id = '-1'
UNION ALL
SELECT 'externalReferences', 'external_id_type', COUNT(*) FROM externalReferences WHERE external_id_type = '-1'

-- Check reconstructionSources table
UNION ALL
SELECT 'reconstructionSources', 'id', COUNT(*) FROM reconstructionSources WHERE id = -1
UNION ALL
SELECT 'reconstructionSources', 'Zotero_URI', COUNT(*) FROM reconstructionSources WHERE Zotero_URI = '-1'
UNION ALL
SELECT 'reconstructionSources', 'geographical_scope', COUNT(*) FROM reconstructionSources WHERE geographical_scope = '-1'
UNION ALL
SELECT 'reconstructionSources', 'creation_period_start', COUNT(*) FROM reconstructionSources WHERE creation_period_start = '-1'
UNION ALL
SELECT 'reconstructionSources', 'creation_period_end', COUNT(*) FROM reconstructionSources WHERE creation_period_end = '-1'
UNION ALL
SELECT 'reconstructionSources', 'external_id_type', COUNT(*) FROM reconstructionSources WHERE external_id_type = '-1'
UNION ALL
SELECT 'reconstructionSources', 'comment', COUNT(*) FROM reconstructionSources WHERE comment = '-1'

) WHERE count_minus_one > 0
ORDER BY table_name, column_name;