# Claude Memory Ops

Claude Code 記憶系統的維運中心——讓 AI 自己管理跨對話的知識記憶。

## 解決什麼問題

Claude Code 每次開新 session 都從零開始。雖然有 auto-memory 機制，但只能捕捉當下 session 的知識。過去數百個對話裡的踩坑經驗、架構決策、使用者偏好，沒有系統性的方式回收。

本專案補上這個缺口：自動從對話紀錄中萃取知識、寫入記憶、定期清理過期內容，形成閉合的知識循環。

## 架構

```
┌──────────────────── 知識循環 ────────────────────┐
│                                                   │
│  新 session ──→ 工作 ──→ JSONL ──→ hook 偵測 ─┐  │
│      ↑           │                [JSONL-DIGEST]│  │
│      │           ├→ auto-memory 自動捕捉 ─────┤  │
│      │           └→ memsearch 語意搜尋 ───────┤  │
│      │                                        ▼  │
│      │           /jsonl-digest（背景代理）        │
│      │           ├→ 高信心 → 直接寫入記憶       │
│      │           ├→ 中低信心 → 靜默跳過         │
│      │           └→ 順手做記憶健康檢查          │
│      └──────────── 記憶載入 ◄──── 記憶更新 ───┘  │
│                                                   │
│  ┌────────── 新陳代謝循環 ──────────┐              │
│  │  /memory-cleanup → 過期淘汰     │              │
│  │      ↑（按需）     合併/晉升    │              │
│  │      └── @learn 人工回饋 ◄── 你 │              │
│  └──────────────────────────────────┘              │
└───────────────────────────────────────────────────┘
```

## 核心組件

| 組件 | 說明 |
|------|------|
| `/jsonl-digest` | 從對話紀錄萃取知識。自排模式自動寫入，手排模式逐條審核 |
| `/memory-cleanup` | 記憶新陳代謝。掃描過期/閒置條目，經人工核准後清理 |
| `check-new-jsonl.sh` | SessionStart hook，偵測新對話並觸發自動萃取 |
| `extract_ai_text.py` | 從 JSONL 提取 AI 回應文字（壓縮比約 300:1） |
| memsearch | 語意記憶搜尋（BGE-M3，中英雙語） |

## 運作方式

### 自排模式（預設，零操作）

1. SessionStart hook 偵測到 >10 個新對話
2. 輸出 `[JSONL-DIGEST]` 標籤
3. Claude 自動以背景代理執行 `/jsonl-digest`
4. 高信心知識直接寫入 auto-memory
5. 順手檢查既有記憶的健康狀態

### 手排模式（按需）

```
/jsonl-digest --review
```

列出所有候選記憶，逐條審核。

## 檔案結構

```
claude-memory-ops/
├── CLAUDE.md                    # 專案指令
├── HANDOFF.md                   # 交接說明
├── README.md                    # 本檔案
├── extract_ai_text.py           # JSONL 文字提取工具
├── effectiveness-protocol.md    # 四週成效量測協定
├── platform-tracking.md         # 自建組件退役追蹤
├── task_plan.md                 # 完整規劃（Phase 0-5）
├── findings.md                  # 研究發現與決策矩陣
├── progress.md                  # 進度紀錄與測試結果
└── claude-code-memory-strategy.pptx  # 策略簡報
```

## 設計原則

- **組裝優於自建**：用現有工具（memsearch、auto-memory），只寫沒人寫過的部分
- **Claude Code 本身就是 AI**：不繞道外部 API，讓 Claude 自己讀、理解、寫
- **雙向門策略**：所有行動可逆，刪掉 `.md` 檔就回退到原始狀態
- **閉迴路設計**：知識循環（持續萃取）+ 新陳代謝循環（持續淘汰），缺一不可
- **零噪音**：沒問題時靜默，有問題才通知

## 建置歷程

| Phase | 成果 |
|-------|------|
| Phase 0 | MEMORY.md 壓縮（111→40 行純索引） |
| Phase 1 | memsearch 安裝驗證（10/10 搜尋命中） |
| Phase 2a | JSONL 抽樣（50 個對話，知識密度 0.20%） |
| Phase 2b | 半自動萃取（4 專案產出 19 個新記憶檔） |
| Phase 3 | 閉合迴路（hook + skill + 品質回饋） |
| 萃取重設計 | `/jsonl-digest` 取代四步手動流程 |
| §0.9 | 新增「驗證自己的思考品質」認知原則 |

## 相關工具

- [memsearch](https://github.com/zilliztech/memsearch) — Claude Code 語意記憶搜尋外掛
- [Claude Code auto-memory](https://docs.anthropic.com/en/docs/claude-code) — 官方記憶機制

## 授權

MIT
