-- Placeholder schema. Revise once the address data source is chosen.
CREATE TABLE addresses (
    id          bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    full_address text NOT NULL,
    normalized  text NOT NULL,
    geom        geometry(Point, 4326) NOT NULL
);

CREATE INDEX addresses_geom_idx ON addresses USING gist (geom);
CREATE INDEX addresses_normalized_trgm_idx
    ON addresses USING gin (normalized gin_trgm_ops);
