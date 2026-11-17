import json

with open("C:/Users/boben/.gemini/antigravity/brain/7b578c0a-9b3d-430a-baf1-aeea0b40b378/.system_generated/logs/transcript.jsonl", "r", encoding="utf-8") as f:
    lines = f.readlines()

for idx in range(1430, 1441):
    line = lines[idx]
    data = json.loads(line)
    calls = data.get("tool_calls", [])
    for c in calls:
        print(f"Line {idx}: {c.get('name')} | {c.get('args', {}).get('toolSummary')}")
        cmd = c.get("args", {}).get("CommandLine", "")
        if cmd:
            print("Cmd:", cmd[:300])
