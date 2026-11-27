# Architecture Decision Records (ADRs)

> **Purpose**: An **ADR (Architecture Decision Record)** captures a high-impact technical decision alongside its context, rejected alternatives, and trade-offs. Each ADR below is grounded directly in the live `ComfyUI-ZIT-Dataset-Workstation` codebase and written from first principles.

---

## ADR-001: Dual-Channel Prompt & Training Caption Compilation

- **Status**: Accepted (`zit_prompt_caption_compiler_node.py`, `zit_character_profile_node.py`, `scripts/run_joycaption_folder.py`)
- **Context**: When generating synthetic training images for a **LoRA (Low-Rank Adaptation)** character model without an existing identity LoRA (Phase 1), the diffusion model requires rich physical descriptors (bone structure, eye color, curl pattern, body proportions) in the *generation prompt*. However, if those same invariant physical descriptors are written into the `.txt` *training caption* paired with each image, the trainer maps the character's permanent identity onto generic English words instead of binding it to the single trigger token (`vespera`).
- **Decision**: Implement `ZITPromptCaptionCompilerNode` as a single source of truth that compiles two decoupled text outputs from the same `CHARACTER_PROFILE` and `MATRIX_SLOT_PAYLOAD`:
  1. `positive_prompt`: Injects tier-appropriate biometrics in Phase 1 (facial-only on `T1`, clothed silhouette on `T3`/`T4`/`T5`, full anatomy on `T2`), or trigger-first phrasing in Phase 2/3.
  2. `training_caption_txt`: Prepends `trigger_word` (`vespera`) and applies `invariant_strip_regex` patterns from `data/characters/*.json` to strip permanent traits while preserving variable context (pose, expression, cosmetics, wardrobe, scene, lighting).
  - For final staged datasets, `scripts/run_joycaption_folder.py` applies the same dissociation principle to **JoyCaption Beta One** (`fancyfeast/llama-joycaption-beta-one-hf-llava`, 4-bit NF4) outputs via grammar-safe regex sanitization.
- **Alternatives Considered**:
  - *Single shared prompt/caption string*: Rejected because it causes identity dilution and cosmetic/wardrobe burn-in during `ai-toolkit` training.
  - *Manual caption editing for 250–450 images*: Rejected due to human error, inconsistency, and non-reproducibility.
- **Consequences**:
  - *Positive*: Guarantees zero invariant biometric leakage in `.txt` captions and eliminates wardrobe-malfunction token collisions on clothed tiers (`T3`/`T4`).
  - *Trade-off*: Regex strip lists in `data/characters/*.json` and `scripts/run_joycaption_folder.py` must be maintained whenever new phrasing patterns emerge from vision captioners.

---

## ADR-002: Positional Widget Stability & LiteGraph Dual-Hook Hydration

- **Status**: Accepted (`zit_hyper_lora_loader_node.py`, `zit_matrix_sequencer_node.py`, `web/tier_lora_router_ui.js`, `.agents/skills/comfyui-node-craft/SKILL.md`)
- **Context**: ComfyUI's **LiteGraph** frontend serializes node widget values in saved **GUI (Graphical User Interface)** workflow JSON files as positional arrays (`widgets_values: [...]`), not keyed dictionaries. Inserting a new widget into the middle of a Python node's `required` `INPUT_TYPES` shifts every downstream index and silently corrupts saved workflows. Furthermore, when ComfyUI reloads a saved graph, it executes `onNodeCreated` *before* `onConfigure` hydrates saved widget values.
- **Decision**:
  1. **Append-Only Optional Schema**: Never reorder existing `required` inputs; append new parameters only to the end of `optional` with safe defaults.
  2. **Defensive Runtime Type Guards**: Coerce and validate incoming widget values in Python (e.g., `ZITHyperLoRALoaderNode.route_and_apply_loras` guards floats and dropdown strings against positional shift corruption).
  3. **Dual-Hook Frontend Hydration**: In `web/tier_lora_router_ui.js`, register `buildRouterUI(this)` in *both* `onNodeCreated` and `onConfigure`, resolve widgets strictly by `.name` (`node.widgets?.find(w => w.name === "...")`), and sync live recipe edits over ComfyUI `PromptServer` **REST (Representational State Transfer)** endpoints (`/vespera/tier_recipes`, `/stage`, `/save`, `/revert`).
- **Alternatives Considered**:
  - *Rebuilding saved workflow JSONs on every node update*: Rejected because it destroys human-curated canvas layouts and breaks user-saved graphs.
  - *Mounting UI solely inside `onNodeCreated`*: Rejected because `custom_recipe_path` and `phase_config` links are not yet hydrated until `onConfigure` completes.
- **Consequences**:
  - *Positive*: Existing saved canvases (`Vespera_v2_Phase1_HyperStudio.json`, `Vespera_LoRA_StressTest_Lab.json`, `Vespera_ZIT_Cosplay_Pro_Upscale_FaceDetailer.json`) remain forward-compatible across upgrades.
  - *Trade-off*: Slightly more defensive boilerplate in Python entrypoints and JS extension lifecycle hooks.

---

## ADR-003: Strict GUI vs. API Workflow Separation & Reverse-Sync Sanctity

- **Status**: Accepted (`scripts/sync_to_comfy.py`, `workflows/*.json`, `data/phase1_api_prompt_template.json`)
- **Context**: ComfyUI uses two fundamentally incompatible JSON formats:
  - **GUI Workflows** (`workflows/*.json` and `D:\AI\Projects\ComfyUI\user\default\workflows\*.json`) store a `nodes` list with human-curated LiteGraph layout coordinates (`pos`, `size`, `groups`, zoom `ds`).
  - **API (Application Programming Interface) Prompt Payloads** (`data/phase1_api_prompt_template.json`) store a flat dictionary keyed by node ID for headless `POST /prompt` submission.
  One-way copy scripts previously risked clobbering visual layout adjustments saved by the user inside ComfyUI.
- **Decision**:
  1. Keep GUI workflows exclusively in `workflows/` and headless API templates exclusively in `data/`. Never overwrite a GUI workflow with an API payload.
  2. Treat `D:\AI\Projects\ComfyUI\user\default\workflows` as the visual source of truth. `scripts/sync_to_comfy.py` (`sync_workflows_protected`) compares modification timestamps (`st_mtime`): if ComfyUI's copy is newer by `> 1.0s`, it **reverse-syncs** the file back into workspace `workflows/`; if the repo copy is newer, it creates a `.pre_sync.bak` backup before forward-syncing.
  3. Enforce **Zero Hardlinks**: All file copies across `scripts/sync_to_comfy.py` and `tools/curation/dataset_450_webui.py` use `shutil.copy2` (true independent copies) and verify `st_nlink == 1`.
- **Alternatives Considered**:
  - *Symlinks or NTFS hardlinks between repo and ComfyUI*: Rejected to prevent accidental cross-directory mutations and comply with workstation zero-hardlink policy.
  - *Unidirectional repo-to-ComfyUI overwrite*: Rejected because it erases visual node arrangements.
- **Consequences**:
  - *Positive*: Visual canvas layouts are preserved across refactors, and headless batch dispatch (`dataset_450_webui.py`) operates independently via `data/phase1_api_prompt_template.json`.
  - *Trade-off*: Operators should run `scripts/sync_to_comfy.py` rather than manual drag-and-drop copying when syncing workflows.

---

## ADR-004: SQLite WAL Manifests & Dual FastAPI Curation Studios

- **Status**: Accepted (`tools/curation/curation_studio_webui.py`, `tools/curation/dataset_450_webui.py`)
- **Context**: Reviewing hundreds of high-resolution renders alongside face crops, Laplacian pore scores, Red/Green skin ratios, tier quotas, and background ComfyUI/JoyCaption jobs requires fast local state persistence without the operational overhead of a client-server database (like PostgreSQL). Standard **SQLite (Structured Query Language Lite)** rollback-journal mode suffers from `database is locked` errors when concurrent HTTP requests and background polling threads read and write simultaneously.
- **Decision**:
  1. Run two purpose-built **FastAPI** local web applications backed by SQLite:
     - **Dynamic Curation Studio** (`127.0.0.1:8885`, `data/curation_manifest.db`): Tier-by-tier live polling, Golden Vault champion flushing, and vision-model synthesis.
     - **450-Dataset Balance & Curation Studio** (`127.0.0.1:8886`, `data/dataset_450_manifest.db`): 65-slot quota tracking, defect/positive tagging, deficit-only ComfyUI queuing, true-copy staging (`shutil.copy2`), and background JoyCaption Beta One captioning.
  2. Configure every SQLite connection with **WAL (Write-Ahead Logging)** (`PRAGMA journal_mode=WAL;`) and a 5-second lock wait (`PRAGMA busy_timeout=5000;`), enabling concurrent readers while a writer commits.
- **Alternatives Considered**:
  - *Flat JSON manifest files*: Rejected due to race conditions on concurrent browser clicks and O(N) full-file rewrites on every rating change.
  - *External PostgreSQL/Redis stack*: Rejected as unnecessary infrastructure complexity for a single-workstation desktop pipeline.
- **Consequences**:
  - *Positive*: Sub-millisecond local queries, crash-safe atomic transactions, and zero external database daemon management.
  - *Trade-off*: WAL mode generates transient `-wal` and `-shm` sidecar files alongside `.db` files, which must be excluded from Git (see ADR-006).

---

## ADR-005: Persistent Experimental LoRA Audit Ledger & Anti-Burn Normalization

- **Status**: Accepted (`data/experimental_lora_audit.json`, `zit_hyper_lora_loader_node.py`, `data/cosplay_lora_recipes.json`)
- **Context**: **Z-Image-Turbo (ZIT)** uses low-step distilled sampling where stacking excessive cumulative LoRA weights burns out latent contrast and skin micro-texture, and unvetted experimental style LoRAs can hijack facial identity or hallucinate anatomical defects.
- **Decision**:
  1. **Runtime Weight Ceiling**: `ZITHyperLoRALoaderNode` includes an **Anti-Burn Dynamic Limiter** (default `Auto Normalization (2.0 max)`). If the sum of `abs(strength_model)` across active LoRAs exceeds the ceiling, all active model and **CLIP (Contrastive Language-Image Pre-training)** weights are proportionally scaled down to fit the ceiling.
  2. **Persistent QA Blacklist**: Track experimental LoRA pass/fail outcomes and failure notes in `data/experimental_lora_audit.json`. LoRAs with `0%` pass rates across Wave 01 review (`Experimental-Another_Earth.safetensors`, `Experimental-Daniel_Hahn_Style.safetensors`, `Experimental-Midjourney_Aesthetic.safetensors`) are explicitly listed in `"blacklisted"`.
  3. **Isolated Inference Recipes**: Isolate creative Cosplay Studio stacks in `data/cosplay_lora_recipes.json` (using `separate_tier_stacks: false` with `vespera_zit_fresh250_6000ada_v4.safetensors` at `1.0`) so experimental inference tweaks never contaminate Phase 1–3 dataset curation recipes.
- **Alternatives Considered**:
  - *Ad-hoc mental tracking of bad LoRAs*: Rejected because institutional amnesia between sessions caused previously failed LoRAs to be re-tested.
- **Consequences**:
  - *Positive*: Prevents latent burn-out and documents empirical evidence for every blacklisted checkpoint.
  - *Trade-off*: Requires updating `data/experimental_lora_audit.json` after each experimental visual QA wave.

---

## ADR-006: Repository Hygiene, `.gitignore` Enforcement & Agent Skill Governance

- **Status**: Accepted (`.gitignore`, `.agents/skills/comfyui-node-craft/SKILL.md`, `docs/`)
- **Context**: During rapid Phase 1 iteration, volatile runtime artifacts—including SQLite databases (`data/curation_manifest.db`, `data/dataset_450_manifest.db`, `data/sweep_rankings.db`, `sweep_rankings.db`), `data/synthesis.log`, `data/recipe_snapshots/`, and `613` files under `data/backups/`—became tracked in Git, bloating repository diffs and risking accidental overwrites of local workstation state on `git pull`.
- **Decision**:
  1. Harden `.gitignore` to block all SQLite DBs and WAL sidecars (`*.db`, `*.db-wal`, `*.db-shm`, `*.sqlite*`), logs (`*.log`, `data/synthesis.log`), rolling backups/snapshots (`data/backups/`, `data/recipe_snapshots/`, `*.bak*`), generated media/weights (`*.png`, `*.jpg`, `*.webp`, `*.safetensors`, `*.ckpt`, `*.pt`, `_rejected_mutations/`), and Python/OS caches (`__pycache__/`, `.venv/`, `.pytest_cache/`).
  2. Safely untrack previously committed runtime DBs, logs, backups, and snapshots via `git rm --cached` while preserving all local files on disk.
  3. Commit repository-local engineering playbooks (`.agents/skills/comfyui-node-craft/SKILL.md`) and the 4-document `docs/` suite alongside **SemVer (Semantic Versioning)** milestone tags (`v1.0.0-phase1`).
- **Alternatives Considered**:
  - *Keeping rolling backups and runtime SQLite DBs in Git*: Rejected because binary DB diffs are unreadable, cause merge conflicts, and pollute portfolio history.
- **Consequences**:
  - *Positive*: Clean, reproducible, portfolio-ready Git history with clear separation between versioned source/config templates and local runtime state.
  - *Trade-off*: Local runtime manifests (`data/*.db`) and backups (`data/backups/`) must be backed up outside Git (e.g., local drive archival).
