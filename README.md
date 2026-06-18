# slack-live-translate

即時把 Slack Huddle（或任何 Mac 聲音）轉錄並翻譯成繁體中文，顯示在終端機。

## 原理

```
Slack 聲音 → BlackHole（虛擬音訊）→ GPT-4o Audio API → 原文 + 繁體中文翻譯
```

## 安裝

### 1. 安裝 BlackHole

```bash
brew install blackhole-2ch
```

### 2. 設定 Multi-Output Device

1. 打開 **Audio MIDI Setup**（Spotlight 搜尋）
2. 左下角 `+` → **建立 Multi-Output Device**
3. 勾選：`BlackHole 2ch` + 你的耳機/喇叭
4. **系統設定 > 聲音 > 輸出**，選剛建立的 `Multi-Output Device`

### 3. 安裝 Python 依賴

```bash
brew install uv  # 如果還沒有
cd slack-live-translate
uv init
uv add openai sounddevice numpy
```

### 4. 設定 OpenAI API Key

```bash
export OPENAI_API_KEY="你的 API Key"
```

## 執行

```bash
uv run main.py
```

## 輸出範例

```
✅ 開始監聽（每 6 秒處理一次）
──────────────────────────────────────
原文：So the Q3 numbers are looking better than expected.
翻譯：Q3 的數字比預期要好。
──────────────────────────────────────
```

## 調整參數

`main.py` 頂部可修改：

| 參數 | 預設 | 說明 |
|---|---|---|
| `CHUNK_SECONDS` | `6` | 每幾秒處理一次，越小反應越快但容易切句 |

## 費用

- GPT-4o Audio API 約 $0.30/小時（1on1 偶爾用幾乎可忽略）
