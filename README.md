# ComfyUI ZIT Dataset Workstation (`ComfyUI-Vespera-ZIT` v2.0)

A modular ComfyUI custom-node suite, deterministic 5-tier pose/wardrobe matrix (`2,275` authored poses), dual-channel prompt/caption compiler, and FastAPI curation studio for building high-parity **Z-Image-Turbo (ZIT)** character **LoRA (Low-Rank Adaptation)** datasets.

---

## Architecture Overview

The workstation separates **generation**, **curation**, and **captioning** into clean, deterministic stages:

1. **8-Node ComfyUI v2.0 Core** (`__init__.py`):
   - `📁 0. ZIT Master Output Render Path` (`ZITOutputPathNode`) — Centralized relative/absolute output routing.
   - `👑 1. ZIT Character Profile & Invariant Core` (`ZITCharacterProfileNode`) — Loads `data/characters/*.json` and emits `CHARACTER_PROFILE` with Phase 1/2/3 injection modes.
   - `👑 2. ZIT 50-Pose Matrix Sequencer (T1-T4)` (`ZITMatrixSequencerNode`) — Cycles 5 tiers / 65 slots × 35 rounds (`2,275` poses in `data/zit_matrix_poses_2275.json`), shuffles `270` outfits from `data/wardrobe_vault.json`, supports 9 Cosplay Studio universes (`59` scenes in `data/cosplay_themes_vault.json`), and optionally runs VRAM-safe Hybrid Ollama synthesis (`keep_alive=0`).
   - `👑 3. ZIT Prompt & Caption Compiler (Dual-Output)` (`ZITPromptCaptionCompilerNode`) — Compiles full biometric diffusion prompts alongside regex-dissociated `.txt` training captions (`trigger_word` + variable traits only).
   - `🔀 3b. ZIT Prompt Override Switch (Auto vs Custom)` (`ZITPromptOverrideSwitchNode`) — Switches between matrix prompts and manual overrides without canvas rewiring.
   - `👑 4. ZIT Hyper LoRA Loader (Forge)` (`ZITHyperLoRALoader`) — Unified or per-tier LoRA patching with Anti-Burn weight normalization, safetensors trigger harvesting, and a live LiteGraph UI (`web/tier_lora_router_ui.js`).
   - `👑 4b. Curation Phase Selector` (`CurationPhaseSelector`) — Emits `PHASE_CONFIG` for Phase 1, 2, or 3 runs.
   - `👑 5. ZIT Biometric & Quality Culling Gate` (`ZITBiometricCullingGateNode`) — Evaluates Laplacian variance dermal pore acutance (`>= 85.0`) and inner-crop skin Red/Green ratio (`<= 1.65`), exporting `.png`, 512px face crop, `.txt`, and `.meta.json`.
2. **5-Tier Character Dataset Methodology (65 Slots)**:
   - **Tier 1 (`T1`, Slots `0–14`)**: Identity Anchors & Macro Facial Portraits (bare-face enforced).
   - **Tier 2 (`T2`, Slots `15–24`)**: Raw Anatomy & Boudoir (bare-face enforced, proportion lock).
   - **Tier 3 (`T3`, Slots `25–39`)**: Wardrobe Agnosticism & Editorial Styling (clothed silhouette + anti-malfunction guards).
   - **Tier 4 (`T4`, Slots `40–49`)**: 3D Spatial Awareness & Dynamic Movement (full-body perspective + de-conflicted lighting).
   - **Tier 5 (`T5`, Slots `50–64`)**: Candid Lifestyle & Micro-Expressions (natural everyday lighting & framing).
3. **Dual FastAPI Curation Studios** (`tools/curation/`):
   - **Dynamic Curation Studio** (`curation_studio_webui.py`, `http://127.0.0.1:8885`) — Tier-by-tier live review, Golden Vault champion flushing, and vision-model synthesis (`data/curation_manifest.db`, SQLite WAL mode).
   - **450-Dataset Balance & Curation Studio** (`dataset_450_webui.py`, `http://127.0.0.1:8886`) — 65-slot quota tracking (`250`-image `fresh_250` Phase 1 active config in `data/dataset_450_config.json`, scalable to `450`), deficit-only ComfyUI dispatch, `shutil.copy2` staging, and background JoyCaption Beta One captioning (`scripts/run_joycaption_folder.py`).

---

## Documentation Suite (`docs/`)

| Document | Purpose |
| :--- | :--- |
| [EVOLUTION_CHRONICLE.md](docs/EVOLUTION_CHRONICLE.md) | Chronological narrative of Phase 1 milestones, breakthroughs, lessons learned, and the Phase 2 roadmap. |
| [ARCHITECTURE_DECISIONS.md](docs/ARCHITECTURE_DECISIONS.md) | Numbered Architecture Decision Records (`ADR-001` through `ADR-006`) explaining key system trade-offs from first principles. |
| [EXPERIMENT_LEDGER.json](docs/EXPERIMENT_LEDGER.json) | Machine-readable ledger of vault inventories, dataset blueprints, LoRA stacks, and Wave 01 experimental QA metrics. |
| [WORKFLOW_AND_NODE_GUIDES.md](docs/WORKFLOW_AND_NODE_GUIDES.md) | Code-grounded reference for all 8 v2.0 custom nodes, LiteGraph UI, FastAPI endpoints, and GUI vs. API workflow rules. |
| [CHANGELOG.md](CHANGELOG.md) | Release history in Keep a Changelog + SemVer format (`v1.0.0-phase1`). |

---

## Key Workflows (`workflows/`)

- `workflows/Vespera_v2_Phase1_HyperStudio.json` — Primary Phase 1 dataset generation & culling canvas (18 nodes).
- `workflows/Vespera_LoRA_StressTest_Lab.json` — Interactive Auto-vs-Custom prompt LoRA stress-testing lab (24 nodes).
- `workflows/Vespera_ZIT_Cosplay_Pro_Upscale_FaceDetailer.json` — 9-universe Cosplay Studio with upscale & FaceDetailer (24 nodes).

> **Workflow Sync Rule**: Use `python scripts/sync_to_comfy.py` to synchronize custom nodes and workflows with ComfyUI. The script uses true file copies (`shutil.copy2`, zero hardlinks) and automatically reverse-syncs newer GUI canvas layouts from ComfyUI back into `workflows/`.

---

## Setup & Usage (Windows PowerShell)

### 1. Sync Custom Nodes into ComfyUI
```powershell
python scripts/sync_to_comfy.py
```
Restart ComfyUI so the 8 v2.0 core nodes and `web/tier_lora_router_ui.js` extension register cleanly.

### 2. Launch Curation Studios
```powershell
# Dynamic Tier-by-Tier Curation Studio (http://127.0.0.1:8885)
python tools/curation/curation_studio_webui.py

# 450-Dataset Balance, Deficit Dispatch & JoyCaption Studio (http://127.0.0.1:8886)
python tools/curation/dataset_450_webui.py
```

### 3. Run Standalone JoyCaption Beta One Batch Captioning
```powershell
python scripts/run_joycaption_folder.py --target-dir "<staging_dir>"
```

---

## License
MIT License. Free for open-source AI community use and dataset curation pipelines.
