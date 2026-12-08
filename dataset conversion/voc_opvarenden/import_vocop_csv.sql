-- Create temporary tables for import
CREATE TABLE "t_activeAs" (
    "id" INTEGER,
    "URI" TEXT,
    "observation_id" TEXT,
    "reconstruction_id" TEXT,
    "original_label" TEXT,
    "activity" TEXT,
    "activityType" TEXT,
    "employer" TEXT,
    "location" TEXT,
    "original_location_description" TEXT,
    "annotationDate" TEXT,
    "startDate" TEXT,
    "endDate" TEXT,
    "startDate_min" TEXT,
    "startDate_max" TEXT,
    "endDate_min" TEXT,
    "endDate_max" TEXT,
    "observation_source" TEXT,
    "location_in_observation_source" TEXT,
    "reconstruction_source" TEXT,
    "location_in_reconstruction_source" TEXT,
    "comment" TEXT
);

CREATE TABLE "t_appellations" (
    "id" INTEGER,
    "URI" TEXT,
    "observation_id" TEXT,
    "reconstruction_id" TEXT,
    "appellation" TEXT,
    "appellationType" INT,
    "annotationDate" TEXT,
    "startDate" TEXT,
    "endDate" TEXT,
    "startDate_min" TEXT,
    "startDate_max" TEXT,
    "endDate_min" TEXT,
    "endDate_max" TEXT,
    "toponym" TEXT,
    "observation_source" TEXT,
    "location_in_observation_source" TEXT,
    "reconstruction_source" TEXT,
    "location_in_reconstruction_source" TEXT,
    "comment" TEXT
);

CREATE TABLE "t_identities" (
    "id" INTEGER,
    "URI" TEXT,
    "observation_id" TEXT,
    "reconstruction_id" TEXT,
    "original_label" TEXT,
    "identity" TEXT,
    "identityType" TEXT,
    "location" TEXT,
    "original_location_description" TEXT,
    "annotationDate" TEXT,
    "startDate" TEXT,
    "endDate" TEXT,
    "startDate_min" TEXT,
    "startDate_max" TEXT,
    "endDate_min" TEXT,
    "endDate_max" TEXT,
    "observation_source" TEXT,
    "location_in_observation_source" TEXT,
    "reconstruction_source" TEXT,
    "location_in_reconstruction_source" TEXT,
    "comment" TEXT
);

CREATE TABLE "t_statuses" (
    "id" INTEGER,
    "URI" TEXT,
    "observation_id" TEXT,
    "reconstruction_id" TEXT,
    "original_label" TEXT,
    "status" TEXT,
    "statusType" TEXT,
    "location" TEXT,
    "original_location_description" TEXT,
    "annotationDate" TEXT,
    "startDate" TEXT,
    "endDate" TEXT,
    "startDate_min" TEXT,
    "startDate_max" TEXT,
    "endDate_min" TEXT,
    "endDate_max" TEXT,
    "observation_source" TEXT,
    "location_in_observation_source" TEXT,
    "reconstruction_source" TEXT,
    "location_in_reconstruction_source" TEXT,
    "comment" TEXT
);

CREATE TABLE "t_locationRelations" (
    "id" INTEGER,
    "URI" TEXT,
    "observation_id" TEXT,
    "reconstruction_id" TEXT,
    "original_label" TEXT,
    "locationRelation" TEXT,
    "location" TEXT,
    "original_location_description" TEXT,
    "annotationDate" TEXT,
    "startDate" TEXT,
    "endDate" TEXT,
    "startDate_min" TEXT,
    "startDate_max" TEXT,
    "endDate_min" TEXT,
    "endDate_max" TEXT,
    "observation_source" TEXT,
    "location_in_observation_source" TEXT,
    "reconstruction_source" TEXT,
    "location_in_reconstruction_source" TEXT,
    "comment" TEXT
);

CREATE TABLE "t_relations" (
    "id" INTEGER,
    "URI" TEXT,
    "observation_id" TEXT,
    "reconstruction_id" TEXT,
    "original_label" TEXT,
    "relation" TEXT,
    "otherPerson" TEXT,
    "annotationDate" TEXT,
    "startDate" TEXT,
    "endDate" TEXT,
    "startDate_min" TEXT,
    "startDate_max" TEXT,
    "endDate_min" TEXT,
    "endDate_max" TEXT,
    "observation_source" TEXT,
    "location_in_observation_source" TEXT,
    "reconstruction_source" TEXT,
    "location_in_reconstruction_source" TEXT,
    "comment" TEXT
);

CREATE TABLE "t_events" (
    "id" INTEGER,
    "URI" TEXT,
    "observation_id" TEXT,
    "reconstruction_id" TEXT,
    "original_label" TEXT,
    "event" TEXT,
    "argument" TEXT,
    "location" TEXT,
    "original_location_description" TEXT,
    "annotationDate" TEXT,
    "startDate" TEXT,
    "endDate" TEXT,
    "startDate_min" TEXT,
    "startDate_max" TEXT,
    "endDate_min" TEXT,
    "endDate_max" TEXT,
    "observation_source" TEXT,
    "location_in_observation_source" TEXT,
    "reconstruction_source" TEXT,
    "location_in_reconstruction_source" TEXT,
    "comment" TEXT
);

CREATE TABLE "t_externalReferences" (
    "id" INTEGER,
    "URI" TEXT,
    "reconstruction_id" TEXT,
    "external_db_name" TEXT,
    "external_id" TEXT,
    "external_id_type" TEXT
);

CREATE TABLE "t_persons" (
    "id" INTEGER,
    "URI" TEXT,
    "comment" TEXT
);

.mode csv

-- Import CSV files
.import --csv --skip 1 linked_activities.csv t_activeAs
.import --csv --skip 1 appellations.csv t_appellations
.import --csv --skip 1 identities.csv t_identities
.import --csv --skip 1 linked_locationRelations.csv t_locationRelations
.import --csv --skip 1 statuses.csv t_statuses
.import --csv --skip 1 relations.csv t_relations
.import --csv --skip 1 events.csv t_events
.import --csv --skip 1 external_references.csv t_externalReferences
.import --csv --skip 1 overview.csv t_persons

-- Insert into main tables
INSERT INTO persons ("URI", "comment") 
SELECT "URI", "comment" FROM t_persons;

INSERT INTO activeAs (
    "URI", 
    "observation_id",
    "reconstruction_id",
    "original_label",
    "activity",
    "activityType",
    "employer",
    "location",
    "original_location_description",
    "annotationDate",
    "startDate",
    "endDate",
    "startDate_min",
    "startDate_max",
    "endDate_min",
    "endDate_max",
    "observation_source",
    "location_in_observation_source",
    "reconstruction_source",
    "location_in_reconstruction_source",
    "comment") 
SELECT 
    "URI", 
    "observation_id",
    "reconstruction_id",
    "original_label",
    "activity",
    "activityType",
    "employer",
    "location",
    "original_location_description",
    "annotationDate",
    "startDate",
    "endDate",
    "startDate_min",
    "startDate_max",
    "endDate_min",
    "endDate_max",
    "observation_source",
    "location_in_observation_source",
    "reconstruction_source",
    "location_in_reconstruction_source",
    "comment"
FROM t_activeAs;

INSERT INTO appellations (
    "URI", 
    "observation_id",
    "reconstruction_id",
    "appellation",
    "appellationType",
    "annotationDate",
    "startDate",
    "endDate",
    "startDate_min",
    "startDate_max",
    "endDate_min",
    "endDate_max",
    "toponym",
    "observation_source",
    "location_in_observation_source",
    "reconstruction_source",
    "location_in_reconstruction_source",
    "comment") 
SELECT 
    "URI", 
    "observation_id",
    "reconstruction_id",
    "appellation",
    "appellationType",
    "annotationDate",
    "startDate",
    "endDate",
    "startDate_min",
    "startDate_max",
    "endDate_min",
    "endDate_max",
    "toponym",
    "observation_source",
    "location_in_observation_source",
    "reconstruction_source",
    "location_in_reconstruction_source",
    "comment"
FROM t_appellations;

INSERT INTO identities (
    "URI", 
    "observation_id",
    "reconstruction_id",
    "original_label",
    "identity",
    "identityType",
    "location",
    "original_location_description",
    "annotationDate",
    "startDate",
    "endDate",
    "startDate_min",
    "startDate_max",
    "endDate_min",
    "endDate_max",
    "observation_source",
    "location_in_observation_source",
    "reconstruction_source",
    "location_in_reconstruction_source",
    "comment") 
SELECT 
    "URI", 
    "observation_id",
    "reconstruction_id",
    "original_label",
    "identity",
    "identityType",
    "location",
    "original_location_description",
    "annotationDate",
    "startDate",
    "endDate",
    "startDate_min",
    "startDate_max",
    "endDate_min",
    "endDate_max",
    "observation_source",
    "location_in_observation_source",
    "reconstruction_source",
    "location_in_reconstruction_source",
    "comment"
FROM t_identities;    

INSERT INTO statuses (
    "URI", 
    "observation_id",
    "reconstruction_id",
    "original_label",
    "status",
    "statusType",
    "location",
    "original_location_description",
    "annotationDate",
    "startDate",
    "endDate",
    "startDate_min",
    "startDate_max",
    "endDate_min",
    "endDate_max",
    "observation_source",
    "location_in_observation_source",
    "reconstruction_source",
    "location_in_reconstruction_source",
    "comment") 
SELECT 
    "URI", 
    "observation_id",
    "reconstruction_id",
    "original_label",
    "status",
    "statusType",
    "location",
    "original_location_description",
    "annotationDate",
    "startDate",
    "endDate",
    "startDate_min",
    "startDate_max",
    "endDate_min",
    "endDate_max",
    "observation_source",
    "location_in_observation_source",
    "reconstruction_source",
    "location_in_reconstruction_source",
    "comment"
FROM t_statuses;

INSERT INTO locationRelations (
    "URI", 
    "observation_id",
    "reconstruction_id",
    "original_label",
    "locationRelation",
    "location",
    "original_location_description",
    "annotationDate",
    "startDate",
    "endDate",
    "startDate_min",
    "startDate_max",
    "endDate_min",
    "endDate_max",
    "observation_source",
    "location_in_observation_source",
    "reconstruction_source",
    "location_in_reconstruction_source",
    "comment") 
SELECT 
    "URI", 
    "observation_id",
    "reconstruction_id",
    "original_label",
    "locationRelation",
    "location",
    "original_location_description",
    "annotationDate",
    "startDate",
    "endDate",
    "startDate_min",
    "startDate_max",
    "endDate_min",
    "endDate_max",
    "observation_source",
    "location_in_observation_source",
    "reconstruction_source",
    "location_in_reconstruction_source",
    "comment"
FROM t_locationRelations;

INSERT INTO relations (
    "URI", 
    "observation_id",
    "reconstruction_id",
    "original_label",
    "relation",
    "otherPerson",
    "annotationDate",
    "startDate",
    "endDate",
    "startDate_min",
    "startDate_max",
    "endDate_min",
    "endDate_max",
    "observation_source",
    "location_in_observation_source",
    "reconstruction_source",
    "location_in_reconstruction_source",
    "comment") 
SELECT 
    "URI", 
    "observation_id",
    "reconstruction_id",
    "original_label",
    "relation",
    "otherPerson",
    "annotationDate",
    "startDate",
    "endDate",
    "startDate_min",
    "startDate_max",
    "endDate_min",
    "endDate_max",
    "observation_source",
    "location_in_observation_source",
    "reconstruction_source",
    "location_in_reconstruction_source",
    "comment"
FROM t_relations;

INSERT INTO events (
    "URI", 
    "observation_id",
    "reconstruction_id",
    "original_label",
    "event",
    "argument",
    "location",
    "original_location_description",
    "annotationDate",
    "startDate",
    "endDate",
    "startDate_min",
    "startDate_max",
    "endDate_min",
    "endDate_max",
    "observation_source",
    "location_in_observation_source",
    "reconstruction_source",
    "location_in_reconstruction_source",
    "comment") 
SELECT 
    "URI", 
    "observation_id",
    "reconstruction_id",
    "original_label",
    "event",
    "argument",
    "location",
    "original_location_description",
    "annotationDate",
    "startDate",
    "endDate",
    "startDate_min",
    "startDate_max",
    "endDate_min",
    "endDate_max",
    "observation_source",
    "location_in_observation_source",
    "reconstruction_source",
    "location_in_reconstruction_source",
    "comment"
FROM t_events;

INSERT INTO externalReferences (
    "URI",
    "reconstruction_id",
    "external_db_name",
    "external_id",
    "external_id_type") 
SELECT 
    "URI",
    "reconstruction_id",
    "external_db_name",
    "external_id",
    "external_id_type"
FROM t_externalReferences;

-- Clean up temporary tables
DROP TABLE t_persons;
DROP TABLE t_activeAs;
DROP TABLE t_appellations;
DROP TABLE t_identities;
DROP TABLE t_statuses;
DROP TABLE t_locationRelations;
DROP TABLE t_relations;
DROP TABLE t_events;
DROP TABLE t_externalReferences;