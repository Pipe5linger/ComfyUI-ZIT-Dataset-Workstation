import json

with open("C:/Users/boben/.gemini/antigravity/brain/7b578c0a-9b3d-430a-baf1-aeea0b40b378/.system_generated/logs/transcript.jsonl", "r", encoding="utf-8") as f:
    lines = f.readlines()

for idx in range(1425, 1445):
    line = lines[idx]
    data = json.loads(line)
    calls = data.get("tool_calls", [])
    for c in calls:
        cmd = c.get("args", {}).get("CommandLine", "")
        if "python" in cmd.lower() or "queue" in cmd.lower() or "meta" in cmd.lower():
            print(f"Line {idx}: {c.get('name')} | {c.get('args', {}).get('toolSummary')}")
            print(cmd)
            print("="*60)
