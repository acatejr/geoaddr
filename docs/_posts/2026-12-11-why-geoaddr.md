---
layout: post
title: "Why I'm building geoaddr"
---

Can PostgreSQL handle geocoding and address matching by itself, without a paid
geocoding service? I'm building geoaddr, a small proof of concept, to find out.

## Three questions about an address

geoaddr is meant to answer three questions:

- **Where is this address?** Geocoding turns an address into coordinates.
- **What address is here?** Reverse geocoding turns coordinates into the nearest
  address.
- **Are these the same address?** Address matching connects different spellings of
  one place.

The third is harder than it looks. Take these three lines:

```text
255 West Alameda Street, Tucson, Arizona 85701
255 W Alameda St, Tucson AZ
255 w. alameda tucson
```

A person can see that they probably mean the same place. To a computer, they're
three different strings.

## Why PostgreSQL?

Much of what I need already exists as PostgreSQL extensions:

- **PostGIS** stores locations and runs spatial queries, such as finding the nearest
  point.
- **postgis_tiger_geocoder** geocodes US addresses using free TIGER data from the
  Census Bureau.
- **pg_trgm** and **fuzzystrmatch** compare text that's similar but not identical.

Running it all in my own database means no per-request fees, and no sending addresses
to another company. The tradeoff is that I have to load and maintain the data, and
TIGER only covers the United States.

## A first query

With a state's TIGER data loaded, geocoding is a SQL query:

```sql
SELECT g.rating,
       ST_X(g.geomout) AS longitude,
       ST_Y(g.geomout) AS latitude,
       pprint_addy(g.addy) AS address
FROM geocode('255 W Alameda St, Tucson, AZ 85701', 1) AS g;
```

The `rating` says how good the match is: 0 is exact, and higher numbers mean less
confidence.

## Where things stand

It's early. The database runs in Docker, a script loads TIGER data one or more states
at a time, and the first geocoding query is written. Reverse geocoding and address
matching come next, along with a FastAPI service to put all three behind a web API.

I'll post here about what works and what doesn't.
