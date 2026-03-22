# 交接說明：Claude Code 記憶系統維運

## 5 秒定位

你在 `~/Downloads/Codebase/playground/claude-memory-ops/`，這是 Claude Code **記憶系統的維運中心**。Phase 0~3 全部完成，萃取流程重設計已完成。這裡用來做日常記憶維護，不是一次性專案。

## 最近完成（2026-03-22）

**萃取流程重設計**：用 `/jsonl-digest` 技能取代原本的四步手動萃取流程。

| 原流程（四步手動） | 新流程（自排/手排） |
|-------------------|-------------------|
| hook 偵測 → 手打指令 → 叫 AI 讀 → 手動 touch | hook 偵測 → `[JSONL-DIGEST]` 標籤 → Claude 自動以背景代理執行 `/jsonl-digest` |

三個組件：
1. **`/jsonl-digest` skill**（`packages/jsonl-digest/`）— 自排模式高信心直接寫入，手排模式逐條審核
2. **增強版 hook**（`~/.claude/scripts/check-new-jsonl.sh`）— 閾值降至 10，輸出 `[JSONL-DIGEST]` 標籤 + 專案分佈
3. **CLAUDE.md §9.5**（全域 + 專案）— 告訴 Claude 看到標籤時自動以背景代理執行

## 已完成的建置

| Phase | 成果 |
|-------|------|
| **Phase 0** | TSMC MEMORY.md 111→40 行純索引 + 5 新主題檔 |
| **Phase 1** | memsearch ccplugin 安裝 + 10/10 搜尋測試通過 |
| **Phase 2a** | 50 個 JSONL 抽樣，密度 0.20%，判定半自動萃取 |
| **Phase 2b** | 4 個專案產出 19 個新記憶檔 |
| **Phase 3a** | SessionStart hook 偵測新增 JSONL |
| **Phase 3b** | `/memory-cleanup` skill 封裝並分發 |
| **SOUL** | §0 認知框架整合至全域 CLAUDE.md（8 條原則） |
| **萃取重設計** | `/jsonl-digest` skill + 增強版 hook + §9.5 自動觸發 |
| **§0.9** | 新增「驗證自己的思考品質」原則至全域 CLAUDE.md |
| **成效量測** | `effectiveness-protocol.md`：四週觀察期、三個量測信號、成功標準 |
| **平台追蹤** | `platform-tracking.md`：7 個組件退役條件 + 月度檢查 + 四步退役流程 |

## 日常操作

### 1. 知識萃取（自動觸發）

SessionStart hook 偵測到超過 10 個新對話後，輸出 `[JSONL-DIGEST]` 標籤。Claude 依 §9.5 指令自動以背景代理執行 `/jsonl-digest`，高信心記憶直接寫入，中低信心跳過。

手動觸發：
- `/jsonl-digest` — 自排模式（預設）
- `/jsonl-digest --review` — 手排模式（逐條審核）

### 2. 月度維護

執行 `/memory-cleanup`，按報告逐條核准。

### 3. 品質回饋

每 ~10 個 session 手動執行 `@learn`。

## 工具清單

| 工具 | 位置 | 狀態 |
|------|------|------|
| `/jsonl-digest` | skill（`packages/jsonl-digest/`） | 新建 |
| `extract_ai_text.py` | 本目錄 | 被 `/jsonl-digest` 內部呼叫 |
| `check-new-jsonl.sh` | `~/.claude/scripts/` | 已更新（閾值 10、`[JSONL-DIGEST]` 標籤） |
| `/memory-cleanup` | skill（`packages/memory-cleanup/`） | 既有 |
| memsearch | plugin（`claude plugin list` 可確認） | 既有 |
| `.last-jsonl-extraction` | `~/.claude/` | 萃取時間戳標記 |

## 閉迴路架構

```
┌──────────────────── 知識循環 ────────────────────┐
│                                                   │
│  新 session ──→ 工作 ──→ JSONL ──→ hook 偵測 ─┐  │
│      ↑           │                [JSONL-DIGEST]│  │
│      │           ├→ auto-memory 自動捕捉 ─────┤  │
│      │           └→ memsearch 記錄觀察 ───────┤  │
│      │                                        ▼  │
│      │           /jsonl-digest（背景代理）        │
│      │           ├→ 高信心 → 直接寫入           │
│      │           └→ 中低信心 → 跳過             │
│      └──────────── 記憶載入 ◄──── 記憶更新 ───┘  │
│                                                   │
│  ┌────────── 新陳代謝循環 ──────────┐              │
│  │  /memory-cleanup → 過期淘汰     │              │
│  │      ↑（月度）     合併/晉升    │              │
│  │      └── @learn 人工回饋 ◄── 你 │              │
│  └──────────────────────────────────┘              │
└───────────────────────────────────────────────────┘
```

## 規劃文件

- `task_plan.md` — 完整計畫與決策紀錄
- `findings.md` — 生態系統研究與辯論洞察
- `progress.md` — 進度與 memsearch 10 查詢測試結果
- `claude-code-memory-strategy.pptx` — 15 頁簡報
- `effectiveness-protocol.md` — 四週成效量測協定
- `platform-tracking.md` — 自建組件退役追蹤
