import json

with open(r"C:\Users\boben\.gemini\antigravity\brain\258b5483-608a-4356-8f17-73bc931ce68e\.system_generated\logs\transcript_full.jsonl", "r", encoding="utf-8") as f:
    for line in f:
        data = json.loads(line)
        idx = data.get("step_index", 0)
        if 712 <= idx <= 735:
            print(f"\n=== STEP {idx} ({data.get('type')}) ===")
            if data.get("content"):
                print("CONTENT:", data["content"][:300])
            if data.get("tool_calls"):
                for tc in data["tool_calls"]:
                    print("TOOL CALL:", tc.get("name"), str(tc.get("args"))[:200])
