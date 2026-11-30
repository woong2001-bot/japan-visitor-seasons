"""python prepare_map.py extracted/N03-20250101_prefecture.shp (GDAL + shapely)"""
from collections import defaultdict
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import pandas as pd
from shapely import make_valid
from shapely.geometry import shape, mapping
from shapely.ops import unary_union

source = Path(sys.argv[1])
with tempfile.TemporaryDirectory() as temp:
    simple = Path(temp)/"simple.json"
    sql = f"SELECT N03_001, geometry FROM '{source.stem}' WHERE ST_Area(geometry)>0.0002"
    subprocess.run(["ogr2ogr","-f","GeoJSON",str(simple),str(source),"-dialect","SQLite",
                    "-sql",sql,"-simplify","0.016","-t_srs","EPSG:4326","-lco","COORDINATE_PRECISION=4"],check=True)
    groups = defaultdict(list)
    for f in json.loads(simple.read_text())["features"]:
        groups[f["properties"]["N03_001"]].append(make_valid(shape(f["geometry"])))
data = Path(__file__).parent/"data"
names = pd.read_csv(data/"prefecture_total_stays.csv").drop_duplicates("code")
features = []
for r in names[names.code>0].itertuples():
    geometry = unary_union(groups.pop(r.jp))
    assert geometry.is_valid and geometry.geom_type in ["MultiPolygon","Polygon"]
    features.append(dict(type="Feature",id=str(r.code),properties=dict(jp=r.jp,region=r.region),geometry=mapping(geometry)))
assert len(features)==47 and not groups
(data/"prefectures.geojson").write_text(json.dumps(dict(type="FeatureCollection",features=features),ensure_ascii=False,separators=(",",":")))
