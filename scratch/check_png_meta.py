from PIL import Image
import json

for fname in ['T3_S08_R401.png', 'T3_S08_R403.png', 'T3_S12_R402.png', 'T3_S12_R404.png']:
    path = f"D:/AI/Projects/ComfyUI/output/ZIT_Phase1_Workspace/{fname}"
    im = Image.open(path)
    print("="*70)
    print(f"FILE: {fname}")
    for k, v in im.info.items():
        if k in ['prompt', 'workflow']:
            try:
                data = json.loads(v)
                # Look for CLIPTextEncode nodes
                if k == 'prompt':
                    for node_id, node in data.items():
                        if node.get('class_type') == 'CLIPTextEncode':
                            print(f"  CLIPTextEncode ({node_id}):", node.get('inputs', {}).get('text'))
            except:
                pass
        elif k in ['parameters']:
            print("  Parameters:", v[:300])
