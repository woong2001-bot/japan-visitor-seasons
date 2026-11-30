from calendar import isleap, monthrange
import json
from pathlib import Path
import shutil
import tempfile

import pandas as pd
import plotly
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
import streamlit.components.v1 as components

ROOT = Path(__file__).parent
DEFAULT = ["한국", "중국", "대만", "미국", "홍콩"]
SCALE = [[0,"#dcf2ed"],[0.4,"#85c6ba"],[0.7,"#338f89"],[1,"#095758"]]

@st.cache_data
def load():
    total = pd.read_csv(ROOT/"data/prefecture_total_stays.csv",keep_default_na=False,na_values={"nights":[""],"occupancy":[""]})
    origin = pd.read_csv(ROOT/"data/prefecture_nationality_stays.csv.gz",keep_default_na=False,na_values={"nights":[""]})
    geo = json.loads((ROOT/"data/prefectures.geojson").read_text())
    return total, origin, geo

@st.cache_resource
def map_component():
    # Serve the Plotly bundle already installed with Python, without external map tiles.
    directory = Path(tempfile.mkdtemp())
    shutil.copy(ROOT/"map_ui/index.html",directory)
    shutil.copy(Path(plotly.__file__).parent/"package_data/plotly.min.js",directory)
    return components.declare_component("prefecture_map",path=str(directory))

def number(value, digits=0):
    return "자료 없음" if pd.isna(value) else f"{value:,.{digits}f}"

def pick_region(frame,geo,value,label,key,version):
    names = frame.set_index("code").region.to_dict()
    widget = key+"_region"
    if widget not in st.session_state:
        st.session_state[widget]=13
    # A click is consumed once. The drop-down remains available on small screens.
    frame=frame.copy()
    frame["tip"]=[f"{name}<br>{label}　{number(v,1 if value=='index' else 0)}" for name,v in zip(frame.region,frame[value])]
    if "caution" in frame:
        frame.loc[frame.caution,"tip"] += " *"
    trace=dict(geojson=geo,locations=frame.code.astype(str).tolist(),featureidkey="id",
               marker_line_width=[2.8 if c==st.session_state[widget] else 0.8 for c in frame.code],
               marker_line_color=["#173c43" if c==st.session_state[widget] else "#ffffff" for c in frame.code],hovertemplate="%{text}<extra></extra>",text=frame.tip.tolist())
    fig=go.Figure(go.Choroplethmap(**trace,z=[0]*len(frame),colorscale=[[0,"#ccd1d2"],[1,"#ccd1d2"]],showscale=False))
    fig.add_trace(go.Choroplethmap(**trace,z=frame[value].tolist(),colorscale=SCALE,
        colorbar=dict(title="지수" if value=="index" else "인박",thickness=12,len=.65),zmin=0))
    fig.update_layout(map=dict(style="white-bg",center=dict(lat=35.6,lon=136.3)),margin=dict(t=0,b=0,l=0,r=0),paper_bgcolor="#fff",clickmode="event")
    event=map_component()(figure=json.loads(fig.to_json()),version=version,key=key+"_map",default=None)
    # Codes identify the same prefecture in every year and month.
    changed = bool(event and event != st.session_state.get(key+"_last")
                   and int(event["id"]) in names)
    if changed:
        st.session_state[key+"_last"]=event
        st.session_state[widget]=int(event["id"])
    selected=st.selectbox("상세 지역",list(names),format_func=names.get,key=widget)
    # Render the widget before rerunning so Streamlit keeps its selection.
    if changed:
        st.rerun()
    return selected

def chart(fig):
    fig.update_layout(margin=dict(t=12,b=12),legend_title_text="")
    st.plotly_chart(fig,width="stretch")

def traveler(total,geo):
    col=st.columns(3)
    year=col[0].selectbox("숙박 연도",[2025,2024,2023])
    month=col[1].selectbox("여행 예정 월",range(1,13),index=9,format_func=lambda n:f"{n}월")
    metric=col[2].selectbox("지도 색상 기준",["숙박 수요 집중 지수","전체 숙박 수요"])
    data=total[(total.year==year)&(total.code>0)].copy()
    annual=data[data.month==0].set_index("code").nights
    months=data[data.month>0].copy()
    valid=months.groupby("code").nights.count().eq(12)
    denominator=months.code.map(annual.where(valid & annual.gt(0)))
    days=months.month.map(lambda m:monthrange(year,m)[1])
    months["index"]=months.nights/days/(denominator/(365+isleap(year)))*100
    view=months[months.month==month]
    st.caption("전체 시설 규모 · 일본인과 외국인의 합계 · 1명이 2박하면 2인박입니다.")
    st.caption("집중 지수 100은 이 지역의 연간 일평균입니다. 120은 20% 높고, 80은 20% 낮습니다. 과거 숙박 수요를 비교하는 지도로, 실제 거리 혼잡도는 측정하지 않습니다.")
    field="index" if metric.startswith("숙박 수요 집중") else "nights"
    code=pick_region(view,geo,field,"집중 지수" if field=="index" else "전체 숙박(인박)","trip",f"{year}-{month}-{field}")
    if view.nights.notna().any():
        top=view.loc[view.nights.idxmax()]
        st.caption(f"{year}년 {month}월 숙박 규모가 가장 큰 지역은 {top.region}({number(top.nights)}인박)입니다.")
    row=view[view.code==code].iloc[0]
    series=months[months.code==code]
    st.subheader(f"{row.region} · {row.jp}　{month}월")
    a,b,c=st.columns(3)
    a.metric("전체 숙박(인박)",number(row.nights));b.metric("집중 지수",number(row["index"],1));c.metric("객실 가동률(%)",number(row.occupancy,1))
    if pd.notna(row["index"]):
        st.write(f"이 달의 하루 평균 숙박 수요는 같은 해 지역 평균의 {row['index']:.1f}%입니다.")
    st.caption("객실 가동률은 같은 전 시설 규모의 이용 객실 수 ÷ 이용 가능 객실 수입니다.")
    unit=st.radio("월별 숙박 추이 기준",["월 합계","일평균"],horizontal=True)
    series=series.assign(daily=series.nights/series.month.map(lambda m:monthrange(year,m)[1]))
    fig=px.line(series,x="month",y="daily" if unit=="일평균" else "nights",markers=True,labels={"month":"월","nights":"숙박 연인원(인박)","daily":"일평균 숙박(인박/일)"},color_discrete_sequence=["#087b77"])
    fig.update_xaxes(dtick=1);fig.update_yaxes(rangemode="tozero");chart(fig)
    if series.nights.notna().all():
        hi=series.loc[series.nights.idxmax()];lo=series.loc[series.nights.idxmin()]
        st.write(f"월간 숙박 합계는 {int(hi.month)}월에 가장 많고({number(hi.nights)}인박), {int(lo.month)}월에 가장 적었습니다({number(lo.nights)}인박).")
    st.caption("프로젝트 계산 지수 = (월 숙박 ÷ 그 달 일수) ÷ (공식 연간 숙박 ÷ 365일 또는 366일) × 100. 거리 혼잡·당일 여행객·주민 이동은 측정하지 않습니다.")

def popular_regions(total,origin,geo):
    year=st.selectbox("국적별 숙박 연도",[2025,2024,2023])
    start,end=st.slider("숙박 월 범위",1,12,(1,12))
    markets=st.multiselect("국가·지역",origin.market.unique(),default=DEFAULT,key="target")
    st.caption("종업원 10명 이상 시설 · 국적(출신지) 기준 · 여러 시장을 고르면 지도는 선택 시장 합계, 아래 차트는 개별 시장입니다.")
    if not markets:
        st.info("숙박 수요를 비교할 시장을 하나 이상 골라 주세요.")
        return
    st.caption("1명이 여러 밤을 머물면 여러 인박입니다. 당일치기는 집계되지 않습니다. *는 표준오차율 30% 이상인 원표 값이 포함된 경우입니다.")
    span=end-start+1
    data=origin[(origin.year==year)&origin.market.isin(markets)&origin.month.between(start,end)]
    by=data.groupby(["code","market"]).nights.sum(min_count=span).reset_index()
    flags=data.assign(caution=data.flag.eq("*")).groupby(["code","market"]).caution.any()
    by=by.join(flags,on=["code","market"])
    by["표시"]=by.caution.map({True:"*",False:""})
    national=by[by.code==0].set_index("market").nights
    national_flag=by[by.code==0].set_index("market").caution
    by["비중 주석"]=(by.caution | by.market.map(national_flag)).map({True:"*",False:""})
    by["share"]=100*by.nights/by.market.map(national.where(national.gt(0)))
    names=total[(total.year==year)&(total.month==start)&(total.code>0)][["code","region"]]
    sums=by.groupby("code").nights.sum(min_count=len(markets))
    view=names.assign(nights=names.code.map(sums),caution=names.code.map(by.groupby("code").caution.any()))
    if view.caution.any():
        st.caption("지도에서 *가 붙은 지역 합계에는 주의 추정값이 포함됩니다.")
    code=pick_region(view,geo,"nights","선택 시장 합계(인박)","brand",str((year,start,end,markets)))
    local=by[by.code==code]; region=names.set_index("code").loc[code,"region"]
    st.subheader(f"{region} · {start}~{end}월")
    st.metric("선택 시장 합계(인박)",number(sums.get(code)) + (" *" if view.set_index("code").at[code,"caution"] else ""))
    st.write("시장별 숙박 규모")
    chart(px.bar(local,x="market",y="nights",hover_data=["표시"],labels={"market":"시장","nights":"숙박 연인원(인박)"},color_discrete_sequence=["#127d79"]))
    st.write("선택 기간의 월별 숙박 수요")
    series=data[data.code==code].sort_values("month").copy()
    chart(px.line(series,x="month",y="nights",color="market",markers=True,hover_data=["flag"],labels={"month":"월","nights":"숙박 연인원(인박)","market":"시장"}).update_xaxes(dtick=1))
    st.write("각 시장의 전국 숙박 중 이 지역의 비중")
    chart(px.bar(local,x="market",y="share",hover_data=["비중 주석"],text_auto=".1f",labels={"market":"시장","share":"동일 시장 전국 대비 (%)"},color_discrete_sequence=["#267c7b"]))
    st.caption("분모는 같은 기간·시장·시설 범위의 공식 전국 행입니다. 전국과 지역별 공표값에는 반올림 차이가 있습니다.")
    rank_market=st.selectbox("숙박 상위 5개 지역을 볼 국가·지역",markets)
    ranking=by[(by.code>0)&(by.market==rank_market)].merge(names,on="code").dropna(subset=["nights"])
    ranking=ranking.sort_values(["nights","code"],ascending=[False,True]).head(5)
    st.write(f"**{rank_market} 숙박 상위 5개 도도부현 · {start}~{end}월**")
    if ranking.empty:
        st.info("선택 기간의 숙박 자료가 없습니다.")
    else:
        chart(px.bar(ranking,x="nights",y="region",orientation="h",text="표시",hover_data=["표시"],
                     labels={"region":"도도부현","nights":"숙박 연인원(인박)"},color_discrete_sequence=["#087b77"]).update_yaxes(autorange="reversed"))
    with st.expander("이 지역의 연간 계절 패턴"):
        st.caption("같은 연도·지역의 12개월 전체 기준입니다. 겨울은 해당 역년의 1·2·12월입니다.")
        full = origin[(origin.year==year) & (origin.code==code) & (origin.month>0) & origin.market.isin(markets)].copy()
        full["계절"] = full.month.map(lambda m: ["겨울","봄","여름","가을","겨울"][m//3])
        season = full.groupby(["market","계절"]).nights.sum(min_count=3).unstack()
        cautions=full.assign(caution=full.flag.eq("*")).groupby(["market","계절"]).caution.any().unstack()
        for col in season:
            season[col]=season[col].map(number)+cautions[col].map({True:" *",False:""})
        st.dataframe(season[["봄","여름","가을","겨울"]].rename_axis("시장별 인박"),width="stretch")
    if series.flag.eq("*").any():
        st.info("선택 지역·기간에 표준오차율 30% 이상인 원표 추정값(*)이 포함되어 있습니다.")
    with st.expander("월별 수치와 원표 주석"):
        st.dataframe(series[["month","market","nights","flag"]].rename(columns={"month":"월","market":"시장","nights":"인박","flag":"원표 표시"}),hide_index=True)
