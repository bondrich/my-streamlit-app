import streamlit as st

# colored_header
st.header(
    body='매출분석',
    divider='blue'
)
st.caption('지역별 매출 현황')

# metric_cards(테두리 있는 KPI)
st.markdown('''
<style>
    /* Metric 카드 전체 */
    div[data-testid="stMetric"] {
        background-color: #FFFFFF;
        border: 1px solid #CCCCCC;
        border-left: 5px solid #1E90FF;
        padding: 15px 20px;
        border-radius: 10px;
        box-shadow: 0 2px 5px rgba(0, 0, 0, 0.10);
    }

    /* Metric 라벨 */
    div[data-testid="stMetricLabel"] {
        color: #555555;
    }

    /* Metric 값 */
    div[data-testid="stMetricValue"] {
        color: #222222;
    }

    /* Metric 증감률 */
    div[data-testid="stMetricDelta"] {
        font-weight: 600;
    }
</style>
''', unsafe_allow_html=True)


c1, c2, c3 = st.columns(3)
c1.metric('매출', '₩12.4M', '+8%')
c2.metric('주문', '1,240', '+58')
c3.metric('이탈', '2.3%', '-0.4pp')
