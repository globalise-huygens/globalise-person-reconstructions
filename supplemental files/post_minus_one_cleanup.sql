-- Script to convert all -1 values to NULL in your SQLite database
-- IMPORTANT: Backup your database before running this!

BEGIN TRANSACTION;

-- activeAs table updates
UPDATE activeAs SET activity = NULL WHERE activity = '-1';
UPDATE activeAs SET annotationDate = NULL WHERE annotationDate = '-1';
UPDATE activeAs SET comment = NULL WHERE comment = '-1';
UPDATE activeAs SET employer = NULL WHERE employer = '-1';
UPDATE activeAs SET endDate = NULL WHERE endDate = '-1';
UPDATE activeAs SET endDate_max = NULL WHERE endDate_max = '-1';
UPDATE activeAs SET endDate_min = NULL WHERE endDate_min = '-1';
UPDATE activeAs SET location = NULL WHERE location = '-1';
UPDATE activeAs SET location_in_observation_source = NULL WHERE location_in_observation_source = '-1';
UPDATE activeAs SET observation_id = NULL WHERE observation_id = '-1';
UPDATE activeAs SET reconstruction_id = NULL WHERE reconstruction_id = '-1';
UPDATE activeAs SET startDate = NULL WHERE startDate = '-1';
UPDATE activeAs SET startDate_max = NULL WHERE startDate_max = '-1';
UPDATE activeAs SET startDate_min = NULL WHERE startDate_min = '-1';

-- appellations table updates
UPDATE appellations SET annotationDate = NULL WHERE annotationDate = '-1';
UPDATE appellations SET appellationType = NULL WHERE appellationType = -1;
UPDATE appellations SET comment = NULL WHERE comment = '-1';
UPDATE appellations SET endDate = NULL WHERE endDate = '-1';
UPDATE appellations SET endDate_max = NULL WHERE endDate_max = '-1';
UPDATE appellations SET endDate_min = NULL WHERE endDate_min = '-1';
UPDATE appellations SET location_in_observation_source = NULL WHERE location_in_observation_source = '-1';
UPDATE appellations SET observation_id = NULL WHERE observation_id = '-1';
UPDATE appellations SET reconstruction_id = NULL WHERE reconstruction_id = '-1';
UPDATE appellations SET startDate = NULL WHERE startDate = '-1';
UPDATE appellations SET startDate_max = NULL WHERE startDate_max = '-1';
UPDATE appellations SET startDate_min = NULL WHERE startDate_min = '-1';
UPDATE appellations SET toponym = NULL WHERE toponym = '-1';

-- events table updates
UPDATE events SET annotationDate = NULL WHERE annotationDate = '-1';
UPDATE events SET comment = NULL WHERE comment = '-1';
UPDATE events SET endDate = NULL WHERE endDate = '-1';
UPDATE events SET endDate_max = NULL WHERE endDate_max = '-1';
UPDATE events SET endDate_min = NULL WHERE endDate_min = '-1';
UPDATE events SET location = NULL WHERE location = '-1';
UPDATE events SET location_in_observation_source = NULL WHERE location_in_observation_source = '-1';
UPDATE events SET observation_id = NULL WHERE observation_id = '-1';
UPDATE events SET reconstruction_id = NULL WHERE reconstruction_id = '-1';
UPDATE events SET startDate = NULL WHERE startDate = '-1';
UPDATE events SET startDate_max = NULL WHERE startDate_max = '-1';
UPDATE events SET startDate_min = NULL WHERE startDate_min = '-1';

-- identities table updates
UPDATE identities SET comment = NULL WHERE comment = '-1';
UPDATE identities SET endDate = NULL WHERE endDate = '-1';
UPDATE identities SET endDate_max = NULL WHERE endDate_max = '-1';
UPDATE identities SET endDate_min = NULL WHERE endDate_min = '-1';
UPDATE identities SET location = NULL WHERE location = '-1';
UPDATE identities SET location_in_observation_source = NULL WHERE location_in_observation_source = '-1';
UPDATE identities SET observation_id = NULL WHERE observation_id = '-1';
UPDATE identities SET original_label = NULL WHERE original_label = '-1';
UPDATE identities SET reconstruction_id = NULL WHERE reconstruction_id = '-1';
UPDATE identities SET startDate = NULL WHERE startDate = '-1';
UPDATE identities SET startDate_max = NULL WHERE startDate_max = '-1';
UPDATE identities SET startDate_min = NULL WHERE startDate_min = '-1';

-- locationRelations table updates
UPDATE locationRelations SET annotationDate = NULL WHERE annotationDate = '-1';
UPDATE locationRelations SET comment = NULL WHERE comment = '-1';
UPDATE locationRelations SET endDate = NULL WHERE endDate = '-1';
UPDATE locationRelations SET endDate_max = NULL WHERE endDate_max = '-1';
UPDATE locationRelations SET endDate_min = NULL WHERE endDate_min = '-1';
UPDATE locationRelations SET location = NULL WHERE location = '-1';
UPDATE locationRelations SET location_in_observation_source = NULL WHERE location_in_observation_source = '-1';
UPDATE locationRelations SET observation_id = NULL WHERE observation_id = '-1';
UPDATE locationRelations SET reconstruction_id = NULL WHERE reconstruction_id = '-1';
UPDATE locationRelations SET startDate = NULL WHERE startDate = '-1';
UPDATE locationRelations SET startDate_max = NULL WHERE startDate_max = '-1';
UPDATE locationRelations SET startDate_min = NULL WHERE startDate_min = '-1';

-- persons table updates
UPDATE persons SET comment = NULL WHERE comment = '-1';

-- relations table updates
UPDATE relations SET comment = NULL WHERE comment = '-1';
UPDATE relations SET endDate = NULL WHERE endDate = '-1';
UPDATE relations SET endDate_max = NULL WHERE endDate_max = '-1';
UPDATE relations SET endDate_min = NULL WHERE endDate_min = '-1';
UPDATE relations SET observation_id = NULL WHERE observation_id = '-1';
UPDATE relations SET startDate = NULL WHERE startDate = '-1';
UPDATE relations SET startDate_max = NULL WHERE startDate_max = '-1';
UPDATE relations SET startDate_min = NULL WHERE startDate_min = '-1';

-- statuses table updates
UPDATE statuses SET annotationDate = NULL WHERE annotationDate = '-1';
UPDATE statuses SET comment = NULL WHERE comment = '-1';
UPDATE statuses SET endDate = NULL WHERE endDate = '-1';
UPDATE statuses SET endDate_max = NULL WHERE endDate_max = '-1';
UPDATE statuses SET endDate_min = NULL WHERE endDate_min = '-1';
UPDATE statuses SET location_in_observation_source = NULL WHERE location_in_observation_source = '-1';
UPDATE statuses SET observation_id = NULL WHERE observation_id = '-1';
UPDATE statuses SET reconstruction_id = NULL WHERE reconstruction_id = '-1';
UPDATE statuses SET startDate = NULL WHERE startDate = '-1';
UPDATE statuses SET startDate_max = NULL WHERE startDate_max = '-1';
UPDATE statuses SET startDate_min = NULL WHERE startDate_min = '-1';
UPDATE statuses SET statusType = NULL WHERE statusType = '-1';

-- Show summary of changes
SELECT 'Update completed. Run VACUUM to reclaim space.' as message;

-- Uncomment the line below if everything looks good:
COMMIT;
VACUUM;

-- If you need to rollback (run this instead of COMMIT):
-- ROLLBACK;