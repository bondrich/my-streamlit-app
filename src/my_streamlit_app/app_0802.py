import numpy as np
import pandas as pd
import plotly.express as px
import streamlit as st

st.set_page_config(page_title='Sales BI',layout='wide', page_icon='📊')
st.title('📊 영업 대시보드')

# --- 기본데이터 ---------------
@st.cache_data(show_spinner='다운로드중...')
def fake_date(n=8000, seed=0):
    rng = np.random.default_rng(seed)
    regions = ['서울','경기','부산','대구','광주','대전']
    products = [f'제품 {chr(65+i)}' for i in range(8)]
    dates = pd.date_range('2026-01-01','2026-05-14', freq='D')
    df = pd.DataFrame({
        'date': rng.choice(dates, n),
        'region': rng.choice(regions, n),
        'product': rng.choice(products, n),
        'qty': rng.integers(1, 12, n),
        'price': rng.choice([9900, 19900, 29900, 49900], n),
    })
    df['amount'] = df['qty'] * df['price']
    return df

# 기본데이터 생성
df = fake_date()

# st.write(df)
# st.write(df['date'].min(), df['date'].min().date())

# --- 사이드바 필터 ---------------
with st.sidebar:
    st.header('🔍 필터')
    period = st.date_input('기간', value=(df['date'].min().date(), df['date'].max().date()))
    region_sel = st.multiselect(
        '지역',
        sorted(df['region'].unique()),
        default=sorted(df['region'].unique()),
        placeholder='지역을 선택하시오.'
    )
    prod_sel = st.multiselect(
        '제품',
        sorted(df['product'].unique()),
        default=sorted(df['product'].unique()),
        placeholder='제품을 선택하시오.'
    )

# ---
if isinstance(period, tuple) and len(period) == 2:
    start, end = pd.to_datetime(period[0]), pd.to_datetime(period[1])
elif isinstance(period, tuple) and len(period) == 1:
    st.info('사이드바에서 종료일을 선택해 주세요.')
    st.stop()
else:
    start, end = df['date'].min(), df['date'].max()

m = (
    (df['date'] >= start) 
    & (df['date'] <= end)
    & df['region'].isin(region_sel)
    & df['product'].isin(prod_sel)
)

fdf = df.iloc[m] # df.loc[m]
# st.write(fdf)

# --- 이전 기간 비교(선택기간 만큼 이전으로) ---
prev_len = (end - start).days + 1
prev_start = start - pd.Timedelta(days=prev_len)
prev_end = start - pd.Timedelta(days=1)
pdf = df[
    (df['date'] >= prev_start)
    & (df['date'] <= prev_end)
    & df['region'].isin(region_sel)
    & df['product'].isin(prod_sel)
]

# --- KPI ----
def pct_delta(curr, prev_val):
    if prev_val == 0:
        return None
    return (curr - prev_val) / prev_val * 100

# ----
c1, c2, c3, c4 = st.columns(4)
c1.metric(
    '매출',
    f'₩{fdf['amount'].sum():,}',
    f'{pct_delta(fdf["amount"].sum(), pdf['amount'].sum()):.1f}%' if len(pdf) else None,
    border=True
)
c2.metric(
    '주문건수',
    f'{len(fdf):,}',
    f'{pct_delta(len(fdf), len(pdf)):.1f}%' if len(pdf) else None,
    border=True
)
c3.metric(
    '판매수량',
    f'{fdf['qty'].sum():,}',
    f'{pct_delta(fdf['qty'].sum(), pdf['qty'].sum()):.1f}%' if len(pdf) else None,
    border=True
)
c4.metric(
    '객단가',
    f'₩{int(fdf['amount'].mean()):,}' if len(fdf) else '-',
    f'{pct_delta(fdf["amount"].mean(), pdf["amount"].mean()):.1f}%' if len(pdf) else None,
    border=True
)

# --- 추이 ---
st.subheader('📈 일별 매출 추이')
daily = fdf.groupby('date',as_index=False)['amount'].sum()
fig = px.area(daily, x='date', y='amount')
fig.update_layout(yaxis_title='amount',margin=dict(t=20))
st.plotly_chart(fig, use_container_width=True)
# st.write('daily: ', daily)

# ---지역,제품 비교 ---
c1, c2 = st.columns(2)
with c1:
    st.subheader('📍 지역별 매출')
    by_region = fdf.groupby('region', as_index=False)['amount'].sum().sort_values('amount', ascending=False)
    fig = px.bar(by_region, x='region', y='amount', text_auto='.2s')
    st.plotly_chart(fig, use_container_width=True)
with c2:
    st.subheader('🧱 제품별 매출')
    by_prod = fdf.groupby('product', as_index=False)['amount'].sum().sort_values('amount', ascending=False)
    fig = px.bar(by_prod, x='product', y='amount', text_auto='.2s')
    st.plotly_chart(fig, use_container_width=True)

# --- 상위 트랜잭션 ---
st.subheader('상위주문')
top = fdf.sort_values('amount', ascending=False).head(20)
st.dataframe(
    top, use_container_width=True, hide_index=True,
    column_config={
        'amount': st.column_config.NumberColumn(format='%,d'),
        'date': st.column_config.DateColumn(format='YYYY-MM-DD'),
        'price': st.column_config.NumberColumn(format='%,d')
    }
)

# --- 내보내기 ----
st.divider()
st.download_button('필터된 CSV', fdf.to_csv(index=False).encode('utf-8'), 'filtered.csv', 'text/csv', type='primary')