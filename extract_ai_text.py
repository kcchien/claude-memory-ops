#!/usr/bin/env python3
"""從 Claude Code JSONL 對話紀錄中提取 AI 回應純文字。

用法：
  python3 extract_ai_text.py <jsonl_path_or_dir> [--min-chars 50]

範例：
  # 單一檔案
  python3 extract_ai_text.py session.jsonl > output.txt

  # 整個專案目錄（排除 subagents）
  python3 extract_ai_text.py ~/.claude/projects/my-project/ > output.txt
"""
import json, sys, os, glob

MIN_CHARS = 50  # 過濾太短的回應（通常是確認訊息）

def extract_from_jsonl(path):
    """從單一 JSONL 提取 assistant 文字區塊。"""
    texts = []
    try:
        with open(path, encoding="utf-8") as fh:
            for line in fh:
                try:
                    obj = json.loads(line)
                    msg = obj.get("message", {})
                    if not isinstance(msg, dict) or msg.get("role") != "assistant":
                        continue
                    content = msg.get("content", [])
                    if isinstance(content, str):
                        if len(content) >= MIN_CHARS:
                            texts.append(content)
                    elif isinstance(content, list):
                        for block in content:
                            if isinstance(block, dict) and block.get("type") == "text":
                                text = block.get("text", "")
                                if len(text) >= MIN_CHARS:
                                    texts.append(text)
                except (json.JSONDecodeError, KeyError):
                    continue
    except (OSError, UnicodeDecodeError):
        pass
    return texts

def main():
    if len(sys.argv) < 2:
        print(__doc__, file=sys.stderr)
        sys.exit(1)

    target = sys.argv[1]

    if os.path.isfile(target):
        files = [target]
    elif os.path.isdir(target):
        # 只取主對話，排除 subagents
        files = sorted(glob.glob(os.path.join(target, "*.jsonl")))
    else:
        print(f"找不到: {target}", file=sys.stderr)
        sys.exit(1)

    total_files = 0
    total_texts = 0
    total_chars = 0

    for f in files:
        texts = extract_from_jsonl(f)
        if texts:
            total_files += 1
            session_id = os.path.basename(f).replace(".jsonl", "")
            print(f"\n{'='*60}")
            print(f"SESSION: {session_id}")
            print(f"FILE: {f}")
            print(f"{'='*60}")
            for t in texts:
                total_texts += 1
                total_chars += len(t)
                print(f"\n--- [{total_texts}] ({len(t)} chars) ---")
                print(t)

    # 統計摘要輸出到 stderr
    print(f"\n{'='*60}", file=sys.stderr)
    print(f"提取完成：{total_files}/{len(files)} 個檔案含文字", file=sys.stderr)
    print(f"文字區塊數：{total_texts}", file=sys.stderr)
    print(f"總字元數：{total_chars:,}", file=sys.stderr)
    print(f"{'='*60}", file=sys.stderr)

if __name__ == "__main__":
    main()
