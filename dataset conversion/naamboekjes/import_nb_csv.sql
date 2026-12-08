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

CREATE TABLE "t_persons" (
    "id" INTEGER,
    "URI" TEXT,
    "comment" TEXT
);

.mode csv

-- Import CSV files
.import --csv NBactiveAs_edited.csv t_activeAs
.import --csv NBappellations.csv t_appellations
.import --csv NBidentities.csv t_identities
.import --csv NBpersons.csv t_persons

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

-- Clean up temporary tables
DROP TABLE t_persons;
DROP TABLE t_activeAs;
DROP TABLE t_appellations;
DROP TABLE t_identities;
