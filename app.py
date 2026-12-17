# app.py
# AI Trading Signal Dashboard - Market Direction, AI Scalping, AI Intraday
# For Educational Purpose Only

import streamlit as st
import pandas as pd
import numpy as np
import talib
import plotly.graph_objects as go

st.set_page_config(page_title="AI Trading Signal", layout="wide")
st.title("🤖 AI TRADING SIGNAL DASHBOARD")

# ---------------------- FUNCTIONS ----------------------
def calculate_indicators(df):
    close = df['Close'].values
    high = df['High'].values
    low = df['Low'].values
    
    df['EMA20'] = talib.EMA(close, timeperiod=20)
    df['EMA50'] = talib.EMA(close, timeperiod=50)
    df['EMA200'] = talib.EMA(close, timeperiod=200)
    df['RSI'] = talib.RSI(close, timeperiod=14)
    df['ATR'] = talib.ATR(high, low, close, timeperiod=14)
    df['MACD'], df['MACD_SIGNAL'], df['MACD_HIST'] = talib.MACD(close)
    return df

def get_market_direction(df):
    last = df.iloc[-1]
    if last['Close'] > last['EMA200'] and last['EMA20'] > last['EMA50']:
        return "BULLISH 🟢"
    elif last['Close'] < last['EMA200'] and last['EMA20'] < last['EMA50']:
        return "BEARISH 🔴"
    else:
        return "SIDEWAYS ⚪"

def generate_scalping_signal(df):
    df = df.copy()
    df['SCALP_SIGNAL'] = "HOLD"
    for i in range(1, len(df)):
        if (df['EMA20'].iloc[i] > df['EMA50'].iloc[i] and 
            df['EMA20'].iloc[i-1] <= df['EMA50'].iloc[i-1] and
            40 <= df['RSI'].iloc[i] <= 70):
            df['SCALP_SIGNAL'].iloc[i] = "SCALP BUY 🟢"
        elif (df['EMA20'].iloc[i] < df['EMA50'].iloc[i] and 
              df['EMA20'].iloc[i-1] >= df['EMA50'].iloc[i-1] and
              30 <= df['RSI'].iloc[i] <= 60):
            df['SCALP_SIGNAL'].iloc[i] = "SCALP SELL 🔴"
    return df

def generate_intraday_signal(df):
    df = df.copy()
    df['INTRADAY_SIGNAL'] = "HOLD"
    for i in range(1, len(df)):
        if (df['Close'].iloc[i] > df['EMA200'].iloc[i] and
            df['RSI'].iloc[i] < 50 and
            df['MACD_HIST'].iloc[i] > df['MACD_HIST'].iloc[i-1]):
            df['INTRADAY_SIGNAL'].iloc[i] = "INTRADAY BUY 🟢"
        elif (df['Close'].iloc[i] < df['EMA200'].iloc[i] and
              df['RSI'].iloc[i] > 50 and
              df['MACD_HIST'].iloc[i] < df['MACD_HIST'].iloc[i-1]):
            df['INTRADAY_SIGNAL'].iloc[i] = "INTRADAY SELL 🔴"
    return df

def plot_chart(df):
    fig = go.Figure()
    fig.add_trace(go.Candlestick(x=df.index, open=df['Open'], high=df['High'], low=df['Low'], close=df['Close'], name="Price"))
    fig.add_trace(go.Scatter(x=df.index, y=df['EMA20'], name="EMA20", line=dict(color="blue")))
    fig.add_trace(go.Scatter(x=df.index, y=df['EMA50'], name="EMA50", line=dict(color="orange")))
    fig.add_trace(go.Scatter(x=df.index, y=df['EMA200'], name="EMA200", line=dict(color="red")))
    fig.update_layout(height=500)
    return fig

# ---------------------- UPLOAD DATA ----------------------
uploaded_file = st.file_uploader("📂 Upload price_data.csv (Date, Open, High, Low, Close)", type="csv")

if uploaded_file is not None:
    df = pd.read_csv(uploaded_file, parse_dates=['Date'])
    df = df.set_index('Date')
    df = calculate_indicators(df)
    df = generate_scalping_signal(df)
    df = generate_intraday_signal(df)
    
    # ---------------------- TABS MENU ----------------------
    tab1, tab2, tab3 = st.tabs(["📈 MARKET DIRECTION", "⚡ AI SCALPING", "🕐 AI INTRADAY"])
    
    with tab1:
        st.header("📈 MARKET DIRECTION ANALYSIS")
        direction = get_market_direction(df)
        st.subheader(f"Current Market: {direction}")
        st.plotly_chart(plot_chart(df), use_container_width=True)
        st.dataframe(df[['Close','EMA20','EMA50','EMA200']].tail(20))
    
    with tab2:
        st.header("⚡ AI SCALPING SIGNAL")
        st.plotly_chart(plot_chart(df), use_container_width=True)
        st.dataframe(df[['Close','RSI','SCALP_SIGNAL']].tail(30))
    
    with tab3:
        st.header("🕐 AI INTRADAY SIGNAL")
        st.plotly_chart(plot_chart(df), use_container_width=True)
        st.dataframe(df[['Close','RSI','MACD_HIST','INTRADAY_SIGNAL']].tail(30))

else:
    st.info("👆 Sila muat naik fail price_data.csv untuk mula!")
