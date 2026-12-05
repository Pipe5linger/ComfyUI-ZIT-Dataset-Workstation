# Changelog

All notable changes to `ComfyUI-ZIT-Dataset-Workstation` (`ComfyUI-Vespera-ZIT`) will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and this project adheres to [Semantic Versioning (SemVer)](https://semver.org/spec/v2.0.0.html).

---

## [2.0.0] - 2026-12-05

### Added
- **Phase 2 `3500`-Step Gold Master Solo Workflows & Recipes**:
  - Verified Phase 2 Gold Master checkpoint (`vespera_zit_phase2_h100_cont.safetensors`, `3500` steps, `0.7379` InsightFace BioSim, `274.6` face sharpness).
  - Added `data/phase2_3500_solo_recipe.json` (pure solo `1.0` anchor stack with zero secondary LoRAs) and `data/phase2_3500_cosplay_recipe.json` (with optional `Experimental-Scene_Smith.safetensors` @ `0.4`).
  - Added 3 flagship Phase 2 solo GUI workflows: `workflows/01_ZIT_Solo_Minimal.json`, `workflows/02_ZIT_Solo_HyperStudio.json`, and `workflows/03_ZIT_Solo_CosplayPro.json`.
- **InsightFace Biometric Parity Gate (`ZITBiometricCullingGateNode`)**:
  - Wired CPU-bound `InsightFace buffalo_l` Golden Anchor centroid cosine similarity (`biometric_sim` output, `min_biometric_sim` default `0.65`) with tier- and angle-aware thresholds (`0.55` on T1/T2 profile slots, `0.58` on T3–T5) and optional `save_txt_caption` toggle.
- **Optional Adult Content Pack Architecture (`zit_content_packs.py`)**:
  - Implemented SFW-by-default core (`ZIT_ENABLE_ADULT_PACK=0`) with drop-in `data/packs/adult/` activation (`ZIT_ENABLE_ADULT_PACK=1`), schema-preserving `COMBO` fallback across `zit_nodes.py`, `zit_data.py`, and `zit_matrix_sequencer_node.py`, and pack validation/bundling CLI (`scripts/export_adult_pack.py`).
- **Cross-Platform Portability & Verification Suite**:
  - Added `zit_paths.py` (portable `.env` + `folder_paths` + sibling ComfyUI auto-detection), `requirements.txt`, `.env.example`, `.gitattributes` (enforcing LF/CRLF normalization), and `data/dataset_450_config.example.json`.
  - Added automated pytest suites: `tests/test_content_packs.py`, `tests/test_portability.py`, and `tests/test_workflows_and_recipes.py`.
- **`:8886` Curation Studio v2.0 UX Polish & Visual QA**:
  - Added root `run_studio.py` launcher (`python run_studio.py`), Collapsible Cockpit Drawer, character-agnostic branding with 3-step empty-state onboarding, bottom-right Toast notification stack, and `?` Keyboard Shortcuts cheat-sheet modal.
  - Added Side-by-Side Reference Inspector (`6-Panel` / `Face` / `Body` tabs, wheel zoom, drag pan, multi-anchor stepping), Fast Triage binary mode (`K`/`L`/`X` hotkeys), Calibration Lab (`/api/calibration/*`), silent UX telemetry (`/api/telemetry/event`, `/api/telemetry/summary`), and background Ollama Visual QA + Auto-QA (`/api/qa/run`, `/api/qa/status`, `/api/qa/cancel`).
  - Extracted shared LoRA catalog and recipe helpers into `tools/curation/recipe_core.py`.

### Changed
- **Relative Path Routing (`ZITOutputPathNode` & `golden_anchor_dir`)**: Removed hardcoded workstation drive paths across custom nodes, templates, and Curation Studio defaults; `ZITBiometricCullingGateNode` now resolves relative `golden_anchor_dir` paths against `get_comfy_output_dir()`, and `ZITOutputPathNode` resolves relative/absolute paths via ComfyUI `folder_paths`.
- **Promoted Phase 2 Calibration Stack**: Updated `data/tier_lora_recipes_phase1.json` and `data/dataset_450_recipes.json` to the Calibration Lab winning stack (`vespera_zit_fresh250_6000ada_v4.safetensors` @ `1.0` + `Body-Skinny_Voluptuous_Slider` @ `0.35` + `Realism-Rebel_Authentic` @ `0.24` + `Detailer-Detail_Daemon` @ `0.24`).
- **4-Gate Vault Hygiene**: Enforced Phase 2 statistical budget gates across pose/wardrobe vaults and updated `README.md`, `docs/`, and the 8 flagship public workflows to zero hardcoded local paths.

### Fixed
- **Compiler T1/T3/T4 Wardrobe & Crop Sanitization (`ZITPromptCaptionCompilerNode`)**: Hardened `_sanitize_macro_wardrobe()` in `zit_prompt_caption_compiler_node.py` to normalize mangled bare-legs phrasing, enforce mutual exclusion between dresses/skirts and trousers/pants, and strip footwear/lower-body descriptors on macro (`T1`) and three-quarter/medium (`T3`) crops.

### Removed
- **Public Repository Hygiene Scrub**: Untracked `scratch/` scripts, volatile runtime JSON dumps (`data/dataset_450_config.json`, `data/last_comfy_api_prompt.json`, `data/latest_synthesis_dossier.json`, `data/latest_vespera_bridge_request.json`, `data/dataset_450_synthesis_dossier.json`), legacy explicit Tier-5 vaults/generators, and legacy personal/benchmark workflows via `git rm --cached` (retaining only the 8 curated flagship workflows in Git).
- **Legacy `:8885` Studio Archived**: Retired `curation_studio_webui.py` (`:8885`) into `tools/curation/archive/` in favor of the unified `:8886` ZIT Dataset Balance & Curation Studio (`tools/curation/dataset_450_webui.py`).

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
  - `workflows/08_ZIT_LoRA_StressTest_Lab.json` and `workflows/06_ZIT_CosplayPro_Upscale_FaceDetailer.json`.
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
