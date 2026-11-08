"""
Atomic LoRA Library Renaming & Cold Storage Migration Script
Standardizes all LoRAs in D:\AI\Projects\ComfyUI\models\loras to Category-Name_name_name format.
Moves unneeded Vespera iterations to E:\LoRA's (preserving true copies, zero hardlinks).
Updates data/tier_lora_recipes_phase1.json atomically in lockstep.
"""

import os
import sys
import json
import shutil
import urllib.request
from pathlib import Path

SOURCE_DIR = Path(r"D:\AI\Projects\ComfyUI\models\loras")
COLD_STORAGE_DIR = Path(r"E:\LoRA's")
RECIPE_PATH = Path(r"D:\AI\Projects\ComfyUI-ZIT-Dataset-Workstation\data\tier_lora_recipes_phase1.json")
COMFY_STAGE_URL = "http://127.0.0.1:8188/vespera/tier_recipes/stage"

# 10 Vespera files to move to Cold Storage on E: drive
COLD_STORAGE_VESPERA = [
    "PRE_vespera_zit_v1 (1).safetensors",
    "PRE_vespera_zit_v1 (2).safetensors",
    "PRE_vespera_zit_v1 (3).safetensors",
    "vespera_zit_v1-.safetensors",
    "vespera_zit_phase3_master_000001000.safetensors",
    "vespera_zit_phase3_master_000001500.safetensors",
    "vespera_zit_phase3_master_000002000.safetensors",
    "vespera_zit_phase3_master_000002500.safetensors",
    "vespera_zit_phase3_master_000002750.safetensors",
    "vespera_zit_v3_master.safetensors",
]

# 91 Active LoRAs to rename to Category-Name_name_name.safetensors
RENAMING_MAP = {
    # 1. Body & Anatomy Sliders (16)
    "Body_age_slider_v1_060.safetensors": "Body-Age_Slider.safetensors",
    "Body_curvy_curly_ZiT.safetensors": "Body-Curvy_Curly.safetensors",
    "Body_exagerated_hourglass_figure.safetensors": "Body-Hourglass_Exaggerated.safetensors",
    "Body_FullFineBody_ZTurbo_v1.0.safetensors": "Body-Fine_Toned.safetensors",
    "Body_hyper thick thighs.safetensors": "Body-Thick_Thighs.safetensors",
    "Body_PAWG.safetensors": "Body-PAWG.safetensors",
    "Body_SkinnyVoluptousSlider_v5.1.safetensors": "Body-Skinny_Voluptuous_Slider.safetensors",
    "Body_thick fit Z.safetensors": "Body-Thick_Fit.safetensors",
    "Body_THICK_XL_Thin_Thick_Body.safetensors": "Body-Thin_Thick_Proportions.safetensors",
    "Body_Z-Breast-Slider.safetensors": "Body-Bust_Slider.safetensors",
    "Body_Z-Fat-Slider.safetensors": "Body-Weight_Slider.safetensors",
    "Body_Z-Hip-Slider.safetensors": "Body-Hips_Slider.safetensors",
    "Body_z-image-turbo_hourglass-figure.safetensors": "Body-Hourglass_Figure.safetensors",
    "Body_ZIB_SkinnyVoluptousSlider_v5.1.safetensors": "Body-Voluptuous_Curves.safetensors",
    "Body_ZIT_Better_Women_LoRa_v1.safetensors": "Body-Female_Proportions.safetensors",
    "Body_zit_thickness.safetensors": "Body-Thickness.safetensors",

    # 2. Photo & Camera (10)
    "Camera_angle_Standard.safetensors": "Photo-Camera_Angle_Standard.safetensors",
    "Photo_amateurSnapshotPhotoSTYLE_v160FINALFINAL.safetensors": "Photo-Amateur_Snapshot.safetensors",
    "Photo_gta6_amateur_photography_zimagebase_v2.safetensors": "Photo-Candid_Street.safetensors",
    "Photo_lenovo_z.safetensors": "Photo-Digital_Camera.safetensors",
    "Photo_ProjectRealismPhotoLora_v1.safetensors": "Photo-Raw_Realism.safetensors",
    "Photo_RealisticSnapshot-Zimage-Turbov5.safetensors": "Photo-Realistic_Snapshot.safetensors",
    "Photo_ZIT_photolab_v2.safetensors": "Photo-Editorial_Photolab.safetensors",
    "Photo_zy_CinematicShot_zit.safetensors": "Photo-Cinematic_Shot.safetensors",
    "Photography_35mmPhoto_1536.safetensors": "Photo-35mm_Analog_Film.safetensors",
    "Photography_amateur_selfie.safetensors": "Photo-Amateur_Selfie.safetensors",

    # 3. Detailer (8)
    "Detailer_detail_slider_Z_V2.safetensors": "Detailer-MicroDetail_Slider.safetensors",
    "Detailer_EyeDetail_Z_Turbo.safetensors": "Detailer-Eye_MicroDetail.safetensors",
    "Detailer_eyeliner_byTigonTX.safetensors": "Detailer-Smoky_Eyeliner.safetensors",
    "Detailer_REDZ15_DetailDaemonZ_lora_v1.1.safetensors": "Detailer-Detail_Daemon.safetensors",
    "Detailer_Z-Detail-Slider.safetensors": "Detailer-Fine_Details.safetensors",
    "Detailer_Z-Image_Pro.safetensors": "Detailer-Image_Enhancer.safetensors",
    "Detailer_ZiTD3tailedP0rtraits.safetensors": "Detailer-Detailed_Portraits.safetensors",
    "Detailer_ZiTSh4rpD3tails.safetensors": "Detailer-Sharp_Details.safetensors",

    # 4. Skin & Dermal (6)
    "Skin_ACS_Realism_ZIT_v0.1.safetensors": "Skin-ACS_Natural_Dermis.safetensors",
    "Skin_AntiPlastic_AnalogTexture_v1.safetensors": "Skin-AntiPlastic_Analog.safetensors",
    "Skin_OiledSkin_Zit_Turbo_V1.safetensors": "Skin-Glistening_Highlights.safetensors",
    "Skin_PhotorealTouch_ZIT_v1.safetensors": "Skin-Photoreal_Touch.safetensors",
    "Skin_skin texture Photorealistic style v4.5.safetensors": "Skin-Pore_Texture_Photoreal.safetensors",
    "Skin_skin tone style v2.1.safetensors": "Skin-Warm_Olive_Tone.safetensors",

    # 5. Realism & Optical (7)
    "Realism_Jibs_Realistic_z-image_lora_V1.safetensors": "Realism-Jibs_Natural.safetensors",
    "Realism_kodak_portra_v2_000000624.safetensors": "Realism-Kodak_Portra.safetensors",
    "Realism_RebelReal(z-image).safetensors": "Realism-Rebel_Authentic.safetensors",
    "Realism_skindetails_mild_loraholic.safetensors": "Realism-Dermal_Subtle.safetensors",
    "Realism_Z-Real-v1.0.safetensors": "Realism-Organic_Fidelity.safetensors",
    "Realism_Z_Instapic_V3.safetensors": "Realism-Instapic_Natural.safetensors",
    "Realism_ZETA-RAW.safetensors": "Realism-Zeta_Raw_Sensor.safetensors",

    # 6. Lighting & Atmospheric (16)
    "Lighting_afterdark_v2.safetensors": "Lighting-Afterdark_Mood.safetensors",
    "Lighting_Aurora_E10.safetensors": "Lighting-Aurora_Glow.safetensors",
    "Lighting_Chiaroscuro zib v1.safetensors": "Lighting-Chiaroscuro_Dark.safetensors",
    "Lighting_Cinematic Film Color style v1.2.safetensors": "Lighting-Cinematic_Film_Color.safetensors",
    "Lighting_cinematic KODAK VISION3 500T Color Negative Film 5219 7219 v1.safetensors": "Lighting-Kodak_Vision3_500T.safetensors",
    "Lighting_Dark_Cinematic_Style_SDXL.safetensors": "Lighting-Dark_Cinematic.safetensors",
    "Lighting_dark_dreamcore_style_ZIT_epoch_10.safetensors": "Lighting-Dark_Dreamcore.safetensors",
    "Lighting_DarkAtmospheric01_CE_ZIMG_AIT4k.safetensors": "Lighting-Dark_Atmospheric.safetensors",
    "Lighting_light and shadow Portrait.safetensors": "Lighting-Light_And_Shadow.safetensors",
    "Lighting_Low-key lighting Style v1.safetensors": "Lighting-Low_Key_Moody.safetensors",
    "Lighting_Olympus.safetensors": "Lighting-Olympus_Golden.safetensors",
    "Lighting_Rembrandt Lighting II.safetensors": "Lighting-Rembrandt_Portrait.safetensors",
    "Lighting_Z-Image Turbo Radiant v2.0.safetensors": "Lighting-Radiant_Glow.safetensors",
    "Lighting_Z_Light_Slider.safetensors": "Lighting-Exposure_Slider.safetensors",
    "Lighting_zImageT_zidiusArt_melancholy.safetensors": "Lighting-Melancholy_Atmosphere.safetensors",
    "Lighting_zit_realistic_twisted_light.safetensors": "Lighting-Twisted_Realistic.safetensors",

    # 7. Experimental & Wildcards (20)
    "Experimental_50sNoirZ.safetensors": "Experimental-50s_Noir.safetensors",
    "Experimental_70sHorrorZ.safetensors": "Experimental-70s_Horror.safetensors",
    "Experimental_abf.safetensors": "Experimental-Abstract_Form.safetensors",
    "Experimental_Another_Earth_4_E10.safetensors": "Experimental-Another_Earth.safetensors",
    "Experimental_Cyborg 02.safetensors": "Experimental-Cyborg.safetensors",
    "Experimental_daniel_Hahn_v2_E15.safetensors": "Experimental-Daniel_Hahn_Style.safetensors",
    "Experimental_DC Vivid Dark Fantasy Painting [Z-ImageTurbo.JoyCaptionBetaOne][Trigger=dcdrkfntsy.] v1_000005750.safetensors": "Experimental-Dark_Fantasy_Painting.safetensors",
    "Experimental_Eclipse_cosmos.safetensors": "Experimental-Cosmic_Eclipse.safetensors",
    "Experimental_EFFECTSp001_zit.safetensors": "Experimental-VFX_Aura.safetensors",
    "Experimental_EtherealGothicEleganceZ_000002000.safetensors": "Experimental-Gothic_Elegance.safetensors",
    "Experimental_famegrid_spice_v2_z_image_fp32.safetensors": "Experimental-Famegrid_Spice.safetensors",
    "Experimental_frank_frazetta_z_image_turbo.safetensors": "Experimental-Frank_Frazetta.safetensors",
    "Experimental_Frazetta_E14.safetensors": "Experimental-Frazetta_Fantasy.safetensors",
    "Experimental_InkSketch_2_E10.safetensors": "Experimental-Ink_Sketch.safetensors",
    "Experimental_MidJourneyNSFWZ.safetensors": "Experimental-Midjourney_Aesthetic.safetensors",
    "Experimental_MoriimeZ.safetensors": "Experimental-Moriime_Aesthetic.safetensors",
    "Experimental_OctaneRenderZ.safetensors": "Experimental-Octane_3D.safetensors",
    "Experimental_sleeper_v2.safetensors": "Experimental-Sleeper_Style.safetensors",
    "Experimental_subjectplus_vibes_v1.safetensors": "Experimental-Subject_Vibes.safetensors",
    "Experimental_ZIT- RazsSceneSmith-Mk.1.safetensors": "Experimental-Scene_Smith.safetensors",

    # 8. Character Masters - 3 Kept Champions (3)
    "Vespera_ZIT_Phase_1_.safetensors": "Master-Vespera_Phase1_Trained.safetensors",
    "Vespera_ZIT_Phase_2_.safetensors": "Master-Vespera_Phase2_Trained.safetensors",
    "vespera_zit_phase3_master.safetensors": "Master-Vespera_Phase3_Latest.safetensors",

    # 9. XXX Adult Anatomy & Boudoir (5)
    "XXX_Mystic-XXX-ZIT-V7.safetensors": "XXX-Mystic_Master.safetensors",
    "XXX_nicegirls_Zimage.safetensors": "XXX-Intimate_Boudoir.safetensors",
    "XXX_NSFW_master_ZIT_000008766.safetensors": "XXX-Anatomy_Master_v1.safetensors",
    "XXX_NSFW_master_ZIT_000017532.safetensors": "XXX-Anatomy_Master_v2.safetensors",
    "XXX_pantyhose_000002250.safetensors": "XXX-Lingerie_Pantyhose.safetensors"
}


def run_migration(dry_run: bool = False):
    print("=" * 70)
    print(f"🚀 ATOMIC LORA MIGRATION & COLD STORAGE (Dry Run = {dry_run})")
    print(f"Source Dir       : {SOURCE_DIR}")
    print(f"Cold Storage Dir : {COLD_STORAGE_DIR}")
    print("=" * 70)

    COLD_STORAGE_DIR.mkdir(parents=True, exist_ok=True)

    # 1. Move the 10 cold storage Vespera LoRAs to E:\LoRA's
    print(f"\n[*] Step 1: Cold storage archival ({len(COLD_STORAGE_VESPERA)} files -> E:\\LoRA's)...")
    for fname in COLD_STORAGE_VESPERA:
        src = SOURCE_DIR / fname
        if not src.exists():
            print(f"    [!] Not found on disk: {fname} (bypassed)")
            continue
        dst = COLD_STORAGE_DIR / fname
        stem = src.stem

        if dry_run:
            print(f"    [DRY-RUN MOVE] {src.name} -> {dst}")
        else:
            # True copy, zero hardlinks
            shutil.copy2(src, dst)
            if dst.exists() and dst.stat().st_size == src.stat().st_size:
                src.unlink()
                print(f"    [MOVED] {fname} -> {dst}")
            else:
                raise RuntimeError(f"Copy verification failed for {fname}!")

        # Also move companion preview and metadata files
        for ext in [".metadata.json", ".jpeg", ".jpg", ".png"]:
            c_src = SOURCE_DIR / f"{stem}{ext}"
            if c_src.exists():
                c_dst = COLD_STORAGE_DIR / f"{stem}{ext}"
                if dry_run:
                    print(f"      [DRY-RUN COMPANION] {c_src.name} -> {c_dst}")
                else:
                    shutil.copy2(c_src, c_dst)
                    c_src.unlink()
                    print(f"      [COMPANION MOVED] {c_src.name}")

    # 2. Rename the 91 active LoRAs in D:\AI\Projects\ComfyUI\models\loras
    print(f"\n[*] Step 2: Renaming {len(RENAMING_MAP)} files in {SOURCE_DIR}...")
    for old_name, new_name in RENAMING_MAP.items():
        if old_name == new_name:
            continue
        src = SOURCE_DIR / old_name
        dst = SOURCE_DIR / new_name

        if not src.exists():
            if dst.exists():
                print(f"    [ALREADY RENAMED] {new_name}")
            else:
                print(f"    [!] Source file not found: {old_name}")
            continue

        stem_old = src.stem
        stem_new = dst.stem

        if dry_run:
            print(f"    [DRY-RUN RENAME] {old_name} -> {new_name}")
        else:
            src.rename(dst)
            print(f"    [RENAMED] {old_name} -> {new_name}")

        # Also rename companions
        for ext in [".metadata.json", ".jpeg", ".jpg", ".png"]:
            c_src = SOURCE_DIR / f"{stem_old}{ext}"
            if c_src.exists():
                c_dst = SOURCE_DIR / f"{stem_new}{ext}"
                if dry_run:
                    print(f"      [DRY-RUN COMPANION] {c_src.name} -> {c_dst.name}")
                else:
                    c_src.rename(c_dst)
                    print(f"      [COMPANION RENAMED] {c_src.name} -> {c_dst.name}")

    # 3. Synchronize recipe JSON in lockstep
    print(f"\n[*] Step 3: Updating recipe JSON {RECIPE_PATH}...")
    if RECIPE_PATH.exists():
        raw_text = RECIPE_PATH.read_text(encoding="utf-8")
        recipe_data = json.loads(raw_text)
        replaced_count = 0

        # Replace in tiers and sets
        for t_key, t_val in recipe_data.get("tiers", {}).items():
            for l_entry in t_val.get("loras", []):
                curr_l = l_entry.get("lora")
                if curr_l in RENAMING_MAP:
                    new_l = RENAMING_MAP[curr_l]
                    if curr_l != new_l:
                        l_entry["lora"] = new_l
                        replaced_count += 1
            for s_key, s_val in t_val.get("sets", {}).items():
                for l_entry in s_val.get("loras", []):
                    curr_l = l_entry.get("lora")
                    if curr_l in RENAMING_MAP:
                        new_l = RENAMING_MAP[curr_l]
                        if curr_l != new_l:
                            l_entry["lora"] = new_l
                            replaced_count += 1

        print(f"    [+] Updated {replaced_count} LoRA references in active recipes.")
        if not dry_run:
            temp_path = RECIPE_PATH.with_suffix(".tmp")
            temp_path.write_text(json.dumps(recipe_data, indent=2), encoding="utf-8")
            temp_path.replace(RECIPE_PATH)
            print("    [+] Recipe JSON atomically rewritten and saved.")

    # 4. Broadcast live reload to ComfyUI if running
    if not dry_run:
        print("\n[*] Step 4: Broadcasting recipe reload to ComfyUI...")
        try:
            req = urllib.request.Request(
                COMFY_STAGE_URL,
                data=json.dumps({"phase": "phase1", "dry_run": False}).encode("utf-8"),
                headers={"Content-Type": "application/json"}
            )
            with urllib.request.urlopen(req, timeout=2.5) as resp:
                print(f"    [+] ComfyUI Broadcast response: {resp.status}")
        except Exception as e:
            print(f"    [-] ComfyUI offline or unreachable: {e}")

    print("\n✅ Migration complete!")


if __name__ == "__main__":
    is_dry = "--live" not in sys.argv
    run_migration(dry_run=is_dry)
