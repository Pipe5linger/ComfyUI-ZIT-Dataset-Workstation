# 🌟 Zero-to-Hero: The Master Guide to ZIT Dataset Curation & Synthetic LoRA Training
> *From a Messy Folder of Photos to a Production-Grade Foundation Character LoRA — Designed for Complete Beginners and Studio Veterans Alike.*

---

## 🧭 Introduction: Why Most LoRAs Fail (And How We Fix It)

If you have ever tried to train an AI model or Low-Rank Adaptation (LoRA) on yourself or a model, you probably experienced the classic frustration:
1. You threw 30 random phone photos into a trainer.
2. The model learned the character's face, but it **also** learned the dirty mirror, the one red shirt they wore in 10 photos, and the bad fluorescent lighting.
3. When you prompted for them on a beach in a leather jacket, the model gave you a distorted monster or kept putting them back in their living room.

This is called **catastrophic entanglement** (or "overfitting"). When the AI can't distinguish between the **person's bone structure** and the **background / clothes**, the model is ruined.

### The Zero-Shot Image Transfer (ZIT) Solution
This guide teaches you the exact end-to-end pipeline used by professional synthetic studios. It takes any collection of raw photos—whether 50 shots from an iPhone or 2,000 studio RAW files spanning 15 years—and curates them into the **"Golden 50" Reference Matrix**. 

From there, it feeds them into an automated **ComfyUI HyperStudio Engine** that generates a pristine, mathematically balanced synthetic dataset for training without burning clothing or environments into the identity.

Best of all: **You don't need to know Python, and you don't even need prior ComfyUI experience.** Everything is broken down step-by-step.

```mermaid
flowchart LR
    A["Raw Photos / CR2 / JPG"] --> B["1. Rapid Extraction & EXIF Fix"]
    B --> C["2. Vision Model (VLM) Scan"]
    C --> D["3. Interactive HTML Reviewer"]
    D --> E["4. ComfyUI 50-Pose HyperStudio"]
    E --> F["5. Foundation LoRA Bake"]
    F --> G["👑 Living Character Asset"]
```

---

## 🛠️ System Requirements & What You Need

You do not need a \$20,000 server. This pipeline was battle-tested and optimized specifically for **consumer hardware**:

* **Operating System**: Windows 10 or 11 (64-bit)
* **Graphics Card (GPU)**: NVIDIA RTX 3060 (12GB), RTX 4070 (12GB), or higher. *(Minimum 12GB VRAM recommended for training)*.
* **Storage**: SSD (NVMe preferred) with at least 50 GB free space.
* **Software Prerequisites**:
  * [ComfyUI](https://github.com/comfyanonymous/ComfyUI) installed.
  * [Ollama](https://ollama.com/) (Free local AI engine used for the visual scanner).
  * [Python 3.10 or 3.11](https://www.python.org/).

---

## 📂 Step 1: Raw Image Ingestion & The "SIDELONG" Problem

When you gather photos from cameras (Canon `.CR2`, Nikon `.NEF`, Sony `.ARW`) or old hard drives:
* Professional raw camera files are massive (20–40 MB each).
* Half the portrait-mode photos will show up **sideways** on Windows because the camera's gyroscope tag (EXIF orientation) isn't respected by AI models.

### How We Solve This in Seconds:
Instead of opening 1,500 photos one-by-one in Photoshop:
1. Every RAW file (`.CR2`) already has an ultra-high-resolution, fully-developed JPEG embedded inside it by the camera hardware.
2. We run our automated extractor script:
```powershell
python "scripts/extract_and_orient.py" --input "input/raw_vault/" --output "input/Raw_Staging/all"
```
3. **What happens**: In under 60 seconds, 1,500 pristine 24-megapixel JPEGs are extracted on pure CPU, and every vertical portrait is automatically rotated upright.

> [!TIP]
> Always keep all your extracted photos in a single folder named `all`. Do not sort them manually into folders—our vision AI will do that for you next!

---

## 🧠 Step 2: The Semantic Vision Model (Why OpenCV Fails)

In traditional computer vision, people used mathematical filters (like OpenCV Haar cascades or blur detectors) to find faces. 

**Why that fails miserably:**
* It has zero concept of beauty or flattery. An accidental mid-sneeze blink looks "sharp" to code.
* It mistakes pets, fluffy cats, textured wallpaper, and sofa pillows for human skin.
* It cannot tell if the subject is smiling, making a quirky face, or wearing a neon costume.

### Enter the Vision-Language Model (VLM)
We use a local, private vision model running through Ollama (`qwen2.5vl:3b`). It looks at every image with human-level intelligence and extracts structured metadata:

```json
{
  "subject_visible": true,
  "framing": "close_up",
  "tier": "Tier 1: Identity Anchor",
  "flattery_score": 9.4,
  "sharpness": "high",
  "expression": "smile",
  "angle": "3/4 right",
  "suitable_as_anchor": true
}
```

### Running the VLM Scanner:
```powershell
python "scripts/curation/vlm_tier_curator.py" --model qwen2.5vl:3b
```
The model walks through the entire folder, scores lighting, expression, and sharpness, and automatically sorts the best photos into the **4 Matrix Tiers**.

---

## 🏛️ Step 3: Understanding the 4-Tier Matrix (The 50 Poses)

A balanced character LoRA requires 50 reference slots mapped across 4 specific photographic disciplines:

| Tier | Name | Target Framing | Why It Matters |
| :--- | :--- | :--- | :--- |
| **Tier 1** | **Identity Anchors** *(15 Slots)* | Macro close-ups & headshots | Locks in eye color, iris flecks, nose bridge, jawline contour, and micro-pores. |
| **Tier 2** | **Raw Anatomy** *(10 Slots)* | Mid-body, torso & cowboy | Locks in natural waist-to-hip ratio, bust silhouette, athletic posture, and skin roll-off. |
| **Tier 3** | **Wardrobe Agnosticism** *(15 Slots)* | Varied outfits & couture | Teaches the model what clothes look like so it doesn't permanently weld one outfit to the body. |
| **Tier 4** | **3D Spatial Awareness** *(10 Slots)* | Full-length head-to-toe | Teaches depth, perspective, leg proportions, dynamic walking, and floor contact shadows. |

---

## 🖥️ Step 4: The 1-Click Interactive Reviewer (`amy_curation_reviewer.html`)

Nobody wants to scroll through 1,500 images in Windows Explorer. 

Inside the staging folder, open [`amy_curation_reviewer.html`](file:///input/raw_staging/amy_curation_reviewer.html) directly in any web browser.

### Features at a Glance:
1. **Tabs for Tiers 1 through 4**: Switch instantly between Portraits, Anatomy, Outfits, and Spatial.
2. **Visual Score Badges**: See the VLM Flattery Score (e.g. `9.4/10`), expression, and lighting.
3. **The "Swap Alt" Button**: Don't like a specific photo? Click **🔄 Swap Alt** to open a tray of runner-up photos evaluated for that exact slot and pick your favorite with one click.
4. **Export Button**: Hit **💾 Export Curated Manifest** to generate your locked `amy_golden_50_curated_manifest.json` ready for generation.

---

## ⚡ Step 5: The ComfyUI HyperStudio Engine

Now we bring those 50 reference slots into ComfyUI to synthesize our balanced master dataset.

### Safe Launch (Zero-VRAM Mode)
If you have an ongoing training run or want to inspect workflows without risking a GPU crash:
* Double-click [`START_COMFY_ZERO_VRAM.bat`](file:///./START_COMFY_ZERO_VRAM.bat).
* It forces ComfyUI onto the CPU and disables CUDA, using 0 MB of VRAM.

### The 15-Node Architecture:
Open [`Amy_Phase1_HyperStudio.json`](file:///./user/default/workflows/Amy_Phase1_HyperStudio.json) in ComfyUI:

```mermaid
graph TD
    UNET["UNETLoader (Z-Image Turbo)"] --> HYPER["ZITHyperLoRALoader (Tier Recipes)"]
    CLIP["CLIPLoader (Qwen 3.4B Lumina2)"] --> HYPER
    SEED["PrimitiveNode (Master Seed)"] --> POSE["PoseActionNode (50 Poses)"]
    SEED --> PROMPT["PromptWorkstation (Biometrics)"]
    SEED --> KSAMPLE["KSampler (8 Steps FlowMatch)"]
    POSE -->|Active Tier Tag| HYPER
    POSE -->|Pose Text| PROMPT
    HYPER --> KSAMPLE
    PROMPT -->|Conditioning| KSAMPLE
    KSAMPLE --> VAE["VAEDecode"] --> SAVE["SaveImage (ZIT_Phase1_Studio)"]
```

### Why This Engine is Revolutionary:
1. **`ZITHyperLoRALoader`**: Reads [`tier_lora_recipes_amy_phase1.json`](file:///./custom_nodes/ComfyUI-Vespera-ZIT/data/tier_lora_recipes_amy_phase1.json) and dynamically modulates anatomical and skin texture sliders depending on which tier is currently rendering.
2. **8-Step FlowMatch Lightning Speed**: Generates each 1024x1024 image in ~2 seconds. The full 50-pose sweep completes in under 2 minutes!
3. **Deterministic Seed Sync**: Tying all nodes to the master `PrimitiveNode` ensures every single pose is perfectly reproducible.

---

## 🍳 Step 6: Training the Foundation LoRA (`ai-toolkit`)

Once your 50 (or 250 with 5 rounds) synthetic studio images are saved to disk with their captions:

1. Open `config.yaml` in `ai-toolkit`.
2. Configure the consumer-silicon safety settings:
   * **Model Architecture**: `zimage` (Z-Image Turbo)
   * **Quantization**: `qtype: qfloat8` (Keeps VRAM under 11.5 GB on a 12GB RTX 4070)
   * **Optimizer**: `adamw8bit` with `lr: 0.0002`
   * **LoRA Rank**: `rank: 64`, `alpha: 64`
   * **Steps**: `3000` with saves every `250` steps.
3. Launch the trainer:
   ```powershell
   python run.py config.yaml
   ```

### CPU-Only Health Telemetry:
You can audit the training health at any moment without disturbing GPU memory:
```powershell
python "scratch/scan_checkpoints.py"
```
* **What to look for**: L2 Norm growth should rise smoothly by ~2.5% to 3.5% every 250 steps, with weight values staying comfortably between `[-0.20, +0.20]`.

---

## 🚀 Step 7: The Seamless Phase Upgrade

Once your Phase 1 LoRA is baked (`subject_a_zit_phase1.safetensors`), you never have to rebuild your workflows for Phase 2 or Phase 3.

* In [`tier_lora_recipes_amy_phase1.json`](file:///./custom_nodes/ComfyUI-Vespera-ZIT/data/tier_lora_recipes_amy_phase1.json), simply flip:
  ```json
  "master_identity": {
    "lora": "subject_a_zit_phase1.safetensors",
    "default_strength_model": 1.0,
    "default_strength_clip": 1.0,
    "enabled": true
  }
  ```
The entire studio immediately adopts Subject_A’s new likeness across all future sweeps, moving effortlessly from foundation fabrication to production hyper-studio!

---

## 📚 Summary Checklist for Beginners

- [x] **Consolidate** all RAW or JPG photos into `input/ZIT_Raw_Staging/all`.
- [x] **Run Orientation Script** to extract embedded JPEGs and rotate upright.
- [x] **Run VLM Curator** (`vlm_tier_curator.py`) to score and classify images with `qwen2.5vl`.
- [x] **Open Reviewer** (`amy_curation_reviewer.html`) to lock the Golden 50.
- [x] **Open ComfyUI** and load `Amy_Phase1_HyperStudio.json`.
- [x] **Run the 50-Pose Sweep** to generate the training dataset in minutes.
- [x] **Bake the LoRA** in `ai-toolkit` with `qfloat8` and Rank 64.
- [x] **Plug Baked LoRA** into `master_identity` and celebrate!
