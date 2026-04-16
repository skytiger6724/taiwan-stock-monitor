"""
股票監控服務模組
"""
import time
import threading
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any
import logging
import schedule

from config import MONITOR_INTERVAL, PRICE_ALERT_THRESHOLD, RSI_OVERBOUGHT, RSI_OVERSOLD
from src.data import stock_fetcher
from src.services.technical_analyzer import technical_analyzer
from src.services.notification_service import notification_service

logger = logging.getLogger(__name__)


class StockMonitorService:
    """股票監控服務"""

    def __init__(self):
        self.fetcher = stock_fetcher
        self.analyzer = technical_analyzer
        self.notification = notification_service

        self.running = False
        self.thread = None
        self.scheduler_thread = None

        # 監控清單
        self.watchlist: List[Dict[str, Any]] = []

        # 歷史價格 (用於計算變動)
        self.price_history: Dict[str, float] = {}

    def add_to_watchlist(self, symbol: str, name: str = "", **kwargs):
        """添加到監控清單"""
        # 標準化代碼
        if not symbol.endswith((".TW", ".TWO")):
            symbol = f"{symbol}.TW"

        self.watchlist.append({
            "symbol": symbol,
            "name": name or symbol,
            "last_price": 0,
            "last_alert_time": None,
            "config": kwargs
        })

        logger.info(f"已添加監控: {name} ({symbol})")

    def remove_from_watchlist(self, symbol: str):
        """從監控清單移除"""
        self.watchlist = [s for s in self.watchlist if s['symbol'] != symbol]
        logger.info(f"已移除監控: {symbol}")

    def start_monitoring(self):
        """啟動監控服務"""
        if self.running:
            logger.warning("監控服務已在運行中")
            return

        self.running = True
        self.thread = threading.Thread(target=self._monitor_loop, daemon=True)
        self.thread.start()
        logger.info("✅ 監控服務已啟動")

    def stop_monitoring(self):
        """停止監控服務"""
        self.running = False
        if self.thread:
            self.thread.join(timeout=5)
        logger.info("⏹️ 監控服務已停止")

    def _monitor_loop(self):
        """監控主循環"""
        logger.info(f"監控循環啟動，間隔 {MONITOR_INTERVAL} 分鐘")

        while self.running:
            try:
                self._check_all_stocks()
                # 等待下次執行
                for _ in range(MONITOR_INTERVAL * 60):
                    if not self.running:
                        break
                    time.sleep(1)
            except Exception as e:
                logger.error(f"監控循環錯誤: {e}")
                time.sleep(60)

    def _check_all_stocks(self):
        """檢查所有監控股票"""
        logger.info(f"開始檢查 {len(self.watchlist)} 支股票...")

        for stock in self.watchlist:
            try:
                self._check_single_stock(stock)
                time.sleep(1)  # 避免請求過快
            except Exception as e:
                logger.error(f"檢查股票 {stock['symbol']} 失敗: {e}")

        logger.info("本輪檢查完成")

    def _check_single_stock(self, stock: Dict[str, Any]):
        """檢查單支股票"""
        symbol = stock['symbol']

        # 獲取即時報價
        quote = self.fetcher.get_realtime_quote(symbol)

        if 'error' in quote:
            logger.warning(f"無法獲取 {symbol} 報價: {quote['error']}")
            return

        current_price = quote.get('current_price', 0)
        change_percent = quote.get('change_percent', 0)

        # 存儲價格
        stock['last_price'] = current_price
        stock['last_update'] = datetime.now()

        # 檢查價格變動警報
        threshold = stock['config'].get('price_threshold', PRICE_ALERT_THRESHOLD)
        if abs(change_percent) >= threshold:
            self._send_price_alert(stock, quote, threshold)

        # 獲取歷史資料計算技術指標
        history = self.fetcher.get_stock_history(symbol, period="3mo")
        if not history.empty:
            history = self.analyzer.calculate_indicators(history)
            signals = self.analyzer.get_latest_signals(history)
            stock.update(signals)

            # 檢查技術信號警報
            self._check_technical_alerts(stock, signals)

    def _send_price_alert(
        self,
        stock: Dict[str, Any],
        quote: Dict[str, Any],
        threshold: float
    ):
        """發送價格警報"""
        # 防止短時間內重複發送
        last_alert = stock.get('last_alert_time')
        if last_alert and (datetime.now() - last_alert).seconds < 300:
            return

        stock['last_alert_time'] = datetime.now()

        self.notification.send_price_alert(
            symbol=stock['symbol'],
            name=stock['name'],
            price=quote.get('current_price', 0),
            change_percent=quote.get('change_percent', 0),
            threshold=threshold
        )

    def _check_technical_alerts(self, stock: Dict[str, Any], signals: Dict[str, Any]):
        """檢查技術信號警報"""
        # RSI 警報
        rsi = signals.get('rsi')
        if rsi:
            if rsi >= RSI_OVERBOUGHT:
                self.notification.send_telegram_message(
                    f"⚠️ *{stock['name']} RSI 超買警告*\n"
                    f"RSI: {rsi:.1f}\n"
                    f"可能面臨回調風險"
                )
            elif rsi <= RSI_OVERSOLD:
                self.notification.send_telegram_message(
                    f"💪 *{stock['name']} RSI 超賣信號*\n"
                    f"RSI: {rsi:.1f}\n"
                    f"關注反彈機會"
                )

        # 趨勢反轉警報
        trend = signals.get('trend')
        if trend in ['uptrend', 'downtrend']:
            self.notification.send_telegram_message(
                f"📊 *{stock['name']} 趨勢信號*\n"
                f"當前趨勢: {trend}\n"
                f"均線信號: {signals.get('ma_signal', 'N/A')}"
            )

    def get_watchlist_status(self) -> List[Dict[str, Any]]:
        """獲取監控清單狀態"""
        return [
            {
                "symbol": s['symbol'],
                "name": s['name'],
                "price": s.get('last_price', 'N/A'),
                "change_percent": s.get('change_percent', 'N/A'),
                "rsi": s.get('rsi', 'N/A'),
                "trend": s.get('trend', 'N/A'),
                "last_update": s.get('last_update', 'N/A').strftime('%H:%M:%S') if s.get('last_update') else 'N/A'
            }
            for s in self.watchlist
        ]

    def generate_report(self) -> str:
        """生成監控報告"""
        if not self.watchlist:
            return "監控清單為空"

        lines = ["📊 *台股監控報告*\n"]

        for stock in self.watchlist:
            change = stock.get('change_percent', 0)
            emoji = "🟢" if change > 0 else "🔴" if change < 0 else "⚪"

            lines.append(
                f"{emoji} *{stock['name']}* ({stock['symbol']})\n"
                f"   💰 價格: NT${stock.get('last_price', 0):,.2f} ({change:+.2f}%)\n"
                f"   📈 RSI: {stock.get('rsi', 'N/A'):.1f if stock.get('rsi') else 'N/A'}\n"
                f"   📉 趨勢: {stock.get('trend', 'N/A')}\n"
            )

        lines.append(f"\n🕐 {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")

        return "\n".join(lines)


# 全域實例
monitor_service = StockMonitorService()
