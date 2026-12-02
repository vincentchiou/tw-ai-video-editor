---
name: tw-ai-video-editor
version: 2.0.0
description: 台灣繁體中文 AI 自動影片剪輯管線技能（Taiwanese Traditional Chinese AI Auto Video Editing Pipeline）。當使用者需要進行研習錄影剪輯、口播長片自動去氣口／剪冷場、省略開頭暖場歌曲／彩排、多講者主題分段拆條、台灣口音與中英夾雜語音辨識（Breeze-ASR-25 / Faster-Whisper + OpenCC s2twp）、人名專有名詞校對、或自動上繁體中文字幕與縫合片頭／片尾時使用。
---

# 🎬 TW-AI-Video-Editor v2.0：繁體中文 AI 自動影片剪輯高效管線

本技能專為**台灣繁體中文（含台灣口音與中英夾雜）**之研習錄影、教學課程、訪談與口播長片設計，融合實戰效能優化與防錯鐵律，將冗長原始錄影透過六階段高速自動化管線，產出節奏緊湊、零簡體殘留、零人名錯字且可自動拆分為多講者獨立影片的成品。

---

## 1. 觸發條件 (Triggers)

當使用者提出以下任何需求時，應自動載入本技能：
- 「自動剪輯影片」、「去氣口」、「剪掉靜音／冷場」
- 「省略前面暖場歌曲／試音」、「把幾位老師的主題切開」
- 「幫影片上繁體中文字幕」、「產出逐字稿／SRT」
- 「把長影片剪成精華片段／Shorts／Reels」
- 「把片頭、主片、片尾自動接起來」
- 提及 `auto-editor`、`Breeze-ASR-25`、`Faster-Whisper`、`OpenCC`、`FunClip`、`kinocut` 等關鍵詞。

---

## 2. 實戰防錯與效能鐵律 (Non-Negotiable Rules)

1. **Windows 中文路徑隔離鐵律（防 `Illegal byte sequence`）**：
   - FFmpeg / FFprobe 在 Windows CLI 處理含中文或空白的路徑容易出錯。
   - **所有運算一律在純英文 `work/` 相對路徑下執行**（例如 `work/01_norm.mp4`、`work/03_sub_tw.srt`、`work/intro.mp4`）；對 `source/` 讀取可使用 Python `GetShortPathNameW` 或 `os.chdir(BASE)`；最終完成後再透過 Python `shutil.copy2()` 複製並重新命名為 `output/` 內的繁體中文檔名。
2. **減少重複編碼（GPU NVENC 優先）**：
   - 偵測到 NVIDIA GPU 時，一律使用 `-c:v h264_nvenc -preset p4 -cq 20 -pix_fmt yuv420p`（速度可達 15x～24x），嚴禁對數小時長片使用 CPU `libx264` 慢速重編碼。
   - **避免無謂重編碼**：先產出無字幕的去氣口純淨底片 `work/02_jumpcut.mp4`，確認字稿與人名無誤後，再**一次性**完成硬燒字幕與縫合。
3. **去氣口避坑規範（`silencedetect` 分塊法）**：
   - `auto-editor` 搭配 `h264_nvenc` 在部分版本會發生 B-frame PTS/DTS 寫入錯誤；且新版 FFmpeg (9.0+) 已移除 `-filter_complex_script`。
   - **推薦高效替代方案**：使用 `ffmpeg -af silencedetect=noise=-34dB:d=0.65` 數秒內掃出靜音段 ➔ Python 反轉並保留 `0.15s` 緩衝 ➔ 每 40 段為一組，以 `-ss/-to -copyts` 搭配 `-filter_complex "[0:v]select='...',setpts=N/FPS/TB[outv];[0:a]aselect='...',asetpts=N/SR/TB[outa]"` + `h264_nvenc` 分塊渲染後 `-c copy` 無損合併。
4. **繁體中文校準與防豆腐字規範**：
   - 無論使用 `Breeze-ASR-25`、`Faster-Whisper` 或 `Whisper`，輸出**必須**經過 `OpenCC (s2twp)` 轉為台灣正體與慣用詞。
   - **先校對後燒錄**：從逐字稿中主動掃描講者姓名、單位與專有名詞（如 `micro:bit`、`Claude`、`OSEP`、`貓咪杯`）並修正同音錯字，**確認無誤後才執行硬字幕燒錄**，避免長片返工重燒。
   - 字幕檔一律 UTF-8（無 BOM），FFmpeg `subtitles` 濾鏡必須指定 `charenc=UTF-8` 與台灣繁體字型（如 `Microsoft JhengHei`、`Noto Sans TC`）。

---

## 3. 六階段高速自動化剪輯管線 (6-Stage Pipeline)

### Stage 0：環境偵測與前導暖場掃描（長片必做）
1. **探測硬體與素材**：檢查 `nvidia-smi`、`h264_nvenc`、`faster_whisper`（優先，比原版 `whisper` 快 4～5 倍）或 `whisper`，並以 `ffprobe` 取得原始解析度、FPS、音訊採樣率。
2. **暖場歌曲／彩排定位**：研習或直播錄影常提早 20～40 分鐘開錄並播放音樂或試音。先抽取前 30～50 分鐘 16kHz 單聲道 WAV（約 4 秒），以 CUDA 跑 `small` 模型快速掃描，精準鎖定**「主持人正式開場問候」**與**「結尾道別結束」**之秒數。

### Stage 1：裁切開頭結尾 ＋ 響度標準化 (`-14 LUFS`)
直接裁除暖場歌曲與結尾空白，並將人聲音量標準化（避免不同講者音量落差）：
```bash
ffmpeg -y -ss <start_sec> -to <end_sec> -i "<short_src_path>" \
  -af "loudnorm=I=-14:TP=-1.5:LRA=11" \
  -c:v h264_nvenc -preset p4 -cq 21 -pix_fmt yuv420p \
  -c:a aac -b:a 192k -ar 48000 -ac 2 "work/01_trimmed_norm.mp4"
```

### Stage 2：靜音偵測與分塊 GPU 去氣口
1. 執行 `ffmpeg -i work/01_trimmed_norm.mp4 -vn -af "silencedetect=noise=-34dB:d=0.65" -f null -` 取得靜音區間。
2. 反轉計算保留之說話區間（前後各加 `0.15s` margin，相鄰 `< 0.2s` 合併）。
3. 每 40 段一組用 `select`/`aselect` + `-copyts` + `h264_nvenc` 渲染成 `work/chunks/chunk_XXX.mp4`，最後 `-f concat -c copy` 合併為 `work/02_jumpcut.mp4`。

### Stage 3：台灣繁體中文語音辨識 (ASR) ＋ OpenCC ＋ 人名校對
1. **抽取 16kHz 音軌** `work/02_jumpcut.wav`。
2. **執行 ASR**（依序優先：`Breeze-ASR-25` ➔ `faster-whisper (medium/large-v3, fp16)` ➔ `openai-whisper (medium)`），設定繁中領域 `initial_prompt`。
3. **強制 `OpenCC ('s2twp')` 轉換** + 領域專有名詞字典校正，輸出 `work/03_sub_tw.srt` 與帶時間碼之 `work/03_transcript_tw.txt`。
4. **人名／專有名詞複核**：若為多講者活動，先檢視開場與轉場段落確認講者姓名（避免同音誤植）再進入燒錄。

### Stage 4：多講者主題切分 ＋ LLM 精華拆條
讀取 `work/03_transcript_tw.txt`：
1. **多講者／多主題自動分段**：搜尋轉場關鍵詞（「交給」、「接下來」、「謝謝…老師」、「第二個部分」），精準定位每位講者起訖時間碼。
2. **精華短片挑段**：選出 30～90 秒高張力金句或實操片段時間碼。
3. **產出章節索引與摘要**：提供可直接貼上 YouTube 資訊欄的時間軸章節。

### Stage 5：繁中字幕硬燒 ＋ 多段切分 ＋ 片頭／片尾縫合輸出
1. **一次性硬燒繁中字幕**（使用純英文相對路徑避免跳脫錯誤）：
   ```bash
   ffmpeg -y -i work/02_jumpcut.mp4 \
     -vf "subtitles=work/03_sub_tw.srt:charenc=UTF-8:force_style='FontName=Microsoft JhengHei,FontSize=20,Bold=1,PrimaryColour=&H00FFFFFF,OutlineColour=&H00000000,BorderStyle=1,Outline=2,Shadow=1,MarginV=24'" \
     -c:v h264_nvenc -preset p4 -cq 21 -pix_fmt yuv420p -c:a copy work/04_full_subtitled.mp4
   ```
2. **切分多講者獨立影片與精華短片**：從 `work/04_full_subtitled.mp4` 以 `-ss/-to` 搭配 `h264_nvenc`（確保每支第一幀完整無黑屏）切出各講者主題與精華短片。
3. **片頭／片尾縫合（若存在）**：將 `intro.mp4`、主片、`outro.mp4` 統一縮放為 `1920x1080`、`yuv420p`、`48000Hz` 立體聲後 `concat` 輸出。
4. **安全搬移至 `output/`**：透過 Python `shutil.copy2()` 輸出完整繁體中文檔名之 `.mp4`、`.srt` 與 `.txt`。

---

## 4. 交付前品質檢核清單 (QA Checklist)

- [ ] **去暖場與去氣口**：開頭無暖場歌曲或試音殘留，結尾乾脆，氣口銜接自然不吃字。
- [ ] **繁中與人名**：全片 `.srt` 與硬字幕無簡體字殘留，講者姓名、單位與英文專有名詞 100% 正確。
- [ ] **字型渲染**：硬燒字幕無缺字、無豆腐塊，黑邊白字在 16:9 與手機螢幕皆清晰可讀。
- [ ] **分段完整性**：多講者主題各自獨立成檔且開頭第一幀畫面正常、音畫同步。
- [ ] **原始檔案保護**：`source/` 完全未改動，所有成品皆安全存放於 `output/`。
