---
name: tw-ai-video-editor
version: 3.2.0
description: >-
  台灣繁體中文 AI 自動影片剪輯管線技能（Taiwanese Traditional Chinese AI Auto Video Editing Pipeline）。當使用者需要進行研習錄影剪輯、口播長片自動去氣口／剪冷場、AI 語意精剪（自動刪除重複講錯句與贅字口癖）、波形最低谷精準下刀、省略開頭暖場歌曲／彩排、多講者主題分段拆條、台灣口音與中英夾雜語音辨識（Breeze-ASR-25 / Faster-Whisper + OpenCC s2twp）、人名專有名詞校對、或自動上繁體中文字幕與縫合片頭／片尾時使用。
---

# 🎬 TW-AI-Video-Editor v3.0：台灣繁體中文 AI 語意精剪與高效自動化管線

本技能專為**台灣繁體中文（含台灣口音與中英夾雜）**之研習錄影、教學課程、訪談與口播長片設計。v3.0 融合了開源社群頂尖剪輯 Skill（`ai-jian-koubo` 語意精剪、`coleam00/edit-video` 嚴格三件式驗收、`fluxo-de-edicao` 包裝思維）與實戰效能鐵律，不僅去氣口，更能**精準剪除重複句、吃螺絲與冗餘贅句**，並於音訊波形最低谷下刀，產出零爆音、零簡體殘留、節奏極致緊湊的成品。

---

## 1. 觸發條件 (Triggers)

當使用者提出以下任何需求時，應自動載入本技能：
- 「自動剪輯影片」、「去氣口」、「剪掉靜音／冷場」
- 「剪掉重複的句子／講錯重講／贅字／口癖」
- 「省略前面暖場歌曲／試音」、「把幾位老師的主題切開」
- 「幫影片上繁體中文字幕」、「產出逐字稿／SRT」
- 「把長影片剪成精華片段／Shorts／Reels」
- 「把片頭、主片、片尾自動接起來」
- 提及 `auto-editor`、`Breeze-ASR-25`、`Faster-Whisper`、`OpenCC`、`ai-jian-koubo`、`edit-video` 等關鍵詞。

---

## 2. 實戰防錯與效能鐵律 (Non-Negotiable Rules)

1. **Windows 中文路徑隔離鐵律（防 `Illegal byte sequence`）**：
   - FFmpeg / FFprobe 在 Windows CLI 處理含中文或空白的路徑容易出錯。
   - **所有運算一律在純英文 `work/` 相對路徑下執行**（例如 `work/01_norm.mp4`、`work/03_sub_tw.srt`、`work/intro.mp4`）；對 `source/` 讀取可使用 Python `GetShortPathNameW` 或先複製至 `work/`；最終完成後再透過 Python `shutil.copy2()` 複製並重新命名為 **`output/<專案資料夾>/`** 內的繁體中文檔名。
2. **減少重複編碼與優先使用硬體編碼**
   - 用同一套 FFmpeg 實際試編碼，依序選用 Intel Quick Sync（`h264_qsv`）、NVIDIA NVENC（`h264_nvenc`）或 CPU（`libx264`）。直接使用環境快取的 `video_encoder_args`。若硬體編碼在正式輸出失敗，以 `--refresh` 重測一次。若合成畫面可用、實際素材仍失敗，該次輸出改用 `-c:v libx264 -preset fast -crf 18 -pix_fmt yuv420p`，需拼接的各段維持相同串流規格。
   - Quick Sync 加速 H.264 輸出編碼。字幕、裁切、模糊等既有濾鏡保留原處理方式，ASR 的 CUDA 偵測獨立運作。可直接串接的片段繼續用 `-c copy`。
   - **軟字幕優先（主片保持純淨影像）**：既已產出時間軸精準對齊之 `.srt` 字幕檔供 YouTube／播放器外掛，橫式長片預設輸出**純淨無硬燒字幕影像**，避免遮擋簡報與操作畫面（僅 9:16 直式 Shorts 保留內嵌大字）；`.srt` 時間軸必須加上片頭與章節卡偏移量，使字幕與最終成片 1:1 對齊。
3. **「AI 定剪哪句，程式定切在哪」（波形最低谷下刀鐵律）**：
   - 嚴禁直接拿 ASR 的粗糙時間戳硬切（易切斷氣音或產生爆音）。
   - **雙層精切規範**：先由 LLM 依據詞級逐字稿標記「要刪除的重複句與贅句區間」，再由程式在目標切點前後 `±0.25s` 視窗內掃描**音訊波形振幅最低谷（最安靜處）**下刀，並於切點加上 `15ms–30ms` 極短音訊淡化，確保語氣銜接自然不吃字。
4. **去氣口避坑與靜音零殘留鐵律（`silencedetect` 分塊法）**：
   - 使用 `ffmpeg -af silencedetect=noise=-34dB:d=0.65` 掃出靜音段 ➔ 保留 `0.15s` 呼吸緩衝 ➔ 每 40 段為一組分塊渲染後 `-c copy` 無損合併（避開 `auto-editor` B-frame PTS/DTS 錯誤與 FFmpeg 9.0+ 移除 `-filter_complex_script` 之問題）。
   - **靜音殘留零容忍閘門**：跨檔重組或語意精剪完成後，在縫合片頭／片尾前**必須**對各集主體再跑一次 `silencedetect=noise=-34dB:d=1.5`，確認**零個 $\ge 1.5$ 秒的空白無聲片段**殘留（否則必須再次裁切清理）。
5. **繁體中文校準、關鍵字核對與防豆腐字規範**：
   - ASR 輸出**必須**經過 `OpenCC (s2twp)` 轉為台灣正體與慣用詞，**轉錄時需保留口癖與重複詞**（供 Stage 2B 語意精剪使用），最終字幕再濾除已切除片段。
   - **強制關鍵字與同音錯字全盤核對（禁止只轉繁體就燒錄）**：必須依講者主題與實作工具主動掃描全份逐字稿，修正英文誤辨（如 `Agenttnt -> Agent`、`Ending Gravity -> Antigravity`、`Notebook LM -> NotebookLM`、`Facebook Research -> Fast Research`、`Kemba -> Canva`、`Blendon -> Blender`、`OpenScape -> OpenSCAD`）及同音錯別字（如 `資料獎 -> 資料夾`、`新制圖 -> 心智圖`、`老花園 -> 老花眼`、`破音機 -> 投影機`、`無聲有 -> 無中生有`、`藝人公司 -> 一人公司`、`商會思考 -> 上位思考`、`痊癒 -> 全域`），同步擴充 `references/glossary_tw.json`。
   - 字幕檔一律 UTF-8（無 BOM），FFmpeg `subtitles` 濾鏡指定 `charenc=UTF-8` 與台灣繁體字型（`Microsoft JhengHei`、`Noto Sans TC`）。
6. **依邏輯主題跨檔重組切片鐵律（拒絕只按現場實體檔切分）**：
   - 現場研習錄影常因午休或場次中斷分成多個實體檔（如上午場／下午場），單一主題常橫跨兩個檔案、或單一檔案包含兩個主題與午休／領便當雜訊。
   - **嚴禁直接把實體檔案 1 對 1 當作最終分集**；必須讀完整份逐字稿，依講師實際授課邏輯（如「觀念導入 ➔ 基礎與應用 ➔ 主題實作 ➔ 注意事項與上位思考」）標定跨檔起訖時間碼，剔除午休／發便當雜訊後重新拼接為主題連貫之獨立集數。
7. **YouTube 隱私與個資細緻化模糊保護鐵律（Precision PII & Privacy Blur Gate）**：
   - 教學實戰畫面若出現**學生真實姓名／座號／大頭照／點名表／Excel 名冊、身分證字號、Email、手機、API Key／帳密或未經授權之個人隱私資訊**，**必須在輸出前進行細緻化局部高斯模糊處理**。
   - **兩階段高精度定位與精細分區遮罩規範**：
     1. **5 秒粗掃 ＋ 1 秒精準定位**：先以 `fps=0.2`（每 5 秒）製作 Contact Sheet 掃描全片；凡發現可疑畫面，**必須對該區間前後 `±5s` 進行 `1 fps`（每 1 秒）或逐幀抽幀**，精確鎖定視窗彈出與關閉的瞬間（前後僅加 `±0.5s` 精準緩衝），避免漏遮或視窗關閉後仍殘留模糊。
     2. **精細分區多框遮罩（禁止整塊粗暴馬賽克）**：依敏感元素拆分為獨立的精細子區塊（例如：分頁標籤／視窗標題窄帶、`y=0` 頂部僅 `40–65px`；姓名／Email／帳號欄單獨框；大頭照／頭像單獨框；API Key／密碼欄單獨框），只模糊敏感欄位本身並保留 `20–40px` 合理安全邊距，**完整保留講師正在教學的操作介面與按鈕清晰可見**。
     3. **高質感高斯毛玻璃（`gblur=sigma=28`）**：分段套用 `crop` + `gblur=sigma=28` + `overlay`（取代生硬的方塊 `boxblur`），其餘純淨段落直出後 `-c copy` 無損串接。
     4. **複驗鐵律**：模糊完成後，針對每個遮罩區間的進場、中段與退場抽幀並以 `read_file` 實圖確認「敏感資訊 100% 不可辨識」且「教學主畫面未被過度遮擋」後方可交付。
8. **職責邊界鐵律（嚴禁於本技能生成封面圖）**：
   - `tw-ai-video-editor` 專注於影片精剪、字幕、個資處理與片頭片尾縫合，**嚴禁在本技能管線中生成或輸出 YouTube 封面／縮圖**；所有橫式 A4 封面與直式 Shorts 封面一律交由 **`/tw-youtube-seo`** 統一設計產出。

---

## 3. 六階段高速語意精剪管線 (6-Stage Pipeline)

### Stage 0：環境快取探測與前導暖場掃描（長片必做）
1. **Setup 環境快取（`pstack` 原則）**：優先執行 `python "<skill_dir>/scripts/check_env.py" --out "work/env_profile.json"`，讀取快取的 `video_encoder_args`、ASR 引擎、TTS 與繁中字型。舊格式快取會自動重建，更換 FFmpeg 或顯示驅動時使用 `--refresh`。 若 Windows 的 `python` 指向商店別名，請改用專案 Python 環境的執行檔。只測編碼時也可使用工作區的 Python 執行檔。
2. 若為研習／直播錄影，抽取前 30–50 分鐘 16kHz 單聲道音軌快速定位**「主持人正式開場」**與**「結尾道別」**秒數，裁除暖場歌曲與試音。

### Stage 1：裁切開頭結尾 ＋ 響度標準化 (`-14 LUFS`)
```bash
ffmpeg -y -ss <start_sec> -to <end_sec> -i "work/src.mp4" \
  -af "loudnorm=I=-14:TP=-1.5:LRA=11" \
  <video_encoder_args> \
  -c:a aac -b:a 192k -ar 48000 -ac 2 "work/01_trimmed_norm.mp4"
```
將 `<video_encoder_args>` 展開成獨立參數。Quick Sync 使用 `-c:v h264_qsv -preset medium -global_quality 20 -pix_fmt nv12`，輸出 H.264 仍以 `ffprobe` 確認為 `yuv420p`。

### Stage 2：雙軌精剪（2A 靜音去氣口 ＋ 2B AI 語意去重複與贅句）
1. **Stage 2A｜聲學去氣口**：用 `silencedetect=noise=-34dB:d=0.65` 掃描靜音，反轉保留說話段（前後各留 `0.15s` margin）。
2. **Stage 2B｜語意精剪（去重複句 & 贅字口癖）**：
   - 先產出帶詞級時間碼之原始逐字稿（完整保留「嗯、啊、那個」與重複講錯的句子）。
   - 由 AI 語意審查標記以下三類可刪區間，產出 **Cut Decision List (`work/cut_plan.json`)**：
     - **重說／吃螺絲 (Repetition)**：同一句話卡詞或重講兩次以上 ➔ **自動刪除前面講壞／重複的段落，只保留最後講順的版本**。
     - **贅字與口癖 (Fillers)**：獨立停頓中無意義的「嗯、啊、那個、就是說、對對對」，並於字幕輸出前清理連續重複詞句與純語氣詞。
     - **無效廢話與行政雜訊 (Fluff & Admin Chatter)**：設備測試雜音、中場休息廣播、**訂便當／簽到點名／吃素調查／便當回收等與課程無關之現場行政**，以及**台下學員未持麥克風的小聲互動問答**，一律切除不留。
   - **波形最低谷對齊**：程式在每一個待切時間點前後 `±0.25s` 尋找音訊能量最低谷下刀，避免劈斷字尾。
   - **人機協同防誤刪（推薦）**：長片精剪前先輸出 `work/02_cut_preview.md`（以刪除線列出擬刪句與時間碼），確認無誤後再執行實體分塊渲染為 `work/02_roughcut.mp4`。

### Stage 3：台灣繁體中文語音辨識 (ASR) ＋ OpenCC ＋ 人名校對
1. 從精剪後的 `work/02_roughcut.mp4` 抽取 16kHz 音軌重新對齊時間軸（或依 Cut List 映射時間碼）。
2. 執行 ASR（`Breeze-ASR-25` ➔ `faster-whisper` ➔ `openai-whisper`）＋ `OpenCC ('s2twp')` ＋ 專有名詞字典校正，輸出 `work/03_sub_tw.srt` 與 `work/03_transcript_tw.txt`。
3. 複核講者人名與專有名詞，確認 100% 無簡體與錯字。

### Stage 4：多講者主題切分 ＋ 全片精選 3 高光串燒 9:16 精華 Shorts
1. 從 `work/03_transcript_tw.txt` 定位講者轉換與主題轉場，拆出獨立講者影片。
2. **先通讀全片再選片鐵律（嚴禁盲取開頭或隨機抽段）**：
   - 剪輯任何 Shorts 前，**必須先完整通讀該集（或全集）的 `.srt`／`.txt` 逐字稿**，嚴禁直接取前 60 秒、固定等距抽樣或未看前後文就下刀。
   - **三步選片法**：
     1. **候選掃描**：從完整逐字稿挑出 `6–10` 個候選高光段落（記錄起訖時間碼與完整原話）。
     2. **四維評分篩選**：依「① 前 3 秒反常識／痛點 Hook」、「② 具體成果震撼（如 10 分鐘做出系統、實物拍照轉 3D）」、「③ 獨立語意閉環（不依賴前後文即可聽懂）」、「④ 畫面實作可看性」選出 **Top 3 黃金片段**，並將選片理由與時間碼寫入 `work/shorts_plan.md`。
     3. **波形谷底精剪與 9:16 合成**：總長控制在 `45–58 秒`，3 段依「Hook 破題 ➔ 金句翻轉 ➔ 成果震撼收尾」串燒；中央保留 16:9 教學畫面與硬字幕，上方隨段落動態切換對應金句大字，避開底部 20% 平台 UI 遮擋區。

### Stage 5：繁中字幕硬燒 ＋ 片頭／章節卡／片尾縫合 ＋ 專案歸檔
1. **一次性硬燒繁中字幕**（純英文相對路徑 `work/`）。
2. **無損串接縫合（片頭／章節卡語音完整度鐵律）**：對接 `intro-outro-master` 產出之 `work/intro.mp4`、`work/chapter_*.mp4`、`work/outro.mp4`（統一 `1920x1080`、FPS、時間基準與 `48000 Hz` 立體聲 AAC）後 `-c copy` 縫合。**製作片頭與章節卡時，總時長必須設為 `max(base_visual_dur, tts_audio_dur + 0.5)`，嚴禁寫死 `5s`／`8.4s` 上限或使用 `-shortest` 截斷配音**；縫合前必以 `ffprobe` 驗證每支卡片的 `video_duration >= tts_duration + 0.3s`。
3. **專案資料夾歸檔**：透過 Python `shutil.copy2()` 存放至 **`output/<專案資料夾>/`**。

---

## 4. 三件式交付前品質檢核與確定性閘門 (3-Artifact QA & Verification Gate)

> **確定性閘門鐵律（Lint > Prose）**：不准只靠口頭勾選檢查清單，交付前**必須**執行確定性驗證腳本，回傳非 0 即退回修正，禁止進入下一階段：
> ```bash
> python "<skill_dir>/scripts/verify_srt_and_video.py" --srt "work/03_sub_tw.srt" --video "output/<專案資料夾>/成品.mp4"
> ```

每次精剪交付前，必須檢核並可提供以下三項證據：
1. **逐字對比報告 (`cut_report.md`)**：列出已刪除的重複句／贅字與時間碼（刪除線標記），確認語意連貫不跳針。
2. **確定性腳本與串流檢核 (`verify_srt_and_video.py`)**：自動讀取 `references/glossary_tw.json` 查核無簡體字與黑名單錯字（如人名誤植），並以 `ffprobe` 確認每支成品為 `yuv420p`、`48000 Hz` 立體聲且無損壞影格。**若本次出現新的錯字，必須立即寫入 `references/glossary_tw.json` 永久固化。**
3. **實圖抽幀檢視 (`read_file`)**：抽取開頭、章節卡、正片字幕處與片尾截圖實際檢視，確認無豆腐字、無裁切、無錯字，且 `source/` 完全未改動。
