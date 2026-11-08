"""
Tier 2 (Boudoir & Anatomy) Head-to-Head Candidate Tournament Runner
Executes:
1. Baseline: Vespera Phase 2 alone (Seeds 101, 202, 303)
2. Body Layer Candidates (PAWG, FullFineBody, Hourglass, SkinnyVoluptous)
3. Lighting Layer Candidates (Twisted Light, Chiaroscuro, Low-Key)
4. NSFW Layer Candidates (NSFW Master, Mystic XXX)
Each across 3 fixed seeds at native 1024x1024 FlowMatch.
"""

import json
import urllib.request
import time
import sys
import os

COMFY_URL = "http://127.0.0.1:8188"
RESOLUTION = 1024

# Base Character Anchor
CHAR_LORA = "Vespera_ZIT_Phase_2_.safetensors"
CHAR_STRENGTH = 1.0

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

# Tournament Competitors
TOURNAMENT = [
    # 1. Clean Baseline
    {
        "cat": "Baseline",
        "name": "Phase2_Baseline",
        "loras": []
    },
    # 2. Body Tournament
    {
        "cat": "Body",
        "name": "Body_PAWG",
        "loras": [("Body_PAWG.safetensors", 0.75)]
    },
    {
        "cat": "Body",
        "name": "Body_FullFineBody",
        "loras": [("Body_FullFineBody_ZTurbo_v1.0.safetensors", 0.75)]
    },
    {
        "cat": "Body",
        "name": "Body_Hourglass",
        "loras": [("Body_z-image-turbo_hourglass-figure.safetensors", 0.75)]
    },
    {
        "cat": "Body",
        "name": "Body_SkinnyVoluptous",
        "loras": [("Body_SkinnyVoluptousSlider_v5.1.safetensors", 0.75)]
    },
    # 3. Lighting Tournament
    {
        "cat": "Lighting",
        "name": "Lighting_Twisted",
        "loras": [("Lighting_zit_realistic_twisted_light.safetensors", 0.25)]
    },
    {
        "cat": "Lighting",
        "name": "Lighting_Chiaroscuro",
        "loras": [("Lighting_Chiaroscuro zib v1.safetensors", 0.25)]
    },
    {
        "cat": "Lighting",
        "name": "Lighting_LowKey",
        "loras": [("Lighting_Low-key lighting Style v1.safetensors", 0.25)]
    },
    # 4. NSFW Tournament
    {
        "cat": "NSFW",
        "name": "XXX_NSFW_Master",
        "loras": [("XXX_NSFW_master_ZIT_000008766.safetensors", 0.25)]
    },
    {
        "cat": "NSFW",
        "name": "XXX_Mystic_V7",
        "loras": [("XXX_Mystic-XXX-ZIT-V7.safetensors", 0.25)]
    }
]


def build_workflow(seed: int, candidate_loras: list, prefix: str):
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
        # Master Character Anchor
        "4": {
            "class_type": "LoraLoaderModelOnly",
            "inputs": {
                "model": ["1", 0],
                "lora_name": CHAR_LORA,
                "strength_model": CHAR_STRENGTH
            }
        }
    }

    current_model = ["4", 0]
    next_id = 5

    # Stack additional candidate LoRAs
    for lora_file, lora_str in candidate_loras:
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
    jobs = []
    for item in TOURNAMENT:
        cat = item["cat"]
        cand_name = item["name"]
        for seed in SEEDS:
            prefix = f"EvalSweep/T2_Tournament/{cat}_{cand_name}_s{seed}"
            jobs.append({
                "id_str": f"{cat} | {cand_name} | Seed {seed}",
                "seed": seed,
                "loras": item["loras"],
                "prefix": prefix
            })

    print(f"Total Tournament jobs to execute: {len(jobs)}")
    for i, j in enumerate(jobs):
        wf = build_workflow(seed=j["seed"], candidate_loras=j["loras"], prefix=j["prefix"])
        pid = queue_prompt(wf)
        print(f"  [{i+1}/{len(jobs)}] Queued {j['id_str']} -> ID: {pid}")

    print("\nAll 30 Tournament jobs queued to ComfyUI!")
    print("Monitoring until completion...")

    start_time = time.time()
    while True:
        rem = get_queue_remaining()
        elapsed = time.time() - start_time
        if rem == 0:
            print(f"\nAll 30 renders completed in {elapsed:.1f}s!")
            break
        print(f"\rRemaining in queue: {rem:2d} jobs | Elapsed: {elapsed:5.1f}s", end="", flush=True)
        time.sleep(3)


if __name__ == "__main__":
    main()

