import json
import sys
from PIL import Image

sys.stdout.reconfigure(encoding='utf-8')

# 1. Inspect image metadata
img_path = r'D:\AI\Projects\ComfyUI\output\vespera_v5_agnostic_test\T1_Candid_01_Subway_Platform_Arrival_s0_00001_.png'
try:
    im = Image.open(img_path)
    print("=== IMAGE METADATA ===")
    print("Dimensions:", im.size)
    if 'prompt' in im.info:
        p = json.loads(im.info['prompt'])
        print(f"Executed Prompt has {len(p)} nodes.")
        for nid, node in p.items():
            ctype = node.get('class_type', '')
            inputs = node.get('inputs', {})
            # print samplers, loaders, loras, guidance
            print(f"[{nid}] {ctype} - {node.get('_meta', {}).get('title', '')}")
            for k, v in inputs.items():
                if not isinstance(v, list) or (isinstance(v, list) and len(v) != 2):
                    print(f"    {k}: {repr(v)[:120]}")
    if 'workflow' in im.info:
        wf = json.loads(im.info['workflow'])
        print(f"\nWorkflow in image has {len(wf.get('nodes', []))} nodes.")
except Exception as e:
    print("Error reading image:", e)

# 2. Inspect Vespera_ZIT_v5_Stress_Benchmark.json
print("\n=== STRESS BENCHMARK WORKFLOW ===")
try:
    with open(r'd:\AI\Projects\ComfyUI-ZIT-Dataset-Workstation\workflows\Vespera_ZIT_v5_Stress_Benchmark.json', 'r', encoding='utf-8') as f:
        swf = json.load(f)
    for n in swf.get('nodes', []):
        ntype = n.get('type', '')
        title = n.get('title', '')
        widgets = n.get('widgets_values', [])
        if any(k in ntype.lower() for k in ['sampler', 'lora', 'loader', 'guidance', 'upscale', 'latent', 'model', 'resizer', 'pipe', 'tile', 'freeu', 'pag', 'dora']):
            print(f"Node {n.get('id')}: {ntype} ({title}) -> {widgets}")
except Exception as e:
    print("Error reading stress workflow:", e)
