# Findings & Decisions: Claude Code 記憶管理升級

## Requirements

- 解決上下文視窗零和博弈：MEMORY.md 110/200 行，約 5-8 個密集 session 觸及截斷
- 開採 1.9GB JSONL 對話歷史中的沉沒知識
- 保留人類可讀性、Git 版本控制、手動編輯能力、零相依零常駐服務
- 與 Claude Code hook 機制整合（SessionStart）
- 支援中英混合 IoT 領域術語

## Research Findings

### 現有系統量化分析

| 指標 | 數值 | 意義 |
|------|------|------|
| 記憶檔案數 | 77 個 `.md`（跨 17 個專案） | 結構化記憶的總量 |
| 記憶總大小 | 121KB / ~62,000 tokens | 佔 Claude 200K 上下文的 31% |
| 最大專案 MEMORY.md | 110/200 行（TSMC：19 個記憶檔） | 最接近截斷線 |
| LEARNINGS.md | 4 條有效紀錄 | 知識沉澱率極低 |
| JSONL 會話歷史 | 2,332 個檔 / 1.9GB | 完全未被利用的知識礦脈 |
| JSONL 中有意義的文字 | 估計 5-10MB（約 0.5%） | 含決策脈絡、踩坑經驗（**待驗證**） |

### 第一性原理分析

**記憶系統的根本目的（原始版）**：讓無狀態的 LLM 在新 session 中，用最少的上下文佔用，做出與累積所有歷史經驗的人類一樣品質的決策。

**修正後目的**：用最小投入消除 MEMORY.md 的組織債務，並驗證歷史 JSONL 是否含有值得開採的知識。

> **修正理由**：原始定義預設了「要建系統」，修正版只預設「要驗證假設」。辯論中發現累積更多記憶 ≠ 更好的決策，搜到記憶 ≠ 用了記憶 ≠ 決策更好。

**四個不可或缺的功能**：跨 session 延續、上下文效率（瓶頸）、品質控制、零摩擦整合

**偶然屬性**：人類可讀、Git 控制、手動編輯、零相依——不能犧牲

### 系統動力學（更新版）

- **R1（品質複利）**：記憶累積 → 決策品質↑ → 信任↑ → 記錄意願↑（目前主導）
- **R2（上下文汙染）**：記憶累積 → 低相關佔用↑ → 有效可見度↓（逼近臨界 110/200）
- **R3（知識開採）**：JSONL → 可檢索知識↑ → session 品質↑（目前完全斷路）
- **B2（生態系統追趕，新增）**：問題被識別 → 社群開發方案 → 官方吸收 → 自建方案價值↓

**B2 時間線**（實證）：

| 時間 | 事件 | 影響 |
|------|------|------|
| 2025-10 | episodic-memory 專案出現 | B2 啟動 |
| 2026-02-03 | Claude-Mem 上線（24h 內 1,739 星） | B2 加速 |
| 2026-02-13 | memsearch ccplugin（Milvus 團隊，MIT） | B2 覆蓋 Phase 1 |
| 2026-02-18 | 官方 auto-memory 預設開啟 | 官方吸收 |
| 2026-02-28 | 官方外掛市集開放 | 基礎設施就位 |
| 2026-03-14 | ~~claude-vault~~（**2026-03-22 驗證：不存在**） | B2 資訊需勘誤 |
| 2026-03-18 | manage-memory skill（LobeHub） | B2 覆蓋 Phase 0 |

**最高槓桿點（修正）**：從「改變資訊流」降級為「先壓縮索引 + 驗證 JSONL 價值」。原因：生態系統已提供資訊流改變的工具。

### 方案空間比較（更新版：含社群方案）

原始分析 6 大類 15+ 個方案，但全部聚焦於「自建」。更新後加入社群現有方案：

#### 第一梯隊：完整記憶系統

| 方案 | 類型 | 儲存 | 常駐服務 | 授權 | 回溯 JSONL |
|------|------|------|---------|------|-----------|
| **Claude-Mem** (38K★) | 外掛 | SQLite+FTS5+ChromaDB | Bun worker ~15MB | AGPL-3.0 | 不支援 |
| **memsearch ccplugin** (Milvus) | 外掛 | 本地 md + 向量 | **無** | MIT | 不支援 |
| **claude-memory** | 外掛 | MCP 伺服器 | MCP | — | 不支援 |
| **自建方案（原 Phase 1）** | 自建 | SQLite FTS5 | **無** | — | 支援 |

#### 第二梯隊：JSONL 開採工具

| 方案 | 語言 | 功能 | AI 摘要 | 相依性 |
|------|------|------|---------|--------|
| ~~**claude-vault**~~ | ~~Rust~~ | ~~JSONL→SQLite+FTS5~~ | — | **⚠️ 確認不存在（2026-03-22 驗證）** |
| **conversation-search** | Python skill | 關鍵字搜尋+相關性評分 | **無** | 標準庫 |
| **claude-extractor** | Python (PyPI) | 匯出 markdown/JSON/HTML | **無** | 標準庫 |
| **自建方案（原 Phase 2）** | Python | JSONL→AI 摘要→.md | **有** | Claude API |

#### 第三梯隊：MEMORY.md 組織模式（零程式碼）

| 模式 | 核心做法 | 驗證程度 |
|------|---------|---------|
| **Pointer File Pattern** | MEMORY.md < 50 行索引 + 5-10 主題檔 | 多篇文章+官方文件推薦 |
| **Ian Paterson 四層架構** | 索引+主題檔+共享上下文+每日日誌+cron 輪換 | 34 專案實戰 |
| **manage-memory skill** | 程序化技能：過期偵測、精確度驗證 | LobeHub 市集 |

#### 反向消去法：你的計畫真正獨特的部分

| 功能 | 現有方案能做嗎？ | 需要自建嗎？ |
|------|----------------|------------|
| 壓縮 MEMORY.md | 官方推薦 + 社群共識 | **不需要** |
| 記憶全文搜尋 | Claude-Mem / memsearch | **不需要** |
| SessionStart 注入 | Claude-Mem / memsearch | **不需要** |
| JSONL 匯入 SQLite+FTS5 | ~~claude-vault~~（不存在）；episodic-memory 可替代 | **需重新評估** |
| **JSONL → AI 摘要 → 結構化記憶檔** | **沒有人做過** | **用 Claude Code 自身完成（零程式碼）** |
| 跨 17 專案中英混合搜尋 | 沒有針對性方案 | 需實測現有工具 |

### 辯論關鍵洞察

1. **期望值分析**：手動翻 50 個 JSONL（3h）期望值 ≥ 自建管線（1-2 天），因為人工篩選精確率遠高於自動萃取
2. **邊界批判**：「搜到記憶」≠「用了記憶」≠「決策更好」，原始計畫從未定義決策品質的衡量方式
3. **主導迴路轉移**：B2（生態系統追趕）在半年內快速消化問題空間，自建的時間窗口在縮小
4. **NIH 偏誤修正**：原始方案空間分析全部聚焦自建，遺漏了 10+ 個現有工具
5. **JSONL 知識密度是未驗證假設**：0.5% 只是估計值，99.5% 可能是雜訊
6. **Claude Code 自身就是 AI**：不需要繞道 Python+API 做「AI 萃取」。Claude Code 的 Read/Write 工具 + 子代理就能完成讀取 JSONL、理解內容、撰寫記憶檔的全流程。相依性從 Python+Rust+API Key 降到零
7. **一次性修補不是閉迴路**：原計畫只做一次壓縮 + 一次萃取，但記憶系統需要「知識循環」（持續萃取新 JSONL）和「新陳代謝循環」（持續淘汰過時記憶）兩個迴路同時運轉才不會退化。閉合成本極低：~10 行 bash hook + 一個 skill + 既有 `@learn` 機制

### 加權決策矩陣（更新版）

| 排名 | 方案 | 核心優勢 | 狀態 |
|:----:|------|----------|------|
| 1 | 壓縮 MEMORY.md + 主題檔（Phase 0） | 零程式碼、即時見效、社群驗證 | **立即執行** |
| 2 | memsearch ccplugin 評估（Phase 1） | 零常駐、MIT、組裝即用 | **Phase 0 後** |
| 3 | 手動 JSONL 抽樣（Phase 2a） | 驗證假設、低成本 | **可與 Phase 0 平行** |
| 4 | Claude Code 自身萃取 JSONL（Phase 2b） | **零相依、零費用、用 Claude 自己做** | **Phase 2a 通過後** |
| ~~5~~ | ~~自建 FTS5 索引~~ | ~~零相依~~ | **被 memsearch 替代** |
| ~~6~~ | ~~LanceDB~~ | ~~向量強~~ | **過度設計** |

## Technical Decisions

| # | Decision | Rationale | Date |
|---|----------|-----------|------|
| 1 | SQLite FTS5 而非 LanceDB | 規模不匹配（121KB）+ 零相依 + 決策矩陣 58 vs 42 | 03-22 |
| 2 | .md 保持 SSOT | 保留人類可讀、Git、手動編輯 | 03-22 |
| 3 | SessionStart hook 而非 MCP | MCP 工具呼叫消耗上下文來回 | 03-22 |
| 4 | ~~Claude API 批次萃取 JSONL~~ → **改用 Claude Code 自身** | Claude Code 本身就是 AI，不需要繞道外部 API。零相依、零費用 | 03-22 |
| 5 | 增量架構不替代 | 刪 .db 即回退（雙向門） | 03-22 |
| 6 | **組裝優於自建** | 10+ 個社群方案覆蓋 Phase 1 核心功能，NIH 偏誤修正 | 03-22 |
| 7 | **memsearch 優於 Claude-Mem** | 零常駐、MIT 授權、符合偶然屬性。Claude-Mem AGPL + Bun 常駐 | 03-22 |
| 8 | **萃取知識寫入官方 auto-memory 格式** | 確保可攜性，即使移除自建方案知識仍可用 | 03-22 |

## Issues Encountered

| Issue | Resolution |
|-------|------------|
| 初始分析錨定在 LanceDB | 從第一性原理出發，探索 15+ 方案 |
| 方案空間只看自建，遺漏社群方案（NIH 偏誤） | Perplexity 深度研究，發現 10+ 個現有工具，重新評估 |
| 問題定義預設了「要建系統」 | 辯論修正為「驗證假設」，降低投入門檻 |

## Resources

### 規劃文件
- 計畫檔案：`/Users/kc/.claude/plans/reactive-sleeping-eich.md`
- 最大記憶索引：`~/.claude/projects/-Users-kc-Downloads-Codebase-aipoint-project-tsmc-dataset-2026/memory/MEMORY.md`
- Claude Code 設定：`~/.claude/settings.json`
- 全域學習紀錄：`~/.claude/LEARNINGS.md`

### 社群工具（Phase 1 評估用）
- memsearch ccplugin：https://zilliztech.github.io/memsearch/claude-plugin/（MIT 授權，零常駐）
- Claude-Mem：https://github.com/thedotmack/claude-mem（38K 星，AGPL-3.0，Bun 常駐）
- ~~claude-vault~~：https://github.com/kuroko1t/claude-vault — **⚠️ 2026-03-22 驗證不存在，可能是 AI 幻覺**
- episodic-memory：`/plugin install episodic-memory@superpowers-marketplace`（JSONL 歸檔 + SQLite 向量搜尋，替代 claude-vault）
- claude-memory：https://www.claudepluginhub.com/plugins/codenamev-claude-memory-2（MCP 伺服器）

### 參考文章
- 官方記憶文件：https://code.claude.com/docs/en/memory
- Pointer File Pattern：https://dev.to/jadessoriano/memorymd-doesnt-scale-heres-what-does-34ic
- Ian Paterson 四層架構：https://ianlpaterson.com/blog/claude-code-memory-architecture/
- MEMORY.md 上下文佔用分析：https://dailyprompt.co/claude-code-memory-eating-context
- SFEIR 記憶系統教學：https://institute.sfeir.com/en/claude-code/claude-code-memory-system-claude-md/tutorial/
- SQLite FTS5 文件：https://www.sqlite.org/fts5.html
- conversation-search skill：https://alexop.dev/posts/building-conversation-search-skill-claude-code/

---

*Updated: 2026-03-22 — 經兩輪辯論（第一性原理 + 邊界批判 + 系統動力學）後大幅修訂*
