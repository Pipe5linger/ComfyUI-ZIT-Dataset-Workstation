import json

with open("C:/Users/boben/.gemini/antigravity/brain/7b578c0a-9b3d-430a-baf1-aeea0b40b378/.system_generated/logs/transcript.jsonl", "r", encoding="utf-8") as f:
    lines = f.readlines()

for idx in range(1300, min(1560, len(lines))):
    line = lines[idx]
    if "401" in line or "queue_prompt" in line or "comfy" in line.lower():
        data = json.loads(line)
        calls = data.get("tool_calls", [])
        for c in calls:
            tname = c.get("name")
            summary = c.get("args", {}).get("toolSummary", "")
            cmd = c.get("args", {}).get("CommandLine", "")
            if "queue" in cmd.lower() or "401" in cmd or "queue" in summary.lower() or "render" in summary.lower():
                print(f"Line {idx}: {tname} | {summary}")
                print(f"  {cmd[:250]}")
