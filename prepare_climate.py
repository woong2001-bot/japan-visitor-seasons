"""python prepare_climate.py /path/to/JMA-archives (shapely needed only here)."""
import csv
import json
import sys
from pathlib import Path
from zipfile import ZipFile

import pandas as pd
from shapely.geometry import Point, shape

DATA = Path(__file__).parent / "data"
SOURCE = "https://www.data.jma.go.jp/stats/data/mdrr/normal/index.html"
# AMeDAS station IDs in prefecture-code order. Use IDs because names can repeat.
IDS = """14163 31312 33431 34392 32402 35426 36127 40201 41277 42251 43241
45212 44132 46106 54232 55102 56227 57066 49142 48156 52586 50331 51106
53133 60216 61286 62078 63518 64036 65042 69122 68132 66408 67437 81286
71106 72086 73166 74182 82182 85142 84496 86141 83216 87376 88317 91197""".split()
STATIONS = """삿포로 아오모리 모리오카 센다이 아키타 야마가타 후쿠시마 미토 우쓰노미야 마에바시 사이타마
지바 도쿄 요코하마 니가타 도야마 가나자와 후쿠이 고후 나가노 기후 시즈오카 나고야
쓰 오쓰 교토 오사카 고베 나라 와카야마 돗토리 마쓰에 오카야마 히로시마 야마구치
도쿠시마 다카마쓰 마쓰야마 고치 후쿠오카 사가 나가사키 구마모토 오이타 미야자키 가고시마 나하""".split()
ELEMENTS = {"0500":"mean_temperature", "4000":"precipitation", "3500":"sunshine_hours"}


def extract(directory):
    with ZipFile(directory / "amedas_station_index.zip") as archive:
        lines = archive.read("amedas_station_index.csv").decode("cp932").splitlines()
    station_index = {r[0]:r for r in list(csv.reader(lines))[2:]}
    geometry = json.loads((DATA / "prefectures.geojson").read_text())
    regions = {int(f["id"]):f for f in geometry["features"]}
    records = []
    with ZipFile(directory / "normal_amedas_monthly.zip") as archive:
        for code, (station_id, name) in enumerate(zip(IDS, STATIONS, strict=True), 1):
            station = station_index[station_id]
            point = Point(float(station[6])+float(station[7])/60,
                          float(station[4])+float(station[5])/60)
            feature = regions[code]
            # JMA lists coastal station 45212 at Chiba City, Chuo-ku, Chuoport.
            # Its point is just outside our simplified shoreline.
            if station_id == "45212":
                assert code == 12 and station[1].strip() == "千葉"
                assert shape(feature["geometry"]).distance(point) < 0.002
            else:
                assert shape(feature["geometry"]).covers(point), (code, station_id, name)
            file = f"monthly/area{station_id[:2]}/nml_amd_m_{station_id}.csv"
            rows = list(csv.reader(archive.read(file).decode("ascii").splitlines()))
            elements = {r[2]:r for r in rows if r[2] in ELEMENTS}
            assert set(elements) == set(ELEMENTS)
            for month in range(1, 13):
                result = dict(code=code, prefecture=feature["properties"]["region"],
                              station=name, station_id=station_id, station_jp=station[1].strip(),
                              month=month, normal_period="1991-2020", source=SOURCE)
                for key, field in ELEMENTS.items():
                    r = elements[key]
                    assert r[:2]==["21", station_id] and r[3:6]==["30","1991","2020"]
                    pos = 6 + 2*(month-1)
                    assert r[pos+1] in ("0","8")
                    result[field] = int(r[pos])/10 if r[pos+1]=="8" else None
                records.append(result)
    frame = pd.DataFrame(records)
    assert len(frame)==564 and not frame.duplicated(["code","month"]).any()
    frame.to_csv(DATA / "climate_normals.csv", index=False)
    print(frame[list(ELEMENTS.values())].count())


if __name__=="__main__":
    extract(Path(sys.argv[1]))
