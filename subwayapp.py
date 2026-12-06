import datetime
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import requests
import streamlit as st


인증키 = st.secrets["seoulkey"]

plt.rcParams['font.family'] = 'NanumGothic'
plt.rcParams['axes.unicode_minus'] = False

st.set_page_config(page_title="서울시 지하철 승하차 인원 분석", page_icon="🚇", layout="wide")

st.markdown("""
    <style>
        .stApp {
            background-color: #f8fafc;
        }
        .block-container {
            padding-top: 1.8rem;
            padding-bottom: 2rem;
            max-width: 1300px;
        }
        [data-testid="stSidebar"] {
            background-color: #ffffff;
            border-right: 1px solid #e2e8f0;
        }
        .title-banner {
            background: linear-gradient(135deg, #1e3a8a 0%, #3b82f6 100%);
            padding: 1.8rem 2rem;
            border-radius: 16px;
            color: white;
            text-align: center;
            box-shadow: 0 4px 12px rgba(30, 58, 138, 0.15);
            margin-bottom: 1.2rem;
        }
        .title-banner h1 {
            margin: 0;
            font-size: 2.1rem;
            font-weight: 800;
            letter-spacing: -0.5px;
            color: white;
        }
        .title-banner p {
            margin: 0.5rem 0 0 0;
            font-size: 0.95rem;
            color: #dbeafe;
        }
        .info-card {
            background-color: #ffffff;
            border-radius: 14px;
            padding: 1.4rem 1.6rem;
            box-shadow: 0 2px 8px rgba(0, 0, 0, 0.04);
            border: 1px solid #e2e8f0;
            height: 100%;
        }
        .card-title {
            font-size: 1.05rem;
            font-weight: 700;
            color: #1e293b;
            margin-bottom: 1rem;
            padding-bottom: 0.6rem;
            border-bottom: 2px solid #f1f5f9;
        }
        .stat-row {
            display: flex;
            justify-content: space-between;
            align-items: center;
            padding: 0.45rem 0;
            font-size: 0.95rem;
            color: #475569;
        }
        .stat-value {
            font-weight: 700;
            color: #0f172a;
            font-size: 1.05rem;
        }
        .rank-badge {
            display: inline-block;
            width: 24px;
            height: 24px;
            line-height: 24px;
            text-align: center;
            border-radius: 50%;
            font-size: 0.8rem;
            font-weight: 700;
            margin-right: 8px;
            color: white;
        }
        .rank-1 { background-color: #f59e0b; }
        .rank-2 { background-color: #94a3b8; }
        .rank-3 { background-color: #b45309; }
    </style>
""", unsafe_allow_html=True)

with st.sidebar:
    st.markdown("### 📅 조회 조건 설정")
    selected_date = st.date_input(
        "사용일자 선택",
        value=datetime.date.today(),
        max_value=datetime.date.today()
    )
    st.caption("※ 서울 열린데이터광장 실시간 통계 기준")

st.markdown("""
    <div class="title-banner">
        <h1>🚇 서울시 지하철 승하차 인원 분석</h1>
        <p>날짜별 서울 지하철 호선 및 역별 이용객 현황 대시보드</p>
    </div>
""", unsafe_allow_html=True)

with st.expander("📘 프로젝트 설명서 보기 (클릭해 보세요)"):
    st.markdown("""
    - **데이터 출처**: 서울 열린데이터광장의 지하철 호선별 역별 승하차 인원 정보 API를 활용합니다.
    - **주요 기능**: 사이드바에서 사용일자를 선택하면 해당 날짜의 데이터 기본 정보, 통계 요약 및 상위 이용 역을 자동으로 분석합니다.
    - **시각화**: 승하차 총승객수 기준 상위 10개 역(호선)의 통계를 막대 및 꺾은선 이중축 그래프로 한눈에 비교할 수 있습니다.
    """)
    st.error("README.md 파일에서 더 자세한 설명을 볼 수 있다. 오른쪽 상단 깃허브 아이콘 클릭")

st.divider()

use_ymd = selected_date.strftime("%Y%m%d")
url = f"http://openapi.seoul.go.kr:8088/{인증키}/json/CardSubwayStatsNew/1/1000/{use_ymd}"
response = requests.get(url)
data = response.json()

if "CardSubwayStatsNew" not in data or "row" not in data["CardSubwayStatsNew"] or len(data["CardSubwayStatsNew"]["row"]) == 0:
    st.warning("⚠️ 해당 사용일자의 데이터가 없습니다. 공공데이터 업데이트 일정을 확인하시고 사이드바에서 다른 날짜를 선택해주세요.")
else:
    rows = data["CardSubwayStatsNew"]["row"]
    df = pd.DataFrame(rows)
    df["GTON_TNOPE"] = pd.to_numeric(df["GTON_TNOPE"], errors="coerce")
    df["GTOFF_TNOPE"] = pd.to_numeric(df["GTOFF_TNOPE"], errors="coerce")
    df["총승객수"] = df["GTON_TNOPE"] + df["GTOFF_TNOPE"]

    col1, col2, col3 = st.columns(3)

    with col1:
        st.markdown(f"""<div class="info-card">
<div class="card-title">📊 데이터 기본 정보</div>
<div class="stat-row"><span>총 수집된 역/노선 수</span><span class="stat-value">{len(df):,} 개</span></div>
<div class="stat-row"><span>결측치 개수</span><span class="stat-value">{df.isnull().sum().sum():,} 개</span></div>
<div class="stat-row"><span>중복 행 개수</span><span class="stat-value">{df.duplicated().sum():,} 개</span></div>
</div>""", unsafe_allow_html=True)

    with col2:
        st.markdown(f"""<div class="info-card">
<div class="card-title">📈 총승객수 통계 요약</div>
<div class="stat-row"><span>최대 총승객수</span><span class="stat-value" style="color: #2563eb;">{df['총승객수'].max():,.0f} 명</span></div>
<div class="stat-row"><span>최소 총승객수</span><span class="stat-value">{df['총승객수'].min():,.0f} 명</span></div>
<div class="stat-row"><span>평균 총승객수</span><span class="stat-value">{df['총승객수'].mean():,.0f} 명</span></div>
</div>""", unsafe_allow_html=True)

    with col3:
        top3 = df.groupby("SBWY_STNS_NM")["총승객수"].sum().sort_values(ascending=False).head(3)
        rank_html = "".join(
            f'<div class="stat-row"><span><span class="rank-badge rank-{rank}">{rank}</span>{station}</span><span class="stat-value">{total:,.0f} 명</span></div>'
            for rank, (station, total) in enumerate(top3.items(), start=1)
        )
        st.markdown(f"""<div class="info-card">
<div class="card-title">🏆 역명별 총승객수 TOP 3</div>
{rank_html}
</div>""", unsafe_allow_html=True)

    st.markdown("<div style='height: 1rem;'></div>", unsafe_allow_html=True)

    df["역명(호선명)"] = df["SBWY_STNS_NM"] + "(" + df["SBWY_ROUT_LN_NM"] + ")"
    grouped = df.groupby("역명(호선명)", as_index=False)[["GTON_TNOPE", "GTOFF_TNOPE", "총승객수"]].sum()
    top10 = grouped.sort_values(by="총승객수", ascending=False).head(10)

    fig, ax1 = plt.subplots(figsize=(14, 6.5))
    fig.patch.set_facecolor('white')
    ax1.set_facecolor('#f8fafc')

    x = np.arange(len(top10))
    ax1.bar(x, top10["총승객수"], width=0.55, color="#93c5fd", edgecolor="#60a5fa", linewidth=1, label="총승객수", zorder=2)
    ax1.set_ylabel("총승객수 (명)", fontsize=11, fontweight="bold", color="#334155")
    ax1.yaxis.grid(True, linestyle="--", alpha=0.6, color="#cbd5e1", zorder=1)
    ax1.spines['top'].set_visible(False)

    ax2 = ax1.twinx()
    ax2.plot(x, top10["GTON_TNOPE"], marker="o", markersize=7, linewidth=2.5, color="#f97316", label="승차총승객수", zorder=4)
    ax2.plot(x, top10["GTOFF_TNOPE"], marker="s", markersize=7, linewidth=2.5, color="#1d4ed8", label="하차총승객수", zorder=4)
    ax2.set_ylabel("승하차 승객수 (명)", fontsize=11, fontweight="bold", color="#334155")
    ax2.set_yticks(np.arange(0, 140001, 20000))
    ax2.set_ylim(0, 140000)
    ax2.spines['top'].set_visible(False)

    ax1.set_xticks(x)
    ax1.set_xticklabels(top10["역명(호선명)"], rotation=35, ha="right", fontsize=10.5, fontweight="bold", color="#1e293b")

    handles1, labels1 = ax1.get_legend_handles_labels()
    handles2, labels2 = ax2.get_legend_handles_labels()
    ax1.legend(handles1 + handles2, labels1 + labels2, loc="upper right", frameon=True, facecolor="white", edgecolor="#e2e8f0", fontsize=10)

    formatted_date = f"{use_ymd[:4]}년 {use_ymd[4:6]}월 {use_ymd[6:8]}일"
    plt.title(f"[{formatted_date}] 지하철 역명(호선명) 기준 승하차 인원 상위 10개 항목", fontsize=14, fontweight="bold", color="#0f172a", pad=18)

    plt.tight_layout()
    st.pyplot(fig)