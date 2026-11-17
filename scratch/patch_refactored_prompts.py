import json
import re

# 1. Update vespera_evolved.json
evolved_path = "data/characters/vespera_evolved.json"
with open(evolved_path, "r", encoding="utf-8") as f:
    evolved = json.load(f)

# Refine facial_structure to prevent equine elongation
old_face = evolved["invariant_traits"]["facial_structure"]
evolved["invariant_traits"]["facial_structure"] = (
    "sculpted French-Levantine facial structure with proportional feminine facial width, "
    "full high cheekbones, soft rounded feminine jawline, balanced heart-shaped face, "
    "elegant soft-tapered button nose"
)
print("Updated facial_structure in vespera_evolved.json:")
print("Old:", old_face)
print("New:", evolved["invariant_traits"]["facial_structure"])

with open(evolved_path, "w", encoding="utf-8") as f:
    json.dump(evolved, f, indent=2, ensure_ascii=False)

# 2. Update data/zit_t3_poses_525.json and data/zit_matrix_poses_2275.json
for json_file in ["data/zit_t3_poses_525.json", "data/zit_matrix_poses_2275.json"]:
    with open(json_file, "r", encoding="utf-8") as f:
        data = json.load(f)
    
    count_32 = 0
    count_36 = 0
    for item in data:
        gid = item.get("global_slot_id", item.get("slot_id"))
        slot_in_tier = item.get("slot_in_tier")
        r_num = item.get("round_number", 1)

        # Slot 32 (T3_S08) - Parisian Balcony Athletic Pause
        if gid == 32 or (item.get("tier") == "T3" and slot_in_tier == 8):
            count_32 += 1
            item["framing"] = "three-quarter lifestyle editorial"
            item["name"] = f"T3_S08_R{r_num:02d} (Parisian Balcony Athletic Pause)"
            item["pose"] = (
                "Relaxed effortless candid pause on a sunlit Haussmann limestone balcony overlooking Parisian rooftops. "
                "Standing naturally with weight settled on one hip, arms relaxed, one hand resting lightly on the ornate black wrought-iron railing, "
                "relaxed natural shoulders, zero stiff modeling pose, proportional feminine facial width, full sculpted high cheekbones, "
                "soft rounded feminine jawline, balanced heart-shaped face, voluminous jet-black spiral corkscrew curls tumbling naturally down shoulders framing face. "
                f"Round variation {r_num}: natural balanced silhouette, relaxed authentic posture"
            )
            item["expression"] = (
                "calm magnetic hazel-green almond gaze, subtle confident micro-smirk, natural satin lips, "
                "tiny 1mm beauty mark beside upper-left lip corner, bare natural unblushed cheeks, zero blush, "
                "clean natural neutral-warm olive Mediterranean complexion, velvet-matte skin finish with visible micro-pores"
            )
            item["attire"] = (
                "wearing fitted high-waisted ribbed activewear leggings in washed espresso hugging 38-inch hips, "
                "matching structured zip-up active track jacket with collar slightly open showing clavicles, "
                "clean minimalist white low-top leather court sneakers"
            )
            item["env"] = (
                "standing on private high-floor limestone apartment balcony overlooking Haussmann Parisian rooftops at morning, "
                "warm gentle daylight, clean architectural stone balustrade, peaceful elegant atmosphere"
            )
            item["optics"] = (
                "shot on Hasselblad H6D-100c with HC 100mm f/4.0, tack-sharp edge-to-edge clarity across face and wardrobe, "
                "zero optical distortion, zero wide-angle distortion"
            )
            item["lighting"] = (
                "soft natural morning daylight with delicate 2:1 fill ratio, neutral color balance, "
                "soft skin highlights with zero amber bronzer and zero cheek blush, clean velvet-matte finish"
            )

        # Slot 36 (T3_S12) - Palais Galliera Colonnade Tailoring
        elif gid == 36 or (item.get("tier") == "T3" and slot_in_tier == 12):
            count_36 += 1
            item["framing"] = "three-quarter editorial portrait"
            item["name"] = f"T3_S12_R{r_num:02d} (Palais Galliera Colonnade Tailoring)"
            item["pose"] = (
                "Poised, elegant high-fashion editorial stance paused beside the classical stone colonnade of the Palais Galliera in Paris at quiet twilight. "
                "Body angled slightly with one hand in coat pocket and one resting naturally, proportional feminine facial width, "
                "full sculpted high cheekbones, soft rounded feminine jawline, balanced heart-shaped facial structure, gentle chin, "
                "voluminous jet-black 3B/3C spiral corkscrew curls tumbling over shoulders without bangs. "
                f"Round variation {r_num}: statuesque high-fashion pause, crisp tailored lines, sovereign facial composure"
            )
            item["expression"] = (
                "intense, alluring hazel-green almond gaze holding camera with calm sovereign poise, subtle enigmatic half-smirk, "
                "naturally full soft satin lips, tiny 1mm beauty mark beside upper-left lip corner"
            )
            item["attire"] = (
                "wearing tailored double-breasted charcoal wool trench coat sharply belted at the cinched 24-inch waist, "
                "structured lapels framing sculpted collarbones, tailored dark wool cigarette trousers, classic black leather pointed pumps"
            )
            item["env"] = (
                "standing beside classical stone colonnade of Palais Galliera in Paris at blue hour twilight, "
                "soft distant city bokeh, clean architectural elegance, zero rain, zero neon reflections"
            )
            item["optics"] = (
                "shot on Hasselblad H6D-100c with HC 100mm prime lens at f/4.0, edge-to-edge optical clarity, "
                "center-to-edge facial and textile acutance, zero motion blur, zero ultra-shallow depth of field blur"
            )
            item["lighting"] = (
                "diffused ambient twilight illumination, controlled balanced exposure, rich velvety shadows, "
                "protected highlights, smooth shadow roll-off, clean velvet-matte skin texture with visible micro-pores, zero shine"
            )

    with open(json_file, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
    print(f"Updated {json_file}: Slot 32 items = {count_32}, Slot 36 items = {count_36}")
