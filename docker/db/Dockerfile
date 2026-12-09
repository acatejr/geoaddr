# Built on the official image because postgis/postgis has no arm64 build.
FROM postgres:18-trixie

# Server extensions, then the tools the TIGER loader scripts call
# (shp2pgsql is in the postgis package; psql is already in the base image).
RUN apt-get update \
    && apt-get install -y --no-install-recommends \
        postgresql-18-postgis-3 \
        postgresql-18-postgis-3-scripts \
        postgresql-18-postgis-tiger-geocoder \
        postgresql-18-address-standardizer \
        ca-certificates \
        postgis \
        unzip \
        wget \
    && rm -rf /var/lib/apt/lists/*

COPY initdb/ /docker-entrypoint-initdb.d/
