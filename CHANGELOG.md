# Changelog

All notable changes to `ComfyUI-ZIT-Dataset-Workstation` (`ComfyUI-Vespera-ZIT`) will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and this project adheres to [Semantic Versioning (SemVer)](https://semver.org/spec/v2.0.0.html).

---

## [1.0.0-phase1] - 2026-11-26

### Added
- **v2.0 Modular 8-Node Core** (`__init__.py`):
  - `ZITOutputPathNode` (`zit_output_path_node.py`) — Centralized output path router removing hardcoded paths from downstream nodes.
  - `ZITCharacterProfileNode` (`zit_character_profile_node.py`) — Invariant identity loader emitting `CHARACTER_PROFILE` with Phase 1/2/3 modes and `invariant_strip_regex`.
  - `ZITMatrixSequencerNode` (`zit_matrix_sequencer_node.py`) — 5-tier / 65-slot × 35-round sequencer (`2,275` uniquely authored poses in `data/zit_matrix_poses_2275.json`), deterministic `wardrobe_vault.json` shuffling (`270` outfits across 10 categories), and VRAM-safe Hybrid Ollama synthesis (`keep_alive=0`).
  - `ZITPromptCaptionCompilerNode` (`zit_prompt_caption_compiler_node.py`) — Dual-channel compiler separating inference `positive_prompt` from dissociated `.txt` `training_caption_txt` plus FaceDetailer micro-prompts.
  - `ZITPromptOverrideSwitchNode` (`zit_prompt_override_switch_node.py`) — Auto-vs-Custom prompt switch (`Smart Override`, `Force Auto`, `Force Custom`) with automatic trigger prepending and LoRA trigger appending.
  - `ZITHyperLoRALoader` (`zit_hyper_lora_loader_node.py`) — Unified/per-tier LoRA loader with safetensors metadata trigger harvesting, Anti-Burn dynamic weight normalization, in-memory weight caching, and live `/vespera/tier_recipes/*` REST endpoints.
  - `CurationPhaseSelector` (`phase_selector_node.py`) — Phase 1/2/3 selector emitting `PHASE_CONFIG` and sampler parameters.
  - `ZITBiometricCullingGateNode` (`zit_biometric_culling_gate_node.py`) — Laplacian variance dermal pore acutance gate (`min_dermal_pore_score = 85.0`), inner-crop skin Red/Green ratio guard (`max_rg_ratio_guard = 1.65`), and `.png` + face crop + `.txt` + `.meta.json` export.
- **Interactive LiteGraph Frontend UI** (`web/tier_lora_router_ui.js`): Pinned Master Identity bar, `M/C` Model/CLIP split sliders, Separate vs. Unified stack toggle, Quick Tier Execution Lock, and dual-hook (`onNodeCreated` + `onConfigure`) hydration.
- **Cosplay Studio & StressTest Workflows**:
  - `data/cosplay_themes_vault.json` (9 universes, 59 curated scenes with spice-level filtering) and isolated `data/cosplay_lora_recipes.json` (anchoring `vespera_zit_fresh250_6000ada_v4.safetensors`).
  - `workflows/Vespera_LoRA_StressTest_Lab.json` and `workflows/Vespera_ZIT_Cosplay_Pro_Upscale_FaceDetailer.json`.
- **Dual FastAPI Curation Studios & JoyCaption Pipeline**:
  - `tools/curation/curation_studio_webui.py` (Port `8885`, SQLite WAL mode) and `tools/curation/dataset_450_webui.py` (Port `8886`, SQLite WAL mode, 65-slot quota tracking, deficit-only ComfyUI queuing, and `shutil.copy2` staging).
  - `scripts/run_joycaption_folder.py` — Resumable JoyCaption Beta One (`fancyfeast/llama-joycaption-beta-one-hf-llava`, 4-bit NF4) batch captioner with grammar-safe invariant stripping.
- **QA Governance, Agent Skill & Documentation Suite**:
  - `data/experimental_lora_audit.json` — Wave 01 Experimental LoRA QA ledger (8 LoRAs evaluated, 3 blacklisted).
  - `.agents/skills/comfyui-node-craft/SKILL.md` — Custom node, LiteGraph, safetensors, and canvas-sanctity playbook.
  - 4-Document `docs/` Suite: `docs/EVOLUTION_CHRONICLE.md`, `docs/ARCHITECTURE_DECISIONS.md` (`ADR-001`–`ADR-006`), `docs/EXPERIMENT_LEDGER.json`, and `docs/WORKFLOW_AND_NODE_GUIDES.md`.

### Changed
- **Unified Phase 1 LoRA Stack** (`data/tier_lora_recipes_phase1.json`): Converged `T1`–`T5` onto a single locked 4-LoRA stack (`cumulative model weight = 1.55`) for cross-tier facial and dermal parity.
- **T3/T4 Clothed Tier Sanitization**: Added `_sanitize_t3_t4_fields()` in `ZITMatrixSequencerNode` and anti-malfunction negative guards in `ZITPromptCaptionCompilerNode` to eliminate clothed-tier lighting and wardrobe contradictions.
- **Canvas-Protecting Workflow Sync** (`scripts/sync_to_comfy.py`): Enforced bi-directional timestamp-aware reverse-sync from ComfyUI's user workflows directory and zero-hardlink `shutil.copy2` verification.
- **Repository Hygiene** (`.gitignore`): Blocked runtime SQLite databases/WAL sidecars, logs, rolling `data/backups/`, `data/recipe_snapshots/`, generated media/weights, and Python/OS caches.

### Removed
- **Untracked Runtime State from Git Index** (preserved locally on disk via `git rm --cached`): `data/curation_manifest.db`, `data/dataset_450_manifest.db`, `data/sweep_rankings.db`, `sweep_rankings.db`, `data/synthesis.log`, `data/backups/`, and `data/recipe_snapshots/`.
