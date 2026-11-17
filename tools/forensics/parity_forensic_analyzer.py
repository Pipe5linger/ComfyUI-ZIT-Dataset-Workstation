"""
Module  : parity_forensic_analyzer.py
Package : ComfyUI-ZIT-Dataset-Workstation / Forensics Suite
Purpose : Differential Variance Analysis for Facial Parity Drift.
          Compares an S-Tier Ground Truth Champion against a Drifted/Failed card
          under identical LoRA stacks to isolate root cause variables:
          1. Semantic Token Interference (Adjectives, colors, conflicting ethnic/age vectors)
          2. Camera Optics & Focal Length Distortion (Lens mm, perspective stretch)
          3. Lighting Rigs & Shadow Falloff (Hard flash vs diffused wrap)
          4. Latent Pixel Density (Framing distance vs facial resolution)
"""

import json
import re
from pathlib import Path
from typing import Dict, Any, List, Tuple

BASE_DIR = Path(r"d:\AI\Projects\ComfyUI-ZIT-Dataset-Workstation")
WORKSPACE_DIR = Path(r"D:\AI\Projects\ComfyUI\output\ZIT_Phase1_Workspace")
VAULT_DIR = BASE_DIR / "Golden_Vault_Archive"

# Heuristics for token vectors known to bias facial bone structure or age
AGE_BIAS_TOKENS = ["mature", "weathered", "harsh", "dramatic shadows", "chiseled", "creases", "wrinkles", "intense"]
ETHNIC_DRIFT_TOKENS = ["latina", "bronze", "golden", "amber", "tan", "african", "asian", "exotic", "oriental"]
OPTICAL_DISTORTION_LENSES = ["24mm", "28mm", "35mm", "wide angle", "fisheye"]
PORTRAIT_GOLDEN_LENSES = ["50mm", "85mm", "105mm", "medium format", "telephoto"]

def load_meta(filepath: Path) -> dict:
    if filepath.exists():
        try:
            return json.loads(filepath.read_text(encoding="utf-8"))
        except Exception as e:
            print(f"Error reading {filepath}: {e}")
    return {}

def extract_tokens(text: str) -> set:
    words = re.findall(r"\b[a-zA-Z0-9_\-']+\b", text.lower())
    return set(words)

def analyze_differential_variance(champion_meta: dict, drifted_meta: dict) -> Dict[str, Any]:
    champ_fn = champion_meta.get("filename", "CHAMPION")
    drift_fn = drifted_meta.get("filename", "DRIFTED")
    
    tier = drifted_meta.get("tier", "T1")
    slot_id = drifted_meta.get("slot_id", -1)
    
    # 1. Prompt Token Variance
    champ_caption = champion_meta.get("training_caption", "")
    drift_caption = drifted_meta.get("training_caption", "")
    
    champ_tokens = extract_tokens(champ_caption)
    drift_tokens = extract_tokens(drift_caption)
    
    unique_to_drift = drift_tokens - champ_tokens
    shared_tokens = drift_tokens & champ_tokens
    
    # Check for known bias vectors in the drifted tokens
    flagged_age_tokens = [t for t in unique_to_drift if any(b in t for b in AGE_BIAS_TOKENS)]
    flagged_ethnic_tokens = [t for t in unique_to_drift if any(b in t for b in ETHNIC_DRIFT_TOKENS)]
    
    # 2. Camera Optics & Perspective
    champ_optics = champion_meta.get("optics", "")
    drift_optics = drifted_meta.get("optics", "")
    
    is_wide_angle = any(lens in drift_optics.lower() for lens in OPTICAL_DISTORTION_LENSES)
    
    # 3. Framing & Pixel Density
    champ_framing = champion_meta.get("framing", "medium")
    drift_framing = drifted_meta.get("framing", "medium")
    is_distance_starved = (drift_framing == "full-body" and champ_framing in ["macro", "close-up", "medium"])
    
    # 4. Lighting & Shadow Falloff
    champ_lighting = champion_meta.get("lighting", "")
    drift_lighting = drifted_meta.get("lighting", "")
    has_harsh_shadows = any(term in drift_lighting.lower() for term in ["hard direct flash", "drop shadows", "theatrical rim", "harsh"])

    # Formulate Root Cause Diagnosis & Prescriptive Cure
    diagnoses = []
    prescriptions = []

    if flagged_age_tokens:
        diagnoses.append(f"Age & Nasolabial Drift detected: unique tokens {flagged_age_tokens} added high-frequency facial age stress.")
        prescriptions.append(f"Strip tokens {flagged_age_tokens} or inject anti-aging counter-weight in evolved character profile.")

    if flagged_ethnic_tokens:
        diagnoses.append(f"Ethnic / Complexion Drift detected: tokens {flagged_ethnic_tokens} dragged facial embeddings away from French-Levantine baseline.")
        prescriptions.append(f"Enforce 'sculpted French-European and Levantine facial structure' and 'delicate narrow nose bridge' anchor keys.")

    if is_wide_angle:
        diagnoses.append(f"Optical Perspective Distortion: Drifted card used wide focal length ({[l for l in OPTICAL_DISTORTION_LENSES if l in drift_optics.lower()]}) which distorts feminine facial width.")
        prescriptions.append("Standardize lens optics for this slot to 85mm portrait prime or Carl Zeiss Planar 80mm f/2.8.")

    if is_distance_starved:
        diagnoses.append(f"Latent Pixel Density Starvation: Framing is '{drift_framing}', reducing facial latent resolution below threshold for 1mm beauty mark and eye striations.")
        prescriptions.append("Increase Detailer-Fine_Details model strength by +0.05 or switch framing to 3/4 medium-long shot.")

    if has_harsh_shadows:
        diagnoses.append("High-Contrast Specular / Shadow Bleed: Lighting rig uses hard flash/directional shadows cutting across cheekbones.")
        prescriptions.append("Switch lighting rig to diffused daylight wrap or soft Rembrandt key with ambient fill.")

    return {
        "champion_card": champ_fn,
        "drifted_card": drift_fn,
        "slot_id": slot_id,
        "tier": tier,
        "pore_score_comparison": {
            "champion_pore": champion_meta.get("dermal_pore_score", 0.0),
            "drifted_pore": drifted_meta.get("dermal_pore_score", 0.0)
        },
        "optics_comparison": {
            "champion_optics": champ_optics,
            "drifted_optics": drift_optics
        },
        "framing_comparison": {
            "champion_framing": champ_framing,
            "drifted_framing": drift_framing
        },
        "unique_tokens_introduced": sorted(list(unique_to_drift))[:25],
        "root_cause_diagnoses": diagnoses if diagnoses else ["No severe heuristic deviations found; variance likely seed-trajectory noise."],
        "prescriptive_cures": prescriptions if prescriptions else ["Retain LoRA stack; seed re-roll recommended."]
    }

def main():
    import sys
    print("=== Parity Differential Variance Analyzer ===")
    if len(sys.argv) < 3:
        print("Usage: python parity_forensic_analyzer.py <path_to_champion_meta> <path_to_drifted_meta>")
        return

    c_meta = load_meta(Path(sys.argv[1]))
    d_meta = load_meta(Path(sys.argv[2]))
    
    report = analyze_differential_variance(c_meta, d_meta)
    print(json.dumps(report, indent=2))

if __name__ == "__main__":
    main()
