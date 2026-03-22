# Claude Memory Ops — 記憶系統維運專案

本專案管理 Claude Code 跨所有專案的記憶系統健康度。

## 專案用途

這不是一次性的建置專案——它是記憶系統的**維運中心**。定期回來執行維護任務。

## 可用工具

| 工具 | 位置 | 用途 |
|------|------|------|
| `/jsonl-digest` | skill（`packages/jsonl-digest/`） | 從 JSONL 萃取知識，自排/手排兩用 |
| `extract_ai_text.py` | 本目錄 | 從 JSONL 提取 AI 回應純文字（被 `/jsonl-digest` 內部呼叫） |
| `check-new-jsonl.sh` | `~/.claude/scripts/` | SessionStart hook，偵測新增 JSONL，輸出 `[JSONL-DIGEST]` 觸發標籤 |
| `/memory-cleanup` | skill（`packages/memory-cleanup/`） | 月度記憶維護 |
| memsearch | plugin（已安裝） | 語意記憶搜尋 |

## 日常操作

### 知識萃取（自動觸發）

SessionStart hook 偵測到 >10 個新對話後，輸出 `[JSONL-DIGEST]` 標籤。全域 CLAUDE.md §9.5 指令讓 Claude 自動以背景代理執行 `/jsonl-digest`。

手動觸發：
- `/jsonl-digest` — 自排模式（預設），高信心直接寫入
- `/jsonl-digest --review` — 手排模式，逐條審核

### 月度維護（每月一次）

在任何 Claude Code session 中執行 `/memory-cleanup`。

### 新專案記憶初始化

新專案開始時，memsearch 會自動在 `.memsearch/memory/` 建立每日摘要。無需手動操作。

## 規劃文件

| 檔案 | 內容 |
|------|------|
| `task_plan.md` | 完整計畫（Phase 0-5 + 閉迴路） |
| `findings.md` | 研究發現（生態系統、辯論、決策矩陣） |
| `progress.md` | 進度紀錄（含 memsearch 測試結果） |
| `HANDOFF.md` | 交接說明 |

## 架構概覽

```
知識循環：新 session → JSONL → hook [JSONL-DIGEST] → /jsonl-digest（背景代理） → auto-memory
新陳代謝：/memory-cleanup → 掃描過期/stale → 人工核准 → 淘汰/合併
品質回饋：@learn → 人工回顧 → 候選條目 → 確認寫入
搜尋增強：memsearch → BGE-M3 語意搜尋 → 自動注入上下文
```
