# Changelog / 更新日誌

## v3.3.1 (2026-12-24)
- **考卷補漏（`verify_srt_and_video.py`）**：新增 `glossary_tw.json` `replacements` 漏替換檢查、`--shorts-max-chars`（強制每行 `<= 14` 字）檢查，以及 `--require-opencc` 旗標（未裝 OpenCC 時改為明確警告而非靜默跳過）。

## v3.3.0 (2026-12-21)
- 新增直式 Shorts 字幕防溢位鐵律：強制 `WrapStyle: 0`、每行 `<= 14` 繁體中文字以 `\N` 斷行、`Fontsize: 46`、`MarginL/R: 80`、`MarginV: 460`，並驗證 `-loop 1` 圖層疊加避免靜止影格。
- 強化 Shorts 高光語意精剪：必須讀取實際逐字稿挑選完整金句起迄之 3 段高光，嚴禁機械式切暖場閒聊或斷頭句。
- 擴充 `references/glossary_tw.json` 詞庫：`蕭盈璋`、`S4A協會`、`S4A會長`、`OpenSCAD`、`IC Shop`、`OrcaSlicer`、`Thingiverse`、`MakerWorld`、`Fusion 360`、`pstack`、`煉蠱`、`五維多工閉環` 等正名與禁用詞。

所有關於 `tw-ai-video-editor` 的重要變更與實戰覆盤優化皆記錄於此。

---

## [v3.2.0] - 2026-12-15

### Added & Upgraded（11512東商實戰覆盤全面強化）
- **職責邊界鐵律（嚴禁生成封面圖）**：`tw-ai-video-editor` 專注於影片精剪、字幕、個資模糊與片頭片尾縫合，嚴禁在管線中生成封面或縮圖；所有長片與 Shorts 封面一律交由 `/tw-youtube-seo` 獨家產出。
- **片頭／章節卡語音完整度鐵律**：卡片總時長必須設為 `max(base_visual_dur, tts_audio_dur + 0.5)`，嚴禁寫死 `5s`／`8.4s` 上限或使用 `-shortest` 截斷配音；縫合前必以 `ffprobe` 驗證 `video_duration >= tts_duration + 0.3s`。
- **靜音殘留零容忍閘門（`--check-silence`）**：於 `verify_srt_and_video.py` 新增 `--check-silence`，強制檢核主片與成片零個 $\ge 1.5$ 秒空白無聲片段殘留。
- **細緻化個資與機密畫面模糊（Precision PII Blur）**：升級為「5 秒粗掃 ＋ 1 秒精準定位」＋「精細分區多框遮罩（僅遮蔽頭像、姓名欄、Email 與密碼，完整保留教學主介面與課表清晰）」＋ 高質感高斯毛玻璃（`gblur=sigma=28`）。
- **先通讀全片再選片 Shorts 鐵律（Stage 4）**：剪輯任何 Shorts 前必先通讀整集完整逐字稿，依四維評分選出 Top 3 高光並寫入 `shorts_plan.md` 後再行精剪，嚴禁盲取開頭或隨機抽段。

---

## [v3.1.0] - 2026-12-06

### Added & Upgraded（佛光課程 1205 實戰全盤覆盤）
- **橫式長片軟字幕優先（影像純淨無硬燒字幕）**：既已產出 `.srt` 字幕檔供 YouTube／播放器外掛，橫式長片預設輸出純淨無字畫面避免遮擋操作；`.srt` 時間軸自動加上片頭與章節卡偏移量實現 1:1 對齊（僅 9:16 直式 Shorts 保留內嵌字幕）。
- **依邏輯主題跨檔重組切片鐵律**：禁止直接把現場錄影實體檔 1 對 1 當作最終分集；必須依講師實際授課邏輯跨檔重組拼接為主題連貫之獨立集數。
- **全面切除行政雜訊與台下小聲互動**：Stage 2B 強制掃描並切除訂便當、簽到點名、吃素／鍋邊素調查、便當回收、休息廣播及台下未持麥克風的小聲互動問答。
- **字幕去重與詞庫大幅擴充**：清理連續重複詞句與純語氣詞；`glossary_tw.json` 擴充 `Antigravity`、`NotebookLM`、`Fast Research`、`Canva`、`Blender`、`OpenSCAD`、`OneStack`、`ChatGPT`、`GPTs`、`上位思考`、`全域`、`圖像化`、`情緒價值` 等實戰詞條。
- **YouTube 隱私與個資局部模糊保護鐵律（PII Blur Gate）**：強制全片每 5 秒高密度抽幀掃描（`fps=0.2`），遮罩從 `y=0` 起算涵蓋視窗標題列／瀏覽器分頁，四邊外擴 `80–120px`、時間前後加 `±2s` 緩衝，採分段 `boxblur=32:2` 並實圖複驗零外洩。

---

## [v3.0.0] - 2026-12-03

### Added & Upgraded（借鏡 `ai-jian-koubo`、`coleam00/edit-video`、`fluxo-de-edicao` 與 SpaceX `pstack` 工程哲學）
- **3 高光時刻串燒 Shorts 鐵律（Stage 4）**：規定製作 9:16 精華 Shorts 時，必須從整場精選「Hook 破題 ➔ 痛點金句 ➔ 成果震撼」3 個高光時刻串燒合成並隨段切換上方大字，嚴禁單段充數。
- **Setup 環境快取腳本 (`scripts/check_env.py`)**：對齊 `cursor/plugins/pstack` Setup 機制，一鍵探測並快取 `h264_nvenc`、`faster_whisper`、`edge-tts` 與繁中字型至 `work/env_profile.json`，免去重複探測。
- **確定性驗證閘門 (`scripts/verify_srt_and_video.py`)**：實作不可繞過的自動化檢查腳本，自動驗證 UTF-8 無 BOM、OpenCC `s2twp` 繁簡一致性、`glossary_tw.json` 黑名單錯字與 `ffprobe` 音畫串流規格（失敗回傳非 0）。
- **糾正即代碼永久詞庫 (`references/glossary_tw.json`)**：固化講者人名（如 `邱文盛`、`鄭之婷`、`林宏哲`）與科技詞彙（如 `micro:bit`、`貓咪杯`），杜絕重複犯錯。
- **Stage 2B AI 語意精剪（去重複句＋去贅字）**：突破過去僅靠 `silencedetect` 無法剪除「重複講錯句、吃螺絲、口癖贅字」的限制，新增詞級逐字稿語意標記與 `cut_plan.json` 刪除計畫。
- **波形最低谷精準下刀鐵律**：「AI 定剪哪句，程式定切在哪」，於目標切點 `±0.25s` 尋找波形最低谷下刀並加上 `15–30ms` 音訊淡化，杜絕劈斷氣音與爆音。
- **三件式 QA 驗收規範**：新增刪除線逐字對比報告、`ffprobe` 串流檢核與實圖抽幀視覺檢查。
- **9:16 精華 Shorts 與專案資料夾歸檔**：整合 16:9 轉 9:16 品牌包裝直式短片規格，並統一歸檔至 `output/<專案資料夾>/`。

---

## [v3.2.0] - 2026-12-15

### Added & Upgraded（11512東商實戰覆盤全面強化）
- **職責邊界鐵律（嚴禁生成封面圖）**：`tw-ai-video-editor` 專注於影片精剪、字幕、個資模糊與片頭片尾縫合，嚴禁在管線中生成封面或縮圖；所有長片與 Shorts 封面一律交由 `/tw-youtube-seo` 獨家產出。
- **片頭／章節卡語音完整度鐵律**：卡片總時長必須設為 `max(base_visual_dur, tts_audio_dur + 0.5)`，嚴禁寫死 `5s`／`8.4s` 上限或使用 `-shortest` 截斷配音；縫合前必以 `ffprobe` 驗證 `video_duration >= tts_duration + 0.3s`。
- **靜音殘留零容忍閘門（`--check-silence`）**：於 `verify_srt_and_video.py` 新增 `--check-silence`，強制檢核主片與成片零個 $\ge 1.5$ 秒空白無聲片段殘留。
- **細緻化個資與機密畫面模糊（Precision PII Blur）**：升級為「5 秒粗掃 ＋ 1 秒精準定位」＋「精細分區多框遮罩（僅遮蔽頭像、姓名欄、Email 與密碼，完整保留教學主介面與課表清晰）」＋ 高質感高斯毛玻璃（`gblur=sigma=28`）。
- **先通讀全片再選片 Shorts 鐵律（Stage 4）**：剪輯任何 Shorts 前必先通讀整集完整逐字稿，依四維評分選出 Top 3 高光並寫入 `shorts_plan.md` 後再行精剪，嚴禁盲取開頭或隨機抽段。

---

## [v3.1.0] - 2026-12-06

### Added & Upgraded（佛光課程 1205 實戰全盤覆盤）
- **橫式長片軟字幕優先（影像純淨無硬燒字幕）**：既已產出 `.srt` 字幕檔供 YouTube／播放器外掛，橫式長片預設輸出純淨無字畫面避免遮擋操作；`.srt` 時間軸自動加上片頭與章節卡偏移量實現 1:1 對齊（僅 9:16 直式 Shorts 保留內嵌字幕）。
- **依邏輯主題跨檔重組切片鐵律**：禁止直接把現場錄影實體檔 1 對 1 當作最終分集；必須依講師實際授課邏輯跨檔重組拼接為主題連貫之獨立集數。
- **全面切除行政雜訊與台下小聲互動**：Stage 2B 強制掃描並切除訂便當、簽到點名、吃素／鍋邊素調查、便當回收、休息廣播及台下未持麥克風的小聲互動問答。
- **字幕去重與詞庫大幅擴充**：清理連續重複詞句與純語氣詞；`glossary_tw.json` 擴充 `Antigravity`、`NotebookLM`、`Fast Research`、`Canva`、`Blender`、`OpenSCAD`、`OneStack`、`ChatGPT`、`GPTs`、`上位思考`、`全域`、`圖像化`、`情緒價值` 等實戰詞條。
- **YouTube 隱私與個資局部模糊保護鐵律（PII Blur Gate）**：強制全片每 5 秒高密度抽幀掃描（`fps=0.2`），遮罩從 `y=0` 起算涵蓋視窗標題列／瀏覽器分頁，四邊外擴 `80–120px`、時間前後加 `±2s` 緩衝，採分段 `boxblur=32:2` 並實圖複驗零外洩。

---

## [v2.0.0] - 2026-12-02

### Added
- **Stage 0 前導暖場掃描**：新增開頭暖場歌曲、彩排試音與結尾空白自動定位流程。
- **Stage 4 多講者主題自動拆條**：支援從繁中逐字稿自動偵測轉場詞並切分為多位講者獨立影片。
- **GitHub 首次公開發佈**：建立 `README.md`、`CHANGELOG.md` 與 `LICENSE`，並同步登錄至 `skills/LIST.md`。

### Changed & Optimized（OneStack 實戰覆盤升級）
- **去氣口管線重構**：以 `FFmpeg silencedetect` + 分塊 `select/aselect` + `-copyts` + `h264_nvenc` 取代直接呼叫 `auto-editor --video-codec h264_nvenc`，徹底解決 B-frame PTS/DTS 寫入錯誤與 FFmpeg 9.0 移除 `-filter_complex_script` 的問題。
- **先校對、後燒錄鐵律**：規定在硬燒字幕前先對講者姓名與專有名詞（如 `micro:bit`、`Claude`、`OSEP`）進行逐字稿校對，避免長片返工重編碼。
- **Windows 中文路徑隔離規範**：所有 FFmpeg 中間處理強制使用純英文 `work/` 相對路徑，最後再以 Python `shutil.copy2()` 輸出為 `output/` 中文檔名，防止 `Illegal byte sequence` 與字幕濾鏡跳脫失敗。
- **ASR 引擎優先序調整**：明確優先支援 `Breeze-ASR-25` 與 `faster-whisper (CUDA FP16)`，提升 4～5 倍轉錄效率。

---

## [v3.2.0] - 2026-12-15

### Added & Upgraded（11512東商實戰覆盤全面強化）
- **職責邊界鐵律（嚴禁生成封面圖）**：`tw-ai-video-editor` 專注於影片精剪、字幕、個資模糊與片頭片尾縫合，嚴禁在管線中生成封面或縮圖；所有長片與 Shorts 封面一律交由 `/tw-youtube-seo` 獨家產出。
- **片頭／章節卡語音完整度鐵律**：卡片總時長必須設為 `max(base_visual_dur, tts_audio_dur + 0.5)`，嚴禁寫死 `5s`／`8.4s` 上限或使用 `-shortest` 截斷配音；縫合前必以 `ffprobe` 驗證 `video_duration >= tts_duration + 0.3s`。
- **靜音殘留零容忍閘門（`--check-silence`）**：於 `verify_srt_and_video.py` 新增 `--check-silence`，強制檢核主片與成片零個 $\ge 1.5$ 秒空白無聲片段殘留。
- **細緻化個資與機密畫面模糊（Precision PII Blur）**：升級為「5 秒粗掃 ＋ 1 秒精準定位」＋「精細分區多框遮罩（僅遮蔽頭像、姓名欄、Email 與密碼，完整保留教學主介面與課表清晰）」＋ 高質感高斯毛玻璃（`gblur=sigma=28`）。
- **先通讀全片再選片 Shorts 鐵律（Stage 4）**：剪輯任何 Shorts 前必先通讀整集完整逐字稿，依四維評分選出 Top 3 高光並寫入 `shorts_plan.md` 後再行精剪，嚴禁盲取開頭或隨機抽段。

---

## [v3.1.0] - 2026-12-06

### Added & Upgraded（佛光課程 1205 實戰全盤覆盤）
- **橫式長片軟字幕優先（影像純淨無硬燒字幕）**：既已產出 `.srt` 字幕檔供 YouTube／播放器外掛，橫式長片預設輸出純淨無字畫面避免遮擋操作；`.srt` 時間軸自動加上片頭與章節卡偏移量實現 1:1 對齊（僅 9:16 直式 Shorts 保留內嵌字幕）。
- **依邏輯主題跨檔重組切片鐵律**：禁止直接把現場錄影實體檔 1 對 1 當作最終分集；必須依講師實際授課邏輯跨檔重組拼接為主題連貫之獨立集數。
- **全面切除行政雜訊與台下小聲互動**：Stage 2B 強制掃描並切除訂便當、簽到點名、吃素／鍋邊素調查、便當回收、休息廣播及台下未持麥克風的小聲互動問答。
- **字幕去重與詞庫大幅擴充**：清理連續重複詞句與純語氣詞；`glossary_tw.json` 擴充 `Antigravity`、`NotebookLM`、`Fast Research`、`Canva`、`Blender`、`OpenSCAD`、`OneStack`、`ChatGPT`、`GPTs`、`上位思考`、`全域`、`圖像化`、`情緒價值` 等實戰詞條。
- **YouTube 隱私與個資局部模糊保護鐵律（PII Blur Gate）**：強制全片每 5 秒高密度抽幀掃描（`fps=0.2`），遮罩從 `y=0` 起算涵蓋視窗標題列／瀏覽器分頁，四邊外擴 `80–120px`、時間前後加 `±2s` 緩衝，採分段 `boxblur=32:2` 並實圖複驗零外洩。

---

## [v1.0.0] - 2026-12-02

### Added
- 初版建立 `SKILL.md`，定義台灣繁體中文 AI 自動剪輯五階段基礎管線（`ffprobe` 探測、`-14 LUFS` 響度標準化、`auto-editor` 去氣口、`Breeze-ASR-25 / Whisper + OpenCC s2twp` 字幕校準、繁中防豆腐字燒錄與片頭／片尾 `concat` 縫合）。
