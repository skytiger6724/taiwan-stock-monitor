"""
台灣股市監控系統 - 配置管理
"""
import os
from dotenv import load_dotenv
from pathlib import Path

# 載入環境變量
load_dotenv(override=True)

# 專案根目錄
BASE_DIR = Path(__file__).parent.parent
DATA_DIR = BASE_DIR / "data"
LOGS_DIR = BASE_DIR / "logs"

# 確保目錄存在
DATA_DIR.mkdir(exist_ok=True)
LOGS_DIR.mkdir(exist_ok=True)


# ============== AI 配置 ==============
MINIMAX_API_KEY = os.getenv("MINIMAX_API_KEY", "")
MINIMAX_BASE_URL = os.getenv("MINIMAX_BASE_URL", "https://api.minimax.chat/v1")
DEFAULT_MODEL_NAME = os.getenv("DEFAULT_MODEL_NAME", "abab6.5s-chat")
ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY", "")


# ============== Telegram 配置 ==============
TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN", "")
TELEGRAM_CHAT_ID = os.getenv("TELEGRAM_CHAT_ID", "")


# ============== 監控配置 ==============
PRICE_ALERT_THRESHOLD = float(os.getenv("PRICE_ALERT_THRESHOLD", "3.0"))
RSI_OVERBOUGHT = int(os.getenv("RSI_OVERBOUGHT", "70"))
RSI_OVERSOLD = int(os.getenv("RSI_OVERSOLD", "30"))
MONITOR_INTERVAL = int(os.getenv("MONITOR_INTERVAL", "5"))


# ============== 資料庫 ==============
DB_PATH = os.getenv("DB_PATH", str(DATA_DIR / "taiwan_stock.db"))


# ============== 日誌 ==============
LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")
LOG_FILE = os.getenv("LOG_FILE", str(LOGS_DIR / "taiwan_stock_monitor.log"))


# ============== 台灣股票相關 ==============
# 熱門股票代碼列表 (範例)
DEFAULT_WATCHLIST = [
    "2330.TW",  # 台積電
    "0050.TW",  # 元大台灣50
    "0056.TW",  # 元大高股息
    "2317.TW",  # 鴻海
    "2412.TW",  # 中華電
    "3008.TW",  # 大立光
    "2002.TW",  # 台玻
    "1101.TW",  # 台泥
    "1215.TW",  # 卜蜂
    "6505.TW",  # 聯發科
]

# 交易所代碼前綴
TWSE_PREFIX = ".TW"  # 台灣證券交易所
OTC_PREFIX = ".TWO"   # 櫃檯買賣中心
