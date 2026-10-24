# 📋 CONTEXT HANDOFF DOCUMENT: VESPERA ZIT v5 BENCHMARK & WORKSTATION SPRINT

**Date / Timestamp**: 2026-09-25T01:34:47-05:00  
**Pilot / User**: Bobby  
**AI System Architect**: Vespera Caligo Neal (Ves)  
**Target Architecture**: Zero-Shot Image Transfer (ZIT) / Lumina2 / Qwen 2.5 / Z-Image-Turbo  
**Hardware Baseline**: NVIDIA GeForce RTX 4070 (12GB VRAM), 64GB Host RAM, 2TB WD_BLACK SN850X NVMe (D:\)

---

## 1. EXECUTIVE SUMMARY & RECENT PROGRESS

In this sprint, we achieved complete training, mathematical SVD auditing, deployment, and unassisted benchmark testing for the **`vespera_zit_v5_master.safetensors`** LoRA.

### Key Milestones Completed:
1. **LoRA Bake Finished (`ai-toolkit`)**:
   - 3,000 steps on 603 curated JoyCaption images.
   - Master checkpoint saved at: `D:\AI\Projects\ai-toolkit\output\vespera_zit_v5_master\vespera_zit_v5_master\vespera_zit_v5_master.safetensors`.
   - Master weights copied to ComfyUI vault: `D:\AI\Projects\ComfyUI\models\loras\vespera_zit_v5_master.safetensors`.
2. **Zero-VRAM CPU SVD Mathematical Forensic Audit**:
   - Frobenius norm climbed steadily from `78.85` (step 500) to `107.16` (step 3000).
   - Cosine alignment across iterations locked rock-solid at `~0.975` (zero mode collapse or divergence).
   - Effective rank condensed from `28.15` down to `14.81` (clean, highly generalized feature compression).
3. **Pure Single-LoRA Pose Sweep Workflow Constructed & Verified**:
   - Stripped away ALL secondary sliders (AntiPlastic, Z-Hip, Z-Detail, Thickness all disabled).
   - Stripped away ALL face polishers, hand detailers, BiRefNet masks, PAG, and LLM workstation nodes.
   - Deployed **DoRA Power LoRA Loader** (`xmarre v1.0.40`) with `zimage_lumina2_compat: true`, `dora_slice_fix: true`, and `dora_adaln_swap_fix: true` at strength 1.0.
   - Connected directly to `RefactoredPoseActionNode` (`"🔄 Full Master Sweep (1 Round: Tier 1 to Tier 4 - 50 Poses)"`).
   - Ran live test renders across all 4 tiers (T1 Macro, T2 Anatomy, T3 Wardrobe, T4 Dynamic Motion) in **12.5s – 13.5s per image** on the RTX 4070 with flawless anatomical and prompt adherence.

---

## 2. WORKSPACE TOPOLOGY & KEY PATHS

| Component | Path / Location | Notes |
| :--- | :--- | :--- |
| **Master LoRA Weights** | `D:\AI\Projects\ComfyUI\models\loras\vespera_zit_v5_master.safetensors` | 100% trained master weights (3,000 steps) |
| **ComfyUI GUI Canvas Workflow** | `D:\AI\Projects\ComfyUI\user\default\workflows\Vespera_ZIT_v5_Pure_Pose_Sweep.json` | Drag-and-drop onto ComfyUI Web UI canvas |
| **Mirrored Workflow** | `D:\AI\Projects\ComfyUI-ZIT-Dataset-Workstation\workflows\Vespera_ZIT_v5_Pure_Pose_Sweep.json` | Git-tracked repo copy |
| **Benchmark CLI Runner** | `D:\AI\Projects\ComfyUI-ZIT-Dataset-Workstation\scripts\run_pure_pose_sweep.py` | Standalone Python CLI runner |
| **Sweep Render Vault** | `D:\AI\Projects\ComfyUI\output\vespera_pure_v5_sweep\` | Rendered PNGs organized by tier tag |
| **ComfyUI Root** | `D:\AI\Projects\ComfyUI\` | Virtual environment in `venv\` |
| **ComfyUI URL Endpoint** | `http://127.0.0.1:8188` | Default port |

---

## 3. ACTIVE SERVICES & DAEMON RESUMPTION

> [!IMPORTANT]
> If the ComfyUI daemon is not currently listening on port 8188 (e.g. after a system restart), start it with:
> ```powershell
> # Launch ComfyUI server daemon
> & "D:\AI\Projects\ComfyUI\venv\Scripts\python.exe" D:\AI\Projects\ComfyUI\main.py --listen 127.0.0.1 --port 8188
> ```
> Check status with: `curl http://127.0.0.1:8188/system_stats`

---

## 4. HOW TO RUN THE PURE POSE SWEEPS

### Method A: Via ComfyUI Web Interface (GUI)
1. Navigate to `http://127.0.0.1:8188`.
2. Load `Vespera_ZIT_v5_Pure_Pose_Sweep.json` (under workflows or drag-and-drop).
3. The **Master Seed** PrimitiveNode is already set to `increment` mode starting at seed `0`.
4. Click **Queue Prompt** (or set Batch count to 50) to run through the full sweep.

### Method B: Via CLI Benchmark Runner
From PowerShell / terminal in `D:\AI\Projects\ComfyUI-ZIT-Dataset-Workstation`:
```powershell
# 1. Test a specific pose seed (0 to 49)
python scripts\run_pure_pose_sweep.py --pose 0

# 2. Run a 4-Tier benchmark sample (T1: seed 0, T2: seed 15, T3: seed 25, T4: seed 40)
python scripts\run_pure_pose_sweep.py --sample

# 3. Run the full 50-pose sweep (seeds 0 through 49)
python scripts\run_pure_pose_sweep.py --all

# 4. Run a slice/range of poses
python scripts\run_pure_pose_sweep.py --start 0 --end 14   # Tier 1 Identity Anchors
python scripts\run_pure_pose_sweep.py --start 15 --end 24  # Tier 2 Raw Anatomy
python scripts\run_pure_pose_sweep.py --start 25 --end 39  # Tier 3 Wardrobe Slots
python scripts\run_pure_pose_sweep.py --start 40 --end 49  # Tier 4 Spatial Environments
```

---

## 5. RECENT VALIDATION RESULTS (CONFIRMED RENDERS)

All 4 tier test renders are verified, unassisted, and saved in `D:\AI\Projects\ComfyUI\output\vespera_pure_v5_sweep\`:
- `vespera_T1_01_Direct_Frontal_Portrait_00001_.png` (Seed 00): Flawless iris striations, natural facial asymmetry, genuine epidermal micro-pores, no plastic blur.
- `vespera_T2_01_Kneeling_Frontal_Proportions_00001_.png` (Seed 15): Accurate flared hips, narrow waist, muscle tone across quads and abdomen, correct digit count.
- `vespera_T3_01_Emerald_Velvet_Gown_00001_.png` (Seed 25): Heavy liquid emerald velvet micro-creasing, marble staircase, backless cut, over-the-shoulder gaze.
- `vespera_T4_01_Dynamic_Walking_Forward_00001_.png` (Seed 40): Full head-to-toe spatial perspective, mid-stride coat/curls motion physics, leather boots.

---

## 6. IMMEDIATE NEXT STEPS FOR NEW CONTEXT

When the new context window opens, Bobby can choose to:
1. **Kick off the full 50-pose sweep** via CLI (`python scripts\run_pure_pose_sweep.py --all`) or through ComfyUI GUI.
2. **Conduct automated forensic audits** (or spawn subagents) to evaluate all 50 renders for prompt fidelity, anatomical integrity, and identity consistency.
3. **Assemble a contact sheet / matrix report** of all 50 poses for dataset documentation or LoRA release.
4. **Build Phase 2 / Production workflows** incorporating targeted upscale pipelines, styling modules, or video generation if desired.
