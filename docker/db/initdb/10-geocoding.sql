-- Runs once, when the data volume is first created.
--
-- Schemas are explicit because the topology and TIGER extensions change the
-- database's search_path, which is where later extensions would end up.

-- Spatial
CREATE EXTENSION IF NOT EXISTS postgis;
CREATE EXTENSION IF NOT EXISTS postgis_raster;
CREATE EXTENSION IF NOT EXISTS postgis_sfcgal;
CREATE EXTENSION IF NOT EXISTS postgis_topology;

-- Geocoding and address parsing
CREATE EXTENSION IF NOT EXISTS fuzzystrmatch;
CREATE EXTENSION IF NOT EXISTS address_standardizer;
CREATE EXTENSION IF NOT EXISTS address_standardizer_data_us;
CREATE EXTENSION IF NOT EXISTS postgis_tiger_geocoder;

-- Address matching
CREATE EXTENSION IF NOT EXISTS pg_trgm SCHEMA public;
CREATE EXTENSION IF NOT EXISTS unaccent SCHEMA public;

-- TIGER loader settings (docs/load-geocoder-data.md, "Without Docker"): use the PG* environment
-- variables instead of hard-coded credentials.
UPDATE tiger.loader_platform
SET declare_sect = 'TMPDIR="${staging_fold}/temp/"
UNZIPTOOL=unzip
WGETTOOL="/usr/bin/wget"
PSQL=psql
SHP2PGSQL=shp2pgsql
cd ${staging_fold}
'
WHERE os = 'sh';

UPDATE tiger.loader_variables SET staging_fold = '/gisdata';
