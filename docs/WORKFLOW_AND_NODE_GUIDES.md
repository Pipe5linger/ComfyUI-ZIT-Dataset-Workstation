# Workflow & Custom Node Reference Guide

> **Code-Grounded Reference**: Every node registration, input/output contract, REST (Representational State Transfer) endpoint, portability helper, and workflow rule below is verified directly against `__init__.py`, `zit_*.py`, `phase_selector_node.py`, `web/tier_lora_router_ui.js`, `tools/curation/*.py`, `scripts/sync_to_comfy.py`, and `scripts/export_adult_pack.py`.

---

## 1. Registered v2.0 Core Custom Nodes (`__init__.py`)

All v2.0 core nodes are fault-isolated via `try/except` imports in `__init__.py`, with `WEB_DIRECTORY = "./web"` serving the LiteGraph frontend extension.

| Node Class Key | Display Name | Source File | Category | Key Inputs (`required` / `optional`) | Return Outputs (`RETURN_NAMES`) |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `ZITOutputPathNode` | `📁 0. ZIT Master Output Render Path` | `zit_output_path_node.py` | `ZIT Dataset Workstation/Core` | **Req**: `output_path` (`STRING`, default `""`) | `output_dir`, `output_subfolder` |
| `ZITCharacterProfileNode` | `👑 1. ZIT Character Profile & Invariant Core` | `zit_character_profile_node.py` | `ZIT Dataset Workstation/Core` | **Req**: `character_preset`, `phase_mode`<br>**Opt**: `custom_json_path`, `custom_biometric_override` | `character_profile` (`CHARACTER_PROFILE`), `trigger_word`, `profile_summary` |
| `ZITMatrixSequencerNode` | `👑 2. ZIT 65-Pose Matrix Sequencer (T1-T5)` | `zit_matrix_sequencer_node.py` | `ZIT Dataset Workstation/Core` | **Req**: `master_seed`, `sweep_mode`, `generation_engine`<br>**Opt**: `direct_slot_index` (`0..64`), `starting_round`, `ollama_model`, `ollama_url`, `cosplay_spice_level` | `slot_payload` (`MATRIX_SLOT_PAYLOAD`), `active_tier_tag`, `slot_index`, `sequencer_telemetry` |
| `ZITPromptCaptionCompilerNode` | `👑 3. ZIT Prompt & Caption Compiler (Dual-Output)` | `zit_prompt_caption_compiler_node.py` | `ZIT Dataset Workstation/Core` | **Req**: `character_profile`, `slot_payload`, `output_subfolder`<br>**Opt**: `custom_prompt_suffix`, `custom_negative_suffix` | `positive_prompt`, `negative_prompt`, `training_caption_txt`, `face_detailer_prompt`, `filename_prefix`, `compiler_telemetry` |
| `ZITPromptOverrideSwitchNode` | `🔀 3b. ZIT Prompt Override Switch (Auto vs Custom)` | `zit_prompt_override_switch_node.py` | `ZIT Dataset Workstation/Core` | **Req**: `prompt_source`, `custom_prompt`, `auto_prepend_trigger`<br>**Opt**: `auto_prompt`, `trigger_word`, `extra_trigger_tags`, `auto_append_extra_triggers` | `final_prompt`, `active_source_telemetry` |
| `ZITHyperLoRALoader` | `👑 4. ZIT Hyper LoRA Loader (Forge)` | `zit_hyper_lora_loader_node.py` | `ZIT Dataset Workstation/LoRA` | **Req**: `model`, `clip`, `active_tier_tag`, `tier_override`, `set_exploration_mode`, `weight_jitter_bracket`, `master_identity_weight`, `tier_stack_multiplier`, `anti_burn_limiter`<br>**Opt**: `seed`, `slot_payload`, `custom_recipe_path`, `live_recipe_json`, `phase_config` | `MODEL`, `CLIP`, `stack_report`, `trigger_tags`, `active_lora_stack` |
| `CurationPhaseSelector` | `👑 4b. Curation Phase Selector` | `phase_selector_node.py` | `ZIT Dataset Workstation/Phase Control` | **Req**: `phase` (`Phase 1`–`Phase 3`), `identity_lora`<br>**Opt**: `steps_override`, `cfg_override` | `phase_config` (`PHASE_CONFIG`), `steps`, `cfg`, `width`, `height`, `phase_report` |
| `ZITBiometricCullingGateNode` | `👑 5. ZIT Biometric & Quality Culling Gate` | `zit_biometric_culling_gate_node.py` | `ZIT Dataset Workstation/Core` (`OUTPUT_NODE = True`) | **Req**: `image`, `training_caption_txt`, `slot_payload`, `enable_culling_gate`, `min_dermal_pore_score` (`85.0`), `max_rg_ratio_guard` (`1.65`)<br>**Opt**: `active_lora_stack`, `custom_output_dir`, `golden_anchor_dir`, `save_txt_caption` (`False`), `min_biometric_sim` (`0.65`) | `image`, `culling_status`, `dermal_pore_score`, `rg_color_ratio`, `telemetry_json`, `biometric_sim` |

### Key Node Enhancements in v2.0.0
- **InsightFace Golden Centroid Scoring (`ZITBiometricCullingGateNode`)**: Lazily loads `InsightFace buffalo_l` on `CPUExecutionProvider` (leaving GPU VRAM free for diffusion), resolves relative `golden_anchor_dir` paths against `get_comfy_output_dir()`, and enforces tier- and angle-aware cosine similarity thresholds (`0.65` frontal `T1`/`T2`, `0.55` for `T1`/`T2` profile slots `5–6`, and `0.58` for `T3`–`T5`). Returns `-1.0` for `biometric_sim` when no anchor folder is supplied.
- **Framing-Aware Wardrobe & Crop Sanitization (`ZITPromptCaptionCompilerNode._sanitize_macro_wardrobe`)**: Normalizes mangled hosiery-replacement phrases (`"matte black patterned bare legs"` -> `"bare legs"`), enforces bottom-garment mutual exclusion (preventing dress/skirt + trousers collisions), and strips footwear/lower-body descriptors on `T1`/macro and `T3`/three-quarter/medium framings.
- **Legacy Backward-Compatibility Wrappers**: `__init__.py` conditionally imports `zit_nodes.py` and the refactored v1 nodes (`PromptWorkstation`, `PoseActionNode`, `WardrobeNode`, `SceneLightingNode` plus `Refactored*` aliases) inside fault-isolated blocks so legacy canvases continue to load cleanly.

---

## 2. Cross-Platform Portability & Content Packs (`zit_paths.py`, `zit_content_packs.py`)

### A. Portable Path & Endpoint Resolver (`zit_paths.py`)
`zit_paths.py` removes all hardcoded local paths across `scripts/sync_to_comfy.py`, `zit_biometric_culling_gate_node.py`, and `tools/curation/*.py`.
- **Priority Resolution Order**:
  1. Explicit process environment variable or `<REPO_ROOT>/.env` override (`ZIT_COMFY_ROOT`, `ZIT_COMFY_OUTPUT_DIR`, `ZIT_COMFY_LORAS_DIR`, `ZIT_COMFY_CUSTOM_NODES_DIR`, `ZIT_COMFY_WORKFLOWS_DIR`, `ZIT_WORKSPACE_DIR`, `ZIT_LOGS_DIR`, `ZIT_COMFY_URL`, `ZIT_OLLAMA_URL`), expanding `~` and relative paths.
  2. Active ComfyUI `folder_paths.get_output_directory()` runtime (for `get_comfy_output_dir()`).
  3. Auto-detection when installed under `<ComfyUI>/custom_nodes/<repo>` (checks `main.py`).
  4. Sibling `<parent>/ComfyUI` directory if present.
  5. Portable local fallback (`<REPO_ROOT>/comfyui_local`).
- **Default Service URLs**: `get_comfy_url()` -> `http://127.0.0.1:8188`; `get_ollama_url()` -> `http://127.0.0.1:11434`.

### B. Optional Content Pack Loader (`zit_content_packs.py` & `scripts/export_adult_pack.py`)
Enforces an **SFW-by-default** public repository (`ZIT_ENABLE_ADULT_PACK=0`) while supporting optional drop-in adult/boudoir pools under `data/packs/adult/` (gitignored):
- `get_env_flag(name, default)` reads process env first, then parses `<REPO_ROOT>/.env` with zero third-party dependencies.
- `is_adult_pack_enabled()` returns `True` only when `ZIT_ENABLE_ADULT_PACK` is truthy (`1`/`true`/`yes`/`on`) **and** `get_adult_pack_dir()` exists on disk.
- `load_adult_pack_json(filename, default)` caches validated JSON files from `data/packs/adult/` when enabled (`wardrobe_boudoir.json`, `tier2_adult_poses_350.json`, `zit_t5_poses_150.json`, `zit_adult_pools.json`).
- **Schema-Preserving Fallback**: `ZITMatrixSequencerNode`, `zit_data.py`, and `zit_nodes.py` retain existing `COMBO` node signatures so saved workflows never break; when the adult pack is disabled, NSFW/Boudoir choices map cleanly to SFW couture/editorial pools.
- **Packager CLI (`scripts/export_adult_pack.py`)**: Run `python scripts/export_adult_pack.py --verify` to validate `data/packs/adult/manifest.json` or `python scripts/export_adult_pack.py` to build `dist/ComfyUI-ZIT-Adult-Pack-v2.0.0.zip`.

---

## 3. LiteGraph Frontend Extension (`web/tier_lora_router_ui.js`)

The extension `Vespera.TierLoRAStackRouterUI` attaches an interactive DOM (Document Object Model) panel (`vespera_tier_router_ui`, `serialize: false`) to `ZITHyperLoRALoader` and `TierLoRAStackRouter`:
- **Hydration Lifecycle**: Invokes `buildRouterUI(this)` in both `onNodeCreated` and `onConfigure`, hiding the raw `live_recipe_json` multiline widget and polling `getPhase()` / `getCustomRecipePath()` every `700ms`.
- **Interactive Controls**:
  - **Pinned Master Identity Bar**: Toggle, LoRA selector (auto-grouped by prefix), and `M/C` Model/CLIP split sliders.
  - **Separate vs. Unified Stack Toggle**: Switches `separate_tier_stacks` (`true` for per-tier `T1`–`T5` stacks vs. `false` for one unified stack mirrored across all tiers).
  - **Quick Tier Execution Lock Bar**: One-click lock/unlock of the node's `tier_override` widget to match the currently inspected tab.
- **ComfyUI PromptServer Routes** (registered in `zit_hyper_lora_loader_node.py`):
  - `GET /vespera/tier_recipes?phase=...&custom_path=...` — Loads active staged/disk recipe + available LoRA list.
  - `POST /vespera/tier_recipes/stage` — Stages live slider tweaks in memory (`120ms` debounce).
  - `POST /vespera/tier_recipes/save` — Persists staged recipe to disk JSON.
  - `POST /vespera/tier_recipes/revert` — Discards staged edits and reloads from disk.

---

## 4. ZIT Dataset Balance & Curation Studio (`tools/curation/dataset_450_webui.py`)

> **Consolidation Note**: The legacy `:8885` `curation_studio_webui.py` was retired into `tools/curation/archive/` in v2.0.0. All dataset review, calibration, Visual QA, and caption staging now live in the unified `:8886` studio alongside shared helpers in `tools/curation/recipe_core.py`.

- **URL**: `http://127.0.0.1:8886`
- **Database**: `data/dataset_450_manifest.db` (SQLite WAL mode + `PRAGMA busy_timeout=5000`)
- **Config Template**: `data/dataset_450_config.example.json` (portable empty paths + 65-slot quotas; local runtime edits live in gitignored `data/dataset_450_config.json`)
- **UX Features (`tools/curation/dataset_450_studio.html`)**: Collapsible Cockpit Drawer, character-agnostic 3-step empty-state onboarding, Side-by-Side Reference Inspector (`6-Panel` / `Face` / `Body` with wheel zoom & drag pan), Fast Triage (`K`/`L`/`X`), `?` Keyboard Shortcuts modal, and bottom-right `.toast-stack` notifications.
- **Primary Endpoints**:
  - **Config, Feed & HUD**: `GET /`, `GET /api/config`, `POST /api/config`, `GET /api/renders`, `GET /api/hud`, `GET /api/recipe_telemetry`, `GET /images/{fname}`
  - **Curation & Triage**: `POST /api/rate_render`, `POST /api/lock_render`, `POST /api/flag_defect`, `POST /api/flag_positive`, `POST /api/skip_render`, `POST /api/save_note`, `POST /api/auto_fill_slots`, `POST /api/purge_rejected`
  - **ComfyUI Dispatch & Stack Synthesis**: `POST /api/save_global_stack`, `POST /api/queue_parity_test`, `POST /api/queue_deficit_comfy`, `POST /api/synthesize_and_queue`, `GET /api/synthesis_status`
  - **Calibration Lab**: `GET /api/calibration/options`, `POST /api/calibration/queue`, `GET /api/calibration/leaderboard`, `POST /api/calibration/promote`
  - **Background Visual QA & Auto-QA (Ollama)**: `POST /api/qa/run`, `GET /api/qa/status`, `POST /api/qa/cancel`
  - **Reference Inspector & Telemetry**: `GET /api/master_reference`, `GET /api/reference_anchors`, `GET /api/reference_image`, `POST /api/telemetry/event`, `GET /api/telemetry/summary`
  - **JoyCaption Staging**: `POST /api/stage_and_caption`, `GET /api/caption_status`, `POST /api/cancel_caption`

### JoyCaption Beta One Batch Captioner (`scripts/run_joycaption_folder.py`)
- Runs `fancyfeast/llama-joycaption-beta-one-hf-llava` in 4-bit NF4 precision.
- Resumable by default (skips existing `.txt` pairs unless `--overwrite` is supplied).
- Applies character-LoRA unchangeable-attribute exclusion plus grammar-safe regex sanitization against `data/characters/vespera.json`.

---

## 5. Curated Flagship Workflows (`workflows/`) & Canvas Sanctity

### Phase 1 From-Scratch Recipe
For a brand-new character with no existing LoRA, load `workflows/04_ZIT_Dataset_Generator_Phase1.json` (pre-set to `Phase 1: Full Biometric Injection`, `Full 65-Pose Master Matrix`, incrementing seed `0`, and character-agnostic `data/tier_lora_recipes_phase1_template.json`), curate/balance via `python run_studio.py`, then stage and caption before training.

### All 8 Public GUI Workflows (`workflows/`)
| Workflow File | Format | Node Count | Active ZIT Core / Suite Nodes | Purpose |
| :--- | :--- | :---: | :--- | :--- |
| `workflows/01_ZIT_Solo_Minimal.json` | GUI | 14 | `ZITOutputPathNode` (+ `LoraLoader`, `FaceDetailer`) | Streamlined Phase 2 `3500`-step solo inference + FaceDetailer canvas (`vespera_zit_phase2_h100_cont.safetensors`). |
| `workflows/02_ZIT_Solo_HyperStudio.json` | GUI | 18 | `ZITOutputPathNode`, `ZITCharacterProfileNode`, `ZITMatrixSequencerNode`, `ZITPromptCaptionCompilerNode`, `ZITHyperLoRALoader`, `ZITBiometricCullingGateNode` | Phase 2 `3500`-step solo dataset generation & biometric culling canvas (`data/phase2_3500_solo_recipe.json`). |
| `workflows/03_ZIT_Solo_CosplayPro.json` | GUI | 26 | `ZITOutputPathNode`, `ZITCharacterProfileNode`, `ZITMatrixSequencerNode`, `ZITPromptCaptionCompilerNode`, `ZITPromptOverrideSwitchNode`, `ZITHyperLoRALoader` | Phase 2 `3500`-step solo Cosplay Studio with upscale & FaceDetailer (`data/phase2_3500_cosplay_recipe.json`). |
| `workflows/04_ZIT_Dataset_Generator_Phase1.json` | GUI | 18 | `ZITOutputPathNode`, `ZITCharacterProfileNode`, `ZITMatrixSequencerNode`, `ZITPromptCaptionCompilerNode`, `ZITHyperLoRALoader`, `ZITBiometricCullingGateNode` | Primary Phase 1 dataset generation & culling canvas. |
| `workflows/05_ZIT_Dataset_Template_Blank.json` | GUI | 15 | `ZITHyperLoRALoader`, `PoseActionNode`, `PromptWorkstation`, `ZITManualPromptBypassNode` | Portable Phase 1 template canvas. |
| `workflows/06_ZIT_CosplayPro_Upscale_FaceDetailer.json` | GUI | 25 | `ZITCharacterProfileNode`, `ZITMatrixSequencerNode`, `ZITPromptCaptionCompilerNode`, `ZITPromptOverrideSwitchNode`, `ZITHyperLoRALoader` | 9-universe Cosplay Studio with upscale & FaceDetailer (`data/cosplay_lora_recipes.json`). |
| `workflows/07_ZIT_Master_Phase_Canvas.json` | GUI | 16 | `RefactoredPoseActionNode`, `OllamaCoherentPromptNode`, `RefactoredPromptWorkstation`, `ExecutionWatchdogNode` | Master legacy-compatible phase canvas with Ollama coherence and execution watchdog. |
| `workflows/08_ZIT_LoRA_StressTest_Lab.json` | GUI | 24 | `ZITCharacterProfileNode`, `ZITMatrixSequencerNode`, `ZITPromptCaptionCompilerNode`, `ZITPromptOverrideSwitchNode`, `ZITHyperLoRALoader` | Interactive Auto-vs-Custom prompt LoRA benchmark & stress-testing lab with upscale & FaceDetailer. |

### Headless API Templates (`data/`)
- `data/phase1_api_prompt_template.json` and `data/phase1_api_prompt_template_facedetailer.json` (non-GUI API format): Used exclusively by headless ComfyUI `/prompt` dispatchers (such as `dataset_450_webui.py`).

### Non-Negotiable Workflow Rules
1. **Never overwrite a GUI workflow JSON with an API prompt payload.**
2. **Preserve LiteGraph canvas coordinates**: When updating a node widget inside a GUI workflow, mutate only the target node in place—never alter `pos`, `size`, `groups`, or `ds`.
3. **Sync via `scripts/sync_to_comfy.py`**: Uses `shutil.copy2` (zero hardlinks) and automatically reverse-syncs newer workflows from `<ComfyUI>/user/default/workflows` (resolved via `zit_paths.get_comfy_workflows_dir()`) back into `workflows/`.
