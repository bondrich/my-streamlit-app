import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
import yfinance as yf

st.set_page_config(page_title='📈 주식분석', layout='wide')
st.title('📈 주가/포트폴리오 분석')

DEFAULT = ['AAPL', 'MSFT', 'NVDA']

with st.sidebar:
    tickers_text = st.text_input('티커 (쉼표구분)', ','.join(DEFAULT))
    tickers = [t.strip().upper() for t in tickers_text.split(',') if t.strip()]
    period = st.selectbox('기간', ['3mo', '6mo', '1y', '2y','5y', 'max'], index=2)
    sma_short = st.number_input('단기 이평', 5, 100, 20)
    sma_long = st.number_input('장기 이평', 5, 300, 60)

@st.cache_data(ttl='10m', show_spinner='📥 다운로드 중...')
def fetch(tickers: list[str], perid: str) -> pd.DataFrame:
    return yf.download(
        tickers=tickers,
        period=perid,
        group_by='ticker',
        auto_adjust=True,
        progress=False
    )

if not tickers:
    st.info('티커를 입력하세요. (예: AAPL, MSFT, NVDA)')
    st.stop()

data = fetch(tickers, period)
# st.write(data)

if data.empty:
    st.error('데이터가 없습니다.')
    st.stop()

# --- 단일 종목 캔들차트 ----
focus = st.selectbox('자세히 볼 티커', tickers)

if len(tickers) > 1:
    sub = data[focus].copy()
else:
    sub = data.copy()

# st.write(sub.columns)

# 단일 종목에서도 multiIndex제거
if isinstance(sub.columns, pd.MultiIndex):
    sub.columns = sub.columns.droplevel(0)

sub = sub.dropna()
sub['SMA_S'] = sub['Close'].rolling(sma_short).mean()
sub['SMA_L'] = sub['Close'].rolling(sma_long).mean()

# st.write(sub)

# ---
c1, c2, c3 = st.columns(3)
c1.metric('종가',f'{sub["Close"].iloc[-1]:.2f}')
ret = (sub['Close'].iloc[-1] / sub['Close'].iloc[0] - 1) * 100
c2.metric('기간 수익률', f'{ret:+.2f}%')
c3.metric('최고/최저', f'USD {sub["Close"].max():.0f} / {sub["Close"].min():.0f}')

fig = go.Figure()
fig.add_trace(go.Candlestick(x=sub.index, open=sub["Open"], high=sub["High"],
                              low=sub["Low"], close=sub["Close"], name=focus))
fig.add_trace(go.Scatter(x=sub.index, y=sub["SMA_S"], name=f"SMA{sma_short}", line=dict(width=1)))
fig.add_trace(go.Scatter(x=sub.index, y=sub["SMA_L"], name=f"SMA{sma_long}", line=dict(width=1)))
fig.update_layout(xaxis_rangeslider_visible=False, height=500)
st.plotly_chart(fig, use_container_width=True)

# --- 일일 수익률 분포 ---
st.subheader('📊 일일 수익률 분포')
ret_df = sub['Close'].pct_change().dropna()
# st.write(ret_df)
fig = px.histogram(ret_df,nbins=60, marginal='box')
st.plotly_chart(fig, use_container_width=True)

# --- 포트폴리오 (동등가중) ---
if len(tickers) > 1:
    st.subheader('포트폴리오 누적 수익률 (동등 가중)')
    closes = pd.DataFrame({t: data[t]['Close'] for t in tickers}).dropna()
    weights = pd.Series([1 / len(tickers)] * len(tickers), index=tickers)
    daily_ret = closes.pct_change().dropna()
    port = (daily_ret @ weights)
    cum = (1 + port).cumprod() - 1
    fig = px.line(cum, labels={"value": "수익률", "index": "Date"})
    st.plotly_chart(fig, use_container_width=True)

    c1, c2, c3 = st.columns(3)
    c1.metric("연환산 수익률", f"{((1 + port.mean()) ** 252 - 1) * 100:.2f}%")
    c2.metric("연환산 변동성", f"{port.std() * (252 ** 0.5) * 100:.2f}%")
    c3.metric("샤프(rf=0)", f"{port.mean() / port.std() * (252 ** 0.5):.2f}")

st.caption("⚠️ 본 정보는 학습용입니다. 투자 결정에 사용하지 마세요.")