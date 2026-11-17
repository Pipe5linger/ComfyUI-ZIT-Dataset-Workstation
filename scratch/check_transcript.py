import json

with open("C:/Users/boben/.gemini/antigravity/brain/7b578c0a-9b3d-430a-baf1-aeea0b40b378/.system_generated/logs/transcript.jsonl", "r", encoding="utf-8") as f:
    lines = f.readlines()

print(f"Total transcript lines: {len(lines)}")
for idx in range(max(0, len(lines) - 50), len(lines)):
    line = lines[idx]
    if "R401" in line or "R402" in line or "duel" in line.lower() or "queue" in line.lower():
        data = json.loads(line)
        print(f"Line {idx}, Type: {data.get('type')}")
        calls = data.get("tool_calls", [])
        for c in calls:
            print("  Tool:", c.get("name"), c.get("args", {}).get("toolSummary", ""))
            if c.get("name") == "run_command":
                cmd = c.get("args", {}).get("CommandLine", "")
                print("    Cmd snippet:", cmd[:200])
