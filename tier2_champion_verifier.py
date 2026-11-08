"""
Tier 2 Unified Champion Verification Runner
Renders the winning Tier 2 recipe:
- Vespera Phase 2 (1.0)
- Body_PAWG (0.75)
- XXX_Mystic_V7 (0.20)
- Lighting_LowKey (0.15)
- Skin_AntiPlastic (0.35)
- Skin_skin_texture_v4.5 (0.20)
Across 3 seeds (101, 202, 303) at native 1024x1024 FlowMatch.
"""

import json
import urllib.request
import time
import sys
import os

COMFY_URL = "http://127.0.0.1:8188"
RESOLUTION = 1024

SEEDS = [101, 202, 303]

PROMPT = (
    "sheer black micro-lace bralette with delicate high-waist silk thong, vespera, alluring woman of "
    "French-Levantine and Mediterranean heritage with voluptuous narrow cinched waist, wide hips with "
    "full perfectly rounded gluteal contours, toned thighs, and natural firm high-set D-cup bust, "
    "clean natural neutral-olive Mediterranean complexion, softly diffused matte skin finish with delicate "
    "light absorption, subtle touch of natural skin micro-imperfections, authentic epidermal micro-pores, "
    "un-retouched flesh tones, sculpted facial structure, high cheekbones, deep hazel-green almond eyes, "
    "voluminous jet-black curls framing face, bare natural eyelids, untreated dark lashes, bare natural uncolored lips, "
    "intimate boudoir setting, reclining on vintage velvet chaise lounge, dramatic chiaroscuro key lighting, "
    "authentic un-retouched editorial photographic rendering, smooth continuous skin tone across hips and torso, authentic fabric drape."
)

NEGATIVE_PROMPT = (
    "orange skin, bronzer, oversaturated skin, sunburn, spray tan, artificial red tint, jaundiced yellow skin, "
    "blurry, low quality, cartoon, 3d render, illustration, painting, doll, plastic skin, airbrushed, wax figure, "
    "deformed anatomy, bad hands, watermark, text"
)

STACK = [
    ("Vespera_ZIT_Phase_2_.safetensors", 1.0),
    ("Body_PAWG.safetensors", 0.75),
    ("XXX_Mystic-XXX-ZIT-V7.safetensors", 0.20),
    ("Lighting_Low-key lighting Style v1.safetensors", 0.15),
    ("Skin_AntiPlastic_AnalogTexture_v1.safetensors", 0.35),
    ("Skin_skin texture Photorealistic style v4.5.safetensors", 0.20)
]


def build_workflow(seed: int, prefix: str):
    nodes = {
        "1": {
            "class_type": "UNETLoader",
            "inputs": {
                "unet_name": "z_image_turbo_bf16.safetensors",
                "weight_dtype": "default"
            }
        },
        "2": {
            "class_type": "CLIPLoader",
            "inputs": {
                "clip_name": "qwen_3_4b_fp8_mixed.safetensors",
                "type": "lumina2",
                "device": "default"
            }
        },
        "3": {
            "class_type": "VAELoader",
            "inputs": {
                "vae_name": "ae.safetensors"
            }
        }
    }

    current_model = ["1", 0]
    next_id = 4

    for lora_file, lora_str in STACK:
        nid_str = str(next_id)
        nodes[nid_str] = {
            "class_type": "LoraLoaderModelOnly",
            "inputs": {
                "model": current_model,
                "lora_name": lora_file,
                "strength_model": float(lora_str)
            }
        }
        current_model = [nid_str, 0]
        next_id += 1

    pos_id = str(next_id)
    nodes[pos_id] = {
        "class_type": "CLIPTextEncode",
        "inputs": {
            "clip": ["2", 0],
            "text": PROMPT
        }
    }
    next_id += 1

    neg_id = str(next_id)
    nodes[neg_id] = {
        "class_type": "CLIPTextEncode",
        "inputs": {
            "clip": ["2", 0],
            "text": NEGATIVE_PROMPT
        }
    }
    next_id += 1

    latent_id = str(next_id)
    nodes[latent_id] = {
        "class_type": "EmptySD3LatentImage",
        "inputs": {
            "width": RESOLUTION,
            "height": RESOLUTION,
            "batch_size": 1
        }
    }
    next_id += 1

    sampler_id = str(next_id)
    nodes[sampler_id] = {
        "class_type": "KSampler",
        "inputs": {
            "model": current_model,
            "positive": [pos_id, 0],
            "negative": [neg_id, 0],
            "latent_image": [latent_id, 0],
            "seed": int(seed),
            "steps": 8,
            "cfg": 1.0,
            "sampler_name": "euler",
            "scheduler": "FlowMatchEulerDiscreteScheduler",
            "denoise": 1.0
        }
    }
    next_id += 1

    decode_id = str(next_id)
    nodes[decode_id] = {
        "class_type": "VAEDecode",
        "inputs": {
            "samples": [sampler_id, 0],
            "vae": ["3", 0]
        }
    }
    next_id += 1

    save_id = str(next_id)
    nodes[save_id] = {
        "class_type": "SaveImage",
        "inputs": {
            "images": [decode_id, 0],
            "filename_prefix": prefix
        }
    }

    return nodes


def queue_prompt(prompt_workflow: dict) -> str:
    p = {"prompt": prompt_workflow}
    data = json.dumps(p).encode('utf-8')
    req = urllib.request.Request(f"{COMFY_URL}/prompt", data=data, headers={'Content-Type': 'application/json'})
    with urllib.request.urlopen(req) as resp:
        res = json.loads(resp.read().decode('utf-8'))
        return res.get("prompt_id")


def get_queue_remaining() -> int:
    try:
        with urllib.request.urlopen(f"{COMFY_URL}/queue") as resp:
            data = json.loads(resp.read().decode('utf-8'))
            return len(data.get("queue_running", [])) + len(data.get("queue_pending", []))
    except Exception:
        return 0


def main():
    print("Queuing Tier 2 Champion Verification Stack (Seeds 101, 202, 303)...")
    for seed in SEEDS:
        prefix = f"EvalSweep/T2_Champion/T2_Champion_Unified_s{seed}"
        wf = build_workflow(seed, prefix)
        pid = queue_prompt(wf)
        print(f"  Queued Seed {seed} -> ID: {pid}")

    print("\nJobs queued! Monitoring execution...")
    start_time = time.time()
    while True:
        rem = get_queue_remaining()
        elapsed = time.time() - start_time
        if rem == 0:
            print(f"\nAll Tier 2 Champion renders completed in {elapsed:.1f}s!")
            break
        print(f"\rRemaining in queue: {rem:2d} jobs | Elapsed: {elapsed:5.1f}s", end="", flush=True)
        time.sleep(3)


if __name__ == "__main__":
    main()

