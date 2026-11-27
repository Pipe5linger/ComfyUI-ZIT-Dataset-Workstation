---
name: comfyui-node-craft
description: Engineering playbook for ComfyUI custom Python nodes, LiteGraph JavaScript frontend extensions, safe safetensors architecture checks, and canvas-preserving GUI workflow JSON surgery. Use when creating, debugging, or refactoring ComfyUI custom nodes, web/*.js extensions, or saved workflow JSON files.
---

# ComfyUI Node Craft

Production engineering standard for authoring and maintaining ComfyUI custom nodes, LiteGraph JS widgets, and workflow JSON files in `ComfyUI-ZIT-Dataset-Workstation` without breaking saved graphs or clobbering human-curated canvas layouts.

---

## 1. Python Custom Node Invariants (`INPUT_TYPES` & Widget Stability)

- **Never Reorder Existing `required` Inputs**: ComfyUI serializes widget values in GUI workflows by **positional array index** (`widgets_values: [...]`). Inserting a new widget in the middle of `required` shifts every subsequent index and silently corrupts every saved workflow.
  - **Safe Pattern**: Always append new parameters to the **end** of `optional` (with safe defaults), or provide an explicit migration helper when a breaking schema bump is unavoidable.
- **Explicit Return Contracts**: Always define `RETURN_TYPES`, `RETURN_NAMES`, `FUNCTION`, and `CATEGORY` cleanly, and ensure `IS_CHANGED` returns deterministic hashes when reading external JSON vaults/recipes so ComfyUI's execution cache invalidates properly.
- **VRAM & Encoding Hygiene**:
  - Open all JSON/text files with `encoding="utf-8"` explicitly (prevents Windows `cp1252` charmap crashes).
  - Never create hardlinks (`os.link`)—always use `shutil.copy2` for backups or copies.
  - Route all image outputs strictly to `D:\AI\Projects\ComfyUI\output`.

---

## 2. LiteGraph JS Extension Rules (`web/*.js`)

- **`onNodeCreated` vs. `onConfigure` Hydration Trap**:
  - When a saved workflow loads, ComfyUI runs `onNodeCreated` **first** (with default widget values) and `onConfigure` **second** (restoring saved `widgets_values`).
  - **Rule**: Never rely solely on `onNodeCreated` to toggle widget visibility or populate dynamic dropdowns (e.g., `custom_recipe_path` flickering or resetting on reload). Run UI sync logic in **both** `onNodeCreated` and `onConfigure` (and inside widget `callback` hooks), wrapped in `requestAnimationFrame` if layout resizing (`node.computeSize()`) is required.
- **Guard Against Missing Widgets**: Always resolve widgets by `.name` (`node.widgets?.find(w => w.name === "...")`), never by hardcoded array index.

---

## 3. Safetensors Architecture Guard (Z-Image-Turbo Compatibility)

Never stack SDXL, SD 1.5, or Flux LoRAs onto a Z-Image-Turbo (ZIT) pipeline—they silently degrade output or crash key-matching.

- **Pre-Flight Header Inspection**: Before adding any `.safetensors` LoRA to a recipe or vault, inspect its header metadata/tensor keys (without loading weights into VRAM) via Python:
  - Read the 8-byte little-endian uint64 header length and parse the JSON header.
  - Verify tensor key prefixes match the target DiT/ZIT architecture rather than SDXL (`lora_unet_down_blocks`, `lora_te2_`) or Flux (`lora_unet_double_blocks`) when those are incompatible with the target loader.
- **Blacklist Cross-Check**: Check `data/experimental_lora_audit.json` before wiring experimental LoRAs into production recipes.

---

## 4. Canvas Layout Sanctity & Workflow Reverse-Sync

- **GUI vs. API Workflows**:
  - GUI workflows (`D:\AI\Projects\ComfyUI\user\default\workflows\*.json`) hold human-curated LiteGraph coordinates (`pos`, `size`, `groups`, `flags`, `ds`).
  - API payloads (`data/phase1_api_prompt_template.json`) are flat node-ID dictionaries for `/prompt`. **Never** overwrite a GUI workflow with an API payload.
- **Surgical In-Place Edits Only**: When updating a node's `widgets_values` or `inputs` inside a GUI workflow JSON, mutate **only** that specific node object in place. Never regenerate the `nodes` array or alter `pos`, `size`, `groups`, or `ds`.
- **Reverse-Sync Priority**: `D:\AI\Projects\ComfyUI\user\default\workflows` is the visual source of truth. Always compare timestamps before syncing (`scripts/sync_to_comfy.py`): if ComfyUI's copy is newer, reverse-sync it back into workspace `workflows/` instead of overwriting it.
- **Mandatory Backup Before Surgery**: Always copy (`Copy-Item` / `shutil.copy2`) the target workflow JSON to `data/backups/<name>_pre_<tag>_<YYYYMMDD_HHMMSS>.json` before modifying it.

---

## 5. Verification Checklist

Before declaring any node or workflow change complete:
1. `python -m py_compile <modified_node.py>` passes with exit code 0.
2. Modified JSON files parse cleanly as UTF-8 (`json.load`).
3. No widget index regressions on existing saved workflows.
4. No hardlinks created and no GUI canvas coordinates altered.
