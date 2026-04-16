"""
技術指標計算模組
"""
import pandas as pd
import numpy as np
from typing import Dict, Any
import ta
from ta.volatility import BollingerBands
from ta.momentum import RSIIndicator, StochasticOscillator
from ta.trend import MACD, SMAIndicator, EMAIndicator, ADXIndicator


class TechnicalAnalyzer:
    """技術分析類"""

    def __init__(self):
        pass

    def calculate_indicators(self, df: pd.DataFrame) -> pd.DataFrame:
        """計算所有技術指標"""
        if df.empty or len(df) < 20:
            return df

        close = df['Close']
        high = df['High']
        low = df['Low']
        volume = df['Volume']

        # 移動平均線
        df['MA5'] = SMAIndicator(close, window=5).sma_indicator()
        df['MA10'] = SMAIndicator(close, window=10).sma_indicator()
        df['MA20'] = SMAIndicator(close, window=20).sma_indicator()
        df['MA60'] = SMAIndicator(close, window=60).sma_indicator()
        df['MA120'] = SMAIndicator(close, window=120).sma_indicator()

        # EMA
        df['EMA12'] = EMAIndicator(close, window=12).ema_indicator()
        df['EMA26'] = EMAIndicator(close, window=26).ema_indicator()

        # RSI
        df['RSI'] = RSIIndicator(close, window=14).rsi()

        # MACD
        macd = MACD(close)
        df['MACD'] = macd.macd()
        df['MACD_signal'] = macd.macd_signal()
        df['MACD_hist'] = macd.macd_diff()

        # 布林通道
        bb = BollingerBands(close)
        df['BB_upper'] = bb.bollinger_hband()
        df['BB_middle'] = bb.bollinger_mavg()
        df['BB_lower'] = bb.bollinger_lband()
        df['BB_width'] = (df['BB_upper'] - df['BB_lower']) / df['BB_middle']

        # KDJ / Stochastic
        stoch = StochasticOscillator(high, low, close)
        df['K'] = stoch.stoch()
        df['D'] = stoch.stoch_signal()

        # ADX 趨勢強度
        adx = ADXIndicator(high, low, close)
        df['ADX'] = adx.adx()
        df['ADX_pos'] = adx.adx_pos()
        df['ADX_neg'] = adx.adx_neg()

        # 成交量指標
        df['Volume_MA5'] = df['Volume'].rolling(window=5).mean()
        df['Volume_ratio'] = df['Volume'] / df['Volume_MA5']

        # 價格變動
        df['Returns'] = df['Close'].pct_change()
        df['Volatility'] = df['Returns'].rolling(window=20).std()

        return df

    def get_latest_signals(self, df: pd.DataFrame) -> Dict[str, Any]:
        """獲取最新技術信號"""
        if df.empty or len(df) < 5:
            return {}

        latest = df.iloc[-1]
        prev = df.iloc[-2] if len(df) > 1 else latest

        signals = {
            "price": float(latest['Close']),
            "change_percent": float((latest['Close'] - prev['Close']) / prev['Close'] * 100),

            # 移動平均訊號
            "ma_signal": self._get_ma_signal(latest),
            "price_vs_ma": {
                "vs_ma5": float(latest['Close'] / latest['MA5'] - 1) if pd.notna(latest['MA5']) else None,
                "vs_ma20": float(latest['Close'] / latest['MA20'] - 1) if pd.notna(latest['MA20']) else None,
                "vs_ma60": float(latest['Close'] / latest['MA60'] - 1) if pd.notna(latest['MA60']) else None,
            },

            # RSI
            "rsi": float(latest['RSI']) if pd.notna(latest.get('RSI')) else None,
            "rsi_signal": "overbought" if latest.get('RSI', 50) > 70 else "oversold" if latest.get('RSI', 50) < 30 else "neutral",

            # MACD
            "macd": float(latest['MACD']) if pd.notna(latest.get('MACD')) else None,
            "macd_signal": float(latest['MACD_signal']) if pd.notna(latest.get('MACD_signal')) else None,
            "macd_hist": float(latest['MACD_hist']) if pd.notna(latest.get('MACD_hist')) else None,
            "macd_signal": "golden_cross" if latest.get('MACD', 0) > latest.get('MACD_signal', 0) and prev.get('MACD', 0) <= prev.get('MACD_signal', 0) else "death_cross" if latest.get('MACD', 0) < latest.get('MACD_signal', 0) and prev.get('MACD', 0) >= prev.get('MACD_signal', 0) else "neutral",

            # KDJ
            "k": float(latest['K']) if pd.notna(latest.get('K')) else None,
            "d": float(latest['D']) if pd.notna(latest.get('D')) else None,

            # 布林通道
            "bb_position": float((latest['Close'] - latest['BB_lower']) / (latest['BB_upper'] - latest['BB_lower'])) if pd.notna(latest.get('BB_upper')) else None,

            # 成交量
            "volume": int(latest['Volume']),
            "volume_ratio": float(latest['Volume_ratio']) if pd.notna(latest.get('Volume_ratio')) else None,
            "volume_signal": "high" if latest.get('Volume_ratio', 1) > 1.5 else "low" if latest.get('Volume_ratio', 1) < 0.7 else "normal",

            # 趨勢判斷
            "trend": self._determine_trend(latest),
        }

        return signals

    def _get_ma_signal(self, row: pd.Series) -> str:
        """判斷均線多空"""
        try:
            if pd.isna(row['MA5']) or pd.isna(row['MA20']) or pd.isna(row['MA60']):
                return "unknown"

            price = row['Close']
            ma5 = row['MA5']
            ma20 = row['MA20']
            ma60 = row['MA60']

            # 多頭排列
            if ma5 > ma20 > ma60 and price > ma5:
                return "strong_bullish"
            elif ma5 > ma20 and price > ma5:
                return "bullish"
            # 空頭排列
            elif ma5 < ma20 < ma60 and price < ma5:
                return "strong_bearish"
            elif ma5 < ma20 and price < ma5:
                return "bearish"
            else:
                return "neutral"
        except:
            return "unknown"

    def _determine_trend(self, row: pd.Series) -> str:
        """判斷整體趨勢"""
        try:
            ma5 = row['MA5']
            ma20 = row['MA20']
            ma60 = row['MA60']
            adx = row['ADX']

            if pd.isna(adx) or adx < 20:
                return "sideways"

            if ma5 > ma20 > ma60:
                return "uptrend" if adx > 25 else "weak_uptrend"
            elif ma5 < ma20 < ma60:
                return "downtrend" if adx > 25 else "weak_downtrend"
            else:
                return "sideways"
        except:
            return "unknown"


# 全域實例
technical_analyzer = TechnicalAnalyzer()
