# Vespera ZIT Pipeline Architecture Specification

> [!NOTE]
> **Document Type:** Generative AI Workflow & Pipeline Architecture  
> **Project:** Vespera ZIT (Zero-Shot Image Transfer) Autonomous Pipeline  
> **Status:** Active (Phase 2 Execution)

This document serves as the industry-standard technical specification for the Vespera ZIT dataset curation and rendering pipeline. It outlines the modular Node Graph Architecture, parameter tolerances, and procedural staging required to iteratively lock biological proportions and facial identity without corrupting the underlying diffusion latents.

---

## 🏗️ Phase 1: The Biometric Chassis (Baseline Dataset)

**Reference GUI Workflow File:** 1_Qwen_Dynamic_Wardrobe_Scene_Zit.json

**Objective:** Generate the foundational dataset to bake the physical biometric chassis and core anatomical proportions (creating the V4 LoRA). 
**Execution Rule:** High variance exploration. Broad environmental sweeps to train the model on how the subject exists in various lighting conditions.

### Node Architecture
```mermaid
graph TD
    subgraph "Dynamic Character Generation Engine"
        Q1[Qwen-3-4B Dynamic LLM Engine] --> Q2(Qwen Dynamic Wardrobe Synthesizer)
        Q1 --> Q3(Qwen Dynamic Scene Architect)
    end
    
    Q2 --> B
    Q3 --> B
    B[Refactored Prompt Workstation<br>Deterministic Agnostic Master] -->|Dense Biometric Data| D[Base KSampler]
    D --> E[VAE Decode]
    E --> F[Save Raw Image]
    
    style Q1 stroke:#9b59b6,stroke-width:2px
    style B stroke:#e74c3c,stroke-width:2px
```

### Core Settings
- **Lighting Node:** `🎲 Dynamic / Random Scene Sweep` (130+ Environments)
- **Base Model:** Lumina 2 / Flow-Match architecture
- **Upscaling:** None. Raw 1:1 latents required for pure training data.

---

## 🎯 Phase 2: Refinement & Facial Anchoring (Current)

**Reference GUI Workflow File:** Vespera_Phase2_GUI_Master.json

**Objective:** Tighten the renders for the 2nd bake. We discard environmental variance to strictly audit the V4 LoRA's anatomy, then introduce PuLID to enforce an exact 1:1 facial match with the anchor images. 
**Execution Rule:** Surgical compartmentalization. No global upscalers. No stacked global LoRAs.

### Phase 2a: V4 LoRA Baseline Sweep
Before introducing facial anchors, we mathematically lock the V4 Character LoRA to ensure the biological foundation is pristine.

* **Target:** Find the exact LoRA strength where anatomy peaks before vector collision/burn.
* **Lighting:** Locked to `"Minimalist Editorial Studio"` to remove atmospheric shadows and provide clinical visibility.
* **Engine:** AutoParameterMutator + Qwen Vision Critic.

### Phase 2b: Identity & Micro-Texture Injection
Once V4 is locked, we introduce the Identity Anchor (PuLID) and localized detailing.

* **PuLID Anchor:** Applied at `~0.55` weight. It enforces jawline and eye-spacing mathematically at runtime without altering the UNet like a LoRA.
* **Dual Detailer Cascade:** Face and Hand detailers correct micro-anatomy. 
* **Micro-Skin LoRA:** Injected *exclusively* into the FaceDetailer pipe. Forces hyper-realistic pores without deep-frying the global composition.

### Phase 2 Node Architecture
```mermaid
graph TD
    subgraph "The Global Base"
        A[Ves_ZIT_V4 LoRA] --> B(Base KSampler)
        L[Lighting: Minimalist Studio] --> B
    end

    subgraph "Identity Anchor"
        C[PuLID / FaceID] -->|Weight: 0.55| B
    end

    subgraph "Localized Detail Cascade"
        B -->|Raw Latent| D[Hand Detailer]
        D --> E[Face Detailer]
        S[Micro-Skin LoRA] -.->|Injected Only Here| E
    end

    subgraph "Dataset Export"
        E --> F[Save Image]
        U[Ultimate SD Upscale] -.->|BYPASSED / REMOVED| F
    end
    
    style L stroke:#3498db,stroke-width:2px
    style C stroke:#e74c3c,stroke-width:2px
    style S stroke:#9b59b6,stroke-width:2px
    style U stroke:#e74c3c,stroke-dasharray: 5 5
```

### Core Settings (Lumina 2 Mathematical Baseline)
- **KSampler CFG:** `4.0` (Prevents muddying, enforces prompt adherence)
- **PAG (Perturbed Attention Guidance):** `1.15` (Suppresses background artifacting)
- **Detailer CFG:** `4.0` (Prevents localized latent frying)
- **Upscaling:** STRICTLY PROHIBITED.

---

## 🌟 Phase 3: Production Masterpieces (TBD)

**Reference GUI Workflow File:** TBD

**Objective:** Final high-fidelity rendering for production use.
**Execution Rule:** Full unleash.

* **Architecture (Projected):** Single, unified God-Tier Phase 2 Character LoRA.
* **Detailing:** Active Face/Hand detailers.
* **Upscaling:** Re-introduce `Ultimate SD Upscale` (4x-UltraSharp) to generate 4K UHD masterpieces.
* **Lighting:** Return to `🎲 Dynamic / Random Scene Sweep` for cinematic variance.
