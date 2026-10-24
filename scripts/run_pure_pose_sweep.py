"""
Vespera ZIT v5 - Pure Pose Sweep Benchmark Runner
=================================================
Executes the pure single-LoRA pose sweep workflow via the ComfyUI API.
Zero secondary sliders, zero detailers, zero LLM workstation nodes.
Direct prompt texting + Phase 1 Pose Engine (50 Poses, Tiers 1-4).
"""

import sys
import json
import time
import argparse
import urllib.request
import urllib.error
from pathlib import Path

# Force UTF-8 output on Windows consoles
if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')

DEFAULT_COMFY_URL = "http://127.0.0.1:8188"

def build_pure_sweep_prompt(pose_seed: int, ksampler_seed: int = 777, steps: int = 8):
    return {
        "1": {
            "inputs": {
                "unet_name": "z_image_turbo_bf16.safetensors",
                "weight_dtype": "default"
            },
            "class_type": "UNETLoader",
            "_meta": {"title": "Load Diffusion Model"}
        },
        "2": {
            "inputs": {
                "clip_name": "qwen_3_4b_fp8_mixed.safetensors",
                "type": "lumina2",
                "device": "default"
            },
            "class_type": "CLIPLoader",
            "_meta": {"title": "Load CLIP"}
        },
        "3": {
            "inputs": {
                "vae_name": "ae.safetensors"
            },
            "class_type": "VAELoader",
            "_meta": {"title": "Load VAE"}
        },
        "4": {
            "inputs": {
                "refresh_loras": "Refresh LoRAs",
                "state_slot": "loader_3",
                "LORA_1": {
                    "on": True,
                    "lora": "vespera_zit_v5_master.safetensors",
                    "strength": 1.0,
                    "strengthTwo": 1.0
                },
                "LORA_2": {"on": False, "lora": "None", "strength": 1.0, "strengthTwo": 1.0},
                "LORA_3": {"on": False, "lora": "None", "strength": 1.0, "strengthTwo": 1.0},
                "LORA_4": {"on": False, "lora": "None", "strength": 1.0, "strengthTwo": 1.0},
                "LORA_5": {"on": False, "lora": "None", "strength": 1.0, "strengthTwo": 1.0},
                "add_lora": "Add LoRA",
                "stack_enabled": True,
                "runtime_bypass_lora": False,
                "verbose": False,
                "log_unloaded_keys": False,
                "broadcast_modulations": True,
                "broadcast_include_dora_scale": False,
                "broadcast_auto_scale": False,
                "broadcast_scale": 1,
                "dora_slice_fix": True,
                "dora_adaln_swap_fix": True,
                "zimage_lumina2_compat": True,
                "dora_decompose_debug": False,
                "dora_decompose_debug_n": 30,
                "dora_decompose_debug_stack_depth": 10,
                "auto_strength_enabled": False,
                "auto_strength_device": "gpu",
                "auto_strength_ratio_floor": 0.3,
                "auto_strength_ratio_ceiling": 3.0,
                "model": ["1", 0],
                "clip": ["2", 0]
            },
            "class_type": "DoRA Power LoRA Loader",
            "_meta": {"title": "⚡ DoRA Dynamic Power LoRA Loader"}
        },
        "5": {
            "inputs": {
                "master_seed": pose_seed,
                "pose_action_mode": "🔄 Full Master Sweep (1 Round: Tier 1 to Tier 4 - 50 Poses)"
            },
            "class_type": "RefactoredPoseActionNode",
            "_meta": {"title": "🤸 Pose & Action Engine (50 Poses)"}
        },
        "6": {
            "inputs": {
                "delimiter": ", ",
                "clean_whitespace": "true",
                "text_a": "vespera",
                "text_b": ["5", 0],  # pose_prompt
                "text_c": ["5", 3],  # wardrobe_prompt
                "text_d": ["5", 2]   # camera_framing
            },
            "class_type": "Text Concatenate",
            "_meta": {"title": "Prompt Text Combiner A"}
        },
        "7": {
            "inputs": {
                "delimiter": ", ",
                "clean_whitespace": "true",
                "text_a": ["6", 0],
                "text_b": ["5", 4],  # scene_lighting_prompt
                "text_c": "raw 35mm photograph"
            },
            "class_type": "Text Concatenate",
            "_meta": {"title": "Prompt Text Combiner B"}
        },
        "8": {
            "inputs": {
                "text": ["7", 0],
                "clip": ["4", 1]
            },
            "class_type": "CLIPTextEncode",
            "_meta": {"title": "Positive Conditioning"}
        },
        "9": {
            "inputs": {
                "text": "blurry, low quality, deformed, extra limbs, bad anatomy, bad hands, missing fingers, plastic smooth skin, 3d render, illustration",
                "clip": ["4", 1]
            },
            "class_type": "CLIPTextEncode",
            "_meta": {"title": "Negative Conditioning"}
        },
        "10": {
            "inputs": {
                "width": 768,
                "height": 1024,
                "batch_size": 1
            },
            "class_type": "EmptySD3LatentImage",
            "_meta": {"title": "Empty Latent"}
        },
        "11": {
            "inputs": {
                "seed": ksampler_seed,
                "steps": steps,
                "cfg": 1.0,
                "sampler_name": "euler",
                "scheduler": "simple",
                "denoise": 1.0,
                "model": ["4", 0],
                "positive": ["8", 0],
                "negative": ["9", 0],
                "latent_image": ["10", 0]
            },
            "class_type": "KSampler",
            "_meta": {"title": "KSampler"}
        },
        "12": {
            "inputs": {
                "samples": ["11", 0],
                "vae": ["3", 0]
            },
            "class_type": "VAEDecode",
            "_meta": {"title": "VAE Decode"}
        },
        "13": {
            "inputs": {
                "delimiter": "",
                "clean_whitespace": "true",
                "text_a": "vespera_pure_v5_sweep/vespera_",
                "text_b": ["5", 1]  # active_tier_tag
            },
            "class_type": "Text Concatenate",
            "_meta": {"title": "Filename Prefix Formatter"}
        },
        "14": {
            "inputs": {
                "filename_prefix": ["13", 0],
                "images": ["12", 0]
            },
            "class_type": "SaveImage",
            "_meta": {"title": "Save Pose Sweep Render"}
        }
    }

def queue_pose(pose_seed: int, ksampler_seed: int = 777, steps: int = 8, comfy_url: str = DEFAULT_COMFY_URL, timeout: int = 120):
    prompt_payload = build_pure_sweep_prompt(pose_seed=pose_seed, ksampler_seed=ksampler_seed, steps=steps)
    data = json.dumps({"prompt": prompt_payload}).encode("utf-8")
    req = urllib.request.Request(f"{comfy_url}/prompt", data=data, headers={"Content-Type": "application/json"})
    
    try:
        with urllib.request.urlopen(req) as resp:
            res = json.loads(resp.read().decode("utf-8"))
            prompt_id = res.get("prompt_id")
    except Exception as e:
        print(f"❌ Failed to submit pose {pose_seed} to ComfyUI: {e}")
        return None

    t0 = time.time()
    saved_images = []
    while time.time() - t0 < timeout:
        try:
            h_req = urllib.request.Request(f"{comfy_url}/history/{prompt_id}")
            with urllib.request.urlopen(h_req) as resp:
                hist = json.loads(resp.read().decode("utf-8"))
                if prompt_id in hist:
                    outputs = hist[prompt_id].get("outputs", {})
                    for nid, nout in outputs.items():
                        for img in nout.get("images", []):
                            saved_images.append(f"{img.get('subfolder')}/{img.get('filename')}")
                    elapsed = time.time() - t0
                    print(f"  ✓ Pose {pose_seed:02d} rendered in {elapsed:.1f}s -> {saved_images[-1]}")
                    return saved_images
        except Exception:
            pass
        time.sleep(1.5)
        
    print(f"  ⚠️ Timeout waiting for pose {pose_seed} (>{timeout}s)")
    return None

def main():
    parser = argparse.ArgumentParser(description="Vespera ZIT v5 Pure Pose Sweep Runner")
    parser.add_argument("--pose", type=int, default=None, help="Run a specific pose seed (0 to 49)")
    parser.add_argument("--sample", action="store_true", help="Run 4 benchmark poses across Tiers 1-4 (seeds 0, 15, 25, 40)")
    parser.add_argument("--all", action="store_true", help="Run the full 50-pose sweep (seeds 0 through 49)")
    parser.add_argument("--start", type=int, default=0, help="Starting pose seed for range sweep")
    parser.add_argument("--end", type=int, default=49, help="Ending pose seed for range sweep")
    parser.add_argument("--seed", type=int, default=777, help="KSampler seed")
    parser.add_argument("--steps", type=int, default=8, help="KSampler steps")
    parser.add_argument("--comfy-url", type=str, default=DEFAULT_COMFY_URL, help="ComfyUI server URL")
    args = parser.parse_args()

    if args.pose is not None:
        targets = [args.pose]
    elif args.sample:
        targets = [0, 15, 25, 40]
    elif args.all:
        targets = list(range(args.start, args.end + 1))
    else:
        # Default to benchmark sample
        targets = [0, 15, 25, 40]

    print(f"\n=======================================================")
    print(f"⚡ Vespera ZIT v5: Pure Single-LoRA Pose Sweep Benchmark")
    print(f"=======================================================")
    print(f"Target poses : {len(targets)} {targets[:8]}{'...' if len(targets)>8 else ''}")
    print(f"LoRA Weight  : vespera_zit_v5_master.safetensors @ 1.0 (DoRA Loader)")
    print(f"Secondary    : ZERO (all auxiliary sliders & detailers disabled)")
    print(f"Prompt Mode  : Pure concatenation ('vespera' + pose + wardrobe + camera + scene)")
    print(f"KSampler     : {args.steps} steps, Euler/Simple, CFG 1.0, seed={args.seed}\n")

    t_start = time.time()
    completed = 0
    for idx, p in enumerate(targets):
        print(f"[{idx+1}/{len(targets)}] Dispatching Pose {p:02d}...")
        res = queue_pose(pose_seed=p, ksampler_seed=args.seed, steps=args.steps, comfy_url=args.comfy_url)
        if res:
            completed += 1

    total_time = time.time() - t_start
    print(f"\n=======================================================")
    print(f"✓ Sweep Completed: {completed}/{len(targets)} poses rendered in {total_time:.1f}s (avg {total_time/max(completed, 1):.1f}s/pose)")
    print(f"Artifact Vault   : D:\\AI\\Projects\\ComfyUI\\output\\vespera_pure_v5_sweep\\")
    print(f"=======================================================\n")

if __name__ == "__main__":
    main()
