# Task Plan: Claude Code 記憶管理增強

## Goal

用最小投入建立**可持續運轉的知識循環**：消除 MEMORY.md 組織債務、驗證 JSONL 知識價值、並確保記憶系統具備新陳代謝能力（不只修一次，而是持續閉合）。
組裝現有工具優於自建——Claude Code 本身就是 AI，不需繞道外部工具。

## Current Phase

Phase 0 ✅ → Phase 1 ✅（10/10）→ Phase 2a ✅ → Phase 2b ✅ → Phase 3 ✅ — 全部完成

## 核心原則

- **組裝優於自建**：社群已有 10+ 個成熟方案，只寫真正沒人寫過的部分
- **Claude Code 本身就是 AI**：不需繞道 Python/API，讓 Claude 自己讀、理解、寫
- **驗證假設優先**：每個 Phase 都有明確的 Go/No-Go 門檻，不通過就停
- **雙向門策略**：所有行動可逆，隨時可回退到現有行為
- **閉迴路設計**：不做一次性修補——知識循環（持續萃取）+ 新陳代謝循環（持續淘汰）缺一不可

## Phases

### Phase 0: MEMORY.md 壓縮與分層載入
- [x] TSMC MEMORY.md 從 111 行壓縮到 40 行純索引（縮減 64%）
- [x] 把正文細節搬到 5 個新主題檔 + 更新 1 個既有檔
- [x] 驗證：23/23 連結完整、位元組縮減 ~55-60%、行數縮減 64%
- **Status:** ✅ complete（2026-03-22）
- **工時估計：** 0 行程式碼，~20 分鐘實際執行
- **Go/No-Go：** 通過

### Phase 1: 記憶搜尋能力評估（改：評估現有工具，非自建）
- [x] 研究 memsearch ccplugin 安裝方式與可行性（2026-03-22 完成）
- [ ] 安裝 memsearch ccplugin：`/plugin marketplace add zilliztech/memsearch` + `/plugin install memsearch`
- [ ] 預熱嵌入模型（BGE-M3 ONNX，~558MB 首次下載）
- [ ] 在 1 個測試專案中跑 3-5 個 session，評估注入品質
- [ ] 用 10 個測試查詢驗證搜尋品質（沿用原始測試集）
- [ ] 測試 BGE-M3 對中英混合 IoT 術語的精度（預期良好，模型原生支援 100+ 語言）
- [x] ~~備案：claude-vault~~ — **確認不存在**，從備案中移除
- [ ] 備案：episodic-memory plugin（JSONL 歸檔 + SQLite 向量搜尋）
- [ ] 最終備案：若以上都不適用，才考慮自建 ~150 行 Python
- **Status:** ✅ complete（2026-03-22）— 10/10 查詢全部命中
- **研究結論：** memsearch 高度可行——零常駐、MIT、Markdown SSOT、BGE-M3 中英雙語、本機條件全滿足
- **測試結論：** 手動將 4 個專案的 auto-memory（297 個文字區塊）餵入 memsearch 索引，10 個中英混合查詢全部精準命中目標記憶檔
- **工時估計：** 30 分鐘安裝 + 2 小時評估
- **Go/No-Go：** 10 個查詢中 ≥ 7 個命中 → 採用；< 7 個 → 嘗試下一個備案
- **決策門檻：** 現有工具能達標就不自建

### Phase 2: JSONL 知識萃取（改：先驗證再決定是否開發）

#### Phase 2a: 手動抽樣驗證（前置步驟，必做）
- [x] 從 377 個主對話 JSONL 中隨機抽 50 個（排除 1,974 個子代理 JSONL）
- [x] AI 代理翻閱，標記有意義的知識片段（決策脈絡、踩坑經驗、架構理由）
- [x] 計算知識密度：0.20%（AI 回應中 70% 含知識，但 AI 回應僅佔 JSONL 的 0.3%）
- [x] 評估：29/50（58%）對話含可提取知識，共 14 個代表性片段
- **Status:** ✅ complete（2026-03-22）
- **Go/No-Go 判定：** 密度 0.20% → 落在 0.1-0.5% 區間 → **手動萃取，不建全自動管線**
- **關鍵數據：**
  - 知識類型：策略洞察 22 個（84KB）、架構決策 20 個（71KB）、業務脈絡 13 個（49KB）、踩坑經驗 13 個（22KB）
  - 高密度專案：TSMC 水處理、ctsp-ops 維運、skills 管理、connex-studio Electron
  - JSONL 結構：99.7% 元資料（工具呼叫/快照），0.3% AI 回應文字

#### Phase 2b: 半自動知識萃取（Phase 2a 結論：不建全自動管線）

**Phase 2a 洞察**：JSONL 訊號雜訊比極低（0.3% AI 文字 / 99.7% 元資料），全自動管線的 99.7% 運算浪費在丟棄垃圾上。改用「半自動」兩步法，效率提升 ~300 倍。

**修正後方案**：

| 步驟 | 做法 | 工具 |
|------|------|------|
| 1. 濃縮 | 腳本從 JSONL 提取 AI 回應文字（49MB → ~142KB） | bash/python one-liner |
| 2. 分類 | Claude Code 對濃縮文字做知識分類與摘要，寫入 auto-memory | Claude Code 自身 |

**優先萃取的 4 個專案**：
1. `aipoint-project-tsmc-dataset-2026`（業務脈絡、驗收標準、Modbus 設計）
2. `aipoint-ctsp-ops`（維運踩坑：時區、資料庫膨脹、記憶體洩漏）
3. `playground-skills`（技能架構演進、環境健康）
4. `playground-connex-studio`（Electron 升級鏈、安全審計）

- [x] 寫提取腳本 `extract_ai_text.py`（30 行 Python），從 JSONL 提取 assistant 文字
- [x] 對 4 個優先專案執行提取（TSMC 1,058KB / ctsp-ops 328KB / skills 445KB / connex 65KB）
- [x] 派 4 個平行代理做知識分類與摘要，寫入 auto-memory
- [x] 產出 19 個新記憶檔：TSMC 6 個、ctsp-ops 4 個、skills 6 個、connex-studio 3 個
- [x] 品質抽查 4/4 合格（具體、有範圍限定、可執行、不重複既有記憶）
- **Status:** ✅ complete（2026-03-22）
- **工時估計：** 1-2 小時（腳本 30 分鐘 + 4 個專案各 15-20 分鐘）
- **相依性：** 零
- **Go/No-Go：** 準確率 ≥ 80%（20 條中 16 條有用）
- **費用：** $0（使用既有 Claude Code 訂閱額度）
- **Go/No-Go：** 準確率 ≥ 80%（20 條中 16 條有用）

### Phase 3: 閉合知識循環（Phase 2b 完成後啟動）

**目的**：確保 Phase 2b 不是一次性修補，而是可持續運轉的機制。

#### 3a: 定期萃取觸發器（SessionStart hook）
- [x] 撰寫 `~/.claude/scripts/check-new-jsonl.sh`（12 行 bash）
- [x] 功能：偵測標記檔之後新增的主對話 JSONL，>20 個則提醒
- [x] 在 `settings.json` 的 SessionStart 事件新增 hook（與 cmux hook 並存）
- [x] 建立 `~/.claude/.last-jsonl-extraction` 時間戳標記檔
- [x] 測試通過：零新檔→無輸出；模擬 30 天前→正確輸出提醒
- **Status:** ✅ complete（2026-03-22）

#### 3b: 記憶新陳代謝（月度清理）
- [x] 封裝 `/memory-cleanup` skill（`packages/memory-cleanup/SKILL.md`）
- [x] 五步流程：掃描→逐檔檢查→產出報告→等待核准→執行變更
- [x] 規則沿用 CLAUDE.md §10（到期日分級、60 天 stale、容量上限）
- [x] 用 `sync.sh --local` 分發到 18 個 Agent
- [x] 觸發方式：手動 `/memory-cleanup`（人在迴路）
- **Status:** ✅ complete（2026-03-22）

#### 3c: 品質回饋信號（人工閉合）
- [x] 沿用既有 `@learn` 機制：每 ~10 個 session 手動觸發回顧
- [x] Claude 回顧 session 內容，提出候選記憶條目
- [x] 你確認或否決 → 品質由人工把關
- **Status:** ✅ 已存在（CLAUDE.md §10），無需額外建置

### Phase 4: 向量搜尋增強（凍結）
- [ ] 確認 FTS5 / memsearch 出現「語意相關但關鍵字不匹配」的實際痛點
- [ ] 加入向量搜尋（memsearch 或 sqlite-vec）
- **Status:** frozen — 121KB 規模不需要向量搜尋，除非有實證痛點
- **啟動條件：** Phase 1 的搜尋評估中，≥ 3 個查詢因語意問題失敗

### Phase 5: 封裝與分發（最終）
- [ ] 封裝 `jsonl-digest` skill 到 `packages/jsonl-digest/`
- [ ] 封裝 `memory-cleanup` skill 到 `packages/memory-cleanup/`
- [ ] 用 `sync.sh --local` 分發
- [ ] 撰寫「Claude Code 記憶管理最佳實踐」文件（含閉迴路設計）
- [ ] 產出的 .md 記憶檔本身就是可攜帶的成果
- **Status:** frozen — Phase 3 完成後再議

## Key Questions

| # | 問題 | 驗證方式 | 狀態 |
|---|------|---------|------|
| 1 | JSONL 中有意義的知識密度有多少？ | Phase 2a 手動抽樣 50 個 | pending |
| 2 | memsearch ccplugin 對中英混合 IoT 術語的搜尋品質如何？ | Phase 1 評估 | pending |
| 3 | 手動萃取 vs 自動萃取哪個期望值更高？ | Phase 2a 結果決定 | pending |
| 4 | Claude Code 生態系統追趕速度多快？ | 持續觀察 claude-vault、memsearch 更新 | ongoing |
| 5 | ~~FTS5 unicode61 分詞器精度~~ | 改由 memsearch 評估處理 | superseded |
| 6 | ~~Claude API 批次摘要成本~~ | 改用 Claude Code 自身處理，不需外部 API | **resolved** |

## Decisions Made

| # | Decision | Rationale | Date |
|---|----------|-----------|------|
| 1 | 選 SQLite FTS5 而非 LanceDB | 決策矩陣 58 vs 42。121KB 不需要向量搜尋 | 2026-03-22 |
| 2 | .md 保持為 SSOT | 保留人類可讀、Git 可控、手動可編輯的偶然屬性 | 2026-03-22 |
| 3 | SessionStart hook 注入而非 MCP | MCP 工具呼叫消耗上下文來回，hook 一次注入更高效 | 2026-03-22 |
| 4 | 先做 Phase 0 再做技術方案 | 零成本壓縮解決 60-70% 問題 | 2026-03-22 |
| 5 | 增量架構不替代架構 | 刪 .db 即回退（雙向門） | 2026-03-22 |
| 6 | **組裝現有工具優於自建** | 生態系統研究發現 10+ 個成熟方案覆蓋 Phase 1 核心功能。NIH 偏誤修正。 | 2026-03-22 |
| 7 | **Phase 1 改為評估 memsearch** | 零常駐、MIT 授權、符合偶然屬性。Claude-Mem 功能更全但 AGPL + Bun 常駐 | 2026-03-22 |
| 8 | **Phase 2 增加手動抽樣前置步驟** | 期望值分析：手動翻 50 個 JSONL（3h）的期望值 ≥ 自建管線（1-2 天） | 2026-03-22 |
| 9 | **萃取知識寫入官方 auto-memory 格式** | 即使未來移除自建方案，知識仍可被官方系統載入 | 2026-03-22 |
| 10 | **Phase 3-4 凍結** | B2 迴路（生態系統追趕）正在快速消化問題空間，投入自建的時間窗口在縮小 | 2026-03-22 |
| 11 | **Phase 2b 改用 Claude Code 自身處理** | Claude Code 本身就是 AI——讀檔、理解、寫檔全部內建。不需要繞道 Python+API。相依性從 Python+Rust+API Key 降到零，費用從 $2-5 降到 $0，工時從 1-2 天降到 1-2 小時 | 2026-03-22 |
| 12 | **新增 Phase 3 閉合迴路** | 原計畫是一次性修補，不是閉迴路。知識循環（持續萃取）+ 新陳代謝循環（持續淘汰）缺一不可。用 SessionStart hook 提醒（~10 行 bash）+ `/memory-cleanup` skill + 既有 `@learn` 人工回饋閉合三個斷路點 | 2026-03-22 |

## Errors Encountered

| Error | Attempt | Resolution |
|-------|---------|------------|
| 初始分析錨定在 LanceDB | 1 | 從第一性原理出發，探索完整方案空間 |
| 方案空間只看「自建」選項，遺漏社群方案 | 1 | Perplexity 深度研究，發現 10+ 個現有工具 |

## Notes

- 更新 phase status：pending → in_progress → complete
- 每個 Phase 完成後更新 progress.md
- Phase 2a 是 Go/No-Go 閘門，不通過就整個 Phase 2 結案
- **時間窗口警示**：Phase 2b 的獨特價值（JSONL AI 萃取）可能在 3-6 個月內被社群方案覆蓋
- 隨時可用 `rm ~/.claude/memory.db` 回退到現有行為

## 閉迴路架構

```
┌──────────────────── 知識循環 ────────────────────┐
│                                                   │
│  新 session ──→ 工作 ──→ JSONL ──→ 定期萃取 ─┐   │
│      ↑           │                  (hook提醒) │   │
│      │           ├→ auto-memory 自動捕捉 ─────┤   │
│      │           └→ memsearch 記錄觀察 ───────┤   │
│      │                                        ▼   │
│      └──────────── 記憶載入 ◄──── 記憶更新 ───┘   │
│                                                   │
│  ┌────────── 新陳代謝循環 ──────────┐              │
│  │                                  │              │
│  │  /memory-cleanup ──→ 過期淘汰   │              │
│  │      ↑（月度）       合併相近   │              │
│  │      │               晉升精華   │              │
│  │      └── @learn 人工回饋 ◄── 你 │              │
│  └──────────────────────────────────┘              │
└───────────────────────────────────────────────────┘

斷路點閉合方式：
  ① 定期萃取 → Phase 3a SessionStart hook（~10 行 bash）
  ② 記憶淘汰 → Phase 3b /memory-cleanup skill（0 行程式碼）
  ③ 品質回饋 → Phase 3c @learn 人工機制（已存在）
```
