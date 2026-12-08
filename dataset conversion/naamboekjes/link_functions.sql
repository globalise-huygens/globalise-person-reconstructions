-- Create temporary tables for import
CREATE TABLE "t_linking" ( 
    "original_label" TEXT,
    "URI" TEXT
);

CREATE TABLE "t_delete" ( 
    "original_label" TEXT
);

-- Import CSV files
.mode csv
.import --csv --skip 1 C:/Users/kayp/GitHub/personsdataset/database/conversion_to_model/naamboekjes/source_material/alt_link_list.csv t_linking
.import --csv C:/Users/kayp/GitHub/personsdataset/database/conversion_to_model/naamboekjes/source_material/dont.csv t_delete

UPDATE activeAs SET activity = LTRIM(activity);.s

DELETE FROM "activeAs" WHERE "activity" IN (SELECT * from t_delete);

UPDATE activeAs SET activity = t_linking.URI FROM t_linking WHERE activeAs.activity = t_linking.original_label;

-- Clean up temporary tables
DROP TABLE t_linking;
DROP TABLE t_delete;
