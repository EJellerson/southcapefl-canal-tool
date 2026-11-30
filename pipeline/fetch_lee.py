"""Download Lee County layers needed for the canal tool (coordinates in EPSG:26917)."""
import sys
import os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from arcgis import fetch_all, save

ROOT = "https://gismapserver.leegov.com/gisserver910/rest/services"
BBOX = {"geometry": "-82.13,26.50,-81.84,26.79", "geometryType": "esriGeometryEnvelope",
        "inSR": 4326, "spatialRel": "esriSpatialRelIntersects"}

what = sys.argv[1:] or ["canals", "hydro", "parcels"]

if "canals" in what:
    save(fetch_all(f"{ROOT}/OpenData/OpenData_Hydro/MapServer/0"), "data/lee_canals.geojson")
if "hydro" in what:
    save(fetch_all(f"{ROOT}/OpenData/OpenData_Hydro/MapServer/2", geometry=BBOX,
                   out_fields="OBJECTID,CODE,TYPE,WATERTYPE,Name"), "data/lee_hydropoly.geojson")
if "parcels" in what:
    fields = ("OBJECTID,STRAP,FOLIOID,SITEADDR,SITENUMBER,SITESTREET,SITEUNIT,SITECITY,SITEZIP,"
              "LANDUSECOD,LANDUSEDES,BOATDOCK,SEAWALL,FRONTAGE,DEPTH,CONDOTYPE,NUMUNITS,"
              "LONGITUDE,LATITUDE,MUNICODE")
    save(fetch_all(f"{ROOT}/Layers/ParcelAddress/MapServer/0", where="SITECITY='CAPE CORAL'",
                   out_fields=fields, max_offset=0.3), "data/parcels.geojson")
print("done", what)
