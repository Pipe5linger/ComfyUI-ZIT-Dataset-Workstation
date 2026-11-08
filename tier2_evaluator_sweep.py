"""
Tier 2 (Boudoir & Anatomy) Realism & Skin Texture Evaluator
Tests variations of the Tier 2 LoRA stack:
- Body_PAWG (0.90)
- XXX_NSFW_master (0.30)
- Lighting_twisted (0.25)
- AntiPlastic (0.20 to 0.45)
- Skin texture v4.5 (0.15 to 0.35)
at native 1024x1024 FlowMatch scheduler using production Node 6 prompts.
"""

import json
import urllib.request
import time
import sys
import os

COMFY_URL = "http://127.0.0.1:8188"
RESOLUTION = 1024

# Base Character Anchor
CHAR_LORA = "vespera_zit_phase3_master.safetensors"
CHAR_STRENGTH = 1.0

# Tier 2 Fixed Anatomical / Lighting Foundation
PAWG_LORA = "Body_PAWG.safetensors"
PAWG_STRENGTH = 0.90

NSFW_LORA = "XXX_NSFW_master_ZIT_000008766.safetensors"
NSFW_STRENGTH = 0.30

LIGHT_LORA = "Lighting_zit_realistic_twisted_light.safetensors"
LIGHT_STRENGTH = 0.25

# Skin Realism LoRAs to Vary
ANTIPLASTIC_LORA = "Skin_AntiPlastic_AnalogTexture_v1.safetensors"
SKINTEX_LORA = "Skin_skin texture Photorealistic style v4.5.safetensors"

# 6 Strategic Experimental Configurations for Skin
CONFIGS = [
    {
        "name": "Recipe_A_OriginalT2",
        "desc": "AntiPlastic 0.22 + SkinTex 0.30",
        "antiplastic": 0.22,
        "skintex": 0.30
    },
    {
        "name": "Recipe_B_HighAntiPlastic",
        "desc": "AntiPlastic 0.40 + SkinTex 0.20",
        "antiplastic": 0.40,
        "skintex": 0.20
    },
    {
        "name": "Recipe_C_MaxAntiPlastic",
        "desc": "AntiPlastic 0.50 + SkinTex 0.15",
        "antiplastic": 0.50,
        "skintex": 0.15
    },
    {
        "name": "Recipe_D_BalancedTuning",
        "desc": "AntiPlastic 0.35 + SkinTex 0.25",
        "antiplastic": 0.35,
        "skintex": 0.25
    },
    {
        "name": "Recipe_E_GentleTexture",
        "desc": "AntiPlastic 0.30 + SkinTex 0.15",
        "antiplastic": 0.30,
        "skintex": 0.15
    },
    {
        "name": "Recipe_F_PureAntiPlastic",
        "desc": "AntiPlastic 0.45 + SkinTex 0.00",
        "antiplastic": 0.45,
        "skintex": 0.00
    }
]

# 2 Representative Tier 2 Benchmarks generated directly from Node 5 & 6
BENCHMARKS = [
    {
        "key": "T2_Reclining_Boudoir",
        "seed": 17,
        "prompt": (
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
    },
    {
        "key": "T2_Kneeling_Anatomy",
        "seed": 16,
        "prompt": (
            "completely nude, bare unblemished natural skin with anatomical precision, vespera, alluring woman of "
            "French-Levantine and Mediterranean heritage with voluptuous narrow cinched waist, wide hips with "
            "full perfectly rounded gluteal contours, toned thighs, and natural firm high-set D-cup bust, "
            "clean natural neutral-olive Mediterranean complexion, softly diffused matte skin finish, "
            "authentic biological micro-textures, warm subcutaneous dermal scattering, sculpted Mediterranean features, "
            "deep hazel-green eyes, full soft naturally contoured lips, bare natural eyelids, zero eyeliner, "
            "kneeling tall on luxurious dark satin bedding, direct frontal view, quadriceps and abdominal muscle definition visible, "
            "delicate directional studio fill light, tack-sharp edge-to-edge optical acutance, zero plastic CGI smoothing."
        )
    }
]

NEGATIVE_PROMPT = (
    "orange skin, bronzer, oversaturated skin, sunburn, spray tan, artificial red tint, jaundiced yellow skin, "
    "blurry, low quality, cartoon, 3d render, illustration, painting, doll, plastic skin, airbrushed, wax figure, "
    "deformed anatomy, bad hands, watermark, text"
)


def build_t2_workflow(prompt_text: str, seed: int, antiplastic_str: float, skintex_str: float, prefix: str):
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
        },
        # 1. Master Character
        "4": {
            "class_type": "LoraLoaderModelOnly",
            "inputs": {
                "model": ["1", 0],
                "lora_name": CHAR_LORA,
                "strength_model": CHAR_STRENGTH
            }
        },
        # 2. Body PAWG
        "5": {
            "class_type": "LoraLoaderModelOnly",
            "inputs": {
                "model": ["4", 0],
                "lora_name": PAWG_LORA,
                "strength_model": PAWG_STRENGTH
            }
        },
        # 3. XXX NSFW Master
        "6": {
            "class_type": "LoraLoaderModelOnly",
            "inputs": {
                "model": ["5", 0],
                "lora_name": NSFW_LORA,
                "strength_model": NSFW_STRENGTH
            }
        },
        # 4. Twisted Light
        "7": {
            "class_type": "LoraLoaderModelOnly",
            "inputs": {
                "model": ["6", 0],
                "lora_name": LIGHT_LORA,
                "strength_model": LIGHT_STRENGTH
            }
        }
    }

    current_model = ["7", 0]
    next_id = 8

    # 5. AntiPlastic
    if antiplastic_str > 0.0:
        nodes[str(next_id)] = {
            "class_type": "LoraLoaderModelOnly",
            "inputs": {
                "model": current_model,
                "lora_name": ANTIPLASTIC_LORA,
                "strength_model": float(antiplastic_str)
            }
        }
        current_model = [str(next_id), 0]
        next_id += 1

    # 6. SkinTex
    if skintex_str > 0.0:
        nodes[str(next_id)] = {
            "class_type": "LoraLoaderModelOnly",
            "inputs": {
                "model": current_model,
                "lora_name": SKINTEX_LORA,
                "strength_model": float(skintex_str)
            }
        }
        current_model = [str(next_id), 0]
        next_id += 1

    # Conditioning
    pos_id = str(next_id)
    nodes[pos_id] = {
        "class_type": "CLIPTextEncode",
        "inputs": {
            "clip": ["2", 0],
            "text": prompt_text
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

    # Latent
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

    # KSampler (FlowMatchEulerDiscreteScheduler)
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

    # Decode & Save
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
    jobs = []
    for bench in BENCHMARKS:
        for cfg in CONFIGS:
            prefix = f"EvalSweep/T2_Boudoir/{cfg['name']}_{bench['key']}"
            jobs.append({
                "id_str": f"Tier 2 | {cfg['name']} | {bench['key']}",
                "prompt_text": bench["prompt"],
                "seed": bench["seed"],
                "antiplastic": cfg["antiplastic"],
                "skintex": cfg["skintex"],
                "prefix": prefix
            })

    print(f"Total Tier 2 jobs to execute: {len(jobs)}")
    for i, j in enumerate(jobs):
        wf = build_t2_workflow(
            prompt_text=j["prompt_text"],
            seed=j["seed"],
            antiplastic_str=j["antiplastic"],
            skintex_str=j["skintex"],
            prefix=j["prefix"]
        )
        pid = queue_prompt(wf)
        print(f"  [{i+1}/{len(jobs)}] Queued {j['id_str']} -> ID: {pid}")

    print("\nAll 12 Tier 2 jobs queued to ComfyUI!")
    print("Monitoring until completion...")

    start_time = time.time()
    while True:
        rem = get_queue_remaining()
        elapsed = time.time() - start_time
        if rem == 0:
            print(f"\nAll Tier 2 renders completed in {elapsed:.1f}s!")
            break
        print(f"\rRemaining in queue: {rem:2d} jobs | Elapsed: {elapsed:5.1f}s", end="", flush=True)
        time.sleep(3)


if __name__ == "__main__":
    main()

