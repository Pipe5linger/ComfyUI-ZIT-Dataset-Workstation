# ComfyUI ZIT Dataset Workstation (`ComfyUI-Vespera-ZIT` v2.0.0)

A cross-platform, SFW-by-default ComfyUI custom-node suite, deterministic 5-tier pose/wardrobe matrix (`2,275` authored poses), dual-channel prompt/caption compiler, and FastAPI curation studio for building high-parity **Z-Image-Turbo (ZIT)** character **LoRA (Low-Rank Adaptation)** datasets.

---

## Visual Showcase

![Phase 2 Gold Master Showcase Grid](docs/assets/hero_phase2_showcase_grid.png)

<details>
<summary>📸 More Screenshots — Curation Studio Cockpit, Side-by-Side Ref Inspector & ComfyUI HyperStudio Canvas</summary>

### ZIT Dataset Balance & Curation Studio (`:8886`)
![ZIT Dataset Balance & Curation Studio Cockpit](docs/assets/studio_curation_cockpit.png)

### Lightbox Fast Triage & Side-by-Side Reference Inspector
![Lightbox Side-by-Side Reference Inspector & Visual QA](docs/assets/studio_lightbox_ref_qa.png)

### ComfyUI HyperStudio v2.0 Node Canvas
![ComfyUI HyperStudio v2.0 Node Canvas](docs/assets/comfyui_hyperstudio_canvas.png)

</details>

---

## Phase 2 Gold Master Benchmark

| Metric | Verified Value | Notes |
| :--- | :--- | :--- |
| **Checkpoint** | `vespera_zit_phase2_h100_cont.safetensors` | Pure solo Phase 2 continuation (zero secondary modifier LoRAs required) |
| **Training Steps** | `3500` | High-parity convergence across macro, boudoir/anatomy, wardrobe, spatial, and lifestyle tiers |
| **InsightFace BioSim** | `0.7379` | Cosine similarity against Golden Anchor centroid via `InsightFace buffalo_l` (`CPUExecutionProvider`) |
| **Face Sharpness** | `274.6` | Laplacian variance dermal pore acutance (far above the `85.0` culling gate floor) |
| **Recipes** | `data/phase2_3500_solo_recipe.json`<br>`data/phase2_3500_cosplay_recipe.json` | Solo `1.0` anchor stack and Cosplay Pro variant (optional `Experimental-Scene_Smith.safetensors` @ `0.4`) |

---

## Architecture Overview

The workstation separates **generation**, **curation**, and **captioning** into clean, deterministic stages:

1. **8-Node ComfyUI v2.0 Core** (`__init__.py`):
   - `📁 0. ZIT Master Output Render Path` (`ZITOutputPathNode`) — Portable relative/absolute output routing via ComfyUI `folder_paths` with zero hardcoded machine paths.
   - `👑 1. ZIT Character Profile & Invariant Core` (`ZITCharacterProfileNode`) — Loads `data/characters/*.json` and emits `CHARACTER_PROFILE` with Phase 1/2/3 injection modes.
   - `👑 2. ZIT 65-Pose Matrix Sequencer (T1-T5)` (`ZITMatrixSequencerNode`) — Cycles 5 tiers / 65 slots × 35 rounds (`2,275` poses in `data/zit_matrix_poses_2275.json`), shuffles `270` outfits from `data/wardrobe_vault.json`, supports 9 Cosplay Studio universes (`59` scenes in `data/cosplay_themes_vault.json`), and optionally runs VRAM-safe Hybrid Ollama synthesis (`keep_alive=0`).
   - `👑 3. ZIT Prompt & Caption Compiler (Dual-Output)` (`ZITPromptCaptionCompilerNode`) — Compiles full biometric diffusion prompts alongside regex-dissociated `.txt` training captions (`trigger_word` + variable traits only), with framing-aware T1/T3/T4 wardrobe/crop sanitization (`_sanitize_macro_wardrobe`).
   - `🔀 3b. ZIT Prompt Override Switch (Auto vs Custom)` (`ZITPromptOverrideSwitchNode`) — Switches between matrix prompts and manual overrides without canvas rewiring.
   - `👑 4. ZIT Hyper LoRA Loader (Forge)` (`ZITHyperLoRALoader`) — Unified or per-tier LoRA patching with Anti-Burn weight normalization, safetensors trigger harvesting, and a live LiteGraph UI (`web/tier_lora_router_ui.js`).
   - `👑 4b. Curation Phase Selector` (`CurationPhaseSelector`) — Emits `PHASE_CONFIG` for Phase 1, 2, or 3 runs.
   - `👑 5. ZIT Biometric & Quality Culling Gate` (`ZITBiometricCullingGateNode`) — Evaluates Laplacian variance dermal pore acutance (`>= 85.0`), inner-crop skin Red/Green ratio (`<= 1.65`), and tier-aware `InsightFace buffalo_l` Golden Centroid similarity (`min_biometric_sim`, default `0.65`), exporting `.png`, 512px face crop, optional `.txt`, and `.meta.json`.
2. **5-Tier Character Dataset Methodology (65 Slots)**:
   - **Tier 1 (`T1`, Slots `0–14`)**: Identity Anchors & Macro Facial Portraits (bare-face enforced).
   - **Tier 2 (`T2`, Slots `15–24`)**: Raw Anatomy & Boudoir (SFW athletic/editorial default; optional explicit pack via `ZIT_ENABLE_ADULT_PACK=1`).
   - **Tier 3 (`T3`, Slots `25–39`)**: Wardrobe Agnosticism & Editorial Styling (clothed silhouette + bottom-garment & crop guards).
   - **Tier 4 (`T4`, Slots `40–49`)**: 3D Spatial Awareness & Dynamic Movement (full-body perspective + de-conflicted lighting).
   - **Tier 5 (`T5`, Slots `50–64`)**: Candid Lifestyle & Micro-Expressions (natural everyday lighting & framing).
3. **ZIT Dataset Balance & Curation Studio** (`python run_studio.py` / `tools/curation/dataset_450_webui.py`, `http://127.0.0.1:8886`):
   - **Collapsible Cockpit Drawer**: Keeps the 65-slot quota matrix, ComfyUI deficit dispatcher, JoyCaption staging panel, and Global LoRA Stack editor tucked behind a 1-click drawer so curation stays distraction-free.
   - **Character-Agnostic 3-Step Onboarding**: Clean empty-state card guiding new users through Workspace selection, Render population / parity sweep queueing, and Fast Triage.
   - **Side-by-Side Reference Inspector (`6-Panel` / `Face` / `Body`)**: Pinned top-shade drawer and Lightbox companion with wheel zoom, drag pan, and multi-anchor stepping.
   - **Fast Triage (`K`/`L`/`X`) & Keyboard Shortcuts Modal (`?`)**: Binary keep/accept (`K`/`L`) and skip/reject (`X`) triage alongside direct `S`/`A`/`B`/`C`/`F` rating hotkeys and a `?` cheat-sheet overlay.
   - **Ollama Visual QA + Auto-QA**: Background inspector (`/api/qa/run`, `/api/qa/status`, `/api/qa/cancel`) checking biometric gate flags and vision-model mutation detection with optional Auto-QA on queue completion.
   - **Bottom-Right Toast Notifications & Calibration Lab**: Non-blocking `.toast-stack` status feedback, Calibration Lab sweep ranking/promotion, and background JoyCaption Beta One captioning (`scripts/run_joycaption_folder.py`) backed by SQLite **WAL (Write-Ahead Logging)** (`data/dataset_450_manifest.db`).

---

## Curated Flagship Workflows (`workflows/`)

All **8 public GUI workflows** are graph-validated and free of hardcoded local paths:

1. `workflows/01_ZIT_Solo_Minimal.json` — Streamlined 14-node Phase 2 `3500`-step solo inference + FaceDetailer canvas (`ZITOutputPathNode`).
2. `workflows/02_ZIT_Solo_HyperStudio.json` — 18-node Phase 2 `3500`-step solo dataset generation & biometric culling canvas (`data/phase2_3500_solo_recipe.json`).
3. `workflows/03_ZIT_Solo_CosplayPro.json` — 26-node Phase 2 `3500`-step solo Cosplay Studio with upscale & FaceDetailer (`data/phase2_3500_cosplay_recipe.json`).
4. `workflows/04_ZIT_Dataset_Generator_Phase1.json` — 18-node primary Phase 1 dataset generation & culling canvas.
5. `workflows/05_ZIT_Dataset_Template_Blank.json` — 15-node portable Phase 1 template canvas with `ZITManualPromptBypassNode`.
6. `workflows/06_ZIT_CosplayPro_Upscale_FaceDetailer.json` — 25-node 9-universe Cosplay Studio with upscale & FaceDetailer (`data/cosplay_lora_recipes.json`).
7. `workflows/07_ZIT_Master_Phase_Canvas.json` — 16-node master legacy-compatible phase canvas with Ollama coherence and `ExecutionWatchdogNode`.
8. `workflows/08_ZIT_LoRA_StressTest_Lab.json` — 24-node interactive Auto-vs-Custom prompt LoRA stress-testing lab with upscale & FaceDetailer.

> **Workflow Sync Rule**: Use `python scripts/sync_to_comfy.py` to synchronize custom nodes and workflows with ComfyUI. The script uses true file copies (`shutil.copy2`, zero hardlinks) and automatically reverse-syncs newer GUI canvas layouts from `<ComfyUI>/user/default/workflows` back into `workflows/`.

---

## SFW-by-Default Core & Optional Adult Pack

Public installations ship **SFW-by-default** (`ZIT_ENABLE_ADULT_PACK=0`) via `zit_content_packs.py` so every ComfyUI node dropdown (`COMBO` schema) and saved workflow loads cleanly out of the box without explicit prompts or boudoir pools:

- **Default (`ZIT_ENABLE_ADULT_PACK=0`)**: `ZITMatrixSequencerNode`, `zit_data.py`, and `zit_nodes.py` restrict Tier 2, Tier 5, wardrobe pools, and Cosplay spice filters to SFW editorial/athletic entries. Selecting legacy NSFW options falls back safely without `KeyError` or broken node schemas.
- **Enable Optional Adult Pack (`ZIT_ENABLE_ADULT_PACK=1`)**: Extract the companion pack files into `data/packs/adult/` and set `ZIT_ENABLE_ADULT_PACK=1` in your `.env` file, then restart ComfyUI / the Curation Studio.
- **Maintainer Packaging**: Validate and bundle the companion pack cleanly with:
  ```bash
  python scripts/export_adult_pack.py --verify
  python scripts/export_adult_pack.py
  ```

---

## Cross-Platform Quick Start

Portable path resolution (`zit_paths.py`) auto-detects sibling or parent ComfyUI directories, respects `ZIT_*` overrides in `.env`, and falls back to `./comfyui_local` cleanly on both Windows and Linux/macOS.

### Windows (PowerShell)
```powershell
pip install -r requirements.txt
Copy-Item .env.example .env
python scripts/sync_to_comfy.py
python run_studio.py
```

### Linux / macOS (bash)
```bash
pip install -r requirements.txt
cp .env.example .env
python scripts/sync_to_comfy.py
python run_studio.py
```
*(Or invoke `python tools/curation/dataset_450_webui.py` directly.)*

1. Edit `.env` (optional) if your ComfyUI root lives outside a parent/sibling folder (`ZIT_COMFY_ROOT=/path/to/ComfyUI`).
2. Restart ComfyUI after `sync_to_comfy.py` so the 8 v2.0 core nodes and `web/tier_lora_router_ui.js` register cleanly.
3. Open `http://127.0.0.1:8886` in your browser to launch the **ZIT Dataset Balance & Curation Studio**.

---

## Starting From Scratch at Phase 1 (Your Own Character)

Want to build a brand-new character LoRA from zero? Follow these 5 steps:

1. **Create Your Character Profile**: Copy `data/characters/character_template.json` to `data/characters/<your_character>.json` and update `trigger_word`, `invariant_traits`, and `invariant_strip_regex` (or paste your description directly into `custom_biometric_override` on `ZITCharacterProfileNode`).
2. **Open `workflows/04_ZIT_Dataset_Generator_Phase1.json` in ComfyUI**: Pre-configured out of the box for `Phase 1: Full Biometric Injection (Foundation)`, `Full 65-Pose Master Matrix (1 Round: T1->T5)`, incrementing seed from `0`, and the character-agnostic `data/tier_lora_recipes_phase1_template.json` recipe. Pick your character JSON and queue 65–250 renders.
3. **Curate & Balance in the Studio (`python run_studio.py`)**: Open `http://127.0.0.1:8886`, load `ZIT_Phase1_Workspace`, Fast Triage with `K`/`L` (Accept) and `X` (Skip), and use the **ComfyUI Deficit Dispatcher** inside the Pipeline drawer to fill any underfilled slots until the balance pill turns green.
4. **Stage & Auto-Caption**: Enter a target staging folder in the Pipeline drawer and click **Stage & Queue JoyCaption** to copy accepted renders (`shutil.copy2`, zero hardlinks) and generate regex-dissociated `.txt` captions with zero biometric bleed.
5. **Train & Graduate to Phase 2**: Train your foundation LoRA (e.g., `ai-toolkit` or `kohya_ss`), drop the resulting `.safetensors` into ComfyUI `models/loras/`, and switch to `workflows/02_ZIT_Solo_HyperStudio.json` or `workflows/01_ZIT_Solo_Minimal.json`.

*(For deeper curation background, see [Zero_to_Hero_ZIT_Curation_Guide.md](docs/Zero_to_Hero_ZIT_Curation_Guide.md) and [WORKFLOW_AND_NODE_GUIDES.md](docs/WORKFLOW_AND_NODE_GUIDES.md).)*

---

## Adapting to Other Base Models (Flux / SDXL / Pony / Illustrious)

The core dataset engine (`ZITCharacterProfileNode`, `ZITMatrixSequencerNode`, `ZITPromptCaptionCompilerNode`, and the FastAPI Curation Studio) is model-agnostic and outputs plain text strings (`positive_prompt`, `negative_prompt`, `training_caption_txt`, `filename_prefix`). Only the loader, sampler, and LoRAs at the end of the graph are Z-Image-Turbo specific:

- **Model / CLIP / VAE Loaders**: Replace `UNETLoader` (`z_image_turbo_bf16`) + `CLIPLoader` (`qwen_3_4b` / `lumina2`) + `VAELoader` with your target model's loader (e.g., `CheckpointLoaderSimple` for SDXL/Pony/Illustrious, or `DualCLIPLoader` `t5xxl` + `clip_l` for Flux).
- **Latent & KSampler**:
  - **Flux**: Keep `EmptySD3LatentImage` (16-channel) and `FlowMatch` / `euler`, and bump steps from `8` to `20–28` (with `FluxGuidance ~3.5`).
  - **SDXL / Pony / Illustrious**: Swap `EmptySD3LatentImage` for standard `EmptyLatentImage` (4-channel), and set `KSampler` to your usual settings (e.g., `25–35` steps, `CFG 5–7`, `dpmpp_2m` / `euler_a`, `karras`).
- **LoRAs (`ZITHyperLoRALoader`)**: The bundled recipe JSONs (`data/*.json`) reference Z-Image-Turbo LoRAs, which will not load on SDXL/Flux. Either bypass `ZITHyperLoRALoader` (set `tier_override` to `Bypass (Raw Model)` or remove it) or point the recipe JSONs at LoRAs trained for your target base model.
- **Prompt Style**: The compiler outputs rich natural-language prompts (ideal for ZIT, Flux, SD3.5, and Lumina2). For Pony / Illustrious, add quality/booru tags into `custom_prompt_suffix`.

---

## Documentation Suite (`docs/`)

| Document | Purpose |
| :--- | :--- |
| [EVOLUTION_CHRONICLE.md](docs/EVOLUTION_CHRONICLE.md) | Chronological narrative from v1.0 through Phase 1, the Phase 2 Gold Master (`3500` steps), and v2.0.0 release hardening. |
| [ARCHITECTURE_DECISIONS.md](docs/ARCHITECTURE_DECISIONS.md) | Numbered Architecture Decision Records (`ADR-001` through `ADR-008`) explaining key system trade-offs from first principles. |
| [EXPERIMENT_LEDGER.json](docs/EXPERIMENT_LEDGER.json) | Machine-readable ledger of vault inventories, dataset blueprints, LoRA stacks, Wave 01 QA, and Phase 2 Gold Master metrics. |
| [WORKFLOW_AND_NODE_GUIDES.md](docs/WORKFLOW_AND_NODE_GUIDES.md) | Code-grounded reference for all 8 v2.0 custom nodes, `zit_paths.py`, `zit_content_packs.py`, `:8886` endpoints, and 8 flagship workflows. |
| [CHANGELOG.md](CHANGELOG.md) | Release history in Keep a Changelog + SemVer format (`v2.0.0` & `v1.0.0-phase1`). |

---

## Credits & Acknowledgments

This workstation builds on the shoulders of the open-source AI, ComfyUI, and dataset-curation community:

- **Special Thanks**: **My Wife** — For her patience.
- **Core Diffusion & ComfyUI Ecosystem**:
  - **[ComfyUI](https://github.com/comfyanonymous/ComfyUI)** (`comfyanonymous` & contributors) — Node-graph inference engine and LiteGraph frontend.
  - **Z-Image-Turbo** (`Tongyi-MAI` / Alibaba) & **Qwen 3 4B** (`Qwen Team`) — High-speed diffusion backbone (`z_image_turbo_bf16`) and natural-language text encoder.
  - **[ComfyUI-Impact-Pack](https://github.com/ltdrdata/ComfyUI-Impact-Pack)** (`ltdrdata`) & **Ultralytics** — `FaceDetailer` and `face_yolov8m` face-refinement passes used in the flagship workflows.
- **Biometric QA, Captioning & Local Inference**:
  - **[InsightFace](https://github.com/deepinsight/insightface)** (`deepinsight`, `buffalo_l`) & **ONNX Runtime** — Facial embedding extraction and Golden Centroid cosine-similarity culling.
  - **[JoyCaption](https://github.com/fpgaminer/joycaption)** (`fpgaminer` / Fancyfeast) — Automated dataset captioning via `scripts/run_joycaption_folder.py`.
  - **[Ollama](https://ollama.com/)** — Local LLM prompt synthesis, scene coherence, and vision-model mutation QA.
- **Training & Studio Stack**:
  - **[ai-toolkit](https://github.com/ostris/ai-toolkit)** (`ostris`) & **[kohya_ss](https://github.com/bmaltais/kohya_ss)** — Downstream character LoRA training pipelines.
  - **FastAPI**, **Uvicorn**, **Pydantic**, **Pillow**, **NumPy**, **OpenCV**, **PyYAML**, and **pytest** — Powering the `:8886` Curation Studio, image telemetry, and test suite.
- **AI Engineering Co-Pilot**: **Google Antigravity / Gemini** (with the *Vespera* neural-link persona) — Co-architecture, refactoring, test automation, and documentation synthesis.

---

## License

MIT License. Free for open-source AI community use and dataset curation pipelines.
