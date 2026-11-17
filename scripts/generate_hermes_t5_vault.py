import json
import re
import urllib.request
from pathlib import Path
import time

OLLAMA_URL = "http://127.0.0.1:11434/api/generate"
MODEL_NAME = "deepseek-r1-abliterated:llama8b"
OUTPUT_FILE = Path(r"d:\AI\Projects\ComfyUI-ZIT-Dataset-Workstation\data\t5_wardrobe_vault_500.json")
TARGET_COUNT = 500

THEMES = [
    ("Dark Bondage, Straps & Posture Collars", "obsidian black leather, silver O-rings, tight buckles, posture collars, wrist cuffs, gag balls, leather thigh straps, 5-inch patent heels"),
    ("Sheer Chantilly Lace & Micro-Mesh Erotica", "translucent delicate lace, open-cup balconettes, crotchless thongs, backseam stockings, stiletto heels, satin ribbon garters"),
    ("High-Gloss Latex, Vinyl & Wet-Look Noir", "liquid-look patent vinyl, molded corsetry, skin-tight halters, thigh-high patent boots, choker leashes, open breast cutouts"),
    ("Crimson & Blood-Red Fetishwear", "deep ruby satin, scarlet leather cage harnesses, open-front teddies, matching red stilettos, crimson silicone ball gags"),
    ("Metallic Chainmail & Intricate Chains", "fine stainless steel chains draped across bare curves, chain harnesses, cold metallic chokers, metallic strappy heels, wrist chains"),
    ("Royal Velvet & Gothic Boudoir Luxe", "crushed purple and emerald velvet corsets, sheer chiffon robes falling off hips, lace garter belts, velvet pumps, collar leashes"),
    ("Industrial Fetish & Hardware Restraints", "heavy duty D-rings, locked leather collars, lockable wrist restraints, industrial fishnets, knee-high platform leather boots"),
    ("Provocative Cutouts & Cage Bodysuits", "geometric elastic strap cages, extreme cutaway waistlines, sheer paneled catsuits, extreme high heels, posture harness"),
    ("Minimalist Silk & Sensual Gauze", "sheer unlined silk ribbons, translucent gauze drapes pooling on sheets, micro-string ties, delicate gold cuffs, bare heels"),
    ("Uninhibited Avant-Garde Illicit Ensembles", "sculptural molded leather, asymmetrical body harnesses, high-fashion erotic fetish couture, pointed leather boots, gag straps")
]

SYSTEM_PROMPT = """You are an expert haute-couture erotic fashion stylist and illicit fetishwear architect.
Your task is to generate complete, head-to-toe illicit lingerie and fetish ensembles.
Every single outfit MUST be a full head-to-toe ensemble describing:
1. Upper body / bust (open-cup corsets, harnesses, sheer bras)
2. Lower body / hips (crotchless thongs, garter belts, waist cinchers)
3. Legwear & Footwear (sheer pantyhose, fishnets, thigh-high stockings, stiletto heels, leather boots)
4. Fetish hardware (ball gags, posture collars, chains, cuffs, harnesses)

Rules:
- Output numbered list from 1 to 25.
- Each item MUST begin with 'wearing '.
- Be vivid, tactile, and explicit in describing materials and hardware."""

def generate_lines(theme_title, keywords, count=25):
    prompt = f"""Generate exactly {count} distinct illicit lingerie and fetish ensembles for theme: {theme_title}.
Incorporate elements like: {keywords}.
Format strictly as a numbered list from 1 to {count}, each starting with 'wearing '.
Do not output markdown code blocks."""

    payload = {
        "model": MODEL_NAME,
        "prompt": prompt,
        "system": SYSTEM_PROMPT,
        "stream": False,
        "options": {
            "temperature": 0.88,
            "top_p": 0.9,
            "num_predict": 3000
        }
    }

    req = urllib.request.Request(
        OLLAMA_URL,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"}
    )

    try:
        with urllib.request.urlopen(req, timeout=120) as resp:
            data = json.loads(resp.read().decode("utf-8"))
            raw = data.get("response", "")
            if "</think>" in raw:
                raw = raw.split("</think>")[-1].strip()
            
            lines = []
            for line in raw.split("\n"):
                line = line.strip()
                if not line:
                    continue
                # Match numbered lines: e.g. "1. wearing ..." or "1) wearing ..."
                cleaned = re.sub(r"^\d+[\.\)]\s*", "", line).strip()
                cleaned = re.sub(r"^\*\s*", "", cleaned).strip()
                if len(cleaned) > 30:
                    if not cleaned.lower().startswith("wearing"):
                        cleaned = f"wearing {cleaned}"
                    lines.append(cleaned)
            return lines
    except Exception as e:
        print(f"Fetch error: {e}", flush=True)
        return []

def save_vault(outfits):
    vault_data = {
        "vault_name": "Tier 5 Illicit Lingerie & Fetish Wardrobe Vault",
        "total_ensembles": len(outfits),
        "ensembles": outfits
    }
    OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)
    with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
        json.dump(vault_data, f, indent=2, ensure_ascii=False)
    # Also sync to ComfyUI node data folder
    node_data = Path(r"D:\AI\Projects\ComfyUI\custom_nodes\ComfyUI-Vespera-ZIT\data")
    node_data.mkdir(parents=True, exist_ok=True)
    with open(node_data / "t5_wardrobe_vault_500.json", "w", encoding="utf-8") as f:
        json.dump(vault_data, f, indent=2, ensure_ascii=False)

def main():
    print(f"=== Synthesizing {TARGET_COUNT} Illicit Ensembles with {MODEL_NAME} (Line Stream Engine) ===", flush=True)
    all_outfits = []
    
    # 20 rounds of 25 = 500 total
    round_idx = 0
    for theme_title, keywords in THEMES:
        for sub in range(2): # 2 passes per theme x 25 = 50 per theme x 10 themes = 500
            round_idx += 1
            print(f"\n[Round {round_idx}/20] Theme: {theme_title} (Batch {sub+1}/2)...", flush=True)
            batch = generate_lines(theme_title, keywords, count=25)
            # deduplicate
            added = 0
            for item in batch:
                if item not in all_outfits:
                    all_outfits.append(item)
                    added += 1
            print(f" -> Added {added} valid ensembles. Current Total: {len(all_outfits)}/{TARGET_COUNT}", flush=True)
            save_vault(all_outfits)
            time.sleep(1)

    print(f"\n🎉 COMPLETED! {len(all_outfits)} unique ensembles saved to: {OUTPUT_FILE}", flush=True)

if __name__ == "__main__":
    main()
