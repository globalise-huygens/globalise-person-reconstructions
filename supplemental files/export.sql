.headers ON
.mode csv
.output activities.csv
SELECT * from activeAs;
.output stdout

.mode csv
.output appellations.csv
SELECT * from appellations;
.output stdout

.mode csv
.output identities.csv
SELECT * from identities;
.output stdout

.mode csv
.output statuses.csv
SELECT * from statuses;
.output stdout

.mode csv
.output locationRelations.csv
SELECT * from locationRelations;
.output stdout

.mode csv
.output relations.csv
SELECT * from relations;
.output stdout

.mode csv
.output "events.csv"
SELECT * from events;
.output stdout

.mode csv
.output external.csv
SELECT * from externalReferences;
.output stdout