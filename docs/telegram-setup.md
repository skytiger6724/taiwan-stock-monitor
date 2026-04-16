# Telegram 機器人設定指南

## 步驟 1: 創建機器人

1. 在 Telegram 中搜尋 **@BotFather**
2. 發送 `/newbot`
3. 輸入機器人名稱 (例如: `台股監控機器人`)
4. 輸入用戶名 (必須以 `bot` 結尾，例如: `TaiwanStockBot`)
5. BotFather 會回傳 **Bot Token**，格式如：
   ```
   1234567890:ABCdefGHIjklMNOpqrsTUVwxyz
   ```

## 步驟 2: 獲取 Chat ID

1. 向你的機器人發送任意訊息 (例如: `/start`)
2. 訪問以下 URL 替換 `<YOUR_BOT_TOKEN>`:
   ```
   https://api.telegram.org/bot<YOUR_BOT_TOKEN>/getUpdates
   ```
3. 在回應的 JSON 中找到 `"chat":{"id":123456789,...}`
4. 這個數字就是你的 **Chat ID**

## 步驟 3: 配置系統

在 `.env` 檔案中填入：

```env
TELEGRAM_BOT_TOKEN=1234567890:ABCdefGHIjklMNOpqrsTUVwxyz
TELEGRAM_CHAT_ID=123456789
```

## 步驟 4: 測試連接

```bash
python main.py test
```

或透過 Web UI 的「設定」頁面點擊「發送測試通知」。

## 測試連接成功會收到

```
✅ 連接測試成功
2024-01-01 12:00:00
```
