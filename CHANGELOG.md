# Changelog

所有重要更動將記錄在此文件中。

## [Unreleased]

### 新功能
- 初始版本發布
- 支援台灣股市即時報價查詢
- 技術指標計算 (RSI, MACD, KDJ, 布林通道, 均線系統)
- AI 股票分析 (技術面、基本面、情緒面)
- Telegram 價格警報通知
- Streamlit Web UI
- 命令列工具

### 架構
- MiniMax API 整合 (取代 DeepSeek)
- Yahoo Finance + twstock 雙資料源
- SQLite 資料庫存儲歷史記錄

### 資料來源
- 台灣證券交易所 (TWSE) 上市公司
- 櫃檯買賣中心 (TPEx) 上櫃公司
- 熱門 ETF (0050, 0056, 00878, 00713)

---

## 版本格式

本專案使用 [Semantic Versioning](https://semver.org/lang/zh-TW/):
- `主版本.次版本.修訂號`
- `1.0.0` - 初始版本

## 發布歷史

### v1.0.0 (2026-04-16)
- ✅ 初始版本
- ✅ 台股即時行情查詢
- ✅ 技術指標分析系統
- ✅ AI 代理分析 (MiniMax)
- ✅ Telegram 警報通知
- ✅ Streamlit Web 介面
- ✅ 命令列工具
