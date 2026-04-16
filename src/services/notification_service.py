"""
通知服務模組
支持: Telegram, Email, Line
"""
import os
import logging
from typing import Dict, Any, List, Optional
from datetime import datetime
import requests

from config import TELEGRAM_BOT_TOKEN, TELEGRAM_CHAT_ID

logger = logging.getLogger(__name__)


class NotificationService:
    """通知服務類"""

    def __init__(self):
        self.telegram_token = TELEGRAM_BOT_TOKEN
        self.telegram_chat_id = TELEGRAM_CHAT_ID
        self.enabled = bool(self.telegram_token and self.telegram_chat_id)

    # ============== Telegram 通知 ==============

    def send_telegram_message(self, message: str, parse_mode: str = "Markdown") -> bool:
        """發送 Telegram 訊息"""
        if not self.telegram_token or not self.telegram_chat_id:
            logger.warning("Telegram 未配置，跳過通知")
            return False

        try:
            url = f"https://api.telegram.org/bot{self.telegram_token}/sendMessage"

            payload = {
                "chat_id": self.telegram_chat_id,
                "text": message,
                "parse_mode": parse_mode,
                "disable_web_page_preview": True
            }

            response = requests.post(url, json=payload, timeout=10)
            result = response.json()

            if result.get('ok'):
                logger.info(f"Telegram 訊息發送成功")
                return True
            else:
                logger.error(f"Telegram 發送失敗: {result}")
                return False

        except Exception as e:
            logger.error(f"Telegram 發送異常: {e}")
            return False

    def send_telegram_photo(self, photo_path: str, caption: str = "") -> bool:
        """發送 Telegram 圖片"""
        if not self.telegram_token or not self.telegram_chat_id:
            return False

        try:
            url = f"https://api.telegram.org/bot{self.telegram_token}/sendPhoto"

            with open(photo_path, 'rb') as photo:
                files = {'photo': photo}
                data = {
                    'chat_id': self.telegram_chat_id,
                    'caption': caption
                }
                response = requests.post(url, data=data, files=files, timeout=30)

            result = response.json()
            return result.get('ok', False)

        except Exception as e:
            logger.error(f"Telegram 圖片發送失敗: {e}")
            return False

    def send_price_alert(
        self,
        symbol: str,
        name: str,
        price: float,
        change_percent: float,
        threshold: float
    ) -> bool:
        """發送價格警報"""
        emoji = "🔴" if change_percent < 0 else "🟢"
        direction = "下跌" if change_percent < 0 else "上漲"

        message = f"""
{emoji} *{name}* ({symbol})
📊 最新價: NT${price:,.2f}
{emoji} {direction}: {change_percent:+.2f}%

⚠️ 觸發條件: 變動超过 {threshold}%
🕐 時間: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
"""

        return self.send_telegram_message(message)

    def send_technical_signal(
        self,
        symbol: str,
        name: str,
        signal_type: str,
        signals: Dict[str, Any]
    ) -> bool:
        """發送技術面信號"""
        emoji_map = {
            "strong_bullish": "🟢💪",
            "bullish": "🟢",
            "neutral": "⚪",
            "bearish": "🔴",
            "strong_bearish": "🔴💪",
            "overbought": "⚠️",
            "oversold": "💪"
        }

        emoji = emoji_map.get(signal_type, "⚪")

        message = f"""
{emoji} *{name}* ({symbol}) 技術信號

📈 趨勢: {signals.get('trend', 'N/A')}
📊 RSI: {signals.get('rsi', 'N/A'):.1f} ({signals.get('rsi_signal', 'N/A')})
📉 MACD: {signals.get('macd_signal', 'N/A')}
📊 均線: {signals.get('ma_signal', 'N/A')}

💡 交易建議: {self._get_signal_advice(signals)}
🕐 時間: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
"""

        return self.send_telegram_message(message)

    def send_market_summary(self, data: Dict[str, Any]) -> bool:
        """發送市場摘要"""
        index = data.get('index', {})
        gainers = data.get('top_gainers', [])
        losers = data.get('top_losers', [])

        message = f"""
📊 *台股市場摘要*
🕐 {datetime.now().strftime('%Y-%m-%d %H:%M')}

🏛️ *加權指數*
價格: NT${index.get('price', 'N/A'):,.2f}
漲跌: {index.get('change_percent', 'N/A'):+.2f}%

{'🔥 *漲幅前三大*' if gainers else ''}
{chr(10).join([f"{i+1}. {g['name']} ({g['symbol']}) +{g['change_percent']:.2f}%" for i, g in enumerate(gainers[:3])]) if gainers else ''}

{'❄️ *跌幅前三大*' if losers else ''}
{chr(10).join([f"{i+1}. {l['name']} ({l['symbol']}) {l['change_percent']:.2f}%" for i, l in enumerate(losers[:3])]) if losers else ''}
"""

        return self.send_telegram_message(message)

    def send_watchlist_report(self, stocks: List[Dict[str, Any]]) -> bool:
        """發送自選股報告"""
        if not stocks:
            return False

        lines = ["📋 *自選股監控報告*\n"]

        for stock in stocks:
            change = stock.get('change_percent', 0)
            emoji = "🟢" if change > 0 else "🔴" if change < 0 else "⚪"

            lines.append(
                f"{emoji} {stock.get('name', stock.get('symbol'))} ({stock.get('symbol')})\n"
                f"   價格: NT${stock.get('price', 0):,.2f} | 漲跌: {change:+.2f}%\n"
                f"   RSI: {stock.get('rsi', 'N/A')} | 趨勢: {stock.get('trend', 'N/A')}"
            )

        lines.append(f"\n🕐 {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")

        return self.send_telegram_message("\n".join(lines))

    def _get_signal_advice(self, signals: Dict[str, Any]) -> str:
        """根據信號生成建議"""
        trend = signals.get('trend', 'unknown')
        rsi = signals.get('rsi', 50)
        rsi_signal = signals.get('rsi_signal', 'neutral')

        if trend == "uptrend" and rsi_signal != "overbought":
            return "可考慮買入，順勢而為"
        elif trend == "downtrend" or rsi_signal == "overbought":
            return "謹慎觀望，避免追高"
        elif rsi_signal == "oversold":
            return "注意超賣反彈機會"
        else:
            return "觀望等待確認"

    def test_connection(self) -> Dict[str, Any]:
        """測試通知連接"""
        result = {"success": False, "telegram": False}

        if self.telegram_token and self.telegram_chat_id:
            test_msg = f"✅ *連接測試成功*\n🕐 {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
            result["telegram"] = self.send_telegram_message(test_msg)
            result["success"] = result["telegram"]

        return result


# 全域實例
notification_service = NotificationService()
