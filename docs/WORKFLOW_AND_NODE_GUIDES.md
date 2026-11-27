# Workflow & Custom Node Reference Guide

> **Code-Grounded Reference**: Every node registration, input/output contract, REST (Representational State Transfer) endpoint, and workflow rule below is verified directly against `__init__.py`, `zit_*.py`, `phase_selector_node.py`, `web/tier_lora_router_ui.js`, `tools/curation/*.py`, and `scripts/sync_to_comfy.py`.

---

## 1. Registered v2.0 Core Custom Nodes (`__init__.py`)

All v2.0 core nodes are fault-isolated via `try/except` imports in `__init__.py`, with `WEB_DIRECTORY = "./web"` serving the LiteGraph frontend extension.

| Node Class Key | Display Name | Source File | Category | Key Inputs (`required` / `optional`) | Return Outputs (`RETURN_NAMES`) |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `ZITOutputPathNode` | `📁 0. ZIT Master Output Render Path` | `zit_output_path_node.py` | `Vespera Dataset Suite/v2 Core` | **Req**: `output_path` (`STRING`) | `output_dir`, `output_subfolder` |
| `ZITCharacterProfileNode` | `👑 1. ZIT Character Profile & Invariant Core` | `zit_character_profile_node.py` | `Vespera Dataset Suite/v2 Core` | **Req**: `character_preset`, `phase_mode`<br>**Opt**: `custom_json_path`, `custom_biometric_override` | `character_profile` (`CHARACTER_PROFILE`), `trigger_word`, `profile_summary` |
| `ZITMatrixSequencerNode` | `👑 2. ZIT 50-Pose Matrix Sequencer (T1-T4)` | `zit_matrix_sequencer_node.py` | `Vespera Dataset Suite/v2 Core` | **Req**: `master_seed`, `sweep_mode`, `generation_engine`<br>**Opt**: `direct_slot_index` (`0..64`), `starting_round`, `ollama_model`, `ollama_url`, `cosplay_spice_level` | `slot_payload` (`MATRIX_SLOT_PAYLOAD`), `active_tier_tag`, `slot_index`, `sequencer_telemetry` |
| `ZITPromptCaptionCompilerNode` | `👑 3. ZIT Prompt & Caption Compiler (Dual-Output)` | `zit_prompt_caption_compiler_node.py` | `Vespera Dataset Suite/v2 Core` | **Req**: `character_profile`, `slot_payload`, `output_subfolder`<br>**Opt**: `custom_prompt_suffix`, `custom_negative_suffix` | `positive_prompt`, `negative_prompt`, `training_caption_txt`, `face_detailer_prompt`, `filename_prefix`, `compiler_telemetry` |
| `ZITPromptOverrideSwitchNode` | `🔀 3b. ZIT Prompt Override Switch (Auto vs Custom)` | `zit_prompt_override_switch_node.py` | `Vespera Dataset Suite/v2 Core` | **Req**: `prompt_source`, `custom_prompt`, `auto_prepend_trigger`<br>**Opt**: `auto_prompt`, `trigger_word`, `extra_trigger_tags`, `auto_append_extra_triggers` | `final_prompt`, `active_source_telemetry` |
| `ZITHyperLoRALoader` | `👑 4. ZIT Hyper LoRA Loader (Forge)` | `zit_hyper_lora_loader_node.py` | `Vespera Dataset Suite/LoRA` | **Req**: `model`, `clip`, `active_tier_tag`, `tier_override`, `set_exploration_mode`, `weight_jitter_bracket`, `master_identity_weight`, `tier_stack_multiplier`, `anti_burn_limiter`<br>**Opt**: `seed`, `slot_payload`, `custom_recipe_path`, `live_recipe_json`, `phase_config` | `MODEL`, `CLIP`, `stack_report`, `trigger_tags`, `active_lora_stack` |
| `CurationPhaseSelector` | `👑 4b. Curation Phase Selector` | `phase_selector_node.py` | `Vespera Dataset Suite/Phase Control` | **Req**: `phase` (`Phase 1`–`Phase 3`), `identity_lora`<br>**Opt**: `steps_override`, `cfg_override` | `phase_config` (`PHASE_CONFIG`), `steps`, `cfg`, `width`, `height`, `phase_report` |
| `ZITBiometricCullingGateNode` | `👑 5. ZIT Biometric & Quality Culling Gate` | `zit_biometric_culling_gate_node.py` | `Vespera Dataset Suite/v2 Core` (`OUTPUT_NODE = True`) | **Req**: `image`, `training_caption_txt`, `slot_payload`, `enable_culling_gate`, `min_dermal_pore_score` (`85.0`), `max_rg_ratio_guard` (`1.65`)<br>**Opt**: `active_lora_stack`, `custom_output_dir`, `golden_anchor_dir` | `image`, `culling_status`, `dermal_pore_score`, `rg_color_ratio`, `telemetry_json` |

### Legacy Backward-Compatibility Wrappers
`__init__.py` also conditionally imports `zit_nodes.py` and the refactored v1 nodes (`PromptWorkstation`, `PoseActionNode`, `WardrobeNode`, `SceneLightingNode` plus `Refactored*` aliases) inside fault-isolated blocks so legacy benchmark workflows continue to load cleanly.

---

## 2. LiteGraph Frontend Extension (`web/tier_lora_router_ui.js`)

The extension `Vespera.TierLoRAStackRouterUI` attaches an interactive DOM (Document Object Model) panel (`vespera_tier_router_ui`, `serialize: false`) to `ZITHyperLoRALoader` and `TierLoRAStackRouter`:
- **Hydration Lifecycle**: Invokes `buildRouterUI(this)` in both `onNodeCreated` and `onConfigure`, hiding the raw `live_recipe_json` multiline widget and polling `getPhase()` / `getCustomRecipePath()` every `700ms`.
- **Interactive Controls**:
  - **Pinned Master Identity Bar**: Toggle, LoRA selector (auto-grouped by prefix: Vespera, Body, Detailer, Lighting, Skin/Photo, XXX, Experimental), and `M/C` Model/CLIP split sliders.
  - **Separate vs. Unified Stack Toggle**: Switches `separate_tier_stacks` (`true` for per-tier `T1`–`T5` stacks vs. `false` for one unified stack mirrored across all tiers).
  - **Quick Tier Execution Lock Bar**: One-click lock/unlock of the node's `tier_override` widget to match the currently inspected tab.
- **ComfyUI PromptServer Routes** (registered in `zit_hyper_lora_loader_node.py`):
  - `GET /vespera/tier_recipes?phase=...&custom_path=...` — Loads active staged/disk recipe + available LoRA list.
  - `POST /vespera/tier_recipes/stage` — Stages live slider tweaks in memory (`120ms` debounce).
  - `POST /vespera/tier_recipes/save` — Persists staged recipe to disk JSON.
  - `POST /vespera/tier_recipes/revert` — Discards staged edits and reloads from disk.

---

## 3. FastAPI Curation Studios & Batch Captioning

### A. Dynamic Curation Studio (`tools/curation/curation_studio_webui.py`)
- **URL**: `http://127.0.0.1:8885`
- **Database**: `data/curation_manifest.db` (SQLite WAL mode + `PRAGMA busy_timeout=5000`)
- **Primary Endpoints**:
  - `GET /api/renders`, `GET /api/slots`, `GET /api/hud`, `GET /api/golden_vault`, `GET /api/tier_convergence`, `GET /api/recipe_telemetry`
  - `POST /api/rate_render`, `POST /api/save_note`, `POST /api/lock_render`, `POST /api/skip_render`, `POST /api/crown_slot`, `POST /api/unvault`
  - `POST /api/synthesize_recipe`, `POST /api/save_global_stack`, `POST /api/queue_parity_test`, `POST /api/rerun_batch`, `POST /api/advance_tier`, `POST /api/clear_workspace`

### B. 450-Dataset Balance & Curation Studio (`tools/curation/dataset_450_webui.py`)
- **URL**: `http://127.0.0.1:8886`
- **Database**: `data/dataset_450_manifest.db` (SQLite WAL mode + `PRAGMA busy_timeout=5000`)
- **Config**: `data/dataset_450_config.json` (active 65-slot quotas; currently `250` target images for `fresh_250`, scalable to `450`)
- **Primary Endpoints**:
  - `GET /api/config`, `POST /api/config`, `GET /api/renders`, `GET /api/hud`, `GET /api/recipe_telemetry`
  - `POST /api/rate_render`, `POST /api/lock_render`, `POST /api/flag_defect`, `POST /api/flag_positive`, `POST /api/skip_render`, `POST /api/save_note`
  - `POST /api/auto_fill_slots`, `POST /api/purge_rejected`, `POST /api/queue_deficit_comfy`, `POST /api/queue_parity_test`, `POST /api/synthesize_and_queue`
  - `POST /api/stage_and_caption`, `GET /api/caption_status`, `POST /api/cancel_caption`

### C. JoyCaption Beta One Batch Captioner (`scripts/run_joycaption_folder.py`)
- Runs `fancyfeast/llama-joycaption-beta-one-hf-llava` in 4-bit NF4 precision on RTX 4070 12GB.
- Resumable by default (skips existing `.txt` pairs unless `--overwrite` is supplied).
- Applies character-LoRA unchangeable-attribute exclusion plus grammar-safe regex sanitization against `data/characters/vespera.json`.

---

## 4. Production Workflows & Canvas Layout Sanctity

### Key Phase 1 GUI Workflows (`workflows/`)
| Workflow File | Format | Node Count | Active ZIT Core Nodes | Purpose |
| :--- | :--- | :---: | :--- | :--- |
| `workflows/Vespera_v2_Phase1_HyperStudio.json` | GUI | 18 | `ZITOutputPathNode`, `ZITCharacterProfileNode`, `ZITMatrixSequencerNode`, `ZITPromptCaptionCompilerNode`, `ZITHyperLoRALoader`, `ZITBiometricCullingGateNode` | Primary Phase 1 dataset generation & culling canvas. |
| `workflows/Vespera_LoRA_StressTest_Lab.json` | GUI | 24 | `ZITCharacterProfileNode`, `ZITMatrixSequencerNode`, `ZITPromptCaptionCompilerNode`, `ZITPromptOverrideSwitchNode`, `ZITHyperLoRALoader` | Interactive Auto-vs-Custom prompt LoRA benchmark & stress-testing lab. |
| `workflows/Vespera_ZIT_Cosplay_Pro_Upscale_FaceDetailer.json` | GUI | 24 | `ZITCharacterProfileNode`, `ZITMatrixSequencerNode`, `ZITPromptCaptionCompilerNode`, `ZITPromptOverrideSwitchNode`, `ZITHyperLoRALoader` | 9-universe Cosplay Studio with upscale & FaceDetailer using `data/cosplay_lora_recipes.json`. |

### Headless API Template (`data/`)
- `data/phase1_api_prompt_template.json` (17 node-ID keys, non-GUI API format): Used exclusively by headless ComfyUI `/prompt` dispatchers (such as `dataset_450_webui.py`).

### Non-Negotiable Workflow Rules
1. **Never overwrite a GUI workflow JSON with an API prompt payload.**
2. **Preserve LiteGraph canvas coordinates**: When updating a node widget inside a GUI workflow, mutate only the target node in place—never alter `pos`, `size`, `groups`, or `ds`.
3. **Sync via `scripts/sync_to_comfy.py`**: Uses `shutil.copy2` (zero hardlinks) and automatically reverse-syncs newer workflows from `D:\AI\Projects\ComfyUI\user\default\workflows` back into `workflows/`.
