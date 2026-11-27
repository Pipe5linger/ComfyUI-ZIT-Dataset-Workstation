# Evolution Chronicle — ComfyUI ZIT Dataset Workstation

> **Scope**: Chronological engineering record of `ComfyUI-ZIT-Dataset-Workstation` (`ComfyUI-Vespera-ZIT` v2.0) from initial commit (`2026-08-20`) through the Phase 1 production release (`v1.0.0-phase1`) and the transition to Phase 2 identity refinement.

---

## Timeline of Major Milestones

| Date | Commit / Artifact | Milestone | Architectural Impact |
| :--- | :--- | :--- | :--- |
| **2026-08-20** | `59d33f9` | Initial Commit (v1.0 Monolith) | Seeded the original 4-tier (50-image) prompt generator (`zit_nodes.py`) and legacy refactored nodes (`PromptWorkstation`, `PoseActionNode`, `WardrobeNode`, `SceneLightingNode`). |
| **2026-08-25** | `8a5d10e`, `2744b64` | Scene & Wardrobe Vaults | Extracted static prompt strings into JSON vaults, establishing deterministic zero-VRAM (Video Random Access Memory) data-driven prompting. |
| **2026-09-23** | `b148ba7` | 2,000+ Sweep Matrix & Resilient VRAM Management | Expanded pose coverage to a multi-round matrix, decoupled lighting modulations, and introduced VRAM-safe Ollama synthesis (`keep_alive=0` auto-purge). |
| **2026-10-24** | `1b338e1` | v2.0 Modular Core Overhaul | Decomposed the legacy monolith into fault-isolated v2.0 core nodes (`__init__.py`) while retaining backward-compatible legacy wrappers so existing canvases never broke. |
| **2026-11-08** | `9e0deb3`, `0520267` | Dual-Channel Compiler & Tier 5 Expansion | Added `ZITPromptCaptionCompilerNode` to separate inference prompts from LoRA (Low-Rank Adaptation) training captions, and expanded the matrix to 5 tiers / 65 slots (`2,275` authored poses across 35 rounds). |
| **2026-11-17** | `581a259` | Batch Orchestration, Unified Recipes & 450-Dataset Studio | Unified the Phase 1 LoRA stack (`data/tier_lora_recipes_phase1.json`), expanded FastAPI (Fast Application Programming Interface) curation studios (`8885` & `8886`), and added deficit-based ComfyUI dispatch. |
| **2026-11-25 – 2026-11-26** | Uncommitted Phase 1 Finalization (`v1.0.0-phase1`) | Cosplay Studio, Prompt Override Switch, Experimental QA Audit & Release Hygiene | Added `ZITPromptOverrideSwitchNode`, Cosplay Studio (9 universes, 59 scenes in `data/cosplay_themes_vault.json`), `data/cosplay_lora_recipes.json`, T3/T4 prompt de-confliction, `data/experimental_lora_audit.json` (Wave 01 QA), `.agents/skills/comfyui-node-craft`, and `.gitignore` runtime scrubbing. |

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
- **Post-Curation Captioning**: For final staged datasets, `scripts/run_joycaption_folder.py` runs JoyCaption Beta One (`fancyfeast/llama-joycaption-beta-one-hf-llava`, 4-bit NF4 on RTX 4070 12GB) with native unchangeable-attribute exclusion plus grammar-safe regex sanitization.

### 3. Unified Phase 1 LoRA Stack for Cross-Tier Parity
Earlier multi-tier experiments used divergent LoRA stacks per tier (`T1`–`T5`), which introduced subtle facial and dermal drift between macro portraits (`T1`) and full-body/spatial frames (`T4`).
- **Solution**: `data/tier_lora_recipes_phase1.json` converged on a single locked **Unified Global Master Stack** mirrored across `T1`–`T5`:
  - `Body-Skinny_Voluptuous_Slider.safetensors` (`model: 0.75`, `clip: 0.35`)
  - `Body-Age_Slider.safetensors` (`model: 0.28`, `clip: 0.14`)
  - `Realism-Rebel_Authentic.safetensors` (`model: 0.26`, `clip: 0.12`)
  - `Skin-Pore_Texture_Photoreal.safetensors` (`model: 0.26`, `clip: 0.12`)
  - Total cumulative model weight: `1.55` (comfortably below the default `2.0` Anti-Burn ceiling).

### 4. Visual QA Discipline & Experimental LoRA Auditing
Wave 01 visual review of experimental Z-Image-Turbo (ZIT) LoRAs uncovered severe identity drift, hair-length truncation, and anatomical/prop mutations when unvetted style LoRAs were stacked.
- **Solution**: Established `data/experimental_lora_audit.json` as a persistent QA ledger. Three experimental LoRAs (`Experimental-Another_Earth.safetensors`, `Experimental-Daniel_Hahn_Style.safetensors`, `Experimental-Midjourney_Aesthetic.safetensors`) were formally blacklisted at `0%` pass rate, preventing regression in Cosplay Pro and StressTest workflows.

---

## What Failed & Key Lessons Learned

1. **Positional Widget Shifts in ComfyUI**: Inserting new widgets into `required` shifted positional `widgets_values` arrays in saved GUI (Graphical User Interface) workflows. Defensive type/value guards were added in `ZITHyperLoRALoaderNode.route_and_apply_loras` and `ZITMatrixSequencerNode`, and `.agents/skills/comfyui-node-craft/SKILL.md` codified the rule to append new inputs only to `optional`.
2. **T3/T4 Clothed Prompt Contradictions**: Injecting bare-anatomy descriptors (`defined vertical navel`, bare bust tokens) or conflicting `"Round variation N:"` / harsh studio ringlight suffixes into clothed tiers (`T3`/`T4`) caused wardrobe malfunctions and lighting artifacts. Fixed via tier-aware biometric injection in `ZITPromptCaptionCompilerNode`, anti-malfunction negative guards, and `_sanitize_t3_t4_fields()` in `ZITMatrixSequencerNode`.
3. **Canvas Layout Clobbering**: Naive one-way sync scripts risked overwriting human-curated LiteGraph coordinates in `D:\AI\Projects\ComfyUI\user\default\workflows`. `scripts/sync_to_comfy.py` was upgraded with timestamp-aware **reverse-sync** (`sync_workflows_protected`) and strict zero-hardlink `shutil.copy2` verification.
4. **Runtime State Leaking into Git**: Volatile SQLite (Structured Query Language Lite) manifests (`curation_manifest.db`, `dataset_450_manifest.db`), `synthesis.log`, and `600+` timestamped files in `data/backups/` were previously tracked in Git. Hardened `.gitignore` and untracked runtime artifacts via `git rm --cached` for `v1.0.0-phase1`.

---

## Bridge to Phase 2

Phase 1 (`v1.0.0-phase1`) delivers the complete foundation dataset generation, curation, and captioning workstation—verified on the 250-image `fresh_250` slot quota blueprint (`data/dataset_450_config.json`) and culminating in the `vespera_zit_fresh250_6000ada_v4.safetensors` identity LoRA referenced in `data/cosplay_lora_recipes.json`.

**Phase 2 Objectives**:
- Lock `CurationPhaseSelector` to `Phase 2` with the trained Phase 1 identity LoRA enabled (`master_identity_weight = 1.0`), shifting `ZITCharacterProfileNode` to `Phase 2/3: Trigger + Reinforce (Locked LoRA Active)`.
- Scale curated training sets from the 250-image foundation toward the 450-image 5-tier blueprint (`T1: 120, T2: 70, T3: 105, T4: 65, T5: 90`) supported by `tools/curation/dataset_450_webui.py`.
- Enforce quantitative biometric QA gates (`InsightFace buffalo_l` centroid parity, concept-bleed disentanglement probes, and `<= 10%` hosiery/sheer statistical caps) across Phase 2 prompt vaults.
