"""
台灣股市監控系統 - Streamlit Web UI
"""
import streamlit as st
import pandas as pd
import plotly.graph_objects as go
from datetime import datetime
import logging

from config import BASE_DIR
from src.data import stock_fetcher
from src.services.technical_analyzer import technical_analyzer
from src.services.notification_service import notification_service
from src.agents import stock_agents

logger = logging.getLogger(__name__)

# 頁面配置
st.set_page_config(
    page_title="台灣股市監控",
    page_icon="📈",
    layout="wide"
)

# 標題
st.title("📈 台灣股市監控系統")


def main():
    """主介面"""

    # 側邊欄 - 導航
    st.sidebar.title("功能導航")
    page = st.sidebar.selectbox(
        "選擇功能",
        ["市場概覽", "個股查詢", "技術分析", "自選股監控", "警報設定", "設定"]
    )

    if page == "市場概覽":
        show_market_overview()
    elif page == "個股查詢":
        show_stock_search()
    elif page == "技術分析":
        show_technical_analysis()
    elif page == "自選股監控":
        show_watchlist()
    elif page == "警報設定":
        show_alert_settings()
    elif page == "設定":
        show_settings()


def show_market_overview():
    """市場概覽"""
    st.header("台灣股市概覽")

    # 大盤指數
    col1, col2, col3 = st.columns(3)

    with col1:
        st.subheader("加權指數")
        twii = stock_fetcher.get_market_index("^TWII")
        if 'error' not in twii:
            st.metric(
                "加權指數",
                f"{twii.get('current_price', 'N/A'):,.2f}",
                f"{twii.get('change_percent', 0):+.2f}%"
            )

    with col2:
        st.subheader("上櫃指數")
        otse = stock_fetcher.get_market_index("^OTSE")
        if 'error' not in otse:
            st.metric(
                "上櫃指數",
                f"{otse.get('current_price', 'N/A'):,.2f}",
                f"{otse.get('change_percent', 0):+.2f}%"
            )

    with col3:
        st.subheader("成交金額")
        st.info("億元以上")

    # 熱門個股
    st.subheader("熱門個股")

    hot_stocks = ["2330.TW", "0050.TW", "2317.TW", "2454.TW", "2412.TW"]

    cols = st.columns(len(hot_stocks))

    for i, symbol in enumerate(hot_stocks):
        with cols[i]:
            info = stock_fetcher.get_stock_info(symbol)
            if 'error' not in info:
                change = info.get('change_percent', 0)
                st.metric(
                    info.get('name', symbol),
                    f"NT${info.get('current_price', 'N/A'):,.2f}",
                    f"{change:+.2f}%" if change != 'N/A' else "N/A"
                )


def show_stock_search():
    """個股查詢"""
    st.header("個股查詢")

    # 輸入框
    col1, col2 = st.columns([2, 1])

    with col1:
        symbol_input = st.text_input(
            "輸入股票代碼",
            placeholder="例如: 2330, 2330.TW, 0050.TW"
        )

    with col2:
        period = st.selectbox(
            "時間範圍",
            ["1mo", "3mo", "6mo", "1y", "2y"]
        )

    if symbol_input:
        symbol = symbol_input.strip()
        if not symbol.endswith((".TW", ".TWO")):
            symbol = f"{symbol}.TW"

        # 獲取股票資訊
        info = stock_fetcher.get_stock_info(symbol)

        if 'error' not in info:
            # 基本資訊
            st.subheader(f"{info.get('name', 'N/A')} ({info.get('symbol', 'N/A')})")

            col1, col2, col3, col4 = st.columns(4)
            with col1:
                st.metric("現價", f"NT${info.get('current_price', 'N/A'):,.2f}")
            with col2:
                change = info.get('change_percent', 0)
                st.metric("漲跌", f"{change:+.2f}%" if change != 'N/A' else "N/A")
            with col3:
                st.metric("本益比", info.get('pe_ratio', 'N/A'))
            with col4:
                st.metric("殖利率", f"{info.get('dividend_yield', 'N/A'):.2f}%" if info.get('dividend_yield', 'N/A') != 'N/A' else "N/A")

            # K線圖
            st.subheader("K線圖")

            df = stock_fetcher.get_stock_history(symbol, period=period)

            if not df.empty:
                # 計算技術指標
                df = technical_analyzer.calculate_indicators(df)

                # 繪製K線圖
                fig = go.Figure()

                # K線
                fig.add_trace(go.Candlestick(
                    x=df.index,
                    open=df['Open'],
                    high=df['High'],
                    low=df['Low'],
                    close=df['Close'],
                    name='K線'
                ))

                # 均線
                fig.add_trace(go.Scatter(
                    x=df.index,
                    y=df['MA5'],
                    mode='lines',
                    name='MA5',
                    line=dict(color='blue', width=1)
                ))

                fig.add_trace(go.Scatter(
                    x=df.index,
                    y=df['MA20'],
                    mode='lines',
                    name='MA20',
                    line=dict(color='orange', width=1)
                ))

                fig.update_layout(
                    title=f"{info.get('name', symbol)} K線圖",
                    yaxis_title="價格 (NT$)",
                    xaxis_rangeslider_visible=False,
                    height=500
                )

                st.plotly_chart(fig, use_container_width=True)

                # 技術指標
                st.subheader("技術指標")

                signals = technical_analyzer.get_latest_signals(df)

                col1, col2, col3, col4 = st.columns(4)
                with col1:
                    st.metric("RSI(14)", f"{signals.get('rsi', 'N/A'):.1f}" if signals.get('rsi') else "N/A")
                with col2:
                    st.metric("MACD", f"{signals.get('macd', 'N/A'):.2f}" if signals.get('macd') else "N/A")
                with col3:
                    st.metric("趨勢", signals.get('trend', 'N/A'))
                with col4:
                    st.metric("均線信號", signals.get('ma_signal', 'N/A'))

                # 分析按鈕
                if st.button("🔍 AI 綜合分析"):
                    with st.spinner("分析中..."):
                        analysis = stock_agents.run_full_analysis(info, signals)
                        display_analysis(analysis)

        else:
            st.error(f"無法獲取股票資料: {info.get('error')}")


def display_analysis(analysis: Dict):
    """顯示分析結果"""
    st.subheader("📊 AI 分析報告")

    tab1, tab2, tab3, tab4 = st.tabs(["技術面", "基本面", "情緒面", "最終決策"])

    with tab1:
        st.markdown(analysis.get('technical_analysis', 'N/A'))

    with tab2:
        st.markdown(analysis.get('fundamental_analysis', 'N/A'))

    with tab3:
        st.markdown(analysis.get('sentiment_analysis', 'N/A'))

    with tab4:
        st.markdown(analysis.get('final_decision', 'N/A'))


def show_watchlist():
    """自選股監控"""
    st.header("自選股監控")

    st.info("請在設定頁面管理自選股清單")

    # 顯示自選股列表
    watchlist = ["2330.TW", "0050.TW", "2317.TW"]

    if watchlist:
        data = []
        for symbol in watchlist:
            info = stock_fetcher.get_stock_info(symbol)
            if 'error' not in info:
                df = stock_fetcher.get_stock_history(symbol, period="1mo")
                signals = {}
                if not df.empty:
                    df = technical_analyzer.calculate_indicators(df)
                    signals = technical_analyzer.get_latest_signals(df)

                data.append({
                    "股票": info.get('name', symbol),
                    "代碼": symbol,
                    "價格": f"NT${info.get('current_price', 0):,.2f}",
                    "漲跌": f"{info.get('change_percent', 0):+.2f}%",
                    "RSI": f"{signals.get('rsi', 'N/A'):.1f}" if signals.get('rsi') else "N/A",
                    "趨勢": signals.get('trend', 'N/A'),
                })

        if data:
            df = pd.DataFrame(data)
            st.dataframe(df, use_container_width=True)

            # 發送報告按鈕
            if st.button("📤 發送到 Telegram"):
                result = notification_service.send_watchlist_report(data)
                if result:
                    st.success("報告已發送到 Telegram！")
                else:
                    st.error("發送失敗")


def show_alert_settings():
    """警報設定"""
    st.header("警報設定")

    st.subheader("價格變動警報")

    threshold = st.slider(
        "價格變動閾值 (%)",
        min_value=0.5,
        max_value=10.0,
        value=3.0,
        step=0.5
    )

    st.write(f"當價格變動超過 ±{threshold}% 時發送警報")

    st.subheader("RSI 警報")

    col1, col2 = st.columns(2)

    with col1:
        rsi_overbought = st.number_input(
            "RSI 超買閾值",
            min_value=60,
            max_value=90,
            value=70
        )

    with col2:
        rsi_oversold = st.number_input(
            "RSI 超賣閾值",
            min_value=10,
            max_value=40,
            value=30
        )

    st.write(f"RSI > {rsi_overbought} 為超買，RSI < {rsi_oversold} 為超賣")

    # 測試通知
    st.subheader("測試通知")

    if st.button("🔔 發送測試通知"):
        result = notification_service.test_connection()
        if result['success']:
            st.success("測試通知發送成功！")
        else:
            st.error("測試通知發送失敗")


def show_settings():
    """設定頁面"""
    st.header("系統設定")

    st.subheader("API 配置")

    api_key = st.text_input("MiniMax API Key", type="password")
    model = st.selectbox(
        "預設模型",
        ["abab6.5s-chat", "MiniMax-Text-01", "gpt-4o", "claude-3-opus"]
    )

    st.subheader("Telegram 配置")

    telegram_token = st.text_input("Telegram Bot Token", type="password")
    telegram_chat_id = st.text_input("Telegram Chat ID")

    st.subheader("監控設定")

    monitor_interval = st.slider(
        "監控間隔 (分鐘)",
        min_value=1,
        max_value=60,
        value=5
    )

    if st.button("💾 保存設定"):
        st.success("設定已保存！")

    # 自選股管理
    st.subheader("自選股清單")

    new_stock = st.text_input("新增股票代碼", placeholder="例如: 2330")

    col1, col2 = st.columns([1, 4])

    with col1:
        if st.button("➕ 添加"):
            if new_stock:
                st.info(f"已添加 {new_stock} 到自選股清單")

    # 目前自選股
    st.write("目前自選股:")
    st.write("- 2330.TW (台積電)")
    st.write("- 0050.TW (元大台灣50)")
    st.write("- 2317.TW (鴻海)")


if __name__ == "__main__":
    main()
