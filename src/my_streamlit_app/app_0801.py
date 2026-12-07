import io

import pandas as pd
import plotly.express as px
import streamlit as st

st.set_page_config('EDA Dashboard', layout='wide', page_icon='🔍')
st.title('자동 EDA 대시보드')

up = st.file_uploader('CSV파일을 Upload하세요.', type=['csv'])

if not up:
    st.info('sample data 미리보시오')
    st.stop()

@st.cache_data
def load_csv(b: bytes, encoding: str) -> pd.DataFrame:
    return pd.read_csv(io.BytesIO(b), encoding=encoding)

enc = st.sidebar.selectbox('인코딩', ['utf-8', 'cp949', 'utf-8-sig'], index=0)
df = load_csv(up.getvalue(), enc)

# ---개요-------------------
c1, c2, c3, c4 = st.columns(4)
c1.metric('행', f'{len(df):,}')
c2.metric('열', f'{df.shape[1]:,}')
c3.metric('결측', f'{df.isna().sum().sum():,}')
c4.metric('중복', f'{df.duplicated().sum().sum():,}')

with st.expander('미리보기', expanded=False):
    st.dataframe(df.head(10), use_container_width=True, hide_index=True)


# --- 컬럼 타입.결측 ------------
st.subheader('컬럼정보')
info = pd.DataFrame({
    'dtype': df.dtypes.astype(str),
    '결측': df.isna().sum().sum(),
    '결측률(%)': (df.isna().mean().mean()*100).round(2),
    '유니크': df.nunique(),
})
st.dataframe(data=info, use_container_width=True)

# --- 수치형분포 ----
num_cols = df.select_dtypes(include='number').columns.tolist()
cat_cols = df.select_dtypes(include='object').columns.tolist()

if num_cols:
    st.subheader('수치형 분포')
    target = st.selectbox('칼럼', num_cols)
    bins = st.slider('Bin수', 10, 100, 30)
    fig = px.histogram(df, x=target, nbins=bins, marginal='box')
    st.plotly_chart(fig, use_container_width=True)

# --- 카테고리 빈도 -----
if cat_cols:
    st.subheader('카테고리 빈도')
    cat = st.selectbox('카테고리 칼럼', cat_cols)
    top = df[cat].value_counts().head(20).reset_index()
    top.columns = [cat, 'count']
    fig = px.bar(top, x=cat, y='count')
    st.plotly_chart(fig, use_container_width=True)

# --- 상관관계 =-----
if len(num_cols) >= 2:
    st.subheader('🔗 상관 행렬')
    corr = df[num_cols].corr()
    fig = px.imshow(corr, text_auto='.2f', color_continuous_scale='RdBu_r', aspect='auto')
    st.plotly_chart(fig, use_container_width=True)

# --- 산점도 ----
if len(num_cols) >= 2:
    st.subheader('산점도')
    c1, c2, c3 = st.columns(3)
    x = c1.selectbox('X', num_cols, key='sx')
    y = c2.selectbox('Y', num_cols, index=1, key='sy')
    color = c3.selectbox('색상', [None] + cat_cols, key='sc')
    fig = px.scatter(df, x=x, y=y, color=color, opacity=0.6)
    st.plotly_chart(fig, use_container_width=True)


# --- 다운로드 ----
st.divider()
csv = df.to_csv(index=False).encode('utf-8')
st.download_button('정리된 csv', csv, 'cleaned.csv', 'text/csv', type='secondary', use_container_width=True)