import json
with open('D:/AI/Projects/ComfyUI/output/ZIT_Phase1_Workspace/T1_S01_R176.meta.json', 'r') as f:
    d = json.load(f)
print("Filename:", d.get('filename'))
print("Seed:", d.get('seed'))
print("Slot ID:", d.get('slot_id'))
print("Active stack:", [(l.get('name'), l.get('strength_model')) for l in d.get('active_lora_stack', [])])
print("Pore score:", d.get('dermal_pore_score'))
print("Culling:", d.get('culling_status'))
