import json
for i in range(1, 9):
    fn = f'T1_S{i:02d}_R01'
    p = f'D:/AI/Projects/ComfyUI/output/ZIT_Phase1_Workspace/{fn}.meta.json'
    try:
        with open(p, 'r') as f:
            d = json.load(f)
        stack = [(l.get('name', '').replace('.safetensors', '').replace('Body-', '').replace('Skin-', '').replace('Details-', ''), l.get('strength_model')) for l in d.get('active_lora_stack', [])]
        print(f'{fn}: {stack}')
    except Exception as e:
        print(f'{fn}: err {e}')
