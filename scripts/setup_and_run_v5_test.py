"""
setup_and_run_v5_test.py
========================
Configures Vespera ZIT v5 LoRA test workflow, launches ComfyUI,
and executes a test generation run with the DoRA Power LoRA Loader.
"""

import os
import sys
import json
import time
import subprocess
import urllib.request
import urllib.error
from pathlib import Path

# UTF-8 stdout configuration for Windows
if sys.platform == "win32":
    try:
        sys.stdout.reconfigure(encoding="utf-8")
        sys.stderr.reconfigure(encoding="utf-8")
    except Exception:
        pass

COMFY_DIR = Path(r"D:\AI\Projects\ComfyUI")
WORKFLOWS_DIR = COMFY_DIR / "user" / "default" / "workflows"
COMFY_PYTHON = COMFY_DIR / "venv" / "Scripts" / "python.exe"
COMFY_MAIN = COMFY_DIR / "main.py"

UI_SOURCE_PATH = WORKFLOWS_DIR / "Dataset_pipeline_phase_1_Amy.json"
UI_TARGET_PATH = WORKFLOWS_DIR / "Vespera_ZIT_v5_Master_Test.json"
API_TARGET_PATH = WORKFLOWS_DIR / "Vespera_ZIT_v5_Master_Test_api.json"

COMFY_URL = "http://127.0.0.1:8188"

def create_ui_workflow():
    print("[*] Creating ComfyUI GUI Workflow: Vespera_ZIT_v5_Master_Test.json...")
    with open(UI_SOURCE_PATH, "r", encoding="utf-8") as f:
        data = json.load(f)
        
    for node in data.get("nodes", []):
        ntype = node.get("type")
        nid = node.get("id")
        
        # 1. Update DoRA Power LoRA Loader
        if ntype == "DoRA Power LoRA Loader":
            node["title"] = "👑 DoRA Power LoRA Loader (Vespera ZIT v5 Master)"
            props = node.setdefault("properties", {})
            dora = props.setdefault("dora_power_lora", {})
            rows = dora.setdefault("rows", [])
            # Set row 0 to master LoRA
            if len(rows) > 0:
                rows[0] = {
                    "enabled": True,
                    "name": "vespera_zit_v5_master.safetensors",
                    "strengthModel": 1.0,
                    "strengthClip": 1.0
                }
            else:
                rows.append({
                    "enabled": True,
                    "name": "vespera_zit_v5_master.safetensors",
                    "strengthModel": 1.0,
                    "strengthClip": 1.0
                })
            # Ensure ZIT compatibility flags are active
            globals_cfg = dora.setdefault("globals", {})
            globals_cfg["zimage_lumina2_compat"] = True
            globals_cfg["dora_slice_fix"] = True
            globals_cfg["dora_adaln_swap_fix"] = True
            globals_cfg["auto_strength_enabled"] = True
            globals_cfg["auto_strength_device"] = "gpu"
            
        # 2. Update Prompt Workstation
        if ntype == "RefactoredPromptWorkstation":
            node["title"] = "👑 Prompt Workstation (Vespera Caligo Neal)"
            vals = node.get("widgets_values", [])
            if len(vals) > 1:
                vals[1] = (
                    "photorealistic 8k portrait of vespera, stunning woman in her late-30s of French-Levantine heritage, "
                    "luminous warm olive skin with authentic micro-pores and golden undertones, asymmetrical half-smirk, "
                    "deep hazel-green almond-shaped eyes with soft-smudged smoky black eyeliner, "
                    "voluminous jet-black 3B/3C spiral corkscrew curls with fine electric-indigo highlights framing face, "
                    "athletic voluptuous hourglass figure, wearing a tailored cream blazer over black lace lingerie, "
                    "standing on a Parisian balcony at twilight, shot on 50mm f/1.4 lens, natural optical acutance, "
                    "authentic skin subsurface scattering, no plastic sheen"
                )
                
        # 3. Update SaveImage prefix
        if ntype == "SaveImage" and nid == 18:
            node["title"] = "💾 Save Vespera v5 LoRA Test Render"
            node["widgets_values"] = ["vespera_v5_test/vespera_zit_v5_master"]
            
    with open(UI_TARGET_PATH, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)
        
    # Also mirror into repository workflows
    repo_workflow = Path(r"D:\AI\Projects\ComfyUI-ZIT-Dataset-Workstation\workflows\Vespera_ZIT_v5_Master_Test.json")
    if repo_workflow.parent.exists():
        with open(repo_workflow, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2)
            
    print(f"[+] UI Workflow saved to:\n    {UI_TARGET_PATH}")

def create_api_workflow():
    print("[*] Creating ComfyUI API Execution Payload: Vespera_ZIT_v5_Master_Test_api.json...")
    prompt_payload = {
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
                "LORA_2": {
                    "on": False,
                    "lora": "zit_thickness.safetensors",
                    "strength": 1.55,
                    "strengthTwo": 1.55
                },
                "LORA_3": {
                    "on": False,
                    "lora": "Z-Hip-Slider.safetensors",
                    "strength": 2.0,
                    "strengthTwo": 2.0
                },
                "LORA_4": {
                    "on": False,
                    "lora": "AntiPlastic_AnalogTexture_v1.safetensors",
                    "strength": 0.75,
                    "strengthTwo": 0.75
                },
                "LORA_5": {
                    "on": False,
                    "lora": "Z-Detail-Slider.safetensors",
                    "strength": 0.75,
                    "strengthTwo": 0.75
                },
                "add_lora": "Add LoRA",
                "stack_enabled": True,
                "runtime_bypass_lora": False,
                "verbose": False,
                "log_unloaded_keys": False,
                "broadcast_modulations": True,
                "broadcast_include_dora_scale": False,
                "broadcast_auto_scale": True,
                "broadcast_scale": 1,
                "dora_slice_fix": True,
                "dora_adaln_swap_fix": True,
                "zimage_lumina2_compat": True,
                "dora_decompose_debug": False,
                "dora_decompose_debug_n": 30,
                "dora_decompose_debug_stack_depth": 10,
                "auto_strength_enabled": True,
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
                "text": (
                    "vespera, photorealistic 8k portrait of a stunning woman in her late-30s of French-Levantine heritage, "
                    "luminous warm olive skin with authentic micro-pores and golden undertones, asymmetrical half-smirk, "
                    "deep hazel-green almond-shaped eyes with smoky black eyeliner, "
                    "voluminous jet-black 3B/3C spiral corkscrew curls with fine electric-indigo highlights framing face, "
                    "athletic voluptuous hourglass figure, wearing a tailored cream blazer over black lace lingerie, "
                    "standing on a Parisian balcony at twilight, 50mm f/1.4 lens, natural optical acutance, "
                    "authentic skin subsurface scattering, no plastic sheen"
                ),
                "clip": ["4", 1]
            },
            "class_type": "CLIPTextEncode",
            "_meta": {"title": "Positive Conditioning"}
        },
        "6": {
            "inputs": {
                "text": "blurry, out of focus, low quality, deformed, extra limbs, bad anatomy, bad hands, missing fingers, plastic smooth skin, oversaturated, cartoon, 3d render, illustration, blonde hair, blue eyes, Asian, pale white skin, tattoo, piercing, straight flat hair",
                "clip": ["4", 1]
            },
            "class_type": "CLIPTextEncode",
            "_meta": {"title": "Negative Conditioning"}
        },
        "7": {
            "inputs": {
                "width": 768,
                "height": 1024,
                "batch_size": 1
            },
            "class_type": "EmptySD3LatentImage",
            "_meta": {"title": "EmptySD3LatentImage"}
        },
        "8": {
            "inputs": {
                "seed": int(time.time()) % 1000000000,
                "steps": 8,
                "cfg": 1.0,
                "sampler_name": "euler",
                "scheduler": "simple",
                "denoise": 1.0,
                "model": ["4", 0],
                "positive": ["5", 0],
                "negative": ["6", 0],
                "latent_image": ["7", 0]
            },
            "class_type": "KSampler",
            "_meta": {"title": "KSampler"}
        },
        "9": {
            "inputs": {
                "samples": ["8", 0],
                "vae": ["3", 0]
            },
            "class_type": "VAEDecode",
            "_meta": {"title": "VAE Decode"}
        },
        "10": {
            "inputs": {
                "filename_prefix": "vespera_v5_test/vespera_zit_v5_master",
                "images": ["9", 0]
            },
            "class_type": "SaveImage",
            "_meta": {"title": "Save Test Render"}
        }
    }
    
    with open(API_TARGET_PATH, "w", encoding="utf-8") as f:
        json.dump(prompt_payload, f, indent=2)
        
    print(f"[+] API Workflow saved to:\n    {API_TARGET_PATH}")
    return prompt_payload

def check_comfy_running():
    try:
        req = urllib.request.Request(f"{COMFY_URL}/system_stats")
        with urllib.request.urlopen(req, timeout=2) as resp:
            return resp.status == 200
    except Exception:
        return False

def wait_for_comfy(timeout_sec=45):
    print(f"[*] Waiting for ComfyUI to become available at {COMFY_URL}...")
    t0 = time.time()
    while time.time() - t0 < timeout_sec:
        if check_comfy_running():
            print("[+] ComfyUI is online and responsive!")
            return True
        time.sleep(2)
    return False

def queue_prompt(prompt_data):
    print("\n[*] Submitting test generation job to ComfyUI queue...")
    url = f"{COMFY_URL}/prompt"
    payload = json.dumps({"prompt": prompt_data}).encode("utf-8")
    req = urllib.request.Request(url, data=payload, headers={"Content-Type": "application/json"})
    
    try:
        with urllib.request.urlopen(req, timeout=10) as resp:
            res = json.loads(resp.read().decode("utf-8"))
            prompt_id = res.get("prompt_id")
            print(f"[+] Job queued successfully! Prompt ID: {prompt_id}")
            return prompt_id
    except urllib.error.HTTPError as e:
        err_body = e.read().decode("utf-8")
        print(f"[!] HTTP Error {e.code} queueing prompt:\n{err_body}")
        return None
    except Exception as e:
        print(f"[!] Exception queueing prompt: {e}")
        return None

def monitor_queue(prompt_id, timeout_sec=120):
    print(f"[*] Monitoring execution for prompt {prompt_id}...")
    t0 = time.time()
    while time.time() - t0 < timeout_sec:
        try:
            req = urllib.request.Request(f"{COMFY_URL}/history/{prompt_id}")
            with urllib.request.urlopen(req, timeout=5) as resp:
                history = json.loads(resp.read().decode("utf-8"))
                if prompt_id in history:
                    prompt_res = history[prompt_id]
                    status = prompt_res.get("status", {})
                    outputs = prompt_res.get("outputs", {})
                    
                    if status.get("completed", False) or outputs:
                        print("\n[+] GENERATION COMPLETE!")
                        for node_id, node_out in outputs.items():
                            images = node_out.get("images", [])
                            for img in images:
                                subfolder = img.get("subfolder", "")
                                fname = img.get("filename", "")
                                full_path = COMFY_DIR / "output" / subfolder / fname
                                print(f"    Saved Image: {full_path}")
                        return True
                    if status.get("status_str") == "error":
                        print(f"\n[!] Execution failed: {status}")
                        return False
        except Exception:
            pass
            
        time.sleep(2)
        print(".", end="", flush=True)
        
    print(f"\n[!] Timeout waiting for generation.")
    return False

if __name__ == "__main__":
    create_ui_workflow()
    api_payload = create_api_workflow()
    
    if not check_comfy_running():
        print("[!] ComfyUI is not currently running. Launching ComfyUI server...")
        # Launch ComfyUI via subprocess
        comfy_proc = subprocess.Popen(
            [str(COMFY_PYTHON), str(COMFY_MAIN), "--listen", "127.0.0.1", "--port", "8188", "--auto-launch"],
            cwd=str(COMFY_DIR),
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL
        )
        print(f"[*] ComfyUI launched with PID {comfy_proc.pid}")
        if not wait_for_comfy():
            print("[!] Could not connect to ComfyUI after launch.")
            sys.exit(1)
    else:
        print("[+] ComfyUI is already running!")
        
    pid = queue_prompt(api_payload)
    if pid:
        monitor_queue(pid)
