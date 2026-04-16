#!/usr/bin/env python3
"""
台灣股市監控系統 - 主入口
"""
import os
import sys
import logging
import argparse
from datetime import datetime
from pathlib import Path

# 添加 src 目錄到路徑
sys.path.insert(0, str(Path(__file__).parent))

from config import LOG_LEVEL, LOG_FILE, BASE_DIR
from src.data import stock_fetcher
from src.services.technical_analyzer import technical_analyzer
from src.services.notification_service import notification_service
from src.monitor import monitor_service
from src.agents import stock_agents

# 確保日誌目錄存在
LOG_DIR = BASE_DIR / "logs"
LOG_DIR.mkdir(exist_ok=True)

# 配置日誌
logging.basicConfig(
    level=getattr(logging, LOG_LEVEL),
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(LOG_FILE),
        logging.StreamHandler()
    ]
)

logger = logging.getLogger(__name__)


def cmd_analyze(symbol: str):
    """分析單支股票"""
    logger.info(f"分析股票: {symbol}")

    # 標準化代碼
    if not symbol.endswith((".TW", ".TWO")):
        symbol = f"{symbol}.TW"

    # 獲取資料
    info = stock_fetcher.get_stock_info(symbol)

    if 'error' in info:
        logger.error(f"無法獲取股票資料: {info['error']}")
        return

    logger.info(f"股票: {info.get('name')} ({symbol})")
    logger.info(f"現價: NT${info.get('current_price', 'N/A')}")
    logger.info(f"漲跌: {info.get('change_percent', 'N/A')}%")

    # 技術分析
    df = stock_fetcher.get_stock_history(symbol, period="3mo")

    if df.empty:
        logger.error("無法獲取歷史資料")
        return

    df = technical_analyzer.calculate_indicators(df)
    signals = technical_analyzer.get_latest_signals(df)

    print("\n" + "=" * 50)
    print(f"📊 {info.get('name')} ({symbol}) 技術分析")
    print("=" * 50)

    print(f"\n現價: NT${info.get('current_price', 'N/A')}")
    print(f"RSI(14): {signals.get('rsi', 'N/A'):.1f}" if signals.get('rsi') else "RSI: N/A")
    print(f"趨勢: {signals.get('trend', 'N/A')}")
    print(f"均線信號: {signals.get('ma_signal', 'N/A')}")
    print(f"MACD: {signals.get('macd', 'N/A'):.2f}" if signals.get('macd') else "MACD: N/A")

    # AI 分析
    if notification_service.enabled:
        print("\n執行 AI 分析...")
        analysis = stock_agents.run_full_analysis(info, signals)

        print("\n" + "=" * 50)
        print("📈 技術面分析")
        print("=" * 50)
        print(analysis.get('technical_analysis', 'N/A')[:500])

        print("\n" + "=" * 50)
        print("📊 基本面分析")
        print("=" * 50)
        print(analysis.get('fundamental_analysis', 'N/A')[:500])


def cmd_watch(symbol: str):
    """添加到監控清單"""
    monitor_service.add_to_watchlist(symbol)
    print(f"已添加 {symbol} 到監控清單")


def cmd_monitor():
    """啟動監控服務"""
    print("啟動監控服務...")

    # 添加預設股票
    default_stocks = ["2330.TW", "0050.TW", "2317.TW", "2454.TW"]

    for symbol in default_stocks:
        info = stock_fetcher.get_stock_info(symbol)
        name = info.get('name', symbol) if 'error' not in info else symbol
        monitor_service.add_to_watchlist(symbol, name)

    # 啟動監控
    monitor_service.start_monitoring()

    print("監控服務已啟動，按 Ctrl+C 停止")

    try:
        while True:
            import time
            time.sleep(1)
    except KeyboardInterrupt:
        print("\n停止監控服務...")
        monitor_service.stop_monitoring()


def cmd_report():
    """生成並發送報告"""
    print("生成市場報告...")

    # 大盤指數
    twii = stock_fetcher.get_market_index("^TWII")

    if 'error' not in twii:
        change = twii.get('change_percent', 0)
        print(f"\n加權指數: {twii.get('current_price', 'N/A'):,.2f}")
        print(f"漲跌: {change:+.2f}%")

    # 自選股
    watchlist = ["2330.TW", "0050.TW", "2317.TW", "2454.TW"]

    stocks_data = []
    for symbol in watchlist:
        info = stock_fetcher.get_stock_info(symbol)
        if 'error' not in info:
            stocks_data.append({
                "symbol": symbol,
                "name": info.get('name', symbol),
                "price": info.get('current_price', 0),
                "change_percent": info.get('change_percent', 0),
                "rsi": 'N/A',
                "trend": 'N/A'
            })

    # 發送到 Telegram
    if notification_service.enabled:
        result = notification_service.send_watchlist_report(stocks_data)
        if result:
            print("報告已發送到 Telegram")
        else:
            print("發送失敗")


def cmd_test():
    """測試配置"""
    print("測試系統配置...\n")

    # 測試股票資料獲取
    print("測試股票資料獲取...")
    info = stock_fetcher.get_stock_info("2330.TW")
    if 'error' not in info:
        print(f"✅ 股票資料獲取成功: {info.get('name')}")
    else:
        print(f"❌ 股票資料獲取失敗")

    # 測試通知
    print("\n測試通知服務...")
    result = notification_service.test_connection()
    if result['success']:
        print("✅ Telegram 通知測試成功")
    else:
        print("❌ Telegram 通知測試失敗")


def main():
    parser = argparse.ArgumentParser(description="台灣股市監控系統")

    parser.add_argument(
        "command",
        choices=["analyze", "watch", "monitor", "report", "test"],
        help="命令"
    )

    parser.add_argument(
        "symbol",
        nargs="?",
        help="股票代碼 (用於 analyze 和 watch 命令)"
    )

    parser.add_argument(
        "--period",
        default="3mo",
        help="歷史資料時間範圍 (預設: 3mo)"
    )

    parser.add_argument(
        "--debug",
        action="store_true",
        help="除錯模式"
    )

    args = parser.parse_args()

    if args.debug:
        logging.getLogger().setLevel(logging.DEBUG)

    if args.command == "analyze":
        if not args.symbol:
            print("錯誤: 需要指定股票代碼")
            sys.exit(1)
        cmd_analyze(args.symbol)

    elif args.command == "watch":
        if not args.symbol:
            print("錯誤: 需要指定股票代碼")
            sys.exit(1)
        cmd_watch(args.symbol)

    elif args.command == "monitor":
        cmd_monitor()

    elif args.command == "report":
        cmd_report()

    elif args.command == "test":
        cmd_test()


if __name__ == "__main__":
    main()
