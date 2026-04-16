# CLAUDE.md - 台灣股市監控系統

## 專案概述

基於 aiagents-stock 架構的台灣股市監控系統，提供股票資料獲取、技術分析、AI 代理分析、 Telegram 通知等功能。

## 技術架構

```
taiwan_stock_monitor/
├── config/                    # 設定管理
│   ├── __init__.py          # 環境變量讀取
│   └── taiwan_stocks.json   # 股票代碼清單
├── src/
│   ├── agents/             # AI 分析代理 (MiniMax)
│   ├── data/               # 資料獲取 (yfinance, twstock)
│   ├── monitor/            # 監控服務
│   ├── services/           # 技術分析、通知服務
│   └── database.py         # SQLite 資料庫
├── app.py                  # Streamlit Web UI
├── main.py                 # 命令列入口
└── requirements.txt         # 依賴列表
```

## 常用命令

```bash
# 安裝依賴
pip install -r requirements.txt

# Web UI
streamlit run app.py

# 命令列分析
python main.py analyze 2330
python main.py analyze 2330 --period 1y

# 監控服務
python main.py monitor

# 發送報告
python main.py report

# 測試
python main.py test
```

## 資料來源

- Yahoo Finance (yfinance) - 主要實時報價、K線資料
- twstock - 台股特有資料

## 通知系統

- Telegram Bot - 價格警報、技術信號警報

## 開發規範

1. 所有設定透過 `.env` 管理，不寫死
2. 主要邏輯在 `src/` 目錄
3. Web UI 使用 Streamlit
4. 命令列使用 argparse
