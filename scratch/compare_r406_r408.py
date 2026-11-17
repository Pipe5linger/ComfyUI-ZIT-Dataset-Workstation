import json

with open("data/latest_vespera_bridge_request.json", "r", encoding="utf-8") as f:
    data = json.load(f)

for item in data.get("all_items", []):
    if item.get("filename") in ["T3_S12_R406.png", "T3_S12_R408.png", "T3_S08_R405.png", "T3_S08_R407.png"]:
        print(f"=== {item['filename']} [{item['rpg_tier']}] ({item.get('set_id')}) Note: {item.get('director_note')} ===")
        for l in item.get("active_lora_stack", []):
            print(f"  {l['name']}: model={l['strength_model']}, clip={l['strength_clip']}")
