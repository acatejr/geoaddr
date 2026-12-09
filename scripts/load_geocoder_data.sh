#!/usr/bin/env bash
# Load TIGER geocoder data for one or more states.
#
#   scripts/load_geocoder_data.sh NH
#   scripts/load_geocoder_data.sh NH VT ME
#
# Loads into the database in .env, using local PostGIS tools. If those aren't
# installed, runs in the Docker "db" service instead and loads into its database.
#
# Downloads are kept in data/tiger/ (not in git), or TIGER_DATA_DIR if set.
#
# Uses the loader settings stored in tiger.loader_platform (see
# docs/load-geocoder-data.md, "Without Docker"). Loads the national state/county tables first if
# they are missing. Load each state only
# once: rerunning duplicates its rows.
#
# Keep this compatible with bash 3.2, the version macOS ships.
set -euo pipefail

usage() {
    echo "usage: $0 STATE [STATE...]   (two-letter codes, e.g. NH)" >&2
    exit 2
}

[[ $# -ge 1 ]] || usage

states=()
for arg in "$@"; do
    st=$(tr '[:lower:]' '[:upper:]' <<<"$arg")
    [[ $st =~ ^[A-Z]{2}$ ]] || { echo "invalid state code: $arg" >&2; usage; }
    states+=("$st")
done

cd "$(dirname "${BASH_SOURCE[0]}")/.."

missing=
for tool in psql shp2pgsql wget unzip; do
    command -v "$tool" >/dev/null || missing+=" $tool"
done
if [[ -n $missing ]]; then
    if [[ -n $(docker compose ps -q --status running db 2>/dev/null) ]]; then
        echo "==> running in the Docker db service (not installed here:$missing)"
        exec docker compose exec -T db bash /app/scripts/load_geocoder_data.sh \
            "${states[@]}" </dev/null
    fi
    echo "missing required tools:$missing" >&2
    echo "install them, or start the Docker database: docker compose up -d db" >&2
    exit 1
fi

# Connection settings from the environment (as in the Docker db service) or else the
# project's .env, mapped to libpq variables.
if [[ -z ${POSTGRES_DB:-} ]]; then
    set -a
    # shellcheck disable=SC1091
    . ./.env
    set +a
fi
export PGHOST=${POSTGRES_HOST:-localhost} PGPORT=${POSTGRES_PORT:-5432} \
    PGDATABASE=$POSTGRES_DB PGUSER=$POSTGRES_USER PGPASSWORD=$POSTGRES_PASSWORD
# The loader functions live in the tiger schema and are called unqualified.
export PGOPTIONS='-c search_path=public,tiger'

q() { psql -X -tA -v ON_ERROR_STOP=1 -c "$1"; }

# The generated scripts contain the database's staging folder; swap in ours.
db_staging=$(q "SELECT staging_fold FROM tiger.loader_variables")
staging=${TIGER_DATA_DIR:-$PWD/data/tiger}
mkdir -p "$staging/temp"

run_generated() {
    local script="$staging/$1.sh" generated
    generated=$(q "$2")
    printf '%s\n' "${generated//$db_staging/$staging}" >"$script"
    echo "==> running $script"
    sh "$script"
}

if [[ -z $(q "SELECT to_regclass('tiger_data.state_all')") ]]; then
    run_generated load_nation "SELECT loader_generate_nation_script('sh')"
fi

for st in "${states[@]}"; do
    lower=$(tr '[:upper:]' '[:lower:]' <<<"$st")
    run_generated "load_$lower" \
        "SELECT loader_generate_script(ARRAY['$st'], 'sh')"

    # The generated script keeps going after errors, so check the result.
    if [[ -z $(q "SELECT to_regclass('tiger_data.${lower}_addr')") ]]; then
        echo "load failed: tiger_data.${lower}_addr was not created" >&2
        exit 1
    fi
done

echo "==> adding missing indexes"
q "SELECT install_missing_indexes()" >/dev/null

echo "==> analyzing loaded tables"
for st in "${states[@]}"; do
    lower=$(tr '[:upper:]' '[:lower:]' <<<"$st")
    psql -X -v ON_ERROR_STOP=1 -q <<SQL
SELECT format('VACUUM ANALYZE tiger_data.%I', table_name)
FROM information_schema.tables
WHERE table_schema = 'tiger_data' AND table_name LIKE '${lower}\_%'
\gexec
SQL
done

for st in "${states[@]}"; do
    lower=$(tr '[:upper:]' '[:lower:]' <<<"$st")
    echo "$st addresses: $(q "SELECT count(*) FROM tiger_data.${lower}_addr")"
done
