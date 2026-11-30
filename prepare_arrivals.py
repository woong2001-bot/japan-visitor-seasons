"""JNTO 확정 연감에서 전국 및 개별 국가·지역을 추출한다."""
from pathlib import Path
import sys
import pandas as pd
from openpyxl import load_workbook

DATA = Path(__file__).parent / "data"
JP = "総数 韓国 中国 台湾 米国 香港 タイ シンガポール マレーシア インドネシア フィリピン ベトナム インド イスラエル トルコ マカオ モンゴル 英国 フランス ドイツ イタリア スペイン ロシア スウェーデン デンマーク ノルウェー フィンランド オランダ スイス ベルギー ポーランド オーストリア ポルトガル アイルランド カナダ メキシコ ブラジル 豪州 ニュージーランド"
KO = "전체 한국 중국 대만 미국 홍콩 태국 싱가포르 말레이시아 인도네시아 필리핀 베트남 인도 이스라엘 튀르키예 마카오 몽골 영국 프랑스 독일 이탈리아 스페인 러시아 스웨덴 덴마크 노르웨이 핀란드 네덜란드 스위스 벨기에 폴란드 오스트리아 포르투갈 아일랜드 캐나다 멕시코 브라질 호주 뉴질랜드"
MARKETS = dict(zip(JP.split(), KO.split(), strict=True))


def extract(path):
    book = load_workbook(path, read_only=True, data_only=True)
    records = []
    for year in (2023, 2024, 2025):
        rows = list(book[str(year)].values)
        assert any("すべて確定値" in str(row[0]).replace("全て", "すべて") for row in rows)
        header = rows[3]
        for row in rows:
            name = str(row[0] or row[1]).strip()
            if name in MARKETS:
                counts = [row[header.index(f"{m}月")] for m in range(1, 13)]
                assert all(type(n) is int and n >= 0 for n in counts)
                assert sum(counts) == row[header.index("累計")], (year, name)
                records.extend((year, m, MARKETS[name], n) for m, n in enumerate(counts, 1))
    book.close()
    frame = pd.DataFrame(records, columns=["연도", "월", "시장", "방문객"])
    assert not frame.duplicated(["연도", "월", "시장"]).any()
    assert len(frame) == 36 * len(MARKETS)
    legacy = pd.read_csv(DATA / "arrivals.csv")
    keys = ["연도", "월", "시장"]
    matched = frame[frame.시장.isin(["한국", "대만", "미국"])]
    pd.testing.assert_frame_equal(legacy.sort_values(keys).reset_index(drop=True),
                                  matched.sort_values(keys).reset_index(drop=True))
    frame.to_csv(DATA / "arrivals_expanded.csv", index=False)
    print(len(frame), "월별 행,", len(frame)//12, "연간 누계 일치, 기존 108행 일치")


if __name__ == "__main__":
    extract(sys.argv[1])
