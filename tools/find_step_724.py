import json

with open(r"C:\Users\boben\.gemini\antigravity\brain\258b5483-608a-4356-8f17-73bc931ce68e\.system_generated\logs\transcript_full.jsonl", "r", encoding="utf-8") as f:
    for line in f:
        data = json.loads(line)
        if data.get("step_index") == 724:
            print("STEP 724 CONTENT:")
            print(data.get("content"))
            break
