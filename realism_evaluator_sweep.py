"""
Realism & Dermal Texture Matrix Evaluator
Automated ComfyUI sweep testing realism LoRA candidates, strengths, and schedulers
at native 1024x1024 resolution to find the optimal recipe for authentic, non-airbrushed skin.
"""

import json
import urllib.request
import urllib.parse
import time
import sys
import os
import argparse

COMFY_URL = "http://127.0.0.1:8188"
OUTPUT_DIR = r"D:\AI\Projects\ComfyUI\output"
RESOLUTION = 1024

# Base Character Anchor
CHAR_LORA = "vespera_zit_phase3_master.safetensors"
CHAR_STRENGTH = 1.0

# Realism LoRA Candidates
CANDIDATES = {
    "Baseline": None,
    "ACS": "Skin_ACS_Realism_ZIT_v0.1.safetensors",
    "AntiPlastic": "Skin_AntiPlastic_AnalogTexture_v1.safetensors",
    "SkinTex_v4.5": "Skin_skin texture Photorealistic style v4.5.safetensors",
    "ZETA-RAW": "Realism_ZETA-RAW.safetensors",
}

STRENGTHS = [0.2, 0.4, 0.6]

SCHEDULERS = [
    ("flowmatch", "FlowMatchEulerDiscreteScheduler", False),
    ("simple_auraflow", "simple", True),
]

PROMPTS = {
    "daylight_candid": {
        "text": (
            "vespera, close-up portrait near a window on an overcast morning, hair slightly messy, "
            "calm natural expression, plain neutral top, soft diffused daylight, authentic unretouched "
            "RAW photo, 85mm prime lens, natural skin micro-texture, visible pores, zero makeup, natural bare eyelids."
        ),
        "seed": 777001
    },
    "studio_headshot": {
        "text": (
            "vespera, direct frontal editorial studio portrait, soft key lighting with subtle fill, "
            "natural skin texture, authentic dermal micro-pores with delicate light absorption, "
            "neutral expression with parted lips, 85mm portrait prime lens at f/2.8, tack-sharp focal plane, "
            "no eye makeup, bare natural eyelids, bare natural uncolored lips, uncompressed medium-format digital capture."
        ),
        "seed": 424242
    }
}

NEGATIVE_PROMPT = (
    "orange skin, bronzer, oversaturated skin, sunburn, spray tan, artificial red tint, jaundiced yellow skin, "
    "blurry, low quality, cartoon, 3d render, illustration, painting, doll, plastic skin, airbrushed, wax figure, "
    "deformed anatomy, bad hands, watermark, text"
)


def build_workflow(prompt_text: str, seed: int, lora_name: str, lora_strength: float, scheduler_name: str, use_auraflow: bool, prefix: str):
    """Build ComfyUI API prompt dictionary for single execution."""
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

    # Optional Realism LoRA
    if lora_name:
        nodes["5"] = {
            "class_type": "LoraLoaderModelOnly",
            "inputs": {
                "model": current_model,
                "lora_name": lora_name,
                "strength_model": float(lora_strength)
            }
        }
        current_model = ["5", 0]

    # Optional ModelSamplingAuraFlow for simple scheduler
    if use_auraflow:
        nodes["6"] = {
            "class_type": "ModelSamplingAuraFlow",
            "inputs": {
                "model": current_model,
                "shift": 3.0
            }
        }
        current_model = ["6", 0]

    # Text conditioning
    nodes["7"] = {
        "class_type": "CLIPTextEncode",
        "inputs": {
            "clip": ["2", 0],
            "text": prompt_text
        }
    }
    nodes["8"] = {
        "class_type": "CLIPTextEncode",
        "inputs": {
            "clip": ["2", 0],
            "text": NEGATIVE_PROMPT
        }
    }

    # Latent
    nodes["9"] = {
        "class_type": "EmptySD3LatentImage",
        "inputs": {
            "width": RESOLUTION,
            "height": RESOLUTION,
            "batch_size": 1
        }
    }

    # KSampler
    nodes["10"] = {
        "class_type": "KSampler",
        "inputs": {
            "model": current_model,
            "positive": ["7", 0],
            "negative": ["8", 0],
            "latent_image": ["9", 0],
            "seed": int(seed),
            "steps": 8,
            "cfg": 1.0,
            "sampler_name": "euler",
            "scheduler": scheduler_name,
            "denoise": 1.0
        }
    }

    # VAE Decode & Save
    nodes["11"] = {
        "class_type": "VAEDecode",
        "inputs": {
            "samples": ["10", 0],
            "vae": ["3", 0]
        }
    }
    nodes["12"] = {
        "class_type": "SaveImage",
        "inputs": {
            "images": ["11", 0],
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
            executing = len(data.get("queue_running", []))
            pending = len(data.get("queue_pending", []))
            return executing + pending
    except Exception:
        return 0


def main():
    parser = argparse.ArgumentParser(description="Realism LoRA Matrix Sweep Evaluator")
    parser.add_argument("--dry-run", action="store_true", help="Print queue plan without sending to ComfyUI")
    parser.add_argument("--smoke", action="store_true", help="Run only 2 smoke test renders (Baseline + ACS 0.4 on FlowMatch)")
    parser.add_argument("--candidates", nargs="+", help="Specific candidate keys to run (e.g. Baseline ACS AntiPlastic)")
    args = parser.parse_args()

    active_candidates = {k: v for k, v in CANDIDATES.items() if not args.candidates or k in args.candidates}

    jobs = []

    for p_key, p_info in PROMPTS.items():
        for sched_key, sched_name, use_aura in SCHEDULERS:
            # Baseline (No Realism LoRA)
            if "Baseline" in active_candidates:
                prefix = f"EvalSweep/{sched_key}/Baseline_s0_{p_key}"
                jobs.append({
                    "id_str": f"Baseline | {sched_key} | {p_key}",
                    "prompt_text": p_info["text"],
                    "seed": p_info["seed"],
                    "lora_name": None,
                    "lora_strength": 0.0,
                    "scheduler_name": sched_name,
                    "use_auraflow": use_aura,
                    "prefix": prefix
                })

            if args.smoke:
                # Add just 1 candidate for smoke test
                if "ACS" in active_candidates:
                    prefix = f"EvalSweep/{sched_key}/ACS_0.4_{p_key}"
                    jobs.append({
                        "id_str": f"ACS 0.4 | {sched_key} | {p_key}",
                        "prompt_text": p_info["text"],
                        "seed": p_info["seed"],
                        "lora_name": active_candidates["ACS"],
                        "lora_strength": 0.4,
                        "scheduler_name": sched_name,
                        "use_auraflow": use_aura,
                        "prefix": prefix
                    })
                break  # smoke test only does 1 scheduler

            # Full sweep
            for c_key, c_file in active_candidates.items():
                if c_key == "Baseline":
                    continue
                for st in STRENGTHS:
                    prefix = f"EvalSweep/{sched_key}/{c_key}_{st}_{p_key}"
                    jobs.append({
                        "id_str": f"{c_key} {st} | {sched_key} | {p_key}",
                        "prompt_text": p_info["text"],
                        "seed": p_info["seed"],
                        "lora_name": c_file,
                        "lora_strength": st,
                        "scheduler_name": sched_name,
                        "use_auraflow": use_aura,
                        "prefix": prefix
                    })

    print(f"Total jobs to execute: {len(jobs)}")
    if args.dry_run:
        print("\n--- DRY RUN PLAN ---")
        for i, j in enumerate(jobs):
            print(f"[{i+1}/{len(jobs)}] {j['id_str']} -> prefix: {j['prefix']}")
        return

    queued_ids = []
    print("\nQueuing jobs to ComfyUI at 127.0.0.1:8188...")
    for i, j in enumerate(jobs):
        wf = build_workflow(
            prompt_text=j["prompt_text"],
            seed=j["seed"],
            lora_name=j["lora_name"],
            lora_strength=j["lora_strength"],
            scheduler_name=j["scheduler_name"],
            use_auraflow=j["use_auraflow"],
            prefix=j["prefix"]
        )
        pid = queue_prompt(wf)
        queued_ids.append((pid, j["id_str"]))
        print(f"  [{i+1}/{len(jobs)}] Queued {j['id_str']} -> ID: {pid}")

    print(f"\nAll {len(jobs)} jobs queued successfully!")
    print("Monitoring ComfyUI queue until completion...")

    start_time = time.time()
    while True:
        rem = get_queue_remaining()
        elapsed = time.time() - start_time
        if rem == 0:
            print(f"\nAll renders completed in {elapsed:.1f}s!")
            break
        print(f"\rRemaining in queue: {rem:2d} jobs | Elapsed: {elapsed:5.1f}s", end="", flush=True)
        time.sleep(3)


if __name__ == "__main__":
    main()

