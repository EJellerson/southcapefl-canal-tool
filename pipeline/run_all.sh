#!/usr/bin/env bash
# Rebuild data.json from public GIS data. Run from the repo root:  bash pipeline/run_all.sh
# Needs: python3 with numpy scipy pandas geopandas shapely pyproj rasterio scikit-image pyarrow
set -euo pipefail
export PYTHONPATH=pipeline
mkdir -p data out/web
python3 pipeline/fetch_lee.py            # canals, tidal water near the city, Cape Coral parcels
python3 pipeline/fetch_extra.py          # wide tidal water, roads, bridges (NBI + OSM), culverts, Ceitus outlet
python3 -c "import geopandas as g; g.read_file('data/parcels.geojson').set_crs(26917, allow_override=True).to_parquet('data/parcels.parquet')"
python3 pipeline/build_raster.py         # 5 m water raster: land / fresh / salt / open water
python3 pipeline/connectors_infer.py     # narrow road gaps between salt canals
python3 pipeline/connectors_bridges.py   # mapped bridges (OSM + NBI); culverts stay closed
python3 pipeline/connectors_final.py     # combine evidence + Ceitus outlet
python3 pipeline/route.py                # shortest water path from every waterfront parcel
python3 pipeline/fetch_city_bridges.py   # City of Cape Coral bridge inventory with vertical clearances
python3 pipeline/bridges.py              # clearances onto the route crossings (lower figure wins)
python3 pipeline/export_web.py final     # compact JSON for the page
cp out/web/data.json data.json
echo "data.json rebuilt"
