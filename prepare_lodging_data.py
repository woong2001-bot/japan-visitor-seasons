"""python prepare_lodging_data.py DIRECTORY (2023.xlsx through 2025.xlsx)"""
from pathlib import Path
import re
import sys
import openpyxl
import pandas as pd

OUT = Path(__file__).parent / "data"
MARKETS = dict(zip("韓国 中国 香港 台湾 米国 カナダ 英国 ドイツ フランス ロシア シンガポール タイ マレーシア インド オーストラリア インドネシア ベトナム フィリピン イタリア スペイン その他".split(),
                   "한국 중국 홍콩 대만 미국 캐나다 영국 독일 프랑스 러시아 싱가포르 태국 말레이시아 인도 호주 인도네시아 베트남 필리핀 이탈리아 스페인 기타".split()))
KOREAN = "홋카이도 아오모리 이와테 미야기 아키타 야마가타 후쿠시마 이바라키 도치기 군마 사이타마 지바 도쿄 가나가와 니가타 도야마 이시카와 후쿠이 야마나시 나가노 기후 시즈오카 아이치 미에 시가 교토 오사카 효고 나라 와카야마 돗토리 시마네 오카야마 히로시마 야마구치 도쿠시마 가가와 에히메 고치 후쿠오카 사가 나가사키 구마모토 오이타 미야자키 가고시마 오키나와".split()

def number(cell):
    if isinstance(cell, (float, int)):
        return cell, ""
    raw = str(cell or "").strip()
    if raw.startswith(("*", "＊")):
        return float(raw[1:].replace(",", "")), "*"
    if raw in ("", "-", "－", "…", "X", "x", "秘匿", "―"):
        return None, raw or "blank"
    raise ValueError(f"Unknown source notation: {raw!r}")

def records(sheet):
    rows = list(sheet.values)
    assert str(rows[6][0]).strip().startswith("令和")
    result = {0: ("全国", rows[6])}
    for row in rows[7:]:
        match = re.fullmatch(r"(\d{2})(.+[都道府県])", str(row[0]).strip())
        if match:
            code = int(match[1])
            assert code not in result
            result[code] = (match[2], row)
    assert set(result) == set(range(48))
    return rows[4], result

def extract(directory):
    total, markets = [], []
    names = {}
    for year in [2025, 2024, 2023]:
        book = openpyxl.load_workbook(directory / f"{year}.xlsx", read_only=True, data_only=True)
        for month in range(13):
            period = f"{month}月" if month else "年計"
            _, nights = records(book[f"第2表({period})"])
            _, occupancy = records(book[f"第8表({period})"])
            header, origins = records(book[f"参考第1表({period})"])
            assert list(header[2:23]) == list(MARKETS)
            for code, (name, row) in nights.items():
                assert name == origins[code][0] == occupancy[code][0] == names.setdefault(code,name)
                value, status = number(row[1])
                rate, rate_status = number(occupancy[code][1][1])
                total.append([year,month,code,name,value,status,rate,rate_status])
                for col, market in enumerate(MARKETS.values(), 2):
                    value, status = number(origins[code][1][col])
                    markets.append([year,month,code,market,value,status])
        book.close()
    total = pd.DataFrame(total, columns=['year','month','code','jp','nights','flag','occupancy','occ_flag'])
    markets = pd.DataFrame(markets, columns=['year','month','code','market','nights','flag'])
    total['region'] = total.code.map(dict(enumerate(['전국'] + KOREAN)))
    for df,keys,file in [(total,['year','code'],'prefecture_total_stays.csv'),(markets,['year','code','market'],'prefecture_nationality_stays.csv.gz')]:
        assert not df.duplicated(keys+['month']).any()
        g = df[df.month>0].groupby(keys).nights
        annual = df[df.month==0].set_index(keys).nights
        assert g.size().eq(12).all() and len(g)==len(annual)
        diff = g.sum(min_count=12).sub(annual).dropna()
        print(file,'checks',len(diff),'exact',int(diff.eq(0).sum()),'max abs difference',diff.abs().max(),'flags',df.flag.value_counts().to_dict())
        # Published counts rounded to tens: 12 monthly errors + annual rounding.
        assert diff.abs().max() <= 65
        df.nights = df.nights.astype('Int64')
        df.to_csv(OUT/file,index=False)
if __name__=='__main__':
    extract(Path(sys.argv[1]))
