# Evolution Chronicle — ComfyUI ZIT Dataset Workstation

> **Scope**: Chronological engineering record of `ComfyUI-ZIT-Dataset-Workstation` (`ComfyUI-Vespera-ZIT` v2.0.0) from initial commit (`2026-08-20`) through Phase 1 (`v1.0.0-phase1`), the **Phase 2 Gold Master (`3500`-step)** milestone, and **v2.0.0 public release hardening** (`2026-12-05`).

---

## Timeline of Major Milestones

| Date | Commit / Artifact | Milestone | Architectural Impact |
| :--- | :--- | :--- | :--- |
| **2026-08-20** | `59d33f9` | Initial Commit (v1.0 Monolith) | Seeded the original 4-tier (50-image) prompt generator (`zit_nodes.py`) and legacy refactored nodes (`PromptWorkstation`, `PoseActionNode`, `WardrobeNode`, `SceneLightingNode`). |
| **2026-08-25** | `8a5d10e`, `2744b64` | Scene & Wardrobe Vaults | Extracted static prompt strings into JSON vaults, establishing deterministic zero-VRAM (Video Random Access Memory) data-driven prompting. |
| **2026-09-23** | `b148ba7` | 2,000+ Sweep Matrix & Resilient VRAM Management | Expanded pose coverage to a multi-round matrix, decoupled lighting modulations, and introduced VRAM-safe Ollama synthesis (`keep_alive=0` auto-purge). |
| **2026-10-24** | `1b338e1` | v2.0 Modular Core Overhaul | Decomposed the legacy monolith into fault-isolated v2.0 core nodes (`__init__.py`) while retaining backward-compatible legacy wrappers so existing canvases never broke. |
| **2026-11-08** | `9e0deb3`, `0520267` | Dual-Channel Compiler & Tier 5 Expansion | Added `ZITPromptCaptionCompilerNode` to separate inference prompts from LoRA (Low-Rank Adaptation) training captions, and expanded the matrix to 5 tiers / 65 slots (`2,275` authored poses across 35 rounds). |
| **2026-11-17** | `581a259` | Batch Orchestration, Unified Recipes & 450-Dataset Studio | Unified the Phase 1 LoRA stack (`data/tier_lora_recipes_phase1.json`), expanded FastAPI (Fast Application Programming Interface) curation studios, and added deficit-based ComfyUI dispatch. |
| **2026-11-26** | `8bbf5d3` (`v1.0.0-phase1`) | Phase 1 Production Release & 4-Doc Suite | Added `ZITPromptOverrideSwitchNode`, Cosplay Studio (9 universes / 59 scenes), Wave 01 Experimental LoRA Audit Ledger, T3/T4 sanitization, `comfyui-node-craft` skill, and initial `.gitignore` runtime scrubbing. |
| **2026-11-27** | `0967c54`, `542dd5a`, `0f61381`, `fafa172`, `4ac0daa`, `9312ea0`, `da504de` | Phase 2 Calibration, InsightFace BioSim Gate & Studio UX Overhaul | Enforced 4-gate vault hygiene, retired legacy `:8885` studio into `tools/curation/archive/`, wired `InsightFace buffalo_l` centroid scoring into `ZITBiometricCullingGateNode`, added Calibration Lab + pinned Reference Inspector (`6-Panel`/`Face`/`Body`) + UX telemetry, and promoted the winning Phase 2 stack. |
| **2026-12-05** | `c96530f` & `v2.0.0` Release Hardening | Phase 2 `3500`-Step Gold Master & Public Portability Release | Shipped `vespera_zit_phase2_h100_cont.safetensors` solo workflows/recipes (`0.7379` BioSim / `274.6` face sharpness), hardened T1/T3/T4 wardrobe/crop sanitization, added Ollama Visual QA + Auto-QA + Collapsible Cockpit + Fast Triage (`K`/`L`/`X`), implemented `zit_paths.py` + `zit_content_packs.py` (SFW-by-default core), and scrubbed public repo hygiene across 8 flagship workflows. |

---

## Phase 1 Engineering Breakthroughs

### 1. From Monolithic Prompting to a Modular 8-Node Core
Early v1.0 iterations concentrated character traits, pose selection, wardrobe, and scene assembly inside monolithic nodes. During the v2.0 overhaul (`__init__.py`), the pipeline was factored into single-responsibility nodes:
- **Path & Phase Control**: `ZITOutputPathNode` (removes hardcoded paths from downstream nodes) and `CurationPhaseSelector` (emits `PHASE_CONFIG` for Phase 1/2/3).
- **Identity & Matrix**: `ZITCharacterProfileNode` (loads `data/characters/*.json` and emits `CHARACTER_PROFILE`) and `ZITMatrixSequencerNode` (cycles 65 slots × 35 rounds = `2,275` unique poses in `data/zit_matrix_poses_2275.json`, plus 9 Cosplay Studio universes).
- **Compilation & Routing**: `ZITPromptCaptionCompilerNode` (dual-channel diffusion prompt + `.txt` training caption), `ZITPromptOverrideSwitchNode` (Auto vs. Custom prompt switch without canvas rewiring), and `ZITHyperLoRALoader` (tiered/unified LoRA patching with Anti-Burn weight normalization and live LiteGraph UI in `web/tier_lora_router_ui.js`).
- **Quality Gate**: `ZITBiometricCullingGateNode` (Laplacian variance dermal pore acutance + inner-crop skin Red/Green ratio guard, writing `.png`, face crop, `.txt`, and `.meta.json`).

### 2. Dual-Channel Prompt/Caption Dissociation
A recurring failure mode in character LoRA training is **invariant leakage**: describing permanent identity traits (eye color, bone structure, hair curl pattern, waist-to-hip proportions) inside `.txt` training captions causes the model to attribute those traits to text tokens rather than the trigger word (`vespera`).
- **Solution**: `ZITPromptCaptionCompilerNode` compiles two distinct strings from the same `CHARACTER_PROFILE` and `MATRIX_SLOT_PAYLOAD`:
  1. `positive_prompt` (full biometric injection in Phase 1; trigger-first in Phase 2/3), and
  2. `training_caption_txt` (starts with `vespera`, then runs regex stripping from `invariant_strip_regex` so only *variable* traits—pose, expression, wardrobe, lighting, environment—remain).
- **Post-Curation Captioning**: For final staged datasets, `scripts/run_joycaption_folder.py` runs JoyCaption Beta One (`fancyfeast/llama-joycaption-beta-one-hf-llava`, 4-bit NF4) with native unchangeable-attribute exclusion plus grammar-safe regex sanitization.

### 3. Unified Phase 1 LoRA Stack for Cross-Tier Parity
Earlier multi-tier experiments used divergent LoRA stacks per tier (`T1`–`T5`), which introduced subtle facial and dermal drift between macro portraits (`T1`) and full-body/spatial frames (`T4`).
- **Solution**: `data/tier_lora_recipes_phase1.json` initially converged on a single locked 4-LoRA **Unified Global Master Stack** (`cumulative model weight = 1.55`) for Phase 1 foundation dataset generation (`fresh_250` -> `vespera_zit_fresh250_6000ada_v4.safetensors`), before Phase 2 Calibration Lab promoted the `v4_3000` + 3-modifier stack (`cumulative model weight = 1.83`) used to train the Phase 2 Gold Master.

### 4. Visual QA Discipline & Experimental LoRA Auditing
Wave 01 visual review of experimental Z-Image-Turbo (ZIT) LoRAs uncovered severe identity drift, hair-length truncation, and anatomical/prop mutations when unvetted style LoRAs were stacked.
- **Solution**: Established `data/experimental_lora_audit.json` as a persistent QA ledger. Three experimental LoRAs (`Experimental-Another_Earth.safetensors`, `Experimental-Daniel_Hahn_Style.safetensors`, `Experimental-Midjourney_Aesthetic.safetensors`) were formally blacklisted at `0%` pass rate, preventing regression in Cosplay Pro and StressTest workflows.

---

## Phase 2 Gold Master (`3500`-Step `0.7379` BioSim / `274.6` Face Sharpness)

Phase 2 transitioned the workstation from **description-driven generation** (Phase 1) to **identity-anchored refinement and quantitative biometric gating**:

1. **Quantitative `InsightFace buffalo_l` Gate**: `ZITBiometricCullingGateNode` (`0f61381`, `da504de`) was upgraded to compute CPU-bound `InsightFace buffalo_l` embeddings (`CPUExecutionProvider`, keeping GPU VRAM free for diffusion) and score cosine similarity against a cached Golden Anchor centroid (`golden_anchor_dir`). Tier- and angle-aware thresholds (`0.65` strict frontal `T1`/`T2`, `0.55` for `T1`/`T2` profile slots `5–6`, and `0.58` for `T3`–`T5`) prevent false rejections on wide spatial shots while catching identity drift early.
2. **Calibration Lab & Stack Promotion**: Using the `:8886` Studio Calibration Lab (`/api/calibration/*`), `vespera_zit_fresh250_6000ada_v4.safetensors` (`1.0`) paired with `Body-Skinny_Voluptuous_Slider` (`0.35`), `Realism-Rebel_Authentic` (`0.24`), and `Detailer-Detail_Daemon` (`0.24`) won cross-tier parity scoring and was promoted into `data/tier_lora_recipes_phase1.json` and `data/dataset_450_recipes.json`.
3. **Phase 2 Gold Master Convergence (`3500` Steps)**: Continuing training on the curated Phase 2 dataset produced `vespera_zit_phase2_h100_cont.safetensors` at **`3500` steps**, achieving **`0.7379` InsightFace BioSim** and **`274.6` face sharpness** (Laplacian variance dermal acutance, more than `3×` the `85.0` gate floor).
4. **Solo Recipes & Dedicated Workflows**: Because the `3500`-step checkpoint internalized skin micro-texture, curl geometry, and body proportions directly into the identity LoRA, secondary proportion/realism sliders were no longer needed during inference. Three streamlined solo workflows (`Vespera_Phase2_3500_Solo_Minimal.json`, `Vespera_Phase2_3500_Solo_HyperStudio.json`, and `Vespera_Phase2_3500_Solo_CosplayPro.json`) and dedicated recipe configs (`data/phase2_3500_solo_recipe.json`, `data/phase2_3500_cosplay_recipe.json`) were introduced.
5. **T1/T3/T4 Compiler Crop & Wardrobe Hardening**: `ZITPromptCaptionCompilerNode._sanitize_macro_wardrobe()` (`c96530f`) closed subtle prompt-bleed edge cases: normalizing mangled hosiery-replacement strings (`"matte black patterned bare legs"` -> `"bare legs"`), preventing mutually exclusive skirt/dress + trousers collisions, and stripping footwear/lower-body descriptors from macro (`T1`) and three-quarter/medium (`T3`) framings.

---

## v2.0.0 Public Release Hardening

To transform a fast-moving local workstation into a clean, reproducible, portfolio-ready public repository (`v2.0.0`, `2026-12-05`), five structural upgrades were completed:

1. **Cross-Platform Portability (`zit_paths.py`)**: Replaced all machine-specific drive paths with dynamic path resolution via `.env` / environment overrides (`ZIT_COMFY_ROOT`, `ZIT_COMFY_OUTPUT_DIR`, `ZIT_WORKSPACE_DIR`), ComfyUI `folder_paths`, sibling/parent directory auto-detection, and portable `./comfyui_local` fallbacks. Added `requirements.txt`, `.env.example`, `.gitattributes`, and `data/dataset_450_config.example.json`.
2. **SFW-by-Default Core & Optional Adult Pack (`zit_content_packs.py`)**: Separated adult/boudoir/explicit Tier-2 and legacy Tier-5 pools into an optional drop-in pack (`data/packs/adult/`, gitignored) gated behind `ZIT_ENABLE_ADULT_PACK=0` by default, while preserving ComfyUI `COMBO` node schemas via graceful SFW fallback and providing `scripts/export_adult_pack.py` for clean companion packaging.
3. **Unified `:8886` Curation Studio UX Polish**: Archived the legacy `:8885` `curation_studio_webui.py` into `tools/curation/archive/`, extracted shared helpers into `tools/curation/recipe_core.py`, and refined `dataset_450_studio.html` with a **Collapsible Cockpit Drawer**, character-agnostic **3-step onboarding**, bottom-right **Toast notifications**, **`?` Keyboard Shortcuts modal**, **Side-by-Side Ref Inspector** (`6-Panel`/`Face`/`Body`), **Fast Triage (`K`/`L`/`X`)**, and background **Ollama Visual QA + Auto-QA** (`/api/qa/*`).
4. **Public Repo Hygiene Scrub**: Untracked `scratch/` helper scripts, volatile runtime JSON dumps, legacy explicit vaults/generators, and legacy personal workflows via `git rm --cached`, leaving **8 validated flagship public workflows** in `workflows/`.
5. **Automated Test Coverage**: Added `tests/test_content_packs.py`, `tests/test_portability.py`, and `tests/test_workflows_and_recipes.py` to continuously verify SFW defaults, adult-pack toggling, zero hardcoded local paths, and valid GUI workflow graph integrity.

---

## What Failed & Key Lessons Learned

1. **Positional Widget Shifts in ComfyUI**: Inserting new widgets into `required` shifted positional `widgets_values` arrays in saved GUI (Graphical User Interface) workflows. Defensive type/value guards were added in `ZITHyperLoRALoaderNode.route_and_apply_loras` and `ZITMatrixSequencerNode`, and `.agents/skills/comfyui-node-craft/SKILL.md` codified the rule to append new inputs only to `optional`.
2. **T1/T3/T4 Wardrobe & Crop Prompt Collisions**: Injecting bare-anatomy descriptors, conflicting `"Round variation N:"` suffixes, harsh studio ringlight tokens, or lower-body/footwear tokens into macro or three-quarter frames caused wardrobe malfunctions and crop drift. Fixed via `_sanitize_t3_t4_fields()` in `ZITMatrixSequencerNode` and `_sanitize_macro_wardrobe()` in `ZITPromptCaptionCompilerNode`.
3. **Canvas Layout Clobbering**: Naive one-way sync scripts risked overwriting human-curated LiteGraph coordinates in `<ComfyUI>/user/default/workflows`. `scripts/sync_to_comfy.py` was upgraded with timestamp-aware **reverse-sync** (`sync_workflows_protected`) and strict zero-hardlink `shutil.copy2` verification.
4. **Runtime State & Local Paths Leaking into Git**: Volatile SQLite (Structured Query Language Lite) manifests, `synthesis.log`, rolling `data/backups/`, `scratch/` scripts, and machine-specific paths previously polluted repository history. Hardened `.gitignore`, introduced `zit_paths.py` + `tests/test_portability.py`, and enforced `0` hardcoded local paths across tracked runtime files and workflows.
