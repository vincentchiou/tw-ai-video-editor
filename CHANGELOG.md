# Changelog / 更新日誌

所有關於 `tw-ai-video-editor` 的重要變更與實戰覆盤優化皆記錄於此。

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

## [v1.0.0] - 2026-12-02

### Added
- 初版建立 `SKILL.md`，定義台灣繁體中文 AI 自動剪輯五階段基礎管線（`ffprobe` 探測、`-14 LUFS` 響度標準化、`auto-editor` 去氣口、`Breeze-ASR-25 / Whisper + OpenCC s2twp` 字幕校準、繁中防豆腐字燒錄與片頭／片尾 `concat` 縫合）。
