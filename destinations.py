from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

from demand import monthly_demand

QUIET = "상대적으로 조용한 여행지"
POPULAR = "인기 있는 여행지"
WEATHER = {"mean_temperature": "평균 기온(℃)", "precipitation": "강수량(mm)",
           "sunshine_hours": "일조시간(h)"}


@st.cache_data
def load_climate():
    return pd.read_csv(Path(__file__).parent / "data/climate_normals.csv")


def climate_text(climate, code, month):
    matching = climate[(climate.code == code) & (climate.month == month)]
    if matching.empty:
        return "이 지역·월에 연결된 관측소 평년값이 없습니다."
    row = matching.iloc[0]
    values = [f"{label} {row[field]:,.1f}" for field, label in WEATHER.items()
              if pd.notna(row[field])]
    return f"{row.station} 관측소 · {month}월 평년　" + ("　·　".join(values) or "자료 없음")


@st.cache_data
def monthly_averages(total):
    years = [monthly_demand(total, year) for year in (2023, 2024, 2025)]
    monthly = pd.concat(years, ignore_index=True)
    metrics = ["nights", "index", "occupancy"]
    complete = monthly.dropna(subset=metrics).groupby(["month", "code", "region"])
    averages = complete[metrics].mean()
    # Three distinct years, with one complete observation per year.
    return averages[(complete.year.nunique() == 3) & (complete.size() == 3)].reset_index()


def rank_regions(averages, month, style):
    view = averages[averages.month == month].copy()
    primary = "index" if style == QUIET else "nights"
    # Larger percentile = closer to the preference (ascending=False rewards low values).
    ascending = style == POPULAR
    ranks = view[[primary, "occupancy"]].round(10).rank(method="average", ascending=ascending)
    view["score"] = 100 * ranks.mean(axis=1) / len(view)
    return view.sort_values(["score", primary, "code"], ascending=[False, not ascending, True])


def recommend(total, climate):
    st.subheader("어느 달에, 어느 지역으로 떠날까요?")
    st.write("여행 시기와 선호하는 여행 스타일을 선택하고 나에게 맞는 일본 여행지를 찾아보세요.")
    a, b = st.columns(2)
    month = a.selectbox("여행 예정 월", range(1, 13), index=9, format_func=lambda m:f"{m}월", key="pick_month")
    style = b.radio("선호하는 여행 스타일", [QUIET, POPULAR], key="pick_style")
    ranked = rank_regions(monthly_averages(total), month, style)
    primary = "평소 대비 숙박 수요 집중 지수" if style == QUIET else "전체 숙박 연인원"
    direction = "낮을수록" if style == QUIET else "높을수록"
    st.write(f"**{month}월 추천 지역** · 47개 도도부현 중 자료가 완전한 {len(ranked)}곳 비교")
    st.caption(f"2023–2025년 같은 달의 평균을 비교합니다. {primary}와 객실 가동률이 각각 {direction} 높은 점수를 주고, 두 백분위 순위를 절반씩 반영합니다.")
    best = ranked.head(3)
    if best.empty:
        st.info("세 해의 숙박 자료가 모두 있는 지역이 없습니다.")
        return
    for position, (_, row) in enumerate(best.iterrows(), 1):
        with st.container(border=True):
            st.markdown(f"**{position}위　{row.region}**")
            st.write(f"월평균 숙박 {row.nights:,.0f}인박　·　평균 집중 지수 {row['index']:.1f}　·　평균 객실 가동률 {row.occupancy:.1f}%")
            first = f"집중 지수 {row['index']:.1f}" if style == QUIET else f"숙박 규모 {row.nights:,.0f}인박"
            st.caption(f"{first}와 가동률 {row.occupancy:.1f}%를 함께 비교한 결과, {month}월 선호 점수는 {row.score:.1f}점입니다.")
            st.write(climate_text(climate, row.code, month))
    st.caption("본 추천은 2023–2025년 과거 숙박통계를 기반으로 한 참고 정보이며, 실제 관광지 혼잡도나 미래 여행객 수를 예측하지 않습니다.")
    metric = st.selectbox("추천 지역 비교 지표", ["선호 점수", *WEATHER.values()])
    values = best.merge(climate[climate.month == month], on="code", how="left", validate="one_to_one")
    field = "score" if metric == "선호 점수" else next(k for k,v in WEATHER.items() if v==metric)
    plotted = values.dropna(subset=[field])
    if not plotted.empty:
        chart = px.bar(plotted, x=field, y="region", orientation="h", text_auto=".1f",
                       labels={field:metric, "region":"도도부현"}, color_discrete_sequence=["#147d76"])
        chart.update_yaxes(categoryorder="array", categoryarray=best.region.tolist()[::-1])
        if field == "score":
            chart.update_xaxes(range=[0, 110])
        st.plotly_chart(chart, width="stretch")
    else:
        st.info("선택한 기후 지표의 관측소 자료가 없습니다.")
    st.caption("기후는 일본 기상청 대표 관측소의 1991–2020년 평년값입니다. 도도부현 전체 평균이나 여행일 예보가 아니며 추천 점수에는 반영하지 않습니다.")
