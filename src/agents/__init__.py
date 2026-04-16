"""
AI 股票分析代理模組
參考 aiagents-stock 的多代理架構
"""
import time
from typing import Dict, Any, List, Optional
from datetime import datetime
import logging

from config import MINIMAX_API_KEY, MINIMAX_BASE_URL, DEFAULT_MODEL_NAME

logger = logging.getLogger(__name__)


class MiniMaxClient:
    """MiniMax API 客戶端"""

    def __init__(self, api_key: str = None, base_url: str = None, model: str = None):
        self.api_key = api_key or MINIMAX_API_KEY
        self.base_url = base_url or MINIMAX_BASE_URL
        self.model = model or DEFAULT_MODEL_NAME

        if not self.api_key:
            logger.warning("MiniMax API Key 未配置")

    def call_api(self, messages: List[Dict], max_tokens: int = 4000) -> str:
        """調用 MiniMax API"""
        try:
            from openai import OpenAI

            client = OpenAI(
                api_key=self.api_key,
                base_url=self.base_url
            )

            response = client.chat.completions.create(
                model=self.model,
                messages=messages,
                max_tokens=max_tokens,
                temperature=0.7
            )

            return response.choices[0].message.content

        except Exception as e:
            logger.error(f"API 調用失敗: {e}")
            return f"API 調用失敗: {str(e)}"

    def technical_analysis(self, stock_info: Dict, signals: Dict) -> str:
        """技術面分析"""
        prompt = f"""
作為資深的技術分析師，請分析以下股票的技術面：

股票：{stock_info.get('name', 'N/A')} ({stock_info.get('symbol', 'N/A')})
現價：NT${stock_info.get('current_price', 'N/A')}
漲跌幅：{stock_info.get('change_percent', 'N/A')}%

技術指標：
- RSI(14): {signals.get('rsi', 'N/A')}
- MACD: {signals.get('macd', 'N/A')}
- MACD Signal: {signals.get('macd_signal', 'N/A')}
- MA5: {signals.get('price_vs_ma', {}).get('vs_ma5', 'N/A')}
- MA20: {signals.get('price_vs_ma', {}).get('vs_ma20', 'N/A')}
- 趨勢: {signals.get('trend', 'N/A')}
- 均線信號: {signals.get('ma_signal', 'N/A')}
- KDJ: K={signals.get('k', 'N/A'):.1f}, D={signals.get('d', 'N/A'):.1f}
- 布林位置: {signals.get('bb_position', 'N/A')}
- 成交量比率: {signals.get('volume_ratio', 'N/A')}

請提供：
1. 技術面綜合評估
2. 支撐位和壓力位
3. 買賣信號分析
4. 操作建議
"""

        messages = [
            {"role": "system", "content": "你是一位專業的技術分析師，擅長K線分析、技術指標解讀、趨勢判斷。"},
            {"role": "user", "content": prompt}
        ]

        return self.call_api(messages)

    def fundamental_analysis(self, stock_info: Dict) -> str:
        """基本面分析"""
        prompt = f"""
作為資深的基本面分析師，請分析以下股票的基本面：

股票：{stock_info.get('name', 'N/A')} ({stock_info.get('symbol', 'N/A')})
產業：{stock_info.get('sector', 'N/A')}
現價：NT${stock_info.get('current_price', 'N/A')}
本益比 (P/E)：{stock_info.get('pe_ratio', 'N/A')}
股價淨值比 (P/B)：{stock_info.get('pb_ratio', 'N/A')}
市值：{stock_info.get('market_cap', 'N/A')}
Beta：{stock_info.get('beta', 'N/A')}
52週高低：{stock_info.get('week_52_high', 'N/A')} / {stock_info.get('week_52_low', 'N/A')}
殖利率：{stock_info.get('dividend_yield', 'N/A')}

請提供：
1. 基本面綜合評估
2. 成長性分析
3. 估值合理性判斷
4. 風險評估
5. 投資建議
"""

        messages = [
            {"role": "system", "content": "你是一位專業的基本面分析師，擅長財務分析、估值模型、行業研究。"},
            {"role": "user", "content": prompt}
        ]

        return self.call_api(messages)

    def sentiment_analysis(self, symbol: str, news: List[Dict] = None) -> str:
        """市場情緒分析"""
        news_text = ""
        if news:
            news_text = "\n".join([f"- {n.get('title', 'N/A')}" for n in news[:10]])

        prompt = f"""
作為市場情緒分析師，請分析以下股票的市場情緒：

股票代碼：{symbol}

近期相關新聞：
{news_text or '暫無新聞資料'}

請提供：
1. 市場情緒總結
2. 正面/負面因素分析
3. 投資人情緒指標
4. 後續關注點
"""

        messages = [
            {"role": "system", "content": "你是一位專業的市場情緒分析師，擅長新聞解讀、輿情分析、投資心理判斷。"},
            {"role": "user", "content": prompt}
        ]

        return self.call_api(messages)

    def final_decision(
        self,
        technical: str,
        fundamental: str,
        sentiment: str,
        stock_info: Dict
    ) -> str:
        """最終投資決策"""
        prompt = f"""
作為投資決策團隊的主持人，請綜合以下分析給出最終建議：

股票：{stock_info.get('name', 'N/A')} ({stock_info.get('symbol', 'N/A')})
現價：NT${stock_info.get('current_price', 'N/A')}

【技術面分析】
{technical[:1000]}...

【基本面分析】
{fundamental[:1000]}...

【情緒面分析】
{sentiment[:1000] if sentiment else '暫無情緒數據'}...

請給出：
1. 綜合評分 (1-10)
2. 投資建議 (買入/觀望/賣出)
3. 進場價位建議
4. 止損價位建議
5. 目標價位
6. 風險提示
"""

        messages = [
            {"role": "system", "content": "你是一位經驗豐富的投資顧問，擅長綜合多方分析做出理性投資決策。"},
            {"role": "user", "content": prompt}
        ]

        return self.call_api(messages)


class StockAnalysisAgents:
    """股票分析AI代理集合"""

    def __init__(self):
        self.minimax_client = MiniMaxClient()

    def run_full_analysis(
        self,
        stock_info: Dict,
        signals: Dict,
        news: List[Dict] = None
    ) -> Dict[str, Any]:
        """運行完整分析"""
        logger.info(f"開始分析 {stock_info.get('symbol')}...")

        # 技術面分析
        technical = self.minimax_client.technical_analysis(stock_info, signals)

        # 基本面分析
        fundamental = self.minimax_client.fundamental_analysis(stock_info)

        # 情緒面分析
        sentiment = self.minimax_client.sentiment_analysis(
            stock_info.get('symbol', ''),
            news
        )

        # 最終決策
        decision = self.minimax_client.final_decision(
            technical, fundamental, sentiment, stock_info
        )

        return {
            "technical_analysis": technical,
            "fundamental_analysis": fundamental,
            "sentiment_analysis": sentiment,
            "final_decision": decision,
            "timestamp": datetime.now().isoformat()
        }


# 全域實例
stock_agents = StockAnalysisAgents()
