# Architecture Decision Records (ADRs)

> **Purpose**: An **ADR (Architecture Decision Record)** captures a high-impact technical decision alongside its context, rejected alternatives, and trade-offs. Each ADR below is grounded directly in the live `ComfyUI-Dataset-Workstation` codebase and written from first principles.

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
  - *Positive*: Guarantees zero invariant biometric leakage in `.txt` captions and eliminates wardrobe-malfunction token collisions on clothed tiers (`T1`/`T3`/`T4`).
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
  - *Positive*: Existing saved canvases (`Vespera_v2_Phase1_HyperStudio.json`, `Vespera_LoRA_StressTest_Lab.json`, `Vespera_ZIT_Cosplay_Pro_Upscale_FaceDetailer.json`, `Vespera_Phase2_3500_Solo_*.json`) remain forward-compatible across upgrades.
  - *Trade-off*: Slightly more defensive boilerplate in Python entrypoints and JS extension lifecycle hooks.

---

## ADR-003: Strict GUI vs. API Workflow Separation & Reverse-Sync Sanctity

- **Status**: Accepted (`scripts/sync_to_comfy.py`, `workflows/*.json`, `data/phase1_api_prompt_template.json`)
- **Context**: ComfyUI uses two fundamentally incompatible JSON formats:
  - **GUI Workflows** (`workflows/*.json` and `<ComfyUI>/user/default/workflows/*.json`) store a `nodes` list with human-curated LiteGraph layout coordinates (`pos`, `size`, `groups`, zoom `ds`).
  - **API (Application Programming Interface) Prompt Payloads** (`data/phase1_api_prompt_template.json`) store a flat dictionary keyed by node ID for headless `POST /prompt` submission.
  One-way copy scripts previously risked clobbering visual layout adjustments saved by the user inside ComfyUI.
- **Decision**:
  1. Keep GUI workflows exclusively in `workflows/` and headless API templates exclusively in `data/`. Never overwrite a GUI workflow with an API payload.
  2. Treat `<ComfyUI>/user/default/workflows` (resolved dynamically via `zit_paths.get_comfy_workflows_dir()`) as the visual source of truth. `scripts/sync_to_comfy.py` (`sync_workflows_protected`) compares modification timestamps (`st_mtime`): if ComfyUI's copy is newer by `> 1.0s`, it **reverse-syncs** the file back into workspace `workflows/`; if the repo copy is newer, it creates a `.pre_sync.bak` backup before forward-syncing.
  3. Enforce **Zero Hardlinks**: All file copies across `scripts/sync_to_comfy.py` and `tools/curation/dataset_450_webui.py` use `shutil.copy2` (true independent copies) and verify `st_nlink == 1`.
- **Alternatives Considered**:
  - *Symlinks or NTFS hardlinks between repo and ComfyUI*: Rejected to prevent accidental cross-directory mutations and comply with workstation zero-hardlink policy.
  - *Unidirectional repo-to-ComfyUI overwrite*: Rejected because it erases visual node arrangements.
- **Consequences**:
  - *Positive*: Visual canvas layouts are preserved across refactors, and headless batch dispatch (`dataset_450_webui.py`) operates independently via `data/phase1_api_prompt_template.json`.
  - *Trade-off*: Operators should run `scripts/sync_to_comfy.py` rather than manual drag-and-drop copying when syncing workflows.

---

## ADR-004: SQLite WAL Manifests & Unified FastAPI Curation Studio (`:8886`)

- **Status**: Accepted & Consolidated (`tools/curation/dataset_450_webui.py`, `tools/curation/recipe_core.py`; legacy `:8885` archived in `tools/curation/archive/`)
- **Context**: Reviewing hundreds of high-resolution renders alongside face crops, Laplacian pore scores, Red/Green skin ratios, `InsightFace` biometric scores, tier quotas, and background ComfyUI/JoyCaption/Visual-QA jobs requires fast local state persistence without the operational overhead of a client-server database (like PostgreSQL). Standard **SQLite (Structured Query Language Lite)** rollback-journal mode suffers from `database is locked` errors when concurrent HTTP requests and background polling threads read and write simultaneously.
- **Decision**:
  1. Consolidate curation onto the unified **FastAPI** application (`tools/curation/dataset_450_webui.py`, `127.0.0.1:8886`, `data/dataset_450_manifest.db`), retiring the earlier `:8885` `curation_studio_webui.py` into `tools/curation/archive/` and sharing LoRA catalog helpers in `tools/curation/recipe_core.py`.
  2. Configure every SQLite connection with **WAL (Write-Ahead Logging)** (`PRAGMA journal_mode=WAL;`) and a 5-second lock wait (`PRAGMA busy_timeout=5000;`), enabling concurrent readers while a writer commits.
- **Alternatives Considered**:
  - *Maintaining two overlapping FastAPI studios (`:8885` and `:8886`)*: Rejected in v2.0.0 because duplicated recipe/UI logic created maintenance drift.
  - *Flat JSON manifest files*: Rejected due to race conditions on concurrent browser clicks and O(N) full-file rewrites on every rating change.
  - *External PostgreSQL/Redis stack*: Rejected as unnecessary infrastructure complexity for a single-workstation desktop pipeline.
- **Consequences**:
  - *Positive*: Sub-millisecond local queries, crash-safe atomic transactions, zero external database daemon management, and a single UX surface.
  - *Trade-off*: WAL mode generates transient `-wal` and `-shm` sidecar files alongside `.db` files, which must be excluded from Git (see ADR-006).

---

## ADR-005: Persistent Experimental LoRA Audit Ledger & Anti-Burn Normalization

- **Status**: Accepted (`data/experimental_lora_audit.json`, `zit_hyper_lora_loader_node.py`, `data/cosplay_lora_recipes.json`, `data/phase2_3500_solo_recipe.json`)
- **Context**: **Z-Image-Turbo (ZIT)** uses low-step distilled sampling where stacking excessive cumulative LoRA weights burns out latent contrast and skin micro-texture, and unvetted experimental style LoRAs can hijack facial identity or hallucinate anatomical defects.
- **Decision**:
  1. **Runtime Weight Ceiling**: `ZITHyperLoRALoaderNode` includes an **Anti-Burn Dynamic Limiter** (default `Auto Normalization (2.0 max)`). If the sum of `abs(strength_model)` across active LoRAs exceeds the ceiling, all active model and **CLIP (Contrastive Language-Image Pre-training)** weights are proportionally scaled down to fit the ceiling.
  2. **Persistent QA Blacklist**: Track experimental LoRA pass/fail outcomes and failure notes in `data/experimental_lora_audit.json`. LoRAs with `0%` pass rates across Wave 01 review (`Experimental-Another_Earth.safetensors`, `Experimental-Daniel_Hahn_Style.safetensors`, `Experimental-Midjourney_Aesthetic.safetensors`) are explicitly listed in `"blacklisted"`.
  3. **Isolated Inference Recipes**: Isolate creative Cosplay Studio and Phase 2 Gold Master solo stacks in dedicated recipe JSONs (`data/cosplay_lora_recipes.json`, `data/phase2_3500_solo_recipe.json`, `data/phase2_3500_cosplay_recipe.json`) so inference tweaks never contaminate dataset curation recipes.
- **Alternatives Considered**:
  - *Ad-hoc mental tracking of bad LoRAs*: Rejected because institutional amnesia between sessions caused previously failed LoRAs to be re-tested.
- **Consequences**:
  - *Positive*: Prevents latent burn-out and documents empirical evidence for every blacklisted checkpoint.
  - *Trade-off*: Requires updating `data/experimental_lora_audit.json` after each experimental visual QA wave.

---

## ADR-006: Repository Hygiene, `.gitignore` Enforcement & Agent Skill Governance

- **Status**: Accepted (`.gitignore`, `.gitattributes`, `.agents/skills/comfyui-node-craft/SKILL.md`, `docs/`)
- **Context**: During rapid Phase 1 iteration, volatile runtime artifacts—including SQLite databases (`data/curation_manifest.db`, `data/dataset_450_manifest.db`, `data/sweep_rankings.db`), logs (`data/synthesis.log`), `data/recipe_snapshots/`, `scratch/` scripts, personal workflow variants, and `600+` backup files under `data/backups/`—became tracked in Git, bloating repository diffs and risking accidental overwrites of local workstation state on `git pull`.
- **Decision**:
  1. Harden `.gitignore` to block all SQLite DBs and WAL sidecars (`*.db`, `*.db-wal`, `*.db-shm`, `*.sqlite*`), logs (`*.log`, `data/synthesis.log`, `data/ui_usage_telemetry.jsonl`), rolling backups/snapshots (`data/backups/`, `data/recipe_snapshots/`, `*.bak*`), generated media/weights (`*.png`, `*.jpg`, `*.webp`, `*.safetensors`, `*.ckpt`, `*.pt`, `_rejected_mutations/`), `scratch/`, volatile runtime JSON dumps (`data/dataset_450_config.json`, `data/last_comfy_api_prompt.json`, `data/*dossier.json`), `data/packs/adult/`, and legacy personal workflows (retaining only the 8 flagship public workflows).
  2. Safely untrack previously committed runtime artifacts via `git rm --cached` while preserving all local files on disk, and enforce cross-platform line endings via `.gitattributes` (LF for `.py`/`.json`/`.md`/`.html`/`.js`, CRLF for `.ps1`/`.bat`).
  3. Commit repository-local engineering playbooks (`.agents/skills/comfyui-node-craft/SKILL.md`) and the 4-document `docs/` suite alongside **SemVer (Semantic Versioning)** milestone tags (`v1.0.0-phase1`, `v2.0.0`).
- **Alternatives Considered**:
  - *Keeping rolling backups and runtime SQLite DBs in Git*: Rejected because binary DB diffs are unreadable, cause merge conflicts, and pollute portfolio history.
- **Consequences**:
  - *Positive*: Clean, reproducible, portfolio-ready Git history with clear separation between versioned source/config templates and local runtime state.
  - *Trade-off*: Local runtime manifests (`data/*.db`) and backups (`data/backups/`) must be backed up outside Git (e.g., local drive archival).

---

## ADR-007: SFW-by-Default Core with Drop-In Optional Adult Content Packs & Feature Flags

- **Status**: Accepted (`zit_content_packs.py`, `zit_data.py`, `zit_nodes.py`, `zit_matrix_sequencer_node.py`, `scripts/export_adult_pack.py`, `tests/test_content_packs.py`)
- **Context**: Public GitHub distribution requires a **SFW (Safe For Work)** default repository free of explicit nudity/boudoir prompt vaults, while existing local users and saved ComfyUI workflows still reference legacy dropdown options (`rating_mode`, `wardrobe_level`, `cosplay_spice_level`, Tier 2 anatomy slots). Simply deleting `COMBO` dropdown values from ComfyUI node `INPUT_TYPES` would break saved workflow validation and trigger runtime `KeyError` crashes.
- **Decision**:
  1. **Feature Flag & Pack Loader (`zit_content_packs.py`)**: Gate all adult/boudoir/explicit Tier-2 and legacy Tier-5 content behind `is_adult_pack_enabled()`, which requires *both* `ZIT_ENABLE_ADULT_PACK=1` (read from process environment or `<REPO_ROOT>/.env` without external dependencies) *and* the presence of `data/packs/adult/` (gitignored).
  2. **Schema-Preserving `COMBO` Fallback**: Keep ComfyUI node `INPUT_TYPES` `COMBO` option lists intact with SFW defaults (`"🍷 SFW Editorial & Haute Couture"` in `ZITMasterPromptWorkstation`), while routing explicit/NSFW selections (`ZITDynamicWardrobeEngine`, `ZITMasterPromptWorkstation`, `ZITMatrixSequencerNode` Boudoir spice filter) safely back to SFW editorial/couture pools whenever the adult pack is disabled or absent.
  3. **Dynamic Runtime Hydration (`zit_data.refresh_adult_content()`)**: Populate or clear `POSES_POOL_NSFW`, `EXPRESSIONS_POOL_NSFW`, `PHYSICS_POOL_NSFW`, `LORA_TIER5_EXPLICIT`, and `WARDROBE_DATA` in place so `ZIT_ENABLE_ADULT_PACK` toggles cleanly without mutating import bindings.
  4. **Maintainer Packager (`scripts/export_adult_pack.py`)**: Validate `data/packs/adult/manifest.json` and export a standalone drop-in zip archive (`dist/ComfyUI-Dataset-Workstation-Adult-Pack-v2.0.0.zip`) with `INSTALL_ADULT_PACK.txt` for companion distribution.
- **Alternatives Considered**:
  - *Removing NSFW `COMBO` choices from Python node schemas*: Rejected because ComfyUI rejects saved workflows whose `widgets_values` contain values absent from `INPUT_TYPES`.
  - *Shipping adult vaults directly inside the public Git tree*: Rejected to keep the public GitHub repository SFW-by-default and compliant with platform norms.
- **Consequences**:
  - *Positive*: Zero broken schemas on fresh installs, clean SFW-by-default Git repository verified by `tests/test_content_packs.py`, and frictionless 3-step opt-in for adult-pack users.
  - *Trade-off*: Maintainers must keep `data/packs/adult/manifest.json` synchronized when adding new optional pack vaults.

---

## ADR-008: Cross-Platform Portable Path Resolution & Relative ComfyUI Output Routing

- **Status**: Accepted (`zit_paths.py`, `zit_output_path_node.py`, `zit_biometric_culling_gate_node.py`, `data/dataset_450_config.example.json`, `.env.example`, `tests/test_portability.py`)
- **Context**: Early Phase 1 scripts, workflow templates, and curation studio defaults embedded workstation-specific absolute Windows paths (`D:\...` / `C:\Users\...`), causing immediate startup failures on Linux, macOS, and other Windows installations where ComfyUI lives in a different directory.
- **Decision**:
  1. **Centralized Resolver (`zit_paths.py`)**: Resolve `get_comfy_root()`, `get_comfy_output_dir()`, `get_comfy_loras_dir()`, `get_comfy_custom_nodes_dir()`, `get_comfy_workflows_dir()`, `get_workspace_dir()`, `get_logs_dir()`, `get_comfy_url()`, and `get_ollama_url()` using deterministic priority:
     1. Explicit environment or `.env` override (`ZIT_COMFY_ROOT`, `ZIT_COMFY_OUTPUT_DIR`, etc., supporting `~` and relative paths).
     2. Active ComfyUI `folder_paths` runtime (for output directory inside ComfyUI).
     3. Auto-detection when installed under `<ComfyUI>/custom_nodes/<repo>`.
     4. Sibling `<parent>/ComfyUI` directory if present.
     5. Portable local fallback (`<REPO_ROOT>/comfyui_local`).
  2. **Relative Node & Config Contracts**: `ZITOutputPathNode` maps relative subfolders against `folder_paths.get_output_directory()`, `ZITBiometricCullingGateNode` resolves relative `golden_anchor_dir` paths against `get_comfy_output_dir()`, and `data/dataset_450_config.example.json` ships blank `workspace_dir`/`staging_dir` fields hydrated dynamically at runtime by `dataset_450_webui.py`.
  3. **Automated Zero-Hardcode Guard (`tests/test_portability.py`)**: Enforce a regex regression test across active runtime files, configs, and public workflows (`tests/test_workflows_and_recipes.py`) so hardcoded user paths can never regress into tracked source files.
- **Alternatives Considered**:
  - *Requiring every user to manually edit Python constants after cloning*: Rejected due to poor developer experience and merge conflicts on `git pull`.
- **Consequences**:
  - *Positive*: True clone-and-run portability across Windows PowerShell and Linux/macOS bash while preserving 100% backward compatibility with local `.env` overrides.
  - *Trade-off*: Operators installing ComfyUI in a non-standard location outside parent/sibling folders should set `ZIT_COMFY_ROOT` in `.env`.
