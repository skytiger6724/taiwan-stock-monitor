# 📈 台灣股市監控系統

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)

基於 [aiagents-stock](https://github.com/oficcejo/aiagents-stock) 架構改編的台灣股市監控系統，整合 AI 分析與即時監控。

## ✨ 功能特性

| 模組 | 功能 | 說明 |
|------|------|------|
| 📊 資料獲取 | 即時報價 | 支援 Yahoo Finance / twstock |
| 📈 技術分析 | 指標計算 | RSI、MACD、KDJ、布林通道、均線系統 |
| 🤖 AI 分析 | 多代理分析 | 技術面、基本面、情緒面綜合分析 (MiniMax) |
| 🔔 通知 | Telegram 警報 | 價格變動、RSI 超買超賣、趨勢信號 |
| 🌐 Web UI | Streamlit 介面 | 即時行情、技術圖表、監控管理 |
| ⏰ 自動化 | 排程監控 | 自選股定時檢查與警報 |

## 🚀 快速開始

### 1. 安裝依賴

```bash
cd taiwan_stock_monitor
pip install -r requirements.txt
```

### 2. 配置環境

```bash
cp .env.example .env
```

編輯 `.env` 填入以下配置：

```env
# MiniMax API (用於 AI 分析)
MINIMAX_API_KEY=your_api_key_here
MINIMAX_BASE_URL=https://api.minimax.chat/v1
DEFAULT_MODEL_NAME=abab6.5s-chat

# Telegram 通知 (可選)
TELEGRAM_BOT_TOKEN=your_bot_token
TELEGRAM_CHAT_ID=your_chat_id
```

### 3. 運行

```bash
# Web 介面
streamlit run app.py

# 命令列分析
python main.py analyze 2330

# 啟動監控服務
python main.py monitor

# 發送報告
python main.py report

# 測試配置
python main.py test
```

## 📊 支援的股票格式

| 類型 | 代碼範例 | 說明 |
|------|---------|------|
| 上市公司 | `2330.TW`, `0050.TW` | 台灣證券交易所 |
| 上櫃公司 | `2454.TWO` | 櫃檯買賣中心 |
| 簡化格式 | `2330`, `0050` | 自動識別為上市公司 |

## 🔥 熱門股票代碼

| 代碼 | 名稱 | 產業 |
|------|------|------|
| 2330.TW | 台積電 | 半導體 |
| 0050.TW | 元大台灣50 | ETF |
| 0056.TW | 元大高股息 | ETF |
| 2317.TW | 鴻海 | 電子代工 |
| 2454.TW | 聯發科 | 半導體 |
| 2412.TW | 中華電 | 電信 |

## 🔔 Telegram 機器人設定

1. 在 Telegram 中向 [@BotFather](https://t.me/BotFather) 發送 `/newbot`
2. 取得 Bot Token
3. 向你的機器人發送 `/start`
4. 訪問 `https://api.telegram.org/bot<TOKEN>/getUpdates` 取得 Chat ID

## 📈 技術指標說明

### 均線系統
- MA5 / MA10 / MA20 / MA60 / MA120
- 多頭排列: MA5 > MA10 > MA20 > MA60 → 買入信號
- 空頭排列: MA5 < MA10 < MA20 < MA60 → 賣出信號

### RSI (相對強弱指標)
- RSI > 70: 超買，可能回調
- RSI < 30: 超賣，可能反彈

### MACD
- MACD > Signal: 金叉，買入信號
- MACD < Signal: 死叉，賣出信號

## 🏗️ 專案結構

```
taiwan_stock_monitor/
├── config/              # 配置檔案
│   ├── __init__.py     # 設定管理
│   └── taiwan_stocks.json # 股票清單
├── src/
│   ├── agents/        # AI 代理 (MiniMax)
│   ├── data/          # 資料獲取
│   ├── monitor/       # 監控服務
│   └── services/      # 技術分析、通知
├── app.py             # Streamlit Web UI
├── main.py            # 命令列入口
├── requirements.txt    # 依賴列表
└── docs/              # 文件
```

## 🛠️ 技術棧

- **資料來源**: Yahoo Finance, twstock
- **AI 分析**: MiniMax API (OpenAI 兼容)
- **技術分析**: pandas, ta-lib
- **Web UI**: Streamlit, Plotly
- **通知**: Telegram Bot API
- **資料庫**: SQLite (Peewee ORM)

## 📝 License

MIT License
