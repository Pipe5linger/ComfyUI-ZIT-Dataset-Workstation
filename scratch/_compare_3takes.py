import json
for r in ['R171', 'R172', 'R173']:
    p = f'D:/AI/Projects/ComfyUI/output/ZIT_Phase1_Workspace/T1_S01_{r}.meta.json'
    with open(p, 'r') as f:
        d = json.load(f)
    stack = [(l.get('name', '').replace('.safetensors', '').replace('Body-', '').replace('Skin-', '').replace('Details-', ''), l.get('strength_model')) for l in d.get('active_lora_stack', [])]
    print(f"{r}: Age={d.get('active_lora_stack', [{}])[1].get('strength_model')} Pore={d.get('dermal_pore_score')} Culling={d.get('culling_status')}")
