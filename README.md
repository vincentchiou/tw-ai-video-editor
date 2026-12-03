# 🎬 tw-ai-video-editor

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Version](https://img.shields.io/badge/Version-3.0.0-brightgreen.svg)](CHANGELOG.md)
[![Platform](https://img.shields.io/badge/Platform-Windows%20%7C%20CUDA%20NVENC-orange.svg)]()

> **台灣繁體中文 AI 自動影片剪輯管線技能（Antigravity / Claude Code Agent Skill）**  
> 專為台灣研習錄影、線上課程、訪談與口播長片設計：自動省略開頭暖場歌曲／彩排、NVENC GPU 分塊去氣口、`Breeze-ASR-25 / Whisper + OpenCC (s2twp)` 台灣正體語音辨識、多講者主題自動切分、繁中防豆腐字硬燒與片頭／片尾無縫縫合。

---

## ✨ 核心特色

- 🎵 **Stage 0｜前導暖場掃描**：自動偵測直播／研習錄影開頭數十分鐘的暖場音樂與彩排試音，精準鎖定主持人正式開場與結尾時間點。
- 🔊 **Stage 1｜人聲響度標準化**：統一將音訊正規化至 `-14 LUFS`（`48000 Hz` 立體聲），消除不同講者麥克風音量落差。
- ✂️ **Stage 2｜雙軌精剪（聲學去氣口 ＋ AI 語意去重複與贅字）**：結合 `FFmpeg silencedetect` 與詞級逐字稿語意審查，自動抓出重複講錯句、吃螺絲與贅字口癖，並於音訊波形最低谷精準下刀（零爆音）。
- 📋 **三件式 QA 驗收證據**：輸出刪除線逐字對比報告、`ffprobe` 串流檢核與切點抽幀截圖，確保語意連貫不誤刪。
- 🇹🇼 **Stage 3｜台灣繁中 ASR ＋ OpenCC 校準**：支援聯發創新基地 `MediaTek-Research/Breeze-ASR-25`、`Faster-Whisper` 與 `Whisper`，強制經過 `OpenCC (s2twp)` 轉換台灣慣用語，並於燒錄前先完成講者人名與專有名詞校對。
- 🧩 **Stage 4｜多講者自動切分與精華拆條**：依逐字稿轉場訊號自動拆分多位講者獨立影片，並挑選高張力金句剪出精華短片。
- 🔥 **Stage 5｜防豆腐字硬燒與無縫縫合**：UTF-8 字幕搭配台灣繁體字型（`Microsoft JhengHei` / `Noto Sans TC`）與黑邊白字樣式，安全執行於純英文 `work/` 路徑避免 Windows 編碼錯誤。

---

## 📦 安裝方式 (Installation)

將本專案複製到你的 Agent Skills 目錄即可自動啟用：

### Antigravity
```bash
git clone https://github.com/vincentchiou/tw-ai-video-editor.git C:\Users\%USERNAME%\.gemini\config\skills\tw-ai-video-editor
```

### Claude Code
```bash
git clone https://github.com/vincentchiou/tw-ai-video-editor.git ~/.claude/skills/tw-ai-video-editor
```

---

## 🛠️ 環境需求

- **FFmpeg / FFprobe**（建議 6.0+，具 `h264_nvenc` 與 `libass` 支援）
- **Python 3.10+**
- **核心套件**：
  ```bash
  pip install openai-whisper opencc-python-reimplemented
  # 選配提速（比原版 whisper 快 4~5 倍）：
  pip install faster-whisper
  ```
- **硬體建議**：NVIDIA GPU（支援 CUDA 與 NVENC 硬體編碼可將 2~3 小時長片處理時間壓縮至數分鐘）

---

## 🚀 使用方式

在支援 Agent Skills 的環境中直接下達自然語言指令或呼叫斜線指令：

```text
/tw-ai-video-editor 幫我把 source 資料夾的研習錄影剪輯好放到 output，省略前面的暖場歌曲，並依三位講者切開成獨立影片。
```

詳細流程與指令規範請參閱 [SKILL.md](SKILL.md)。

---

## 📄 授權條款

採用 [MIT License](LICENSE) 開源釋出。
