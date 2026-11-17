import json
for r in ['R174', 'R175', 'R176']:
    p = f'D:/AI/Projects/ComfyUI/output/ZIT_Phase1_Workspace/T1_S01_{r}.meta.json'
    with open(p, 'r') as f:
        d = json.load(f)
    age = d.get('active_lora_stack', [{}])[1].get('strength_model')
    print('=== ' + r + ' (Age ' + str(age) + ') ===')
    print('Pose:', d.get('pose', '')[:120])
    print('Expression:', d.get('expression', ''))
