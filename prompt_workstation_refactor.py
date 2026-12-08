"""
File    : prompt_workstation_refactor.py
Purpose : Standalone Refactored Deterministic Agnostic Master Workstation for Vespera & Amy
          with Maximum Sultry Allure, Biometrically Anchored Facial Precision & Tier 2 Intimate Nude Vault.
"""

import os
import re
import json
from pathlib import Path

_COSMETICS_VAULT_CACHE = {"mtime": 0, "data": {}}
_FOOTWEAR_VAULT_CACHE = {"mtime": 0, "data": {}}

def _load_cosmetics_vault():
    global _COSMETICS_VAULT_CACHE
    vault_file = Path(__file__).resolve().parent / "data" / "cosmetics_vault.json"
    if not vault_file.exists():
        return {}
    try:
        current_mtime = os.path.getmtime(vault_file)
        if _COSMETICS_VAULT_CACHE["mtime"] == current_mtime:
            return _COSMETICS_VAULT_CACHE["data"]
        with open(vault_file, "r", encoding="utf-8") as f:
            data = json.load(f)
        _COSMETICS_VAULT_CACHE["mtime"] = current_mtime
        _COSMETICS_VAULT_CACHE["data"] = data
        return data
    except Exception:
        return _COSMETICS_VAULT_CACHE.get("data", {})

def _load_footwear_vault():
    global _FOOTWEAR_VAULT_CACHE
    vault_file = Path(__file__).resolve().parent / "data" / "footwear_vault.json"
    if not vault_file.exists():
        return {}
    try:
        current_mtime = os.path.getmtime(vault_file)
        if _FOOTWEAR_VAULT_CACHE["mtime"] == current_mtime:
            return _FOOTWEAR_VAULT_CACHE["data"]
        with open(vault_file, "r", encoding="utf-8") as f:
            data = json.load(f)
        _FOOTWEAR_VAULT_CACHE["mtime"] = current_mtime
        _FOOTWEAR_VAULT_CACHE["data"] = data
        return data
    except Exception:
        return _FOOTWEAR_VAULT_CACHE.get("data", {})

try:
    from .zit_data import (
        LORA_TIER1_ANCHORS,
        LORA_TIER2_ANATOMY,
        LORA_TIER3_WARDROBE,
        LORA_TIER4_SPATIAL,
        LORA_TIER5_EXPLICIT,
        EXPRESSIONS_POOL_SFW,
        EXPRESSIONS_POOL_NSFW
    )
except (ImportError, ModuleNotFoundError):
    try:
        from zit_data import (
            LORA_TIER1_ANCHORS,
            LORA_TIER2_ANATOMY,
            LORA_TIER3_WARDROBE,
            LORA_TIER4_SPATIAL,
        LORA_TIER5_EXPLICIT,
            EXPRESSIONS_POOL_SFW,
            EXPRESSIONS_POOL_NSFW
        )
    except Exception:
        LORA_TIER1_ANCHORS = []
        LORA_TIER2_ANATOMY = []
        LORA_TIER3_WARDROBE = []
        LORA_TIER4_SPATIAL = []
        LORA_TIER5_EXPLICIT = []
        EXPRESSIONS_POOL_SFW = []
        EXPRESSIONS_POOL_NSFW = []


class RefactoredPromptWorkstation:
    """Deterministic Master Prompt Workstation for Vespera & Amy ZIT LoRA Dataset Generation."""

    EXPRESSION_PRESETS = [
        "calm intense direct gaze with parted soft naturally contoured satin lips and clean white teeth slightly visible",
        "thoughtful captivating upward gaze with raised arched sable brow and relaxed lips",
        "radiant magnetic smile with parted lips revealing clean ivory teeth, eyes crinkling with genuine warmth",
        "dominant sultry half-lidded gaze looking down into camera with a subtle knowing smirk",
        "enigmatic heavy-lidded bedroom gaze with soft-smudged smoky eyeliner and parted lips",
        "serene composed expression with closed satin lips and steady gaze",
        "sharp witty spark in hazel eyes with an amused confident micro-smirk",
        "wicked razor-sharp sarcastic micro-smirk with arched dark sable brow and amused hazel eyes",
        "breathless sensual expression with parted lips and dilated hazel pupils",
        "an intense direct gaze with soft-smudged smoky eyeliner and subtle half-smile"
    ]


    DEFAULT_SUBJECT_CORE = (
        "Vespera, an alluring woman of French-Levantine and Mediterranean heritage with a voluptuous hourglass figure, a narrow 24-inch waist, wide 38-inch hips, thick toned 30-inch thighs, and a natural firm high-set D-cup bust. She has a sculpted facial structure with high cheekbones, subtle cheek hollows, a chiseled heart-oval jawline, and a soft-tapered button nose. Her captivating deep hazel-green almond-shaped eyes have amber-gold flecks, framed by full soft naturally contoured satin lips with a defined cupid's bow and a tiny 1mm beauty mark beside the upper-left lip corner. Her voluminous jet-black 3B/3C spiral corkscrew curls feature fine interwoven electric-indigo highlights cascading naturally without bangs. Her authentic neutral-olive Mediterranean complexion exhibits natural dermal micro-pores and subtle subcutaneous warmth."
    )

    DEFAULT_CUSTOM_PROMPT = (
    "captured on medium-format digital cinema sensor, crisp edge-to-edge optical acutance, softly diffused velvety matte skin finish with realistic light dispersion, natural dermal texture variations and micro-pores, authentic tonal gradation, clean shadow roll-off, zero specular glare, zero plastic CGI smoothing"
)

    DEFAULT_NEGATIVE = (
        "chubby face, round face, fat face, puffy cheeks, double chin, bloated face, fleshy neck, soft round jawline, overfilled lips, duck lips, lip filler, swollen lips, water droplets on skin, sweat beads, specular beads, skin glitter, white dots on skin, stretch marks, thigh striations, white lines on skin, facial hair, beard, stubble, jawline fuzz, peach fuzz, vellus hair, excessive coarse pores, pitted acne scars, diseased skin, hair dust, dandruff, white specks in hair, gold flecks in hair, hair pins, floating dust particles, dappled light spots on skin, blotchy skin shadows, oily skin, greasy sheen, hip crease, double hip line, phantom thong, leotard, bodysuit, booty shorts, cutout clothing, butt cutout, exposed buttocks, torn pants, missing trousers, multiple people, duplicate person, deformed anatomy, poorly rendered, cartoon, 3d render, illustration, anime, low quality, blurry, text, watermark, beach, tropical environments"
    )

    DEFAULT_FACE_DETAILER = (
        "hyper-detailed 8k photograph of Vespera, deep-set almond hazel-green eyes with glowing amber-gold striations, "
        "positive canthal tilt, delicate lash shadow, high sculpted cheekbones, "
        "cute refined soft-tapered button nose with delicate bridge, sculpted cheekbones with subtle hollows and chiseled jawline, "
        "full lips with defined cupid's bow, natural epidermal micro-pores, raw unedited skin texture, authentic biological dermal warmth, pristine eye focus"
    )

    DEFAULT_AMY_SUBJECT_CORE = (
        "photorealistic 8k portrait of Amy, stunning woman in her mid-30s, "
        "luminous natural neutral-olive skin with authentic micro-pores and delicate subcutaneous warmth, natural warm skin tone and delicate specular highlights across sculpted cheekbones, "
        "sculpted heart-oval face with defined high cheekbones, subtle cheek hollows, chiseled sharp jawline, high smooth forehead, "
        "cute refined button nose with delicate bridge and soft-tapered tip, "
        "deep-set almond-shaped hazel eyes with amber-gold striations, dark limbal rings, positive feline canthal tilt, heavy-lidded seductive gaze, "
        "soft-smudged smoky eyeliner shadow eyeshadow with diffused winged edges, arched dark sable brows, "
        "sharply defined philtral columns and carved curved cupid's bow, "
        "full plush naturally contoured rosy-nude satin lips with subtle natural moisture, "
        "wet-look glossy jet-black 3B/3C spiral corkscrew curls with subtle deep indigo-dyed hair strands, organic wet keratin sheen catching natural sunlight, non-emissive dark violet hair fiber texture framing cheekbones and bare shoulders, "
        "athletic voluptuous hourglass figure with toned feminine curves, "
        "shot on 50mm f/1.4 lens, natural optical acutance, authentic skin subsurface scattering, no plastic sheen"
    )

    DEFAULT_AMY_FACE_DETAILER = (
        "hyper-detailed 8k photograph of Amy, deep-set almond-shaped hazel eyes with amber-gold striations and dark limbal rings, "
        "positive feline canthal tilt, heavy-lidded seductive gaze, soft-smudged smoky eyeliner shadow eyeshadow, arched dark sable brows, "
        "high smooth forehead, sculpted high cheekbones with subtle cheek hollows and delicate specular highlights, razor-sharp chiseled jawline, lean tapered facial structure, "
        "cute refined button nose with delicate bridge and soft-tapered tip, defined philtrum and curved cupid's bow, "
        "full plush naturally contoured rosy-nude satin lips with subtle moisture, "
        "authentic epidermal micro-pores and delicate subcutaneous warmth, wet-look defined curls framing face, pristine eye focus"
    )

    AMY_HAIR_STYLES = [
        "high-piled messy textured up-do with loose spiral tendrils jet-black with midnight-blue dimensional highlights",
        "heavy cascading spiral curls framing the cheekbones obsidian black with dark violet undertones",
        "half-up half-down hairstyle with cascading spiral curls jet-black with midnight-blue dimensional highlights",
        "high-piled messy textured up-do with loose spiral tendrils wet-look jet-black with indigo specular bounce",
        "wet slicked-back spiral ringlets glistening with moisture wet-look jet-black with indigo specular bounce",
        "sweeping side-parted voluminous 3B/3C ringlets rich espresso-black with subtle deep denim-blue dyed ribbons",
        "textured pinned-back updo with delicate curl definition obsidian black with dark violet undertones",
        "textured pinned-back updo with delicate curl definition rich espresso-black with subtle deep denim-blue dyed ribbons",
        "textured pinned-back updo with delicate curl definition deep raven-black with subtle indigo reflex",
        "loose tousled natural curls with deep side part wet-look jet-black with indigo specular bounce",
        "sweeping side-parted voluminous 3B/3C ringlets jet-black with midnight-blue dimensional highlights",
        "heavy cascading spiral curls framing the cheekbones deep raven-black with subtle indigo reflex",
        "textured pinned-back updo with delicate curl definition jet-black with fine deep indigo-dyed highlights",
        "half-up half-down hairstyle with cascading spiral curls jet-black with fine deep indigo-dyed highlights",
        "half-up half-down hairstyle with cascading spiral curls deep raven-black with subtle indigo reflex",
        "textured pinned-back updo with delicate curl definition jet-black with midnight-blue dimensional highlights",
        "wet slicked-back spiral ringlets glistening with moisture obsidian black with dark violet undertones",
        "loose tousled natural curls with deep side part rich espresso-black with subtle deep denim-blue dyed ribbons",
        "windblown unruly corkscrew curls catching ambient light rich espresso-black with subtle deep denim-blue dyed ribbons",
        "voluminous cascading 3B/3C spiral corkscrew ringlets rich espresso-black with subtle deep denim-blue dyed ribbons",
        "windblown unruly corkscrew curls catching ambient light wet-look jet-black with indigo specular bounce",
        "half-up half-down hairstyle with cascading spiral curls wet-look jet-black with indigo specular bounce",
        "windblown unruly corkscrew curls catching ambient light obsidian black with dark violet undertones",
        "heavy cascading spiral curls framing the cheekbones jet-black with fine deep indigo-dyed highlights",
        "sweeping side-parted voluminous 3B/3C ringlets wet-look jet-black with indigo specular bounce",
        "heavy cascading spiral curls framing the cheekbones rich espresso-black with subtle deep denim-blue dyed ribbons",
        "heavy cascading spiral curls framing the cheekbones wet-look jet-black with indigo specular bounce",
        "high-piled messy textured up-do with loose spiral tendrils obsidian black with dark violet undertones",
        "half-up half-down hairstyle with cascading spiral curls rich espresso-black with subtle deep denim-blue dyed ribbons",
        "wet slicked-back spiral ringlets glistening with moisture deep raven-black with subtle indigo reflex",
        "voluminous cascading 3B/3C spiral corkscrew ringlets deep raven-black with subtle indigo reflex",
        "sleek high ponytail bursting into bouncy spiral curls jet-black with fine deep indigo-dyed highlights",
        "wet slicked-back spiral ringlets glistening with moisture rich espresso-black with subtle deep denim-blue dyed ribbons",
        "wet slicked-back spiral ringlets glistening with moisture jet-black with midnight-blue dimensional highlights",
        "sweeping side-parted voluminous 3B/3C ringlets deep raven-black with subtle indigo reflex",
        "sleek high ponytail bursting into bouncy spiral curls obsidian black with dark violet undertones",
        "voluminous cascading 3B/3C spiral corkscrew ringlets jet-black with fine deep indigo-dyed highlights",
        "sleek high ponytail bursting into bouncy spiral curls deep raven-black with subtle indigo reflex",
        "voluminous cascading 3B/3C spiral corkscrew ringlets wet-look jet-black with indigo specular bounce",
        "wet slicked-back spiral ringlets glistening with moisture jet-black with fine deep indigo-dyed highlights",
        "voluminous cascading 3B/3C spiral corkscrew ringlets jet-black with midnight-blue dimensional highlights",
        "loose tousled natural curls with deep side part jet-black with fine deep indigo-dyed highlights",
        "windblown unruly corkscrew curls catching ambient light jet-black with fine deep indigo-dyed highlights",
        "sweeping side-parted voluminous 3B/3C ringlets obsidian black with dark violet undertones",
        "voluminous cascading 3B/3C spiral corkscrew ringlets obsidian black with dark violet undertones",
        "high-piled messy textured up-do with loose spiral tendrils deep raven-black with subtle indigo reflex",
        "loose tousled natural curls with deep side part deep raven-black with subtle indigo reflex",
        "loose tousled natural curls with deep side part jet-black with midnight-blue dimensional highlights",
        "high-piled messy textured up-do with loose spiral tendrils rich espresso-black with subtle deep denim-blue dyed ribbons",
        "half-up half-down hairstyle with cascading spiral curls obsidian black with dark violet undertones",
        "windblown unruly corkscrew curls catching ambient light jet-black with midnight-blue dimensional highlights",
        "windblown unruly corkscrew curls catching ambient light deep raven-black with subtle indigo reflex",
        "sleek high ponytail bursting into bouncy spiral curls rich espresso-black with subtle deep denim-blue dyed ribbons",
        "heavy cascading spiral curls framing the cheekbones jet-black with midnight-blue dimensional highlights",
        "high-piled messy textured up-do with loose spiral tendrils jet-black with fine deep indigo-dyed highlights",
        "sleek high ponytail bursting into bouncy spiral curls wet-look jet-black with indigo specular bounce",
        "loose tousled natural curls with deep side part obsidian black with dark violet undertones",
        "textured pinned-back updo with delicate curl definition wet-look jet-black with indigo specular bounce",
        "sweeping side-parted voluminous 3B/3C ringlets jet-black with fine deep indigo-dyed highlights",
        "sleek high ponytail bursting into bouncy spiral curls jet-black with midnight-blue dimensional highlights"
    ]

    AMY_LIP_COLORS = [
        "plush naturally contoured lips with soft matte finish",
        "sheer stained bare rosy lips with soft matte finish",
        "rich creamy dark cherry lips with subtle specular highlight",
        "high-gloss naturally contoured lips with defined cupid bow",
        "deep velvet dark cherry lips with subtle natural moisture",
        "matte naturally contoured lips with subtle specular highlight",
        "matte naturally contoured lips with clean crisp edges",
        "sheer stained dark cherry lips with a diffused bitten look",
        "matte brick-red lips with subtle natural moisture",
        "high-gloss berry plum lips with clean crisp edges",
        "sheer stained oxblood lips with subtle natural moisture",
        "sheer stained berry plum lips with defined cupid bow",
        "matte oxblood lips with subtle specular highlight",
        "plush berry plum lips with clean crisp edges",
        "matte dark blood-red lips with clean crisp edges",
        "deep velvet espresso chocolate lips with defined cupid bow",
        "plush vampy plum lips with defined cupid bow",
        "sheer stained bare rosy lips with subtle natural moisture",
        "high-gloss smoky mauve nude lips with clean crisp edges",
        "matte burgundy-wine lips with clean crisp edges",
        "high-gloss bare rosy lips with defined cupid bow",
        "high-gloss dark blood-red lips with subtle natural moisture",
        "deep velvet berry plum lips with subtle natural moisture",
        "plush berry plum lips with defined cupid bow",
        "high-gloss espresso chocolate lips with subtle specular highlight",
        "sheer stained naturally contoured lips with defined cupid bow",
        "deep velvet oxblood lips with subtle specular highlight",
        "sheer stained dark cherry lips with defined cupid bow",
        "rich creamy dark cherry lips with defined cupid bow",
        "soft satin smoky mauve nude lips with subtle natural moisture",
        "soft satin oxblood lips with a diffused bitten look",
        "matte bare rosy lips with subtle specular highlight",
        "rich creamy vampy plum lips with clean crisp edges",
        "rich creamy espresso chocolate lips with defined cupid bow",
        "high-gloss dark blood-red lips with a diffused bitten look",
        "matte burgundy-wine lips with a diffused bitten look",
        "soft satin naturally contoured lips with clean crisp edges",
        "rich creamy oxblood lips with subtle natural moisture",
        "rich creamy berry plum lips with defined cupid bow",
        "sheer stained dark blood-red lips with soft matte finish",
        "matte oxblood lips with clean crisp edges",
        "deep velvet naturally contoured lips with defined cupid bow",
        "rich creamy oxblood lips with a diffused bitten look",
        "rich creamy oxblood lips with clean crisp edges",
        "deep velvet smoky mauve nude lips with subtle specular highlight",
        "soft satin naturally contoured lips with soft matte finish",
        "high-gloss bare rosy lips with subtle specular highlight",
        "matte dark cherry lips with soft matte finish",
        "deep velvet dark cherry lips with defined cupid bow",
        "sheer stained burgundy-wine lips with subtle natural moisture",
        "matte espresso chocolate lips with clean crisp edges",
        "sheer stained dark cherry lips with soft matte finish",
        "high-gloss naturally contoured lips with subtle natural moisture",
        "plush burgundy-wine lips with subtle specular highlight",
        "soft satin brick-red lips with subtle natural moisture",
        "sheer stained dark cherry lips with clean crisp edges",
        "soft satin espresso chocolate lips with soft matte finish",
        "deep velvet vampy plum lips with clean crisp edges",
        "deep velvet naturally contoured lips with soft matte finish",
        "soft satin berry plum lips with clean crisp edges",
        "high-gloss brick-red lips with subtle specular highlight",
        "sheer stained burgundy-wine lips with subtle specular highlight",
        "plush oxblood lips with clean crisp edges",
        "matte bare rosy lips with defined cupid bow",
        "soft satin dark cherry lips with clean crisp edges",
        "plush berry plum lips with soft matte finish",
        "deep velvet berry plum lips with clean crisp edges",
        "sheer stained naturally contoured lips with subtle specular highlight",
        "high-gloss burgundy-wine lips with subtle natural moisture",
        "sheer stained bare rosy lips with subtle specular highlight",
        "high-gloss dark cherry lips with defined cupid bow",
        "soft satin dark cherry lips with subtle specular highlight",
        "matte brick-red lips with subtle specular highlight",
        "rich creamy brick-red lips with subtle specular highlight",
        "deep velvet burgundy-wine lips with subtle natural moisture",
        "deep velvet naturally contoured lips with soft matte finish",
        "deep velvet smoky mauve nude lips with soft matte finish",
        "matte oxblood lips with soft matte finish",
        "sheer stained burgundy-wine lips with a diffused bitten look",
        "soft satin vampy plum lips with a diffused bitten look"
    ]

    AMY_NAIL_COLORS = [
        "chic manicured dark cherry nails with gloss finish",
        "elegant almond jet-black nails with velvet matte finish",
        "chic manicured blood red nails with high-shine resin coat",
        "chic manicured espresso brown nails with subtle gold foil accents",
        "chic manicured clean sheer nude nails with high-shine resin coat",
        "long coffin espresso brown nails with velvet matte finish",
        "sharp stiletto clean sheer nude nails with gloss finish",
        "sharp stiletto matte black nails with subtle gold foil accents",
        "long coffin dark cherry nails with a subtle metallic sheen",
        "elegant almond matte black nails with high-shine resin coat",
        "sleek almond rich burgundy wine nails with a subtle metallic sheen",
        "long coffin matte black nails with a subtle metallic sheen",
        "long coffin clean sheer nude nails with chrome reflex",
        "long coffin rich burgundy wine nails with velvet matte finish",
        "classic square espresso brown nails with subtle gold foil accents",
        "chic manicured dark emerald nails with velvet matte finish",
        "sleek almond clean sheer nude nails with gloss finish",
        "chic manicured midnight blue nails with subtle gold foil accents",
        "sleek almond dark emerald nails with subtle gold foil accents",
        "elegant almond midnight blue nails with subtle gold foil accents",
        "sharp stiletto espresso brown nails with velvet matte finish",
        "long coffin blood red nails with chrome reflex",
        "elegant almond deep plum purple nails with high-shine resin coat",
        "chic manicured rich burgundy wine nails with a subtle metallic sheen",
        "sleek almond blood red nails with gloss finish",
        "sharp stiletto blood red nails with velvet matte finish",
        "sleek almond dark emerald nails with gloss finish",
        "classic square dark emerald nails with a subtle metallic sheen",
        "sharp stiletto jet-black nails with velvet matte finish",
        "chic manicured matte black nails with subtle gold foil accents",
        "long coffin dark cherry nails with high-shine resin coat",
        "sharp stiletto espresso brown nails with subtle gold foil accents",
        "elegant almond deep plum purple nails with velvet matte finish",
        "elegant almond jet-black nails with a subtle metallic sheen",
        "elegant almond clean sheer nude nails with velvet matte finish",
        "elegant almond deep metallic indigo nails with high-shine resin coat",
        "sleek almond clean sheer nude nails with velvet matte finish",
        "sleek almond blood red nails with subtle gold foil accents",
        "classic square blood red nails with high-shine resin coat",
        "sharp stiletto matte black nails with a subtle metallic sheen",
        "classic square jet-black nails with chrome reflex",
        "chic manicured deep plum purple nails with gloss finish",
        "classic square deep metallic indigo nails with subtle gold foil accents",
        "long coffin espresso brown nails with chrome reflex",
        "sharp stiletto rich burgundy wine nails with a subtle metallic sheen",
        "classic square jet-black nails with high-shine resin coat",
        "sharp stiletto clean sheer nude nails with subtle gold foil accents",
        "elegant almond deep metallic indigo nails with chrome reflex",
        "classic square dark emerald nails with high-shine resin coat",
        "chic manicured rich burgundy wine nails with velvet matte finish",
        "sleek almond deep metallic indigo nails with high-shine resin coat",
        "classic square midnight blue nails with chrome reflex",
        "elegant almond clean sheer nude nails with subtle gold foil accents",
        "chic manicured deep metallic indigo nails with chrome reflex",
        "chic manicured rich burgundy wine nails with gloss finish",
        "elegant almond matte black nails with velvet matte finish",
        "elegant almond clean sheer nude nails with high-shine resin coat",
        "long coffin midnight blue nails with chrome reflex",
        "long coffin deep plum purple nails with subtle gold foil accents",
        "elegant almond dark cherry nails with gloss finish",
        "elegant almond rich burgundy wine nails with velvet matte finish",
        "sleek almond clean sheer nude nails with high-shine resin coat",
        "chic manicured rich burgundy wine nails with subtle gold foil accents",
        "sharp stiletto jet-black nails with subtle gold foil accents",
        "sharp stiletto espresso brown nails with chrome reflex",
        "classic square deep metallic indigo nails with a subtle metallic sheen",
        "classic square dark emerald nails with velvet matte finish",
        "sharp stiletto blood red nails with high-shine resin coat",
        "classic square dark cherry nails with a subtle metallic sheen",
        "elegant almond deep plum purple nails with a subtle metallic sheen"
    ]

    EYE_MAKEUP_STYLES = [
        "diffused grunge shadow with tightlined rims with diffused sultry bedroom eyes in deep burgundy and plum",
        "fox-eye lifted eyeliner with inner corner point with razor-sharp black liquid flick and separated lashes in deep burgundy and plum",
        "sultry smoked eyeshadow with blackened waterline with diffused sultry bedroom eyes in deep charcoal and espresso",
        "sultry smoked eyeshadow with blackened waterline with untreated dark curled lashes in emerald green and deep olive",
        "sultry smoked eyeshadow with blackened waterline with razor-sharp black liquid flick and separated lashes in metallic deep indigo-dyed and navy",
        "bare minimal eye makeup with dewy sheen with deliberately messy diffuse edges in deep charcoal and espresso",
        "sharp graphic liquid eyeliner catching rim light with dark black mascara in emerald green and deep olive",
        "glossy wet-look eyelid with subtle mascara with feathered dark brows and wispy outer lashes in warm terracotta and gold",
        "classic French winged cat-eye eyeliner with diffused sultry bedroom eyes in rich copper and molten bronze",
        "sultry smoked eyeshadow with blackened waterline with razor-sharp black liquid flick and separated lashes in rich copper and molten bronze",
        "classic French winged cat-eye eyeliner with deliberately messy diffuse edges in metallic deep indigo-dyed and navy",
        "sultry smoked eyeshadow with blackened waterline with razor-sharp black liquid flick and separated lashes",
        "diffused grunge shadow with tightlined rims with soft smoky under-eye diffusion in deep burgundy and plum",
        "subtle metallic winged eyeliner with a dramatic feline blend in rich copper and molten bronze",
        "sharp graphic liquid eyeliner with razor-sharp black liquid flick and separated lashes in rich copper and molten bronze",
        "bare minimal eye makeup with dewy sheen with untreated dark curled lashes in emerald green and deep olive",
        "sharp graphic liquid eyeliner with soft smoky under-eye diffusion",
        "subtle metallic winged eyeliner with a deep crease cut and glowing specular highlights in deep charcoal and espresso",
        "classic French winged cat-eye eyeliner with razor-sharp black liquid flick and separated lashes in warm terracotta and gold",
        "sultry smoked eyeshadow with blackened waterline catching rim light with dark black mascara in warm terracotta and gold",
        "glossy wet-look eyelid with subtle mascara with a dramatic feline blend in warm terracotta and gold",
        "bare minimal eye makeup with dewy sheen with feathered dark brows and wispy outer lashes in warm terracotta and gold",
        "velvety shadow halo with soft lash rim with a dramatic feline blend in emerald green and deep olive",
        "velvety shadow halo with soft lash rim with feathered dark brows and wispy outer lashes in warm terracotta and gold",
        "diffused grunge shadow with tightlined rims with razor-sharp black liquid flick and separated lashes in warm terracotta and gold",
        "heavy lived-in charcoal smudged eyeliner with deliberately messy diffuse edges in deep charcoal and espresso",
        "soft-smudged smoky kohl eyeliner with razor-sharp black liquid flick and separated lashes in warm terracotta and gold",
        "heavy lived-in charcoal smudged eyeliner with deliberately messy diffuse edges in metallic deep indigo-dyed and navy",
        "sharp graphic liquid eyeliner with untreated dark curled lashes in warm terracotta and gold",
        "classic French winged cat-eye eyeliner with a deep crease cut and glowing specular highlights in emerald green and deep olive",
        "soft-smudged smoky kohl eyeliner with a deep crease cut and glowing specular highlights in deep charcoal and espresso",
        "warm metallic eyeshadow wash with feathered dark brows and wispy outer lashes",
        "heavy lived-in charcoal smudged eyeliner with rich espresso brown pencil tightlining in warm terracotta and gold",
        "sharp graphic liquid eyeliner with untreated dark curled lashes",
        "classic French winged cat-eye eyeliner with untreated dark curled lashes",
        "glossy wet-look eyelid with subtle mascara with soft smoky under-eye diffusion in rich copper and molten bronze",
        "warm metallic eyeshadow wash with feathered dark brows and wispy outer lashes in rich copper and molten bronze",
        "heavy lived-in charcoal smudged eyeliner with diffused sultry bedroom eyes in warm terracotta and gold",
        "classic French winged cat-eye eyeliner with a dramatic feline blend in midnight blue and slate",
        "bare minimal eye makeup with dewy sheen catching rim light with dark black mascara in emerald green and deep olive",
        "diffused grunge shadow with tightlined rims with a deep crease cut and glowing specular highlights in deep charcoal and espresso",
        "sultry smoked eyeshadow with blackened waterline with diffused sultry bedroom eyes in deep burgundy and plum",
        "bare minimal eye makeup with dewy sheen with a deep crease cut and glowing specular highlights in deep burgundy and plum",
        "bare minimal eye makeup with dewy sheen with a deep crease cut and glowing specular highlights",
        "diffused grunge shadow with tightlined rims with deliberately messy diffuse edges in deep charcoal and espresso",
        "sultry smoked eyeshadow with blackened waterline with soft smoky under-eye diffusion",
        "warm metallic eyeshadow wash with feathered dark brows and wispy outer lashes in metallic deep indigo-dyed and navy",
        "bare minimal eye makeup with dewy sheen catching rim light with dark black mascara in rich copper and molten bronze",
        "sharp graphic liquid eyeliner with soft smoky under-eye diffusion in deep burgundy and plum",
        "heavy lived-in charcoal smudged eyeliner catching rim light with dark black mascara in deep burgundy and plum",
        "sharp graphic liquid eyeliner with razor-sharp black liquid flick and separated lashes in emerald green and deep olive",
        "fox-eye lifted eyeliner with inner corner point with feathered dark brows and wispy outer lashes in midnight blue and slate",
        "velvety shadow halo with soft lash rim with deliberately messy diffuse edges in deep charcoal and espresso",
        "glossy wet-look eyelid with subtle mascara with untreated dark curled lashes in midnight blue and slate",
        "sharp graphic liquid eyeliner with rich espresso brown pencil tightlining in rich copper and molten bronze",
        "subtle metallic winged eyeliner with rich espresso brown pencil tightlining in metallic deep indigo-dyed and navy",
        "sharp graphic liquid eyeliner with diffused sultry bedroom eyes in rich copper and molten bronze",
        "bare minimal eye makeup with dewy sheen with rich espresso brown pencil tightlining in metallic deep indigo-dyed and navy",
        "soft-smudged smoky kohl eyeliner with deliberately messy diffuse edges in deep burgundy and plum",
        "sharp graphic liquid eyeliner with deliberately messy diffuse edges in emerald green and deep olive",
        "soft-smudged smoky kohl eyeliner catching rim light with dark black mascara in rich copper and molten bronze",
        "heavy lived-in charcoal smudged eyeliner with razor-sharp black liquid flick and separated lashes in deep charcoal and espresso",
        "subtle metallic winged eyeliner with a dramatic feline blend in midnight blue and slate",
        "glossy wet-look eyelid with subtle mascara with a deep crease cut and glowing specular highlights in deep burgundy and plum",
        "subtle metallic winged eyeliner with deliberately messy diffuse edges in warm terracotta and gold",
        "diffused grunge shadow with tightlined rims with a dramatic feline blend in emerald green and deep olive",
        "glossy wet-look eyelid with subtle mascara with razor-sharp black liquid flick and separated lashes in deep burgundy and plum",
        "velvety shadow halo with soft lash rim with feathered dark brows and wispy outer lashes in midnight blue and slate",
        "glossy wet-look eyelid with subtle mascara with diffused sultry bedroom eyes in warm terracotta and gold",
        "fox-eye lifted eyeliner with inner corner point with feathered dark brows and wispy outer lashes in rich copper and molten bronze",
        "soft-smudged smoky kohl eyeliner catching rim light with dark black mascara in warm terracotta and gold",
        "bare minimal eye makeup with dewy sheen catching rim light with dark black mascara in metallic deep indigo-dyed and navy",
        "warm metallic eyeshadow wash with soft smoky under-eye diffusion in warm terracotta and gold",
        "fox-eye lifted eyeliner with inner corner point with deliberately messy diffuse edges in rich copper and molten bronze",
        "classic French winged cat-eye eyeliner catching rim light with dark black mascara in emerald green and deep olive",
        "diffused grunge shadow with tightlined rims with rich espresso brown pencil tightlining in rich copper and molten bronze",
        "soft-smudged smoky kohl eyeliner with a deep crease cut and glowing specular highlights in metallic deep indigo-dyed and navy",
        "fox-eye lifted eyeliner with inner corner point with diffused sultry bedroom eyes in emerald green and deep olive",
        "sultry smoked eyeshadow with blackened waterline with untreated dark curled lashes in metallic deep indigo-dyed and navy",
        "velvety shadow halo with soft lash rim with soft smoky under-eye diffusion in metallic deep indigo-dyed and navy"
    ]

    HAIR_STYLES = [
        "high-piled messy textured up-do with loose spiral tendrils jet-black with midnight-blue dimensional highlights",
        "heavy cascading spiral curls framing the cheekbones obsidian black with dark violet undertones",
        "half-up half-down hairstyle with cascading spiral curls jet-black with midnight-blue dimensional highlights",
        "high-piled messy textured up-do with loose spiral tendrils wet-look jet-black with indigo specular bounce",
        "wet slicked-back spiral ringlets glistening with moisture wet-look jet-black with indigo specular bounce",
        "sweeping side-parted voluminous 3B/3C ringlets rich espresso-black with subtle deep denim-blue dyed ribbons",
        "textured pinned-back updo with delicate curl definition obsidian black with dark violet undertones",
        "textured pinned-back updo with delicate curl definition rich espresso-black with subtle deep denim-blue dyed ribbons",
        "textured pinned-back updo with delicate curl definition deep raven-black with subtle indigo reflex",
        "loose tousled natural curls with deep side part wet-look jet-black with indigo specular bounce",
        "sweeping side-parted voluminous 3B/3C ringlets jet-black with midnight-blue dimensional highlights",
        "heavy cascading spiral curls framing the cheekbones deep raven-black with subtle indigo reflex",
        "textured pinned-back updo with delicate curl definition jet-black with fine deep indigo-dyed highlights",
        "half-up half-down hairstyle with cascading spiral curls jet-black with fine deep indigo-dyed highlights",
        "half-up half-down hairstyle with cascading spiral curls deep raven-black with subtle indigo reflex",
        "textured pinned-back updo with delicate curl definition jet-black with midnight-blue dimensional highlights",
        "wet slicked-back spiral ringlets glistening with moisture obsidian black with dark violet undertones",
        "loose tousled natural curls with deep side part rich espresso-black with subtle deep denim-blue dyed ribbons",
        "windblown unruly corkscrew curls catching ambient light rich espresso-black with subtle deep denim-blue dyed ribbons",
        "voluminous cascading 3B/3C spiral corkscrew ringlets rich espresso-black with subtle deep denim-blue dyed ribbons",
        "windblown unruly corkscrew curls catching ambient light wet-look jet-black with indigo specular bounce",
        "half-up half-down hairstyle with cascading spiral curls wet-look jet-black with indigo specular bounce",
        "windblown unruly corkscrew curls catching ambient light obsidian black with dark violet undertones",
        "heavy cascading spiral curls framing the cheekbones jet-black with fine deep indigo-dyed highlights",
        "sweeping side-parted voluminous 3B/3C ringlets wet-look jet-black with indigo specular bounce",
        "heavy cascading spiral curls framing the cheekbones rich espresso-black with subtle deep denim-blue dyed ribbons",
        "heavy cascading spiral curls framing the cheekbones wet-look jet-black with indigo specular bounce",
        "high-piled messy textured up-do with loose spiral tendrils obsidian black with dark violet undertones",
        "half-up half-down hairstyle with cascading spiral curls rich espresso-black with subtle deep denim-blue dyed ribbons",
        "wet slicked-back spiral ringlets glistening with moisture deep raven-black with subtle indigo reflex",
        "voluminous cascading 3B/3C spiral corkscrew ringlets deep raven-black with subtle indigo reflex",
        "sleek high ponytail bursting into bouncy spiral curls jet-black with fine deep indigo-dyed highlights",
        "wet slicked-back spiral ringlets glistening with moisture rich espresso-black with subtle deep denim-blue dyed ribbons",
        "wet slicked-back spiral ringlets glistening with moisture jet-black with midnight-blue dimensional highlights",
        "sweeping side-parted voluminous 3B/3C ringlets deep raven-black with subtle indigo reflex",
        "sleek high ponytail bursting into bouncy spiral curls obsidian black with dark violet undertones",
        "voluminous cascading 3B/3C spiral corkscrew ringlets jet-black with fine deep indigo-dyed highlights",
        "sleek high ponytail bursting into bouncy spiral curls deep raven-black with subtle indigo reflex",
        "voluminous cascading 3B/3C spiral corkscrew ringlets wet-look jet-black with indigo specular bounce",
        "wet slicked-back spiral ringlets glistening with moisture jet-black with fine deep indigo-dyed highlights",
        "voluminous cascading 3B/3C spiral corkscrew ringlets jet-black with midnight-blue dimensional highlights",
        "loose tousled natural curls with deep side part jet-black with fine deep indigo-dyed highlights",
        "windblown unruly corkscrew curls catching ambient light jet-black with fine deep indigo-dyed highlights",
        "sweeping side-parted voluminous 3B/3C ringlets obsidian black with dark violet undertones",
        "voluminous cascading 3B/3C spiral corkscrew ringlets obsidian black with dark violet undertones",
        "high-piled messy textured up-do with loose spiral tendrils deep raven-black with subtle indigo reflex",
        "loose tousled natural curls with deep side part deep raven-black with subtle indigo reflex",
        "loose tousled natural curls with deep side part jet-black with midnight-blue dimensional highlights",
        "high-piled messy textured up-do with loose spiral tendrils rich espresso-black with subtle deep denim-blue dyed ribbons",
        "half-up half-down hairstyle with cascading spiral curls obsidian black with dark violet undertones",
        "windblown unruly corkscrew curls catching ambient light jet-black with midnight-blue dimensional highlights",
        "windblown unruly corkscrew curls catching ambient light deep raven-black with subtle indigo reflex",
        "sleek high ponytail bursting into bouncy spiral curls rich espresso-black with subtle deep denim-blue dyed ribbons",
        "heavy cascading spiral curls framing the cheekbones jet-black with midnight-blue dimensional highlights",
        "high-piled messy textured up-do with loose spiral tendrils jet-black with fine deep indigo-dyed highlights",
        "sleek high ponytail bursting into bouncy spiral curls wet-look jet-black with indigo specular bounce",
        "loose tousled natural curls with deep side part obsidian black with dark violet undertones",
        "textured pinned-back updo with delicate curl definition wet-look jet-black with indigo specular bounce",
        "sweeping side-parted voluminous 3B/3C ringlets jet-black with fine deep indigo-dyed highlights",
        "sleek high ponytail bursting into bouncy spiral curls jet-black with midnight-blue dimensional highlights"
    ]

    LIP_COLORS = [
        "plush naturally contoured lips with soft matte finish",
        "sheer stained bare rosy lips with soft matte finish",
        "rich creamy dark cherry lips with subtle specular highlight",
        "high-gloss naturally contoured lips with defined cupid bow",
        "deep velvet dark cherry lips with subtle natural moisture",
        "matte naturally contoured lips with subtle specular highlight",
        "matte naturally contoured lips with clean crisp edges",
        "sheer stained dark cherry lips with a diffused bitten look",
        "matte brick-red lips with subtle natural moisture",
        "high-gloss berry plum lips with clean crisp edges",
        "sheer stained oxblood lips with subtle natural moisture",
        "sheer stained berry plum lips with defined cupid bow",
        "matte oxblood lips with subtle specular highlight",
        "plush berry plum lips with clean crisp edges",
        "matte dark blood-red lips with clean crisp edges",
        "deep velvet espresso chocolate lips with defined cupid bow",
        "plush vampy plum lips with defined cupid bow",
        "sheer stained bare rosy lips with subtle natural moisture",
        "high-gloss smoky mauve nude lips with clean crisp edges",
        "matte burgundy-wine lips with clean crisp edges",
        "high-gloss bare rosy lips with defined cupid bow",
        "high-gloss dark blood-red lips with subtle natural moisture",
        "deep velvet berry plum lips with subtle natural moisture",
        "plush berry plum lips with defined cupid bow",
        "high-gloss espresso chocolate lips with subtle specular highlight",
        "sheer stained naturally contoured lips with defined cupid bow",
        "deep velvet oxblood lips with subtle specular highlight",
        "sheer stained dark cherry lips with defined cupid bow",
        "rich creamy dark cherry lips with defined cupid bow",
        "soft satin smoky mauve nude lips with subtle natural moisture",
        "soft satin oxblood lips with a diffused bitten look",
        "matte bare rosy lips with subtle specular highlight",
        "rich creamy vampy plum lips with clean crisp edges",
        "rich creamy espresso chocolate lips with defined cupid bow",
        "high-gloss dark blood-red lips with a diffused bitten look",
        "matte burgundy-wine lips with a diffused bitten look",
        "soft satin naturally contoured lips with clean crisp edges",
        "rich creamy oxblood lips with subtle natural moisture",
        "rich creamy berry plum lips with defined cupid bow",
        "sheer stained dark blood-red lips with soft matte finish",
        "matte oxblood lips with clean crisp edges",
        "deep velvet naturally contoured lips with defined cupid bow",
        "rich creamy oxblood lips with a diffused bitten look",
        "rich creamy oxblood lips with clean crisp edges",
        "deep velvet smoky mauve nude lips with subtle specular highlight",
        "soft satin naturally contoured lips with soft matte finish",
        "high-gloss bare rosy lips with subtle specular highlight",
        "matte dark cherry lips with soft matte finish",
        "deep velvet dark cherry lips with defined cupid bow",
        "sheer stained burgundy-wine lips with subtle natural moisture",
        "matte espresso chocolate lips with clean crisp edges",
        "sheer stained dark cherry lips with soft matte finish",
        "high-gloss naturally contoured lips with subtle natural moisture",
        "plush burgundy-wine lips with subtle specular highlight",
        "soft satin brick-red lips with subtle natural moisture",
        "sheer stained dark cherry lips with clean crisp edges",
        "soft satin espresso chocolate lips with soft matte finish",
        "deep velvet vampy plum lips with clean crisp edges",
        "deep velvet naturally contoured lips with soft matte finish",
        "soft satin berry plum lips with clean crisp edges",
        "high-gloss brick-red lips with subtle specular highlight",
        "sheer stained burgundy-wine lips with subtle specular highlight",
        "plush oxblood lips with clean crisp edges",
        "matte bare rosy lips with defined cupid bow",
        "soft satin dark cherry lips with clean crisp edges",
        "plush berry plum lips with soft matte finish",
        "deep velvet berry plum lips with clean crisp edges",
        "sheer stained naturally contoured lips with subtle specular highlight",
        "high-gloss burgundy-wine lips with subtle natural moisture",
        "sheer stained bare rosy lips with subtle specular highlight",
        "high-gloss dark cherry lips with defined cupid bow",
        "soft satin dark cherry lips with subtle specular highlight",
        "matte brick-red lips with subtle specular highlight",
        "rich creamy brick-red lips with subtle specular highlight",
        "deep velvet burgundy-wine lips with subtle natural moisture",
        "deep velvet naturally contoured lips with soft matte finish",
        "deep velvet smoky mauve nude lips with soft matte finish",
        "matte oxblood lips with soft matte finish",
        "sheer stained burgundy-wine lips with a diffused bitten look",
        "soft satin vampy plum lips with a diffused bitten look"
    ]

    NAIL_COLORS = [
        "chic manicured dark cherry nails with gloss finish",
        "elegant almond jet-black nails with velvet matte finish",
        "chic manicured blood red nails with high-shine resin coat",
        "chic manicured espresso brown nails with subtle gold foil accents",
        "chic manicured clean sheer nude nails with high-shine resin coat",
        "long coffin espresso brown nails with velvet matte finish",
        "sharp stiletto clean sheer nude nails with gloss finish",
        "sharp stiletto matte black nails with subtle gold foil accents",
        "long coffin dark cherry nails with a subtle metallic sheen",
        "elegant almond matte black nails with high-shine resin coat",
        "sleek almond rich burgundy wine nails with a subtle metallic sheen",
        "long coffin matte black nails with a subtle metallic sheen",
        "long coffin clean sheer nude nails with chrome reflex",
        "long coffin rich burgundy wine nails with velvet matte finish",
        "classic square espresso brown nails with subtle gold foil accents",
        "chic manicured dark emerald nails with velvet matte finish",
        "sleek almond clean sheer nude nails with gloss finish",
        "chic manicured midnight blue nails with subtle gold foil accents",
        "sleek almond dark emerald nails with subtle gold foil accents",
        "elegant almond midnight blue nails with subtle gold foil accents",
        "sharp stiletto espresso brown nails with velvet matte finish",
        "long coffin blood red nails with chrome reflex",
        "elegant almond deep plum purple nails with high-shine resin coat",
        "chic manicured rich burgundy wine nails with a subtle metallic sheen",
        "sleek almond blood red nails with gloss finish",
        "sharp stiletto blood red nails with velvet matte finish",
        "sleek almond dark emerald nails with gloss finish",
        "classic square dark emerald nails with a subtle metallic sheen",
        "sharp stiletto jet-black nails with velvet matte finish",
        "chic manicured matte black nails with subtle gold foil accents",
        "long coffin dark cherry nails with high-shine resin coat",
        "sharp stiletto espresso brown nails with subtle gold foil accents",
        "elegant almond deep plum purple nails with velvet matte finish",
        "elegant almond jet-black nails with a subtle metallic sheen",
        "elegant almond clean sheer nude nails with velvet matte finish",
        "elegant almond deep metallic indigo nails with high-shine resin coat",
        "sleek almond clean sheer nude nails with velvet matte finish",
        "sleek almond blood red nails with subtle gold foil accents",
        "classic square blood red nails with high-shine resin coat",
        "sharp stiletto matte black nails with a subtle metallic sheen",
        "classic square jet-black nails with chrome reflex",
        "chic manicured deep plum purple nails with gloss finish",
        "classic square deep metallic indigo nails with subtle gold foil accents",
        "long coffin espresso brown nails with chrome reflex",
        "sharp stiletto rich burgundy wine nails with a subtle metallic sheen",
        "classic square jet-black nails with high-shine resin coat",
        "sharp stiletto clean sheer nude nails with subtle gold foil accents",
        "elegant almond deep metallic indigo nails with chrome reflex",
        "classic square dark emerald nails with high-shine resin coat",
        "chic manicured rich burgundy wine nails with velvet matte finish",
        "sleek almond deep metallic indigo nails with high-shine resin coat",
        "classic square midnight blue nails with chrome reflex",
        "elegant almond clean sheer nude nails with subtle gold foil accents",
        "chic manicured deep metallic indigo nails with chrome reflex",
        "chic manicured rich burgundy wine nails with gloss finish",
        "elegant almond matte black nails with velvet matte finish",
        "elegant almond clean sheer nude nails with high-shine resin coat",
        "long coffin midnight blue nails with chrome reflex",
        "long coffin deep plum purple nails with subtle gold foil accents",
        "elegant almond dark cherry nails with gloss finish",
        "elegant almond rich burgundy wine nails with velvet matte finish",
        "sleek almond clean sheer nude nails with high-shine resin coat",
        "chic manicured rich burgundy wine nails with subtle gold foil accents",
        "sharp stiletto jet-black nails with subtle gold foil accents",
        "sharp stiletto espresso brown nails with chrome reflex",
        "classic square deep metallic indigo nails with a subtle metallic sheen",
        "classic square dark emerald nails with velvet matte finish",
        "sharp stiletto blood red nails with high-shine resin coat",
        "classic square dark cherry nails with a subtle metallic sheen",
        "elegant almond deep plum purple nails with a subtle metallic sheen"
    ]

    TIER2_INTIMATE_VAULT = [
        "wearing sheer chiffon babydoll unbuttoned to the navel in emerald green with delicate satin strappy back details",
        "wearing sheer chiffon babydoll unbuttoned to the navel in obsidian black catching ray-traced reflections on hip curvature",
        "completely nude, wet bare Natural Skin in obsidian black glistening under soft ambient light with translucent skin depth",
        "wearing sheer micro-lace bralette with matching high-cut silk garter thong in blush pink with subtle micro-perspiration sheen and biological texture",
        "wearing open silk kimono robe draped loosely in pale champagne with delicate satin strappy back details",
        "wearing silk satin balconette bra with matching sheer lace-panel string panties in blush pink glistening under soft ambient light with translucent skin depth",
        "wearing sheer chiffon babydoll unbuttoned to the navel glistening under soft ambient light with translucent skin depth",
        "completely nude, bare unblemished Natural Skin in blush pink exposing narrow waist and athletic hips",
        "wearing silk slip nightdress with eyelash lace trim in sapphire blue with subtle micro-perspiration sheen and biological texture",
        "wearing silk satin balconette bra with matching sheer lace-panel string panties in pale champagne with dewy specular highlights across collarbone and thighs",
        "wearing minimalist caged elastic lingerie set in sapphire blue with anatomical precision and natural subcutaneous warmth",
        "completely nude, oiled golden-olive skin in pale champagne catching ray-traced reflections on hip curvature",
        "wearing sheer micro-lace bralette with matching high-cut silk garter thong in ivory white catching ray-traced reflections on hip curvature",
        "wearing silk satin balconette bra with matching sheer lace-panel string panties in dark plum exposing narrow waist and athletic hips",
        "completely nude, oiled golden-olive skin in pale champagne glistening under soft ambient light with translucent skin depth",
        "wearing sheer lace chemise with deep décolletage in pale champagne with anatomical precision and natural subcutaneous warmth",
        "completely nude, oiled golden-olive skin in deep crimson with subtle micro-perspiration sheen and biological texture",
        "wearing sheer lace chemise with deep décolletage in dark plum with dewy specular highlights across collarbone and thighs",
        "wearing silk satin balconette bra with matching sheer lace-panel string panties in pale champagne with subtle micro-perspiration sheen and biological texture",
        "wearing minimalist caged elastic lingerie set in sapphire blue glistening under soft ambient light with translucent skin depth",
        "completely nude, bare unblemished Natural Skin with subtle micro-perspiration sheen and biological texture",
        "wearing silk satin balconette bra with matching sheer lace-panel string panties in ivory white with dewy specular highlights across collarbone and thighs",
        "wearing sheer floral lace bodysuit with plunging neckline illuminated by soft directional key light and rim light",
        "completely nude, bare unblemished Natural Skin in dark plum with anatomical precision and natural subcutaneous warmth",
        "wearing open silk kimono robe draped loosely with subtle micro-perspiration sheen and biological texture",
        "wearing sheer chiffon babydoll unbuttoned to the navel in dark plum illuminated by soft directional key light and rim light",
        "wearing sheer tulle plunge teddy with satin ribbon ties in ivory white with dewy specular highlights across collarbone and thighs",
        "wearing silk satin balconette bra with matching sheer lace-panel string panties in deep crimson catching ray-traced reflections on hip curvature",
        "wearing silk slip nightdress with eyelash lace trim in sapphire blue with exposed side curves and natural shadow gradients",
        "wearing sheer tulle plunge teddy with satin ribbon ties in rich burgundy exposing narrow waist and athletic hips",
        "wearing silk slip nightdress with eyelash lace trim in pale champagne with anatomical precision and natural subcutaneous warmth",
        "wearing minimalist caged elastic lingerie set in deep crimson glistening under soft ambient light with translucent skin depth",
        "wearing silk slip nightdress with eyelash lace trim in pale champagne with delicate satin strappy back details",
        "wearing minimalist silk micro-harness top and sheer strappy bottoms in sapphire blue with dewy specular highlights across collarbone and thighs",
        "wearing silk slip nightdress with eyelash lace trim in sapphire blue illuminated by soft directional key light and rim light",
        "wearing sheer micro-lace bralette with matching high-cut silk garter thong in pale champagne with anatomical precision and natural subcutaneous warmth",
        "wearing silk slip nightdress with eyelash lace trim in deep crimson with exposed side curves and natural shadow gradients",
        "wearing sheer chiffon babydoll unbuttoned to the navel in emerald green exposing narrow waist and athletic hips",
        "wearing sheer tulle plunge teddy with satin ribbon ties in obsidian black exposing narrow waist and athletic hips",
        "completely nude, bare unblemished Natural Skin with dewy specular highlights across collarbone and thighs",
        "wearing minimalist silk micro-harness top and sheer strappy bottoms in emerald green catching ray-traced reflections on hip curvature",
        "completely nude, oiled golden-olive skin in sapphire blue glistening under soft ambient light with translucent skin depth",
        "wearing sheer lace chemise with deep décolletage in dark plum draped off bare shoulders exposing the clavicle",
        "wearing sheer floral lace bodysuit with plunging neckline in ivory white with delicate satin strappy back details",
        "completely nude, bare unblemished Natural Skin in deep crimson with exposed side curves and natural shadow gradients",
        "wearing sheer micro-lace bralette with matching high-cut silk garter thong in sapphire blue with exposed side curves and natural shadow gradients",
        "wearing sheer floral lace bodysuit with plunging neckline in obsidian black catching ray-traced reflections on hip curvature",
        "wearing sheer micro-lace bralette with matching high-cut silk garter thong in obsidian black draped off bare shoulders exposing the clavicle",
        "wearing sheer lace chemise with deep décolletage in obsidian black with delicate satin strappy back details",
        "wearing minimalist silk micro-harness top and sheer strappy bottoms in rich burgundy with exposed side curves and natural shadow gradients",
        "wearing open silk kimono robe draped loosely with exposed side curves and natural shadow gradients",
        "wearing sheer floral lace bodysuit with plunging neckline in ivory white with subtle micro-perspiration sheen and biological texture",
        "completely nude, bare unblemished Natural Skin in obsidian black with subtle micro-perspiration sheen and biological texture",
        "completely nude, bare unblemished Natural Skin in deep crimson with subtle micro-perspiration sheen and biological texture",
        "wearing sheer floral lace bodysuit with plunging neckline in emerald green with delicate satin strappy back details",
        "completely nude, bare unblemished Natural Skin in obsidian black catching ray-traced reflections on hip curvature",
        "completely nude, bare unblemished Natural Skin in obsidian black with delicate satin strappy back details",
        "completely nude, wet bare Natural Skin in dark plum with exposed side curves and natural shadow gradients",
        "wearing silk satin balconette bra with matching sheer lace-panel string panties in emerald green with dewy specular highlights across collarbone and thighs",
        "completely nude, oiled golden-olive skin in emerald green catching ray-traced reflections on hip curvature",
        "wearing silk slip nightdress with eyelash lace trim exposing narrow waist and athletic hips",
        "wearing whisper-thin silk bralette with matching garter belt and sheer stockings in rich burgundy catching ray-traced reflections on hip curvature",
        "wearing minimalist caged elastic lingerie set in blush pink with subtle micro-perspiration sheen and biological texture",
        "wearing sheer lace chemise with deep décolletage in ivory white illuminated by soft directional key light and rim light",
        "wearing open silk kimono robe draped loosely in dark plum with dewy specular highlights across collarbone and thighs",
        "completely nude, bare unblemished Natural Skin in pale champagne with subtle micro-perspiration sheen and biological texture",
        "wearing whisper-thin silk bralette with matching garter belt and sheer stockings glistening under soft ambient light with translucent skin depth",
        "wearing sheer lace chemise with deep décolletage in pale champagne with delicate satin strappy back details",
        "completely nude, oiled golden-olive skin in sapphire blue illuminated by soft directional key light and rim light",
        "completely nude, wet bare Natural Skin in deep crimson catching ray-traced reflections on hip curvature",
        "completely nude, bare unblemished Natural Skin in pale champagne catching ray-traced reflections on hip curvature",
        "wearing sheer floral lace bodysuit with plunging neckline in blush pink catching ray-traced reflections on hip curvature",
        "completely nude, bare unblemished Natural Skin in sapphire blue with delicate satin strappy back details",
        "completely nude, wet bare Natural Skin in emerald green with delicate satin strappy back details",
        "wearing sheer lace chemise with deep décolletage in obsidian black with subtle micro-perspiration sheen and biological texture",
        "wearing whisper-thin silk bralette with matching garter belt and sheer stockings in rich burgundy illuminated by soft directional key light and rim light",
        "completely nude, oiled golden-olive skin with exposed side curves and natural shadow gradients",
        "wearing minimalist silk micro-harness top and sheer strappy bottoms in blush pink glistening under soft ambient light with translucent skin depth",
        "wearing whisper-thin silk bralette with matching garter belt and sheer stockings in deep crimson with subtle micro-perspiration sheen and biological texture",
        "wearing open silk kimono robe draped loosely in dark plum with subtle micro-perspiration sheen and biological texture",
        "wearing silk satin balconette bra with matching sheer lace-panel string panties in blush pink with exposed side curves and natural shadow gradients",
        "wearing sheer tulle plunge teddy with satin ribbon ties in blush pink with anatomical precision and natural subcutaneous warmth",
        "wearing sheer chiffon babydoll unbuttoned to the navel in sapphire blue exposing narrow waist and athletic hips",
        "wearing sheer floral lace bodysuit with plunging neckline in rich burgundy draped off bare shoulders exposing the clavicle",
        "wearing sheer floral lace bodysuit with plunging neckline in emerald green catching ray-traced reflections on hip curvature",
        "wearing sheer lace chemise with deep décolletage in deep crimson glistening under soft ambient light with translucent skin depth",
        "completely nude, bare unblemished Natural Skin catching ray-traced reflections on hip curvature",
        "wearing whisper-thin silk bralette with matching garter belt and sheer stockings in deep crimson exposing narrow waist and athletic hips",
        "completely nude, bare unblemished Natural Skin exposing narrow waist and athletic hips",
        "wearing minimalist caged elastic lingerie set in rich burgundy with exposed side curves and natural shadow gradients",
        "wearing sheer micro-lace bralette with matching high-cut silk garter thong in dark plum with anatomical precision and natural subcutaneous warmth",
        "wearing sheer tulle plunge teddy with satin ribbon ties in emerald green with exposed side curves and natural shadow gradients",
        "wearing sheer micro-lace bralette with matching high-cut silk garter thong in emerald green glistening under soft ambient light with translucent skin depth",
        "wearing sheer micro-lace bralette with matching high-cut silk garter thong in pale champagne catching ray-traced reflections on hip curvature",
        "wearing sheer micro-lace bralette with matching high-cut silk garter thong glistening under soft ambient light with translucent skin depth",
        "wearing sheer tulle plunge teddy with satin ribbon ties in ivory white glistening under soft ambient light with translucent skin depth",
        "wearing open silk kimono robe draped loosely in rich burgundy with delicate satin strappy back details",
        "completely nude, wet bare Natural Skin in deep crimson with delicate satin strappy back details",
        "wearing sheer micro-lace bralette with matching high-cut silk garter thong with delicate satin strappy back details",
        "wearing open silk kimono robe draped loosely in rich burgundy catching ray-traced reflections on hip curvature",
        "completely nude, wet bare Natural Skin in sapphire blue illuminated by soft directional key light and rim light",
        "wearing sheer tulle plunge teddy with satin ribbon ties with dewy specular highlights across collarbone and thighs",
        "completely nude, oiled golden-olive skin in obsidian black catching ray-traced reflections on hip curvature",
        "wearing silk satin balconette bra with matching sheer lace-panel string panties in blush pink exposing narrow waist and athletic hips",
        "wearing minimalist caged elastic lingerie set in dark plum illuminated by soft directional key light and rim light",
        "wearing sheer floral lace bodysuit with plunging neckline in blush pink glistening under soft ambient light with translucent skin depth",
        "wearing sheer lace chemise with deep décolletage in pale champagne illuminated by soft directional key light and rim light",
        "wearing sheer chiffon babydoll unbuttoned to the navel in rich burgundy glistening under soft ambient light with translucent skin depth",
        "wearing sheer micro-lace bralette with matching high-cut silk garter thong in pale champagne draped off bare shoulders exposing the clavicle",
        "wearing minimalist caged elastic lingerie set in obsidian black draped off bare shoulders exposing the clavicle",
        "wearing whisper-thin silk bralette with matching garter belt and sheer stockings in sapphire blue with dewy specular highlights across collarbone and thighs",
        "wearing silk slip nightdress with eyelash lace trim in ivory white draped off bare shoulders exposing the clavicle",
        "wearing sheer tulle plunge teddy with satin ribbon ties in obsidian black with dewy specular highlights across collarbone and thighs",
        "wearing sheer lace chemise with deep décolletage in sapphire blue with exposed side curves and natural shadow gradients",
        "wearing open silk kimono robe draped loosely in deep crimson glistening under soft ambient light with translucent skin depth",
        "completely nude, oiled golden-olive skin in obsidian black glistening under soft ambient light with translucent skin depth",
        "wearing minimalist caged elastic lingerie set in blush pink catching ray-traced reflections on hip curvature",
        "wearing sheer tulle plunge teddy with satin ribbon ties in obsidian black with delicate satin strappy back details",
        "wearing open silk kimono robe draped loosely in pale champagne with dewy specular highlights across collarbone and thighs",
        "completely nude, wet bare Natural Skin in obsidian black with anatomical precision and natural subcutaneous warmth",
        "wearing ultra-sheer 10-denier black nylon stockings with vintage backseam detailing and satin garter straps paired with sheer lace bralette",
        "wearing delicate French point d'esprit dotted sheer black pantyhose contouring toned legs and hips with black satin underwire corset",
        "wearing glossy 15-denier semi-sheer smoked charcoal pantyhose with elegant silk sheen and matching satin balconette bra",
        "wearing fine micro-fishnet black tights tightly hugging thighs and hips paired with sheer floral lace bodysuit",
        "wearing sculpted sheer black stay-up thigh-high stockings with wide floral chantilly lace top bands and silk garter thong",
        "wearing matte sheer espresso-brown nylon tights with matching sheer chiffon slip nightdress",
        "wearing luxurious sheer midnight-navy 15D pantyhose with smooth satin-sheen finish and plunge lace teddy",
        "wearing sheer black Cuban-heel stockings with straight backseams fastened by high-waisted silk garter belt and matching silk panties",
        "wearing ultra-fine sheer nude-bronze 8-denier pantyhose with delicate shimmering silk luster and minimalist satin bralette",
        "wearing geometric diamond-mesh micro-tights contouring the legs and hips with sheer micro-lace lingerie set",
        "wearing translucent black lace-top thigh-high stockings with double hold-up bands paired with sheer babydoll unbuttoned to the navel",
        "wearing sheer ribbed-line vertical black tights paired with structured satin corset bodysuit",
        "wearing deep burgundy semi-sheer 20-denier stockings with shadow garter welt and matching silk lace camisole",
        "wearing sheer slate-grey nylon pantyhose with subtle matte luster under ambient light and high-cut silk bodysuit",
        "wearing vintage Cuban-heel backseam black nylons with high-waist silk garter harness set",
        "wearing sheer black micro-fishnet stockings with floral lace thigh bands paired with sheer tulle plunge teddy",
        "wearing high-shine sheer black gloss pantyhose with smooth light roll-off and minimalist silk strappy set",
        "wearing sheer graphite-grey seamless tights with invisible toe paired with sheer chantilly lace chemise",
        "wearing opaque-to-sheer ombré black gradient tights paired with open silk kimono robe",
        "wearing sheer black stockings with subtle jacquard baroque swirl motifs paired with satin underwire bra and string panties",
        # Haute Kink, Provocative Strapping & Bondage Wear:
        "wearing polished obsidian leather body harness with silver O-rings over sheer mesh open-cup bralette and matching strappy leather garter belt with chrome buckles",
        "wearing liquid black latex underwire corset with chrome eyelets, lace-up back, and matching latex thigh-high stockings with garter clips",
        "wearing intricate crimson shibari silk rope bondage harness intricately knotted across bare chest, ribs, and hips with silver suspension rings",
        "wearing strappy elastic bondage cage bodysuit with open décolletage, polished chrome studs, and high-cut Brazilian thong",
        "wearing cupless black patent leather balconette bra paired with dual-strap leather thigh holsters and sheer backseam thigh-high stockings",
        "wearing translucent wet-look vinyl plunge teddy with high-neck posture collar, silver padlock pendant, and exposed curved hips",
        "wearing micro-coverage metallic chainmail bralette with draped sterling hip chains and soft black leather wrist restraints",
        "wearing matte black leather spiderweb harness framing collarbones and waist, paired with sheer chantilly lace string thong",
        "wearing structured black PVC underbust waist cincher with steel boning over sheer micro-tulle bandeau and caged garter straps",
        "wearing provocative strappy bondage harness in deep wine-red leather with dual breast cages, connected waist lead, and silver O-rings",
        "wearing liquid patent vinyl catsuit with plunging diamond cutout from neck to navel and exposed curved hips",
        "wearing sheer black fishnet bodysuit with integrated leather posture collar, connected chrome chains, and high-cut leg openings",
        "wearing open-cup French floral lace corset with black leather strapping, silver buckle hardware, and sheer stay-up stockings",
        "wearing glossy crimson latex plunge bra with matching micro-skirt garter set and chrome ring connectors",
        "wearing minimalist leather chest harness with center O-ring over bare skin, paired with ultra-sheer black lace thong",
        "wearing high-gloss black vinyl monokini with geometric cutouts along ribcage and waist, laced tightly with satin cords",
        "wearing provocative multi-strap elastic bondage cage framing cleavage and hips with delicate rose-gold hardware and sheer lace trim",
        "wearing sculpted leather posture collar connected by fine chrome chains to a form-fitting underbust corset and thigh straps",
        "wearing sheer obsidian tulle chemise with exposed open back, criss-crossed by taut black leather bondage straps and silver studs",
        "wearing wet-look patent leather bikini harness with micro-coverage cups, buckled hip straps, and polished gunmetal hardware",
        "wearing intricate black silk cord macramé bondage harness encasing the torso with dangling metallic tassels and bare back",
        "wearing deep emerald latex waist cincher with lace-up steel eyelets over sheer black lace demi-bra and garter stockings",
        "wearing scandalous open-front leather cage bra with cross-body strapping and matching high-waisted bondage harness briefs",
        "wearing ultra-revealing liquid latex micro-teddy with asymmetrical zip front, exposed hip contours, and high-gloss sheen",
        "wearing double-strap black leather leg holsters over sheer nude stockings, paired with cupless satin bustier and studded collar",
        "wearing crimson velvet and black leather bondage corset with brass buckles, exposed side panels, and silk ribbon lace-up detailing",
        "wearing minimalist black elastic body cage tracing natural curves from collarbone to upper thighs with polished nickel O-rings",
        "wearing sheer smoked-grey mesh teddy reinforced with patent leather harness straps, buckled waist cincher, and open back",
        "wearing glossy plum latex underwire bustier with molded cups, matching latex garter briefs, and sheer black thigh-highs",
        "wearing provocative strappy leather bustier with criss-cross chest bondage cords, locking collar, and exposed waist curves",
        "wearing gold chainmail chest harness draped over bare breasts, connected to black leather hip straps with polished brass rings",
        "wearing sculpted patent leather corset with exposed steel rib boning and attached dual leg-garter bondage straps",
        "wearing sheer burgundy mesh bodysuit with open keyhole cleavage and criss-cross leather bondage straps cinching the waist",
        "wearing midnight-blue liquid latex balconette bra and micro garter belt with chrome studs, paired with black fishnet stockings",
        "wearing minimalist black leather chest harness and matching bondage cuff bracelets with brushed steel D-rings and sheer string bikini"
    ]


    TIER5_EXPLICIT_VAULT = [
        'wearing polished obsidian leather body harness with silver O-rings over sheer open-cup bralette and strappy garter belt with heavy nickel D-rings, connected chain leash, and knee-high leather stiletto boots',
        'wearing polished obsidian leather underwire corset with steel eyelets, lace-up back, and matching thigh-high stockings with polished silver O-rings, chrome buckles, and sheer backseam stockings with 5-inch patent heels',
        'wearing polished obsidian leather cupless balconette shelf bra paired with dual-strap leather thigh holsters with criss-cross elastic pelvic strapping, silver studs, and fine micro-fishnet thigh-highs',
        'wearing polished obsidian leather open-crotch bodysuit with deep plunging neckline and locked posture collar with antique brass eyelets, velvet choker collar, and sheer Cuban-heel stockings',
        'wearing polished obsidian leather caged elastic bodysuit with open décolletage and high-cut Brazilian thong with brushed gunmetal studs, locking wrist cuffs, and ultra-sheer 10-denier stockings with stiletto pumps',
        'wearing polished obsidian leather plunge micro-teddy with high-neck collar, silver padlock, and exposed hip contours with dual buckled thigh holsters, open rear glute framing, and 5-inch platform dagger heels',
        'wearing polished obsidian leather micro-coverage chainmail bralette with draped sterling hip chains and wrist restraints with chrome zipper tracks, lockable miniature padlocks, and glossy patent ankle booties',
        'wearing polished obsidian leather spiderweb harness framing collarbones and waist over sheer string thong with delicate rose-gold hardware, satin garter straps, and pointed patent stiletto mules',
        "wearing polished obsidian leather underbust waist cincher with steel boning over sheer micro-tulle bandeau with whisper-thin gold body chains, locking silver torque collar, and sheer point d'esprit tights",
        'wearing polished obsidian leather provocative strappy bondage harness with dual breast cages and center O-ring with taut crimson shibari silk rope ties, silver suspension rings, and bare feet on dark parquet',
        'wearing polished obsidian leather liquid patent catsuit with plunging diamond sternum cutout and exposed curved hips with heavy nickel D-rings, connected chain leash, and knee-high leather stiletto boots',
        'wearing polished obsidian leather fishnet bodysuit with integrated leather posture collar and connected chrome chains with polished silver O-rings, chrome buckles, and sheer backseam stockings with 5-inch patent heels',
        'wearing polished obsidian leather open-cup corset with black leather strapping, silver buckles, and stay-up stockings with criss-cross elastic pelvic strapping, silver studs, and fine micro-fishnet thigh-highs',
        'wearing polished obsidian leather plunge bra with matching micro-skirt garter set and chrome ring connectors with antique brass eyelets, velvet choker collar, and sheer Cuban-heel stockings',
        'wearing polished obsidian leather minimalist chest harness with center O-ring over bare skin and ultra-sheer thong with brushed gunmetal studs, locking wrist cuffs, and ultra-sheer 10-denier stockings with stiletto pumps',
        'wearing polished obsidian leather high-gloss monokini with geometric ribcage cutouts laced tightly with satin cords with dual buckled thigh holsters, open rear glute framing, and 5-inch platform dagger heels',
        'wearing polished obsidian leather multi-strap elastic bondage cage framing cleavage and hips with rose-gold hardware with chrome zipper tracks, lockable miniature padlocks, and glossy patent ankle booties',
        'wearing polished obsidian leather posture collar connected by fine chrome chains to an underbust corset and thigh straps with delicate rose-gold hardware, satin garter straps, and pointed patent stiletto mules',
        "wearing polished obsidian leather obsidian tulle chemise with open back criss-crossed by taut leather bondage straps with whisper-thin gold body chains, locking silver torque collar, and sheer point d'esprit tights",
        'wearing polished obsidian leather patent leather bikini harness with micro-coverage cups and buckled hip straps with taut crimson shibari silk rope ties, silver suspension rings, and bare feet on dark parquet',
        'wearing polished obsidian leather macramé silk cord bondage harness encasing the torso with dangling metallic tassels with heavy nickel D-rings, connected chain leash, and knee-high leather stiletto boots',
        'wearing polished obsidian leather waist cincher with lace-up eyelets over sheer lace demi-bra and garter stockings with polished silver O-rings, chrome buckles, and sheer backseam stockings with 5-inch patent heels',
        'wearing polished obsidian leather open-front cage bra with cross-body strapping and high-waisted harness briefs with criss-cross elastic pelvic strapping, silver studs, and fine micro-fishnet thigh-highs',
        'wearing polished obsidian leather liquid latex micro-teddy with asymmetrical zip front and high-gloss sheen with antique brass eyelets, velvet choker collar, and sheer Cuban-heel stockings',
        'wearing polished obsidian leather double-strap leather leg holsters over nude stockings with cupless satin bustier with brushed gunmetal studs, locking wrist cuffs, and ultra-sheer 10-denier stockings with stiletto pumps',
        'wearing polished obsidian leather velvet and leather bondage corset with brass buckles and silk ribbon lacing with dual buckled thigh holsters, open rear glute framing, and 5-inch platform dagger heels',
        'wearing polished obsidian leather elastic body cage tracing natural curves from collarbone to upper thighs with O-rings with chrome zipper tracks, lockable miniature padlocks, and glossy patent ankle booties',
        'wearing polished obsidian leather smoked-grey mesh teddy reinforced with patent leather harness straps and open back with delicate rose-gold hardware, satin garter straps, and pointed patent stiletto mules',
        "wearing polished obsidian leather latex underwire bustier with molded cups, matching garter briefs, and thigh-highs with whisper-thin gold body chains, locking silver torque collar, and sheer point d'esprit tights",
        'wearing polished obsidian leather strappy leather bustier with criss-cross chest cords, locking collar, and bare waist with taut crimson shibari silk rope ties, silver suspension rings, and bare feet on dark parquet',
        'wearing polished obsidian leather chainmail chest harness draped over bare breasts with polished brass rings with heavy nickel D-rings, connected chain leash, and knee-high leather stiletto boots',
        'wearing polished obsidian leather sculpted patent leather corset with exposed steel boning and attached garter straps with polished silver O-rings, chrome buckles, and sheer backseam stockings with 5-inch patent heels',
        'wearing polished obsidian leather burgundy mesh bodysuit with open keyhole cleavage and criss-cross leather straps with criss-cross elastic pelvic strapping, silver studs, and fine micro-fishnet thigh-highs',
        'wearing polished obsidian leather liquid latex balconette bra and micro garter belt with chrome studs and fishnets with antique brass eyelets, velvet choker collar, and sheer Cuban-heel stockings',
        'wearing polished obsidian leather leather chest harness and matching bondage cuff bracelets with brushed steel D-rings with brushed gunmetal studs, locking wrist cuffs, and ultra-sheer 10-denier stockings with stiletto pumps',
        'wearing liquid black latex body harness with silver O-rings over sheer open-cup bralette and strappy garter belt with dual buckled thigh holsters, open rear glute framing, and 5-inch platform dagger heels',
        'wearing liquid black latex underwire corset with steel eyelets, lace-up back, and matching thigh-high stockings with chrome zipper tracks, lockable miniature padlocks, and glossy patent ankle booties',
        'wearing liquid black latex cupless balconette shelf bra paired with dual-strap leather thigh holsters with delicate rose-gold hardware, satin garter straps, and pointed patent stiletto mules',
        "wearing liquid black latex open-crotch bodysuit with deep plunging neckline and locked posture collar with whisper-thin gold body chains, locking silver torque collar, and sheer point d'esprit tights",
        'wearing liquid black latex caged elastic bodysuit with open décolletage and high-cut Brazilian thong with taut crimson shibari silk rope ties, silver suspension rings, and bare feet on dark parquet',
        'wearing liquid black latex plunge micro-teddy with high-neck collar, silver padlock, and exposed hip contours with heavy nickel D-rings, connected chain leash, and knee-high leather stiletto boots',
        'wearing liquid black latex micro-coverage chainmail bralette with draped sterling hip chains and wrist restraints with polished silver O-rings, chrome buckles, and sheer backseam stockings with 5-inch patent heels',
        'wearing liquid black latex spiderweb harness framing collarbones and waist over sheer string thong with criss-cross elastic pelvic strapping, silver studs, and fine micro-fishnet thigh-highs',
        'wearing liquid black latex underbust waist cincher with steel boning over sheer micro-tulle bandeau with antique brass eyelets, velvet choker collar, and sheer Cuban-heel stockings',
        'wearing liquid black latex provocative strappy bondage harness with dual breast cages and center O-ring with brushed gunmetal studs, locking wrist cuffs, and ultra-sheer 10-denier stockings with stiletto pumps',
        'wearing liquid black latex liquid patent catsuit with plunging diamond sternum cutout and exposed curved hips with dual buckled thigh holsters, open rear glute framing, and 5-inch platform dagger heels',
        'wearing liquid black latex fishnet bodysuit with integrated leather posture collar and connected chrome chains with chrome zipper tracks, lockable miniature padlocks, and glossy patent ankle booties',
        'wearing liquid black latex open-cup corset with black leather strapping, silver buckles, and stay-up stockings with delicate rose-gold hardware, satin garter straps, and pointed patent stiletto mules',
        "wearing liquid black latex plunge bra with matching micro-skirt garter set and chrome ring connectors with whisper-thin gold body chains, locking silver torque collar, and sheer point d'esprit tights",
        'wearing liquid black latex minimalist chest harness with center O-ring over bare skin and ultra-sheer thong with taut crimson shibari silk rope ties, silver suspension rings, and bare feet on dark parquet',
        'wearing liquid black latex high-gloss monokini with geometric ribcage cutouts laced tightly with satin cords with heavy nickel D-rings, connected chain leash, and knee-high leather stiletto boots',
        'wearing liquid black latex multi-strap elastic bondage cage framing cleavage and hips with rose-gold hardware with polished silver O-rings, chrome buckles, and sheer backseam stockings with 5-inch patent heels',
        'wearing liquid black latex posture collar connected by fine chrome chains to an underbust corset and thigh straps with criss-cross elastic pelvic strapping, silver studs, and fine micro-fishnet thigh-highs',
        'wearing liquid black latex obsidian tulle chemise with open back criss-crossed by taut leather bondage straps with antique brass eyelets, velvet choker collar, and sheer Cuban-heel stockings',
        'wearing liquid black latex patent leather bikini harness with micro-coverage cups and buckled hip straps with brushed gunmetal studs, locking wrist cuffs, and ultra-sheer 10-denier stockings with stiletto pumps',
        'wearing liquid black latex macramé silk cord bondage harness encasing the torso with dangling metallic tassels with dual buckled thigh holsters, open rear glute framing, and 5-inch platform dagger heels',
        'wearing liquid black latex waist cincher with lace-up eyelets over sheer lace demi-bra and garter stockings with chrome zipper tracks, lockable miniature padlocks, and glossy patent ankle booties',
        'wearing liquid black latex open-front cage bra with cross-body strapping and high-waisted harness briefs with delicate rose-gold hardware, satin garter straps, and pointed patent stiletto mules',
        "wearing liquid black latex liquid latex micro-teddy with asymmetrical zip front and high-gloss sheen with whisper-thin gold body chains, locking silver torque collar, and sheer point d'esprit tights",
        'wearing liquid black latex double-strap leather leg holsters over nude stockings with cupless satin bustier with taut crimson shibari silk rope ties, silver suspension rings, and bare feet on dark parquet',
        'wearing liquid black latex velvet and leather bondage corset with brass buckles and silk ribbon lacing with heavy nickel D-rings, connected chain leash, and knee-high leather stiletto boots',
        'wearing liquid black latex elastic body cage tracing natural curves from collarbone to upper thighs with O-rings with polished silver O-rings, chrome buckles, and sheer backseam stockings with 5-inch patent heels',
        'wearing liquid black latex smoked-grey mesh teddy reinforced with patent leather harness straps and open back with criss-cross elastic pelvic strapping, silver studs, and fine micro-fishnet thigh-highs',
        'wearing liquid black latex latex underwire bustier with molded cups, matching garter briefs, and thigh-highs with antique brass eyelets, velvet choker collar, and sheer Cuban-heel stockings',
        'wearing liquid black latex strappy leather bustier with criss-cross chest cords, locking collar, and bare waist with brushed gunmetal studs, locking wrist cuffs, and ultra-sheer 10-denier stockings with stiletto pumps',
        'wearing liquid black latex chainmail chest harness draped over bare breasts with polished brass rings with dual buckled thigh holsters, open rear glute framing, and 5-inch platform dagger heels',
        'wearing liquid black latex sculpted patent leather corset with exposed steel boning and attached garter straps with chrome zipper tracks, lockable miniature padlocks, and glossy patent ankle booties',
        'wearing liquid black latex burgundy mesh bodysuit with open keyhole cleavage and criss-cross leather straps with delicate rose-gold hardware, satin garter straps, and pointed patent stiletto mules',
        "wearing liquid black latex liquid latex balconette bra and micro garter belt with chrome studs and fishnets with whisper-thin gold body chains, locking silver torque collar, and sheer point d'esprit tights",
        'wearing liquid black latex leather chest harness and matching bondage cuff bracelets with brushed steel D-rings with taut crimson shibari silk rope ties, silver suspension rings, and bare feet on dark parquet',
        'wearing crimson patent vinyl body harness with silver O-rings over sheer open-cup bralette and strappy garter belt with heavy nickel D-rings, connected chain leash, and knee-high leather stiletto boots',
        'wearing crimson patent vinyl underwire corset with steel eyelets, lace-up back, and matching thigh-high stockings with polished silver O-rings, chrome buckles, and sheer backseam stockings with 5-inch patent heels',
        'wearing crimson patent vinyl cupless balconette shelf bra paired with dual-strap leather thigh holsters with criss-cross elastic pelvic strapping, silver studs, and fine micro-fishnet thigh-highs',
        'wearing crimson patent vinyl open-crotch bodysuit with deep plunging neckline and locked posture collar with antique brass eyelets, velvet choker collar, and sheer Cuban-heel stockings',
        'wearing crimson patent vinyl caged elastic bodysuit with open décolletage and high-cut Brazilian thong with brushed gunmetal studs, locking wrist cuffs, and ultra-sheer 10-denier stockings with stiletto pumps',
        'wearing crimson patent vinyl plunge micro-teddy with high-neck collar, silver padlock, and exposed hip contours with dual buckled thigh holsters, open rear glute framing, and 5-inch platform dagger heels',
        'wearing crimson patent vinyl micro-coverage chainmail bralette with draped sterling hip chains and wrist restraints with chrome zipper tracks, lockable miniature padlocks, and glossy patent ankle booties',
        'wearing crimson patent vinyl spiderweb harness framing collarbones and waist over sheer string thong with delicate rose-gold hardware, satin garter straps, and pointed patent stiletto mules',
        "wearing crimson patent vinyl underbust waist cincher with steel boning over sheer micro-tulle bandeau with whisper-thin gold body chains, locking silver torque collar, and sheer point d'esprit tights",
        'wearing crimson patent vinyl provocative strappy bondage harness with dual breast cages and center O-ring with taut crimson shibari silk rope ties, silver suspension rings, and bare feet on dark parquet',
        'wearing crimson patent vinyl liquid patent catsuit with plunging diamond sternum cutout and exposed curved hips with heavy nickel D-rings, connected chain leash, and knee-high leather stiletto boots',
        'wearing crimson patent vinyl fishnet bodysuit with integrated leather posture collar and connected chrome chains with polished silver O-rings, chrome buckles, and sheer backseam stockings with 5-inch patent heels',
        'wearing crimson patent vinyl open-cup corset with black leather strapping, silver buckles, and stay-up stockings with criss-cross elastic pelvic strapping, silver studs, and fine micro-fishnet thigh-highs',
        'wearing crimson patent vinyl plunge bra with matching micro-skirt garter set and chrome ring connectors with antique brass eyelets, velvet choker collar, and sheer Cuban-heel stockings',
        'wearing crimson patent vinyl minimalist chest harness with center O-ring over bare skin and ultra-sheer thong with brushed gunmetal studs, locking wrist cuffs, and ultra-sheer 10-denier stockings with stiletto pumps',
        'wearing crimson patent vinyl high-gloss monokini with geometric ribcage cutouts laced tightly with satin cords with dual buckled thigh holsters, open rear glute framing, and 5-inch platform dagger heels',
        'wearing crimson patent vinyl multi-strap elastic bondage cage framing cleavage and hips with rose-gold hardware with chrome zipper tracks, lockable miniature padlocks, and glossy patent ankle booties',
        'wearing crimson patent vinyl posture collar connected by fine chrome chains to an underbust corset and thigh straps with delicate rose-gold hardware, satin garter straps, and pointed patent stiletto mules',
        "wearing crimson patent vinyl obsidian tulle chemise with open back criss-crossed by taut leather bondage straps with whisper-thin gold body chains, locking silver torque collar, and sheer point d'esprit tights",
        'wearing crimson patent vinyl patent leather bikini harness with micro-coverage cups and buckled hip straps with taut crimson shibari silk rope ties, silver suspension rings, and bare feet on dark parquet',
        'wearing crimson patent vinyl macramé silk cord bondage harness encasing the torso with dangling metallic tassels with heavy nickel D-rings, connected chain leash, and knee-high leather stiletto boots',
        'wearing crimson patent vinyl waist cincher with lace-up eyelets over sheer lace demi-bra and garter stockings with polished silver O-rings, chrome buckles, and sheer backseam stockings with 5-inch patent heels',
        'wearing crimson patent vinyl open-front cage bra with cross-body strapping and high-waisted harness briefs with criss-cross elastic pelvic strapping, silver studs, and fine micro-fishnet thigh-highs',
        'wearing crimson patent vinyl liquid latex micro-teddy with asymmetrical zip front and high-gloss sheen with antique brass eyelets, velvet choker collar, and sheer Cuban-heel stockings',
        'wearing crimson patent vinyl double-strap leather leg holsters over nude stockings with cupless satin bustier with brushed gunmetal studs, locking wrist cuffs, and ultra-sheer 10-denier stockings with stiletto pumps',
        'wearing crimson patent vinyl velvet and leather bondage corset with brass buckles and silk ribbon lacing with dual buckled thigh holsters, open rear glute framing, and 5-inch platform dagger heels',
        'wearing crimson patent vinyl elastic body cage tracing natural curves from collarbone to upper thighs with O-rings with chrome zipper tracks, lockable miniature padlocks, and glossy patent ankle booties',
        'wearing crimson patent vinyl smoked-grey mesh teddy reinforced with patent leather harness straps and open back with delicate rose-gold hardware, satin garter straps, and pointed patent stiletto mules',
        "wearing crimson patent vinyl latex underwire bustier with molded cups, matching garter briefs, and thigh-highs with whisper-thin gold body chains, locking silver torque collar, and sheer point d'esprit tights",
        'wearing crimson patent vinyl strappy leather bustier with criss-cross chest cords, locking collar, and bare waist with taut crimson shibari silk rope ties, silver suspension rings, and bare feet on dark parquet',
        'wearing crimson patent vinyl chainmail chest harness draped over bare breasts with polished brass rings with heavy nickel D-rings, connected chain leash, and knee-high leather stiletto boots',
        'wearing crimson patent vinyl sculpted patent leather corset with exposed steel boning and attached garter straps with polished silver O-rings, chrome buckles, and sheer backseam stockings with 5-inch patent heels',
        'wearing crimson patent vinyl burgundy mesh bodysuit with open keyhole cleavage and criss-cross leather straps with criss-cross elastic pelvic strapping, silver studs, and fine micro-fishnet thigh-highs',
        'wearing crimson patent vinyl liquid latex balconette bra and micro garter belt with chrome studs and fishnets with antique brass eyelets, velvet choker collar, and sheer Cuban-heel stockings',
        'wearing crimson patent vinyl leather chest harness and matching bondage cuff bracelets with brushed steel D-rings with brushed gunmetal studs, locking wrist cuffs, and ultra-sheer 10-denier stockings with stiletto pumps',
        'wearing matte nappa leather body harness with silver O-rings over sheer open-cup bralette and strappy garter belt with dual buckled thigh holsters, open rear glute framing, and 5-inch platform dagger heels',
        'wearing matte nappa leather underwire corset with steel eyelets, lace-up back, and matching thigh-high stockings with chrome zipper tracks, lockable miniature padlocks, and glossy patent ankle booties',
        'wearing matte nappa leather cupless balconette shelf bra paired with dual-strap leather thigh holsters with delicate rose-gold hardware, satin garter straps, and pointed patent stiletto mules',
        "wearing matte nappa leather open-crotch bodysuit with deep plunging neckline and locked posture collar with whisper-thin gold body chains, locking silver torque collar, and sheer point d'esprit tights",
        'wearing matte nappa leather caged elastic bodysuit with open décolletage and high-cut Brazilian thong with taut crimson shibari silk rope ties, silver suspension rings, and bare feet on dark parquet',
        'wearing matte nappa leather plunge micro-teddy with high-neck collar, silver padlock, and exposed hip contours with heavy nickel D-rings, connected chain leash, and knee-high leather stiletto boots',
        'wearing matte nappa leather micro-coverage chainmail bralette with draped sterling hip chains and wrist restraints with polished silver O-rings, chrome buckles, and sheer backseam stockings with 5-inch patent heels',
        'wearing matte nappa leather spiderweb harness framing collarbones and waist over sheer string thong with criss-cross elastic pelvic strapping, silver studs, and fine micro-fishnet thigh-highs',
        'wearing matte nappa leather underbust waist cincher with steel boning over sheer micro-tulle bandeau with antique brass eyelets, velvet choker collar, and sheer Cuban-heel stockings',
        'wearing matte nappa leather provocative strappy bondage harness with dual breast cages and center O-ring with brushed gunmetal studs, locking wrist cuffs, and ultra-sheer 10-denier stockings with stiletto pumps',
        'wearing matte nappa leather liquid patent catsuit with plunging diamond sternum cutout and exposed curved hips with dual buckled thigh holsters, open rear glute framing, and 5-inch platform dagger heels',
        'wearing matte nappa leather fishnet bodysuit with integrated leather posture collar and connected chrome chains with chrome zipper tracks, lockable miniature padlocks, and glossy patent ankle booties',
        'wearing matte nappa leather open-cup corset with black leather strapping, silver buckles, and stay-up stockings with delicate rose-gold hardware, satin garter straps, and pointed patent stiletto mules',
        "wearing matte nappa leather plunge bra with matching micro-skirt garter set and chrome ring connectors with whisper-thin gold body chains, locking silver torque collar, and sheer point d'esprit tights",
        'wearing matte nappa leather minimalist chest harness with center O-ring over bare skin and ultra-sheer thong with taut crimson shibari silk rope ties, silver suspension rings, and bare feet on dark parquet',
        'wearing matte nappa leather high-gloss monokini with geometric ribcage cutouts laced tightly with satin cords with heavy nickel D-rings, connected chain leash, and knee-high leather stiletto boots',
        'wearing matte nappa leather multi-strap elastic bondage cage framing cleavage and hips with rose-gold hardware with polished silver O-rings, chrome buckles, and sheer backseam stockings with 5-inch patent heels',
        'wearing matte nappa leather posture collar connected by fine chrome chains to an underbust corset and thigh straps with criss-cross elastic pelvic strapping, silver studs, and fine micro-fishnet thigh-highs',
        'wearing matte nappa leather obsidian tulle chemise with open back criss-crossed by taut leather bondage straps with antique brass eyelets, velvet choker collar, and sheer Cuban-heel stockings',
        'wearing matte nappa leather patent leather bikini harness with micro-coverage cups and buckled hip straps with brushed gunmetal studs, locking wrist cuffs, and ultra-sheer 10-denier stockings with stiletto pumps',
        'wearing matte nappa leather macramé silk cord bondage harness encasing the torso with dangling metallic tassels with dual buckled thigh holsters, open rear glute framing, and 5-inch platform dagger heels',
        'wearing matte nappa leather waist cincher with lace-up eyelets over sheer lace demi-bra and garter stockings with chrome zipper tracks, lockable miniature padlocks, and glossy patent ankle booties',
        'wearing matte nappa leather open-front cage bra with cross-body strapping and high-waisted harness briefs with delicate rose-gold hardware, satin garter straps, and pointed patent stiletto mules',
        "wearing matte nappa leather liquid latex micro-teddy with asymmetrical zip front and high-gloss sheen with whisper-thin gold body chains, locking silver torque collar, and sheer point d'esprit tights",
        'wearing matte nappa leather double-strap leather leg holsters over nude stockings with cupless satin bustier with taut crimson shibari silk rope ties, silver suspension rings, and bare feet on dark parquet',
        'wearing matte nappa leather velvet and leather bondage corset with brass buckles and silk ribbon lacing with heavy nickel D-rings, connected chain leash, and knee-high leather stiletto boots',
        'wearing matte nappa leather elastic body cage tracing natural curves from collarbone to upper thighs with O-rings with polished silver O-rings, chrome buckles, and sheer backseam stockings with 5-inch patent heels',
        'wearing matte nappa leather smoked-grey mesh teddy reinforced with patent leather harness straps and open back with criss-cross elastic pelvic strapping, silver studs, and fine micro-fishnet thigh-highs',
        'wearing matte nappa leather latex underwire bustier with molded cups, matching garter briefs, and thigh-highs with antique brass eyelets, velvet choker collar, and sheer Cuban-heel stockings',
        'wearing matte nappa leather strappy leather bustier with criss-cross chest cords, locking collar, and bare waist with brushed gunmetal studs, locking wrist cuffs, and ultra-sheer 10-denier stockings with stiletto pumps',
        'wearing matte nappa leather chainmail chest harness draped over bare breasts with polished brass rings with dual buckled thigh holsters, open rear glute framing, and 5-inch platform dagger heels',
        'wearing matte nappa leather sculpted patent leather corset with exposed steel boning and attached garter straps with chrome zipper tracks, lockable miniature padlocks, and glossy patent ankle booties',
        'wearing matte nappa leather burgundy mesh bodysuit with open keyhole cleavage and criss-cross leather straps with delicate rose-gold hardware, satin garter straps, and pointed patent stiletto mules',
        "wearing matte nappa leather liquid latex balconette bra and micro garter belt with chrome studs and fishnets with whisper-thin gold body chains, locking silver torque collar, and sheer point d'esprit tights",
        'wearing matte nappa leather leather chest harness and matching bondage cuff bracelets with brushed steel D-rings with taut crimson shibari silk rope ties, silver suspension rings, and bare feet on dark parquet',
        'wearing translucent wet-look vinyl body harness with silver O-rings over sheer open-cup bralette and strappy garter belt with heavy nickel D-rings, connected chain leash, and knee-high leather stiletto boots',
        'wearing translucent wet-look vinyl underwire corset with steel eyelets, lace-up back, and matching thigh-high stockings with polished silver O-rings, chrome buckles, and sheer backseam stockings with 5-inch patent heels',
        'wearing translucent wet-look vinyl cupless balconette shelf bra paired with dual-strap leather thigh holsters with criss-cross elastic pelvic strapping, silver studs, and fine micro-fishnet thigh-highs',
        'wearing translucent wet-look vinyl open-crotch bodysuit with deep plunging neckline and locked posture collar with antique brass eyelets, velvet choker collar, and sheer Cuban-heel stockings',
        'wearing translucent wet-look vinyl caged elastic bodysuit with open décolletage and high-cut Brazilian thong with brushed gunmetal studs, locking wrist cuffs, and ultra-sheer 10-denier stockings with stiletto pumps',
        'wearing translucent wet-look vinyl plunge micro-teddy with high-neck collar, silver padlock, and exposed hip contours with dual buckled thigh holsters, open rear glute framing, and 5-inch platform dagger heels',
        'wearing translucent wet-look vinyl micro-coverage chainmail bralette with draped sterling hip chains and wrist restraints with chrome zipper tracks, lockable miniature padlocks, and glossy patent ankle booties',
        'wearing translucent wet-look vinyl spiderweb harness framing collarbones and waist over sheer string thong with delicate rose-gold hardware, satin garter straps, and pointed patent stiletto mules',
        "wearing translucent wet-look vinyl underbust waist cincher with steel boning over sheer micro-tulle bandeau with whisper-thin gold body chains, locking silver torque collar, and sheer point d'esprit tights",
        'wearing translucent wet-look vinyl provocative strappy bondage harness with dual breast cages and center O-ring with taut crimson shibari silk rope ties, silver suspension rings, and bare feet on dark parquet',
        'wearing translucent wet-look vinyl liquid patent catsuit with plunging diamond sternum cutout and exposed curved hips with heavy nickel D-rings, connected chain leash, and knee-high leather stiletto boots',
        'wearing translucent wet-look vinyl fishnet bodysuit with integrated leather posture collar and connected chrome chains with polished silver O-rings, chrome buckles, and sheer backseam stockings with 5-inch patent heels',
        'wearing translucent wet-look vinyl open-cup corset with black leather strapping, silver buckles, and stay-up stockings with criss-cross elastic pelvic strapping, silver studs, and fine micro-fishnet thigh-highs',
        'wearing translucent wet-look vinyl plunge bra with matching micro-skirt garter set and chrome ring connectors with antique brass eyelets, velvet choker collar, and sheer Cuban-heel stockings',
        'wearing translucent wet-look vinyl minimalist chest harness with center O-ring over bare skin and ultra-sheer thong with brushed gunmetal studs, locking wrist cuffs, and ultra-sheer 10-denier stockings with stiletto pumps',
        'wearing translucent wet-look vinyl high-gloss monokini with geometric ribcage cutouts laced tightly with satin cords with dual buckled thigh holsters, open rear glute framing, and 5-inch platform dagger heels',
        'wearing translucent wet-look vinyl multi-strap elastic bondage cage framing cleavage and hips with rose-gold hardware with chrome zipper tracks, lockable miniature padlocks, and glossy patent ankle booties',
        'wearing translucent wet-look vinyl posture collar connected by fine chrome chains to an underbust corset and thigh straps with delicate rose-gold hardware, satin garter straps, and pointed patent stiletto mules',
        "wearing translucent wet-look vinyl obsidian tulle chemise with open back criss-crossed by taut leather bondage straps with whisper-thin gold body chains, locking silver torque collar, and sheer point d'esprit tights",
        'wearing translucent wet-look vinyl patent leather bikini harness with micro-coverage cups and buckled hip straps with taut crimson shibari silk rope ties, silver suspension rings, and bare feet on dark parquet',
        'wearing translucent wet-look vinyl macramé silk cord bondage harness encasing the torso with dangling metallic tassels with heavy nickel D-rings, connected chain leash, and knee-high leather stiletto boots',
        'wearing translucent wet-look vinyl waist cincher with lace-up eyelets over sheer lace demi-bra and garter stockings with polished silver O-rings, chrome buckles, and sheer backseam stockings with 5-inch patent heels',
        'wearing translucent wet-look vinyl open-front cage bra with cross-body strapping and high-waisted harness briefs with criss-cross elastic pelvic strapping, silver studs, and fine micro-fishnet thigh-highs',
        'wearing translucent wet-look vinyl liquid latex micro-teddy with asymmetrical zip front and high-gloss sheen with antique brass eyelets, velvet choker collar, and sheer Cuban-heel stockings',
        'wearing translucent wet-look vinyl double-strap leather leg holsters over nude stockings with cupless satin bustier with brushed gunmetal studs, locking wrist cuffs, and ultra-sheer 10-denier stockings with stiletto pumps',
        'wearing translucent wet-look vinyl velvet and leather bondage corset with brass buckles and silk ribbon lacing with dual buckled thigh holsters, open rear glute framing, and 5-inch platform dagger heels',
        'wearing translucent wet-look vinyl elastic body cage tracing natural curves from collarbone to upper thighs with O-rings with chrome zipper tracks, lockable miniature padlocks, and glossy patent ankle booties',
        'wearing translucent wet-look vinyl smoked-grey mesh teddy reinforced with patent leather harness straps and open back with delicate rose-gold hardware, satin garter straps, and pointed patent stiletto mules',
        "wearing translucent wet-look vinyl latex underwire bustier with molded cups, matching garter briefs, and thigh-highs with whisper-thin gold body chains, locking silver torque collar, and sheer point d'esprit tights",
        'wearing translucent wet-look vinyl strappy leather bustier with criss-cross chest cords, locking collar, and bare waist with taut crimson shibari silk rope ties, silver suspension rings, and bare feet on dark parquet',
        'wearing translucent wet-look vinyl chainmail chest harness draped over bare breasts with polished brass rings with heavy nickel D-rings, connected chain leash, and knee-high leather stiletto boots',
        'wearing translucent wet-look vinyl sculpted patent leather corset with exposed steel boning and attached garter straps with polished silver O-rings, chrome buckles, and sheer backseam stockings with 5-inch patent heels',
        'wearing translucent wet-look vinyl burgundy mesh bodysuit with open keyhole cleavage and criss-cross leather straps with criss-cross elastic pelvic strapping, silver studs, and fine micro-fishnet thigh-highs',
        'wearing translucent wet-look vinyl liquid latex balconette bra and micro garter belt with chrome studs and fishnets with antique brass eyelets, velvet choker collar, and sheer Cuban-heel stockings',
        'wearing translucent wet-look vinyl leather chest harness and matching bondage cuff bracelets with brushed steel D-rings with brushed gunmetal studs, locking wrist cuffs, and ultra-sheer 10-denier stockings with stiletto pumps',
        'wearing sheer French chantilly lace body harness with silver O-rings over sheer open-cup bralette and strappy garter belt with dual buckled thigh holsters, open rear glute framing, and 5-inch platform dagger heels',
        'wearing sheer French chantilly lace underwire corset with steel eyelets, lace-up back, and matching thigh-high stockings with chrome zipper tracks, lockable miniature padlocks, and glossy patent ankle booties',
        'wearing sheer French chantilly lace cupless balconette shelf bra paired with dual-strap leather thigh holsters with delicate rose-gold hardware, satin garter straps, and pointed patent stiletto mules',
        "wearing sheer French chantilly lace open-crotch bodysuit with deep plunging neckline and locked posture collar with whisper-thin gold body chains, locking silver torque collar, and sheer point d'esprit tights",
        'wearing sheer French chantilly lace caged elastic bodysuit with open décolletage and high-cut Brazilian thong with taut crimson shibari silk rope ties, silver suspension rings, and bare feet on dark parquet',
        'wearing sheer French chantilly lace plunge micro-teddy with high-neck collar, silver padlock, and exposed hip contours with heavy nickel D-rings, connected chain leash, and knee-high leather stiletto boots',
        'wearing sheer French chantilly lace micro-coverage chainmail bralette with draped sterling hip chains and wrist restraints with polished silver O-rings, chrome buckles, and sheer backseam stockings with 5-inch patent heels',
        'wearing sheer French chantilly lace spiderweb harness framing collarbones and waist over sheer string thong with criss-cross elastic pelvic strapping, silver studs, and fine micro-fishnet thigh-highs',
        'wearing sheer French chantilly lace underbust waist cincher with steel boning over sheer micro-tulle bandeau with antique brass eyelets, velvet choker collar, and sheer Cuban-heel stockings',
        'wearing sheer French chantilly lace provocative strappy bondage harness with dual breast cages and center O-ring with brushed gunmetal studs, locking wrist cuffs, and ultra-sheer 10-denier stockings with stiletto pumps',
        'wearing sheer French chantilly lace liquid patent catsuit with plunging diamond sternum cutout and exposed curved hips with dual buckled thigh holsters, open rear glute framing, and 5-inch platform dagger heels',
        'wearing sheer French chantilly lace fishnet bodysuit with integrated leather posture collar and connected chrome chains with chrome zipper tracks, lockable miniature padlocks, and glossy patent ankle booties',
        'wearing sheer French chantilly lace open-cup corset with black leather strapping, silver buckles, and stay-up stockings with delicate rose-gold hardware, satin garter straps, and pointed patent stiletto mules',
        "wearing sheer French chantilly lace plunge bra with matching micro-skirt garter set and chrome ring connectors with whisper-thin gold body chains, locking silver torque collar, and sheer point d'esprit tights",
        'wearing sheer French chantilly lace minimalist chest harness with center O-ring over bare skin and ultra-sheer thong with taut crimson shibari silk rope ties, silver suspension rings, and bare feet on dark parquet',
        'wearing sheer French chantilly lace high-gloss monokini with geometric ribcage cutouts laced tightly with satin cords with heavy nickel D-rings, connected chain leash, and knee-high leather stiletto boots',
        'wearing sheer French chantilly lace multi-strap elastic bondage cage framing cleavage and hips with rose-gold hardware with polished silver O-rings, chrome buckles, and sheer backseam stockings with 5-inch patent heels',
        'wearing sheer French chantilly lace posture collar connected by fine chrome chains to an underbust corset and thigh straps with criss-cross elastic pelvic strapping, silver studs, and fine micro-fishnet thigh-highs',
        'wearing sheer French chantilly lace obsidian tulle chemise with open back criss-crossed by taut leather bondage straps with antique brass eyelets, velvet choker collar, and sheer Cuban-heel stockings',
        'wearing sheer French chantilly lace patent leather bikini harness with micro-coverage cups and buckled hip straps with brushed gunmetal studs, locking wrist cuffs, and ultra-sheer 10-denier stockings with stiletto pumps',
        'wearing sheer French chantilly lace macramé silk cord bondage harness encasing the torso with dangling metallic tassels with dual buckled thigh holsters, open rear glute framing, and 5-inch platform dagger heels',
        'wearing sheer French chantilly lace waist cincher with lace-up eyelets over sheer lace demi-bra and garter stockings with chrome zipper tracks, lockable miniature padlocks, and glossy patent ankle booties',
        'wearing sheer French chantilly lace open-front cage bra with cross-body strapping and high-waisted harness briefs with delicate rose-gold hardware, satin garter straps, and pointed patent stiletto mules',
        "wearing sheer French chantilly lace liquid latex micro-teddy with asymmetrical zip front and high-gloss sheen with whisper-thin gold body chains, locking silver torque collar, and sheer point d'esprit tights",
        'wearing sheer French chantilly lace double-strap leather leg holsters over nude stockings with cupless satin bustier with taut crimson shibari silk rope ties, silver suspension rings, and bare feet on dark parquet',
        'wearing sheer French chantilly lace velvet and leather bondage corset with brass buckles and silk ribbon lacing with heavy nickel D-rings, connected chain leash, and knee-high leather stiletto boots',
        'wearing sheer French chantilly lace elastic body cage tracing natural curves from collarbone to upper thighs with O-rings with polished silver O-rings, chrome buckles, and sheer backseam stockings with 5-inch patent heels',
        'wearing sheer French chantilly lace smoked-grey mesh teddy reinforced with patent leather harness straps and open back with criss-cross elastic pelvic strapping, silver studs, and fine micro-fishnet thigh-highs',
        'wearing sheer French chantilly lace latex underwire bustier with molded cups, matching garter briefs, and thigh-highs with antique brass eyelets, velvet choker collar, and sheer Cuban-heel stockings',
        'wearing sheer French chantilly lace strappy leather bustier with criss-cross chest cords, locking collar, and bare waist with brushed gunmetal studs, locking wrist cuffs, and ultra-sheer 10-denier stockings with stiletto pumps',
        'wearing sheer French chantilly lace chainmail chest harness draped over bare breasts with polished brass rings with dual buckled thigh holsters, open rear glute framing, and 5-inch platform dagger heels',
        'wearing sheer French chantilly lace sculpted patent leather corset with exposed steel boning and attached garter straps with chrome zipper tracks, lockable miniature padlocks, and glossy patent ankle booties',
        'wearing sheer French chantilly lace burgundy mesh bodysuit with open keyhole cleavage and criss-cross leather straps with delicate rose-gold hardware, satin garter straps, and pointed patent stiletto mules',
        "wearing sheer French chantilly lace liquid latex balconette bra and micro garter belt with chrome studs and fishnets with whisper-thin gold body chains, locking silver torque collar, and sheer point d'esprit tights",
        'wearing sheer French chantilly lace leather chest harness and matching bondage cuff bracelets with brushed steel D-rings with taut crimson shibari silk rope ties, silver suspension rings, and bare feet on dark parquet',
        'wearing metallic gunmetal chainmail body harness with silver O-rings over sheer open-cup bralette and strappy garter belt with heavy nickel D-rings, connected chain leash, and knee-high leather stiletto boots',
        'wearing metallic gunmetal chainmail underwire corset with steel eyelets, lace-up back, and matching thigh-high stockings with polished silver O-rings, chrome buckles, and sheer backseam stockings with 5-inch patent heels',
        'wearing metallic gunmetal chainmail cupless balconette shelf bra paired with dual-strap leather thigh holsters with criss-cross elastic pelvic strapping, silver studs, and fine micro-fishnet thigh-highs',
        'wearing metallic gunmetal chainmail open-crotch bodysuit with deep plunging neckline and locked posture collar with antique brass eyelets, velvet choker collar, and sheer Cuban-heel stockings',
        'wearing metallic gunmetal chainmail caged elastic bodysuit with open décolletage and high-cut Brazilian thong with brushed gunmetal studs, locking wrist cuffs, and ultra-sheer 10-denier stockings with stiletto pumps',
        'wearing metallic gunmetal chainmail plunge micro-teddy with high-neck collar, silver padlock, and exposed hip contours with dual buckled thigh holsters, open rear glute framing, and 5-inch platform dagger heels',
        'wearing metallic gunmetal chainmail micro-coverage chainmail bralette with draped sterling hip chains and wrist restraints with chrome zipper tracks, lockable miniature padlocks, and glossy patent ankle booties',
        'wearing metallic gunmetal chainmail spiderweb harness framing collarbones and waist over sheer string thong with delicate rose-gold hardware, satin garter straps, and pointed patent stiletto mules',
        "wearing metallic gunmetal chainmail underbust waist cincher with steel boning over sheer micro-tulle bandeau with whisper-thin gold body chains, locking silver torque collar, and sheer point d'esprit tights",
        'wearing metallic gunmetal chainmail provocative strappy bondage harness with dual breast cages and center O-ring with taut crimson shibari silk rope ties, silver suspension rings, and bare feet on dark parquet',
        'wearing metallic gunmetal chainmail liquid patent catsuit with plunging diamond sternum cutout and exposed curved hips with heavy nickel D-rings, connected chain leash, and knee-high leather stiletto boots',
        'wearing metallic gunmetal chainmail fishnet bodysuit with integrated leather posture collar and connected chrome chains with polished silver O-rings, chrome buckles, and sheer backseam stockings with 5-inch patent heels',
        'wearing metallic gunmetal chainmail open-cup corset with black leather strapping, silver buckles, and stay-up stockings with criss-cross elastic pelvic strapping, silver studs, and fine micro-fishnet thigh-highs',
        'wearing metallic gunmetal chainmail plunge bra with matching micro-skirt garter set and chrome ring connectors with antique brass eyelets, velvet choker collar, and sheer Cuban-heel stockings',
        'wearing metallic gunmetal chainmail minimalist chest harness with center O-ring over bare skin and ultra-sheer thong with brushed gunmetal studs, locking wrist cuffs, and ultra-sheer 10-denier stockings with stiletto pumps',
        'wearing metallic gunmetal chainmail high-gloss monokini with geometric ribcage cutouts laced tightly with satin cords with dual buckled thigh holsters, open rear glute framing, and 5-inch platform dagger heels',
        'wearing metallic gunmetal chainmail multi-strap elastic bondage cage framing cleavage and hips with rose-gold hardware with chrome zipper tracks, lockable miniature padlocks, and glossy patent ankle booties',
        'wearing metallic gunmetal chainmail posture collar connected by fine chrome chains to an underbust corset and thigh straps with delicate rose-gold hardware, satin garter straps, and pointed patent stiletto mules',
        "wearing metallic gunmetal chainmail obsidian tulle chemise with open back criss-crossed by taut leather bondage straps with whisper-thin gold body chains, locking silver torque collar, and sheer point d'esprit tights",
        'wearing metallic gunmetal chainmail patent leather bikini harness with micro-coverage cups and buckled hip straps with taut crimson shibari silk rope ties, silver suspension rings, and bare feet on dark parquet',
        'wearing metallic gunmetal chainmail macramé silk cord bondage harness encasing the torso with dangling metallic tassels with heavy nickel D-rings, connected chain leash, and knee-high leather stiletto boots',
        'wearing metallic gunmetal chainmail waist cincher with lace-up eyelets over sheer lace demi-bra and garter stockings with polished silver O-rings, chrome buckles, and sheer backseam stockings with 5-inch patent heels',
        'wearing metallic gunmetal chainmail open-front cage bra with cross-body strapping and high-waisted harness briefs with criss-cross elastic pelvic strapping, silver studs, and fine micro-fishnet thigh-highs',
        'wearing metallic gunmetal chainmail liquid latex micro-teddy with asymmetrical zip front and high-gloss sheen with antique brass eyelets, velvet choker collar, and sheer Cuban-heel stockings',
        'wearing metallic gunmetal chainmail double-strap leather leg holsters over nude stockings with cupless satin bustier with brushed gunmetal studs, locking wrist cuffs, and ultra-sheer 10-denier stockings with stiletto pumps',
        'wearing metallic gunmetal chainmail velvet and leather bondage corset with brass buckles and silk ribbon lacing with dual buckled thigh holsters, open rear glute framing, and 5-inch platform dagger heels',
        'wearing metallic gunmetal chainmail elastic body cage tracing natural curves from collarbone to upper thighs with O-rings with chrome zipper tracks, lockable miniature padlocks, and glossy patent ankle booties',
        'wearing metallic gunmetal chainmail smoked-grey mesh teddy reinforced with patent leather harness straps and open back with delicate rose-gold hardware, satin garter straps, and pointed patent stiletto mules',
        "wearing metallic gunmetal chainmail latex underwire bustier with molded cups, matching garter briefs, and thigh-highs with whisper-thin gold body chains, locking silver torque collar, and sheer point d'esprit tights",
        'wearing metallic gunmetal chainmail strappy leather bustier with criss-cross chest cords, locking collar, and bare waist with taut crimson shibari silk rope ties, silver suspension rings, and bare feet on dark parquet',
        'wearing metallic gunmetal chainmail chainmail chest harness draped over bare breasts with polished brass rings with heavy nickel D-rings, connected chain leash, and knee-high leather stiletto boots',
        'wearing metallic gunmetal chainmail sculpted patent leather corset with exposed steel boning and attached garter straps with polished silver O-rings, chrome buckles, and sheer backseam stockings with 5-inch patent heels',
        'wearing metallic gunmetal chainmail burgundy mesh bodysuit with open keyhole cleavage and criss-cross leather straps with criss-cross elastic pelvic strapping, silver studs, and fine micro-fishnet thigh-highs',
        'wearing metallic gunmetal chainmail liquid latex balconette bra and micro garter belt with chrome studs and fishnets with antique brass eyelets, velvet choker collar, and sheer Cuban-heel stockings',
        'wearing metallic gunmetal chainmail leather chest harness and matching bondage cuff bracelets with brushed steel D-rings with brushed gunmetal studs, locking wrist cuffs, and ultra-sheer 10-denier stockings with stiletto pumps',
        'wearing deep emerald latex body harness with silver O-rings over sheer open-cup bralette and strappy garter belt with dual buckled thigh holsters, open rear glute framing, and 5-inch platform dagger heels',
        'wearing deep emerald latex underwire corset with steel eyelets, lace-up back, and matching thigh-high stockings with chrome zipper tracks, lockable miniature padlocks, and glossy patent ankle booties',
        'wearing deep emerald latex cupless balconette shelf bra paired with dual-strap leather thigh holsters with delicate rose-gold hardware, satin garter straps, and pointed patent stiletto mules',
        "wearing deep emerald latex open-crotch bodysuit with deep plunging neckline and locked posture collar with whisper-thin gold body chains, locking silver torque collar, and sheer point d'esprit tights",
        'wearing deep emerald latex caged elastic bodysuit with open décolletage and high-cut Brazilian thong with taut crimson shibari silk rope ties, silver suspension rings, and bare feet on dark parquet',
        'wearing deep emerald latex plunge micro-teddy with high-neck collar, silver padlock, and exposed hip contours with heavy nickel D-rings, connected chain leash, and knee-high leather stiletto boots',
        'wearing deep emerald latex micro-coverage chainmail bralette with draped sterling hip chains and wrist restraints with polished silver O-rings, chrome buckles, and sheer backseam stockings with 5-inch patent heels',
        'wearing deep emerald latex spiderweb harness framing collarbones and waist over sheer string thong with criss-cross elastic pelvic strapping, silver studs, and fine micro-fishnet thigh-highs',
        'wearing deep emerald latex underbust waist cincher with steel boning over sheer micro-tulle bandeau with antique brass eyelets, velvet choker collar, and sheer Cuban-heel stockings',
        'wearing deep emerald latex provocative strappy bondage harness with dual breast cages and center O-ring with brushed gunmetal studs, locking wrist cuffs, and ultra-sheer 10-denier stockings with stiletto pumps',
        'wearing deep emerald latex liquid patent catsuit with plunging diamond sternum cutout and exposed curved hips with dual buckled thigh holsters, open rear glute framing, and 5-inch platform dagger heels',
        'wearing deep emerald latex fishnet bodysuit with integrated leather posture collar and connected chrome chains with chrome zipper tracks, lockable miniature padlocks, and glossy patent ankle booties',
        'wearing deep emerald latex open-cup corset with black leather strapping, silver buckles, and stay-up stockings with delicate rose-gold hardware, satin garter straps, and pointed patent stiletto mules',
        "wearing deep emerald latex plunge bra with matching micro-skirt garter set and chrome ring connectors with whisper-thin gold body chains, locking silver torque collar, and sheer point d'esprit tights",
        'wearing deep emerald latex minimalist chest harness with center O-ring over bare skin and ultra-sheer thong with taut crimson shibari silk rope ties, silver suspension rings, and bare feet on dark parquet',
        'wearing deep emerald latex high-gloss monokini with geometric ribcage cutouts laced tightly with satin cords with heavy nickel D-rings, connected chain leash, and knee-high leather stiletto boots',
        'wearing deep emerald latex multi-strap elastic bondage cage framing cleavage and hips with rose-gold hardware with polished silver O-rings, chrome buckles, and sheer backseam stockings with 5-inch patent heels',
        'wearing deep emerald latex posture collar connected by fine chrome chains to an underbust corset and thigh straps with criss-cross elastic pelvic strapping, silver studs, and fine micro-fishnet thigh-highs',
        'wearing deep emerald latex obsidian tulle chemise with open back criss-crossed by taut leather bondage straps with antique brass eyelets, velvet choker collar, and sheer Cuban-heel stockings',
        'wearing deep emerald latex patent leather bikini harness with micro-coverage cups and buckled hip straps with brushed gunmetal studs, locking wrist cuffs, and ultra-sheer 10-denier stockings with stiletto pumps',
        'wearing deep emerald latex macramé silk cord bondage harness encasing the torso with dangling metallic tassels with dual buckled thigh holsters, open rear glute framing, and 5-inch platform dagger heels',
        'wearing deep emerald latex waist cincher with lace-up eyelets over sheer lace demi-bra and garter stockings with chrome zipper tracks, lockable miniature padlocks, and glossy patent ankle booties',
        'wearing deep emerald latex open-front cage bra with cross-body strapping and high-waisted harness briefs with delicate rose-gold hardware, satin garter straps, and pointed patent stiletto mules',
        "wearing deep emerald latex liquid latex micro-teddy with asymmetrical zip front and high-gloss sheen with whisper-thin gold body chains, locking silver torque collar, and sheer point d'esprit tights",
        'wearing deep emerald latex double-strap leather leg holsters over nude stockings with cupless satin bustier with taut crimson shibari silk rope ties, silver suspension rings, and bare feet on dark parquet',
        'wearing deep emerald latex velvet and leather bondage corset with brass buckles and silk ribbon lacing with heavy nickel D-rings, connected chain leash, and knee-high leather stiletto boots',
        'wearing deep emerald latex elastic body cage tracing natural curves from collarbone to upper thighs with O-rings with polished silver O-rings, chrome buckles, and sheer backseam stockings with 5-inch patent heels',
        'wearing deep emerald latex smoked-grey mesh teddy reinforced with patent leather harness straps and open back with criss-cross elastic pelvic strapping, silver studs, and fine micro-fishnet thigh-highs',
        'wearing deep emerald latex latex underwire bustier with molded cups, matching garter briefs, and thigh-highs with antique brass eyelets, velvet choker collar, and sheer Cuban-heel stockings',
        'wearing deep emerald latex strappy leather bustier with criss-cross chest cords, locking collar, and bare waist with brushed gunmetal studs, locking wrist cuffs, and ultra-sheer 10-denier stockings with stiletto pumps',
        'wearing deep emerald latex chainmail chest harness draped over bare breasts with polished brass rings with dual buckled thigh holsters, open rear glute framing, and 5-inch platform dagger heels',
        'wearing deep emerald latex sculpted patent leather corset with exposed steel boning and attached garter straps with chrome zipper tracks, lockable miniature padlocks, and glossy patent ankle booties',
        'wearing deep emerald latex burgundy mesh bodysuit with open keyhole cleavage and criss-cross leather straps with delicate rose-gold hardware, satin garter straps, and pointed patent stiletto mules',
        "wearing deep emerald latex liquid latex balconette bra and micro garter belt with chrome studs and fishnets with whisper-thin gold body chains, locking silver torque collar, and sheer point d'esprit tights",
        'wearing deep emerald latex leather chest harness and matching bondage cuff bracelets with brushed steel D-rings with taut crimson shibari silk rope ties, silver suspension rings, and bare feet on dark parquet',
        'wearing liquid silk satin in dark plum body harness with silver O-rings over sheer open-cup bralette and strappy garter belt with heavy nickel D-rings, connected chain leash, and knee-high leather stiletto boots',
        'wearing liquid silk satin in dark plum underwire corset with steel eyelets, lace-up back, and matching thigh-high stockings with polished silver O-rings, chrome buckles, and sheer backseam stockings with 5-inch patent heels',
        'wearing liquid silk satin in dark plum cupless balconette shelf bra paired with dual-strap leather thigh holsters with criss-cross elastic pelvic strapping, silver studs, and fine micro-fishnet thigh-highs',
        'wearing liquid silk satin in dark plum open-crotch bodysuit with deep plunging neckline and locked posture collar with antique brass eyelets, velvet choker collar, and sheer Cuban-heel stockings',
        'wearing liquid silk satin in dark plum caged elastic bodysuit with open décolletage and high-cut Brazilian thong with brushed gunmetal studs, locking wrist cuffs, and ultra-sheer 10-denier stockings with stiletto pumps',
        'wearing liquid silk satin in dark plum plunge micro-teddy with high-neck collar, silver padlock, and exposed hip contours with dual buckled thigh holsters, open rear glute framing, and 5-inch platform dagger heels',
        'wearing liquid silk satin in dark plum micro-coverage chainmail bralette with draped sterling hip chains and wrist restraints with chrome zipper tracks, lockable miniature padlocks, and glossy patent ankle booties',
        'wearing liquid silk satin in dark plum spiderweb harness framing collarbones and waist over sheer string thong with delicate rose-gold hardware, satin garter straps, and pointed patent stiletto mules',
        "wearing liquid silk satin in dark plum underbust waist cincher with steel boning over sheer micro-tulle bandeau with whisper-thin gold body chains, locking silver torque collar, and sheer point d'esprit tights",
        'wearing liquid silk satin in dark plum provocative strappy bondage harness with dual breast cages and center O-ring with taut crimson shibari silk rope ties, silver suspension rings, and bare feet on dark parquet',
        'wearing liquid silk satin in dark plum liquid patent catsuit with plunging diamond sternum cutout and exposed curved hips with heavy nickel D-rings, connected chain leash, and knee-high leather stiletto boots',
        'wearing liquid silk satin in dark plum fishnet bodysuit with integrated leather posture collar and connected chrome chains with polished silver O-rings, chrome buckles, and sheer backseam stockings with 5-inch patent heels',
        'wearing liquid silk satin in dark plum open-cup corset with black leather strapping, silver buckles, and stay-up stockings with criss-cross elastic pelvic strapping, silver studs, and fine micro-fishnet thigh-highs',
        'wearing liquid silk satin in dark plum plunge bra with matching micro-skirt garter set and chrome ring connectors with antique brass eyelets, velvet choker collar, and sheer Cuban-heel stockings',
        'wearing liquid silk satin in dark plum minimalist chest harness with center O-ring over bare skin and ultra-sheer thong with brushed gunmetal studs, locking wrist cuffs, and ultra-sheer 10-denier stockings with stiletto pumps',
        'wearing liquid silk satin in dark plum high-gloss monokini with geometric ribcage cutouts laced tightly with satin cords with dual buckled thigh holsters, open rear glute framing, and 5-inch platform dagger heels',
        'wearing liquid silk satin in dark plum multi-strap elastic bondage cage framing cleavage and hips with rose-gold hardware with chrome zipper tracks, lockable miniature padlocks, and glossy patent ankle booties',
        'wearing liquid silk satin in dark plum posture collar connected by fine chrome chains to an underbust corset and thigh straps with delicate rose-gold hardware, satin garter straps, and pointed patent stiletto mules',
        "wearing liquid silk satin in dark plum obsidian tulle chemise with open back criss-crossed by taut leather bondage straps with whisper-thin gold body chains, locking silver torque collar, and sheer point d'esprit tights",
        'wearing liquid silk satin in dark plum patent leather bikini harness with micro-coverage cups and buckled hip straps with taut crimson shibari silk rope ties, silver suspension rings, and bare feet on dark parquet',
        'wearing liquid silk satin in dark plum macramé silk cord bondage harness encasing the torso with dangling metallic tassels with heavy nickel D-rings, connected chain leash, and knee-high leather stiletto boots',
        'wearing liquid silk satin in dark plum waist cincher with lace-up eyelets over sheer lace demi-bra and garter stockings with polished silver O-rings, chrome buckles, and sheer backseam stockings with 5-inch patent heels',
        'wearing liquid silk satin in dark plum open-front cage bra with cross-body strapping and high-waisted harness briefs with criss-cross elastic pelvic strapping, silver studs, and fine micro-fishnet thigh-highs',
        'wearing liquid silk satin in dark plum liquid latex micro-teddy with asymmetrical zip front and high-gloss sheen with antique brass eyelets, velvet choker collar, and sheer Cuban-heel stockings',
        'wearing liquid silk satin in dark plum double-strap leather leg holsters over nude stockings with cupless satin bustier with brushed gunmetal studs, locking wrist cuffs, and ultra-sheer 10-denier stockings with stiletto pumps',
        'wearing liquid silk satin in dark plum velvet and leather bondage corset with brass buckles and silk ribbon lacing with dual buckled thigh holsters, open rear glute framing, and 5-inch platform dagger heels',
        'wearing liquid silk satin in dark plum elastic body cage tracing natural curves from collarbone to upper thighs with O-rings with chrome zipper tracks, lockable miniature padlocks, and glossy patent ankle booties',
        'wearing liquid silk satin in dark plum smoked-grey mesh teddy reinforced with patent leather harness straps and open back with delicate rose-gold hardware, satin garter straps, and pointed patent stiletto mules',
        "wearing liquid silk satin in dark plum latex underwire bustier with molded cups, matching garter briefs, and thigh-highs with whisper-thin gold body chains, locking silver torque collar, and sheer point d'esprit tights",
        'wearing liquid silk satin in dark plum strappy leather bustier with criss-cross chest cords, locking collar, and bare waist with taut crimson shibari silk rope ties, silver suspension rings, and bare feet on dark parquet',
        'wearing liquid silk satin in dark plum chainmail chest harness draped over bare breasts with polished brass rings with heavy nickel D-rings, connected chain leash, and knee-high leather stiletto boots',
        'wearing liquid silk satin in dark plum sculpted patent leather corset with exposed steel boning and attached garter straps with polished silver O-rings, chrome buckles, and sheer backseam stockings with 5-inch patent heels',
        'wearing liquid silk satin in dark plum burgundy mesh bodysuit with open keyhole cleavage and criss-cross leather straps with criss-cross elastic pelvic strapping, silver studs, and fine micro-fishnet thigh-highs',
        'wearing liquid silk satin in dark plum liquid latex balconette bra and micro garter belt with chrome studs and fishnets with antique brass eyelets, velvet choker collar, and sheer Cuban-heel stockings',
        'wearing liquid silk satin in dark plum leather chest harness and matching bondage cuff bracelets with brushed steel D-rings with brushed gunmetal studs, locking wrist cuffs, and ultra-sheer 10-denier stockings with stiletto pumps',
        'wearing semi-sheer obsidian mesh body harness with silver O-rings over sheer open-cup bralette and strappy garter belt with dual buckled thigh holsters, open rear glute framing, and 5-inch platform dagger heels',
        'wearing semi-sheer obsidian mesh underwire corset with steel eyelets, lace-up back, and matching thigh-high stockings with chrome zipper tracks, lockable miniature padlocks, and glossy patent ankle booties',
        'wearing semi-sheer obsidian mesh cupless balconette shelf bra paired with dual-strap leather thigh holsters with delicate rose-gold hardware, satin garter straps, and pointed patent stiletto mules',
        "wearing semi-sheer obsidian mesh open-crotch bodysuit with deep plunging neckline and locked posture collar with whisper-thin gold body chains, locking silver torque collar, and sheer point d'esprit tights",
        'wearing semi-sheer obsidian mesh caged elastic bodysuit with open décolletage and high-cut Brazilian thong with taut crimson shibari silk rope ties, silver suspension rings, and bare feet on dark parquet',
        'wearing semi-sheer obsidian mesh plunge micro-teddy with high-neck collar, silver padlock, and exposed hip contours with heavy nickel D-rings, connected chain leash, and knee-high leather stiletto boots',
        'wearing semi-sheer obsidian mesh micro-coverage chainmail bralette with draped sterling hip chains and wrist restraints with polished silver O-rings, chrome buckles, and sheer backseam stockings with 5-inch patent heels',
        'wearing semi-sheer obsidian mesh spiderweb harness framing collarbones and waist over sheer string thong with criss-cross elastic pelvic strapping, silver studs, and fine micro-fishnet thigh-highs',
        'wearing semi-sheer obsidian mesh underbust waist cincher with steel boning over sheer micro-tulle bandeau with antique brass eyelets, velvet choker collar, and sheer Cuban-heel stockings',
        'wearing semi-sheer obsidian mesh provocative strappy bondage harness with dual breast cages and center O-ring with brushed gunmetal studs, locking wrist cuffs, and ultra-sheer 10-denier stockings with stiletto pumps',
        'wearing semi-sheer obsidian mesh liquid patent catsuit with plunging diamond sternum cutout and exposed curved hips with dual buckled thigh holsters, open rear glute framing, and 5-inch platform dagger heels',
        'wearing semi-sheer obsidian mesh fishnet bodysuit with integrated leather posture collar and connected chrome chains with chrome zipper tracks, lockable miniature padlocks, and glossy patent ankle booties',
        'wearing semi-sheer obsidian mesh open-cup corset with black leather strapping, silver buckles, and stay-up stockings with delicate rose-gold hardware, satin garter straps, and pointed patent stiletto mules',
        "wearing semi-sheer obsidian mesh plunge bra with matching micro-skirt garter set and chrome ring connectors with whisper-thin gold body chains, locking silver torque collar, and sheer point d'esprit tights",
        'wearing semi-sheer obsidian mesh minimalist chest harness with center O-ring over bare skin and ultra-sheer thong with taut crimson shibari silk rope ties, silver suspension rings, and bare feet on dark parquet',
        'wearing semi-sheer obsidian mesh high-gloss monokini with geometric ribcage cutouts laced tightly with satin cords with heavy nickel D-rings, connected chain leash, and knee-high leather stiletto boots',
        'wearing semi-sheer obsidian mesh multi-strap elastic bondage cage framing cleavage and hips with rose-gold hardware with polished silver O-rings, chrome buckles, and sheer backseam stockings with 5-inch patent heels',
        'wearing semi-sheer obsidian mesh posture collar connected by fine chrome chains to an underbust corset and thigh straps with criss-cross elastic pelvic strapping, silver studs, and fine micro-fishnet thigh-highs',
        'wearing semi-sheer obsidian mesh obsidian tulle chemise with open back criss-crossed by taut leather bondage straps with antique brass eyelets, velvet choker collar, and sheer Cuban-heel stockings',
        'wearing semi-sheer obsidian mesh patent leather bikini harness with micro-coverage cups and buckled hip straps with brushed gunmetal studs, locking wrist cuffs, and ultra-sheer 10-denier stockings with stiletto pumps',
        'wearing semi-sheer obsidian mesh macramé silk cord bondage harness encasing the torso with dangling metallic tassels with dual buckled thigh holsters, open rear glute framing, and 5-inch platform dagger heels',
        'wearing semi-sheer obsidian mesh waist cincher with lace-up eyelets over sheer lace demi-bra and garter stockings with chrome zipper tracks, lockable miniature padlocks, and glossy patent ankle booties',
        'wearing semi-sheer obsidian mesh open-front cage bra with cross-body strapping and high-waisted harness briefs with delicate rose-gold hardware, satin garter straps, and pointed patent stiletto mules',
        "wearing semi-sheer obsidian mesh liquid latex micro-teddy with asymmetrical zip front and high-gloss sheen with whisper-thin gold body chains, locking silver torque collar, and sheer point d'esprit tights",
        'wearing semi-sheer obsidian mesh double-strap leather leg holsters over nude stockings with cupless satin bustier with taut crimson shibari silk rope ties, silver suspension rings, and bare feet on dark parquet',
        'wearing semi-sheer obsidian mesh velvet and leather bondage corset with brass buckles and silk ribbon lacing with heavy nickel D-rings, connected chain leash, and knee-high leather stiletto boots',
        'wearing semi-sheer obsidian mesh elastic body cage tracing natural curves from collarbone to upper thighs with O-rings with polished silver O-rings, chrome buckles, and sheer backseam stockings with 5-inch patent heels',
        'wearing semi-sheer obsidian mesh smoked-grey mesh teddy reinforced with patent leather harness straps and open back with criss-cross elastic pelvic strapping, silver studs, and fine micro-fishnet thigh-highs',
        'wearing semi-sheer obsidian mesh latex underwire bustier with molded cups, matching garter briefs, and thigh-highs with antique brass eyelets, velvet choker collar, and sheer Cuban-heel stockings',
        'wearing semi-sheer obsidian mesh strappy leather bustier with criss-cross chest cords, locking collar, and bare waist with brushed gunmetal studs, locking wrist cuffs, and ultra-sheer 10-denier stockings with stiletto pumps',
        'wearing semi-sheer obsidian mesh chainmail chest harness draped over bare breasts with polished brass rings with dual buckled thigh holsters, open rear glute framing, and 5-inch platform dagger heels',
        'wearing semi-sheer obsidian mesh sculpted patent leather corset with exposed steel boning and attached garter straps with chrome zipper tracks, lockable miniature padlocks, and glossy patent ankle booties',
        'wearing semi-sheer obsidian mesh burgundy mesh bodysuit with open keyhole cleavage and criss-cross leather straps with delicate rose-gold hardware, satin garter straps, and pointed patent stiletto mules',
        "wearing semi-sheer obsidian mesh liquid latex balconette bra and micro garter belt with chrome studs and fishnets with whisper-thin gold body chains, locking silver torque collar, and sheer point d'esprit tights",
        'wearing semi-sheer obsidian mesh leather chest harness and matching bondage cuff bracelets with brushed steel D-rings with taut crimson shibari silk rope ties, silver suspension rings, and bare feet on dark parquet',
        'wearing rich wine-red patent leather body harness with silver O-rings over sheer open-cup bralette and strappy garter belt with heavy nickel D-rings, connected chain leash, and knee-high leather stiletto boots',
        'wearing rich wine-red patent leather underwire corset with steel eyelets, lace-up back, and matching thigh-high stockings with polished silver O-rings, chrome buckles, and sheer backseam stockings with 5-inch patent heels',
        'wearing rich wine-red patent leather cupless balconette shelf bra paired with dual-strap leather thigh holsters with criss-cross elastic pelvic strapping, silver studs, and fine micro-fishnet thigh-highs',
        'wearing rich wine-red patent leather open-crotch bodysuit with deep plunging neckline and locked posture collar with antique brass eyelets, velvet choker collar, and sheer Cuban-heel stockings',
        'wearing rich wine-red patent leather caged elastic bodysuit with open décolletage and high-cut Brazilian thong with brushed gunmetal studs, locking wrist cuffs, and ultra-sheer 10-denier stockings with stiletto pumps',
        'wearing rich wine-red patent leather plunge micro-teddy with high-neck collar, silver padlock, and exposed hip contours with dual buckled thigh holsters, open rear glute framing, and 5-inch platform dagger heels',
        'wearing rich wine-red patent leather micro-coverage chainmail bralette with draped sterling hip chains and wrist restraints with chrome zipper tracks, lockable miniature padlocks, and glossy patent ankle booties',
        'wearing rich wine-red patent leather spiderweb harness framing collarbones and waist over sheer string thong with delicate rose-gold hardware, satin garter straps, and pointed patent stiletto mules',
        "wearing rich wine-red patent leather underbust waist cincher with steel boning over sheer micro-tulle bandeau with whisper-thin gold body chains, locking silver torque collar, and sheer point d'esprit tights",
        'wearing rich wine-red patent leather provocative strappy bondage harness with dual breast cages and center O-ring with taut crimson shibari silk rope ties, silver suspension rings, and bare feet on dark parquet'
    ]

    @classmethod
    def _extract_slot_expression(cls, active_tier_tag: str, master_seed: int) -> str:
        tag = (active_tier_tag or "").upper()
        m = re.search(r'(T[1-4])_(\d{2})', tag)
        base_exp = ""
        if m:
            tier_code = m.group(1)
            slot_num = int(m.group(2)) - 1
            tier_map = {
                "T1": LORA_TIER1_ANCHORS,
                "T2": LORA_TIER2_ANATOMY,
                "T3": LORA_TIER3_WARDROBE,
                "T4": LORA_TIER4_SPATIAL
            }
            t_list = tier_map.get(tier_code, [])
            if 0 <= slot_num < len(t_list):
                base_exp = t_list[slot_num].get("expression", "")
        
        if not base_exp:
            idx = master_seed % 50
            if idx < 15 and LORA_TIER1_ANCHORS:
                base_exp = LORA_TIER1_ANCHORS[idx % len(LORA_TIER1_ANCHORS)].get("expression", "")
            elif idx < 25 and LORA_TIER2_ANATOMY:
                base_exp = LORA_TIER2_ANATOMY[(idx - 15) % len(LORA_TIER2_ANATOMY)].get("expression", "")
            elif idx < 40 and LORA_TIER3_WARDROBE:
                base_exp = LORA_TIER3_WARDROBE[(idx - 25) % len(LORA_TIER3_WARDROBE)].get("expression", "")
            elif LORA_TIER4_SPATIAL:
                base_exp = LORA_TIER4_SPATIAL[(idx - 40) % len(LORA_TIER4_SPATIAL)].get("expression", "")
            else:
                base_exp = "calm intense direct gaze with parted soft naturally contoured satin lips"

        round_match = re.search(r'R(\d+)', tag)
        round_num = int(round_match.group(1)) if round_match else (((master_seed // 50) % 40) + 1)
        round_nuances = {
            1: "",
            2: "penetrating focused stare with subtle parted lips and deep intensity",
            3: "contemplative, relaxed expression with softened gaze and natural composure",
            4: "knowing confident expression with slight eyebrow arch and subtle micro-smirk",
            5: "radiant magnetic expression with soft parted lips catching warm sun highlights"
        }
        nuance_idx = ((round_num - 1) % 5) + 1
        nuance = round_nuances.get(nuance_idx, "")
        if nuance and round_num > 1:
            return f"{base_exp}, {nuance}"
        return base_exp

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "master_seed":           ("INT", {"default": 0, "min": 0, "max": 0xFFFFFFFFFFFFFFFF}),
                "subject_core":          ("STRING", {"multiline": True, "default": cls.DEFAULT_SUBJECT_CORE}),
            },
            "optional": {
                "pose_prompt":           ("STRING", {"multiline": True, "default": "", "forceInput": True}),
                "active_tier_tag":       ("STRING", {"default": "", "forceInput": True}),
                "wardrobe_prompt":       ("STRING", {"multiline": True, "default": "", "forceInput": True}),
                "scene_lighting_prompt": ("STRING", {"multiline": True, "default": "", "forceInput": True}),
                "eye_makeup_prompt":     ("STRING", {"multiline": True, "default": "", "forceInput": True}),
                "hair_prompt":           ("STRING", {"multiline": True, "default": "", "forceInput": True}),
                "lip_prompt":            ("STRING", {"multiline": True, "default": "", "forceInput": True}),
                "nail_prompt":           ("STRING", {"multiline": True, "default": "", "forceInput": True}),
                "eye_makeup_override":   (["✨ Ollama / LLM Dynamic", "🎲 Dynamic Rotation", "🌿 Natural (No Makeup / Bare Skin)"] + cls.EYE_MAKEUP_STYLES, {"default": "✨ Ollama / LLM Dynamic"}),
                "hair_override":         (["✨ Ollama / LLM Dynamic", "🎲 Dynamic Rotation"] + cls.HAIR_STYLES, {"default": "✨ Ollama / LLM Dynamic"}),
                "lip_override":          (["✨ Ollama / LLM Dynamic", "🎲 Dynamic Rotation", "🌿 No Lipstick / Bare Natural Lips"] + cls.LIP_COLORS, {"default": "✨ Ollama / LLM Dynamic"}),
                "nail_override":         (["✨ Ollama / LLM Dynamic", "🎲 Dynamic Rotation", "🌿 Bare Natural Unpolished Nails"] + cls.NAIL_COLORS, {"default": "✨ Ollama / LLM Dynamic"}),
                                "expression_override":   (["✨ Pose Engine Matched", "🎲 Dynamic Rotation"] + cls.EXPRESSION_PRESETS, {"default": "✨ Pose Engine Matched"}),
                "expression_prompt":     ("STRING", {"multiline": True, "default": "", "forceInput": True}),
                "custom_prompt":         ("STRING", {"multiline": True, "default": cls.DEFAULT_CUSTOM_PROMPT}),
                "custom_negative":       ("STRING", {"multiline": True, "default": cls.DEFAULT_NEGATIVE}),
            }
        }

    RETURN_TYPES  = ("STRING", "STRING", "STRING", "STRING", "STRING", "STRING", "STRING")
    RETURN_NAMES  = ("fused_prompt", "negative_prompt", "face_detailer_prompt", "image_filename_prefix", "mask_filename_prefix", "upscale_filename_prefix", "telemetry")
    FUNCTION      = "run"
    CATEGORY      = "Vespera/ZIT"
    CATEGORY      = "Dataset Workstation/Legacy"

    def _resolve_matrix_slot_cfg(self, active_tier_tag: str, master_seed: int):
        m = re.search(r'T([1-5])_(\d+)', active_tier_tag)
        tier_num = int(m.group(1)) if m else None
        slot_num = (int(m.group(2)) - 1) if m else None
        if tier_num is None:
            idx = master_seed % 50
            if idx < 15:
                tier_num, slot_num = 1, idx
            elif idx < 25:
                tier_num, slot_num = 2, idx - 15
            elif idx < 40:
                tier_num, slot_num = 3, idx - 25
            else:
                tier_num, slot_num = 4, idx - 40

        if tier_num == 1 and LORA_TIER1_ANCHORS:
            return 1, LORA_TIER1_ANCHORS[slot_num % len(LORA_TIER1_ANCHORS)]
        if tier_num == 2 and LORA_TIER2_ANATOMY:
            return 2, LORA_TIER2_ANATOMY[slot_num % len(LORA_TIER2_ANATOMY)]
        if tier_num == 3 and LORA_TIER3_WARDROBE:
            return 3, LORA_TIER3_WARDROBE[slot_num % len(LORA_TIER3_WARDROBE)]
        if tier_num == 4 and LORA_TIER4_SPATIAL:
            return 4, LORA_TIER4_SPATIAL[slot_num % len(LORA_TIER4_SPATIAL)]
        if tier_num == 5 and LORA_TIER5_EXPLICIT:
            return 5, LORA_TIER5_EXPLICIT[slot_num % len(LORA_TIER5_EXPLICIT)]
        return None, None

    def run(
        self,
        master_seed: int,
        subject_core: str,
        pose_prompt: str = "",
        active_tier_tag: str = "",
        wardrobe_prompt: str = "",
        scene_lighting_prompt: str = "",
        eye_makeup_prompt: str = "",
        hair_prompt: str = "",
        lip_prompt: str = "",
        nail_prompt: str = "",
        eye_makeup_override: str = "✨ Ollama / LLM Dynamic",
        hair_override: str = "✨ Ollama / LLM Dynamic",
        lip_override: str = "✨ Ollama / LLM Dynamic",
        nail_override: str = "✨ Ollama / LLM Dynamic",
        expression_override: str = "✨ Pose Engine Matched",
        expression_prompt: str = "",
        custom_prompt: str = "",
        custom_negative: str = "",
    ):
        # 1. Subject Identity Branching
        is_amy = bool(re.search(r'\bamy\b', subject_core, re.IGNORECASE))
        cvault = _load_cosmetics_vault()
        v_eye = cvault.get("eye_makeup")
        v_hair = cvault.get("hair")
        v_lip = cvault.get("lip")
        v_nail = cvault.get("nail")

        if is_amy:
            eye_pool = self.AMY_EYE_MAKEUP_STYLES
            hair_pool = self.AMY_HAIR_STYLES
            lip_pool = self.AMY_LIP_COLORS
            nail_pool = self.AMY_NAIL_COLORS
        else:
            eye_pool = v_eye if (v_eye and len(v_eye) > 0) else self.EYE_MAKEUP_STYLES
            hair_pool = v_hair if (v_hair and len(v_hair) > 0) else self.HAIR_STYLES
            lip_pool = v_lip if (v_lip and len(v_lip) > 0) else self.LIP_COLORS
            nail_pool = v_nail if (v_nail and len(v_nail) > 0) else self.NAIL_COLORS

        # Resolve cosmetics
        is_natural_eye = eye_makeup_override in ("🌿 Natural (No Makeup / Bare Skin)", "Natural (No Makeup / Bare Skin)")
        if not is_natural_eye and (eye_makeup_override == "🎲 Dynamic Rotation" or eye_makeup_override not in self.EYE_MAKEUP_STYLES):
            if master_seed % 4 == 0:
                is_natural_eye = True

        if is_natural_eye:
            eye_makeup = "bare natural eyelids, untreated dark curled lashes"
        elif eye_makeup_override == "✨ Ollama / LLM Dynamic":
            if eye_makeup_prompt and eye_makeup_prompt.strip():
                eye_makeup = eye_makeup_prompt.strip()
            else:
                eye_makeup = eye_pool[master_seed % len(eye_pool)]
        elif eye_makeup_override == "🎲 Dynamic Rotation" or eye_makeup_override not in self.EYE_MAKEUP_STYLES:
            eye_makeup = eye_pool[master_seed % len(eye_pool)]
        else:
            eye_makeup = eye_makeup_override

        if hair_override == "✨ Ollama / LLM Dynamic":
            if hair_prompt and hair_prompt.strip():
                hair = hair_prompt.strip()
            else:
                hair = hair_pool[(master_seed * 3) % len(hair_pool)]
        elif hair_override == "🎲 Dynamic Rotation" or (hair_override not in self.HAIR_STYLES and hair_override not in self.AMY_HAIR_STYLES):
            hair = hair_pool[(master_seed * 3) % len(hair_pool)]
        else:
            hair = hair_override

        is_natural_lip = lip_override in ("🌿 No Lipstick / Bare Natural Lips", "No Lipstick / Bare Natural Lips")
        if not is_natural_lip and (lip_override == "🎲 Dynamic Rotation" or (lip_override not in self.LIP_COLORS and lip_override not in self.AMY_LIP_COLORS)):
            if (master_seed + 1) % 4 == 0:
                is_natural_lip = True

        if is_natural_lip:
            lip = "bare natural uncolored lips with subtle organic lip lines"
        elif lip_override == "✨ Ollama / LLM Dynamic":
            if lip_prompt and lip_prompt.strip():
                lip = lip_prompt.strip()
            else:
                lip = lip_pool[(master_seed * 7 + 1) % len(lip_pool)]
        elif lip_override == "🎲 Dynamic Rotation" or (lip_override not in self.LIP_COLORS and lip_override not in self.AMY_LIP_COLORS):
            lip = lip_pool[(master_seed * 7 + 1) % len(lip_pool)]
        else:
            lip = lip_override

        is_natural_nail = nail_override in ("🌿 Bare Natural Unpolished Nails", "Bare Natural Unpolished Nails")
        if not is_natural_nail and (nail_override == "🎲 Dynamic Rotation" or (nail_override not in self.NAIL_COLORS and nail_override not in self.AMY_NAIL_COLORS)):
            if (master_seed + 2) % 4 == 0:
                is_natural_nail = True

        if is_natural_nail:
            nail = "short natural unpolished fingernails, clean bare nail beds, zero nail polish"
        elif nail_override == "✨ Ollama / LLM Dynamic":
            if nail_prompt and nail_prompt.strip():
                nail = nail_prompt.strip()
            else:
                nail = nail_pool[(master_seed * 11 + 2) % len(nail_pool)]
        elif nail_override == "🎲 Dynamic Rotation" or (nail_override not in self.NAIL_COLORS and nail_override not in self.AMY_NAIL_COLORS):
            nail = nail_pool[(master_seed * 11 + 2) % len(nail_pool)]
        else:
            nail = nail_override

        # Resolve expression
        if expression_override == "✨ Pose Engine Matched":
            if expression_prompt and expression_prompt.strip():
                active_expression = expression_prompt.strip()
            else:
                active_expression = self._extract_slot_expression(active_tier_tag, master_seed)
        elif expression_override == "🎲 Dynamic Rotation":
            all_exps = EXPRESSIONS_POOL_SFW or ["calm poised expression, natural eye contact"]
            active_expression = all_exps[master_seed % len(all_exps)]
        elif expression_override in self.EXPRESSION_PRESETS:
            active_expression = expression_override
        else:
            active_expression = self._extract_slot_expression(active_tier_tag, master_seed)

        tag_lower = (active_tier_tag + " " + pose_prompt).lower()
        is_tier_1 = bool(re.search(r'\bt1\b|t1_|tier\s*1', tag_lower))
        is_tier_5 = bool(re.search(r'\bt5\b|t5_|tier\s*5|explicit|bondage|after-hours', tag_lower))
        is_tier_2 = bool(re.search(r'\bt2\b|t2_|tier\s*2|anatomy|boudoir', tag_lower)) or is_tier_5
        is_tier_3 = bool(re.search(r'\bt3\b|t3_|tier\s*3|wardrobe|couture', tag_lower))
        is_tier_4 = bool(re.search(r'\bt4\b|t4_|tier\s*4|spatial', tag_lower))
        is_close_up = is_tier_1 or any(kw in tag_lower for kw in [
            "macro", "close-up", "closeup", "headshot", "tight focal framing", "face only", "portrait framing"
        ])

        resolved_tier_num, slot_cfg = self._resolve_matrix_slot_cfg(active_tier_tag, master_seed)

        # 2. Wardrobe Enforcement
        if wardrobe_prompt and wardrobe_prompt.strip():
            cleaned_wardrobe = wardrobe_prompt.strip()
        else:
            if is_tier_5:
                exp_idx = master_seed % len(self.TIER5_EXPLICIT_VAULT)
                cleaned_wardrobe = self.TIER5_EXPLICIT_VAULT[exp_idx]
            elif is_tier_2:
                if slot_cfg and slot_cfg.get("attire") and any(k in slot_cfg.get("attire").lower() for k in ["nude", "bare", "lace", "thong", "bra", "lingerie"]):
                    cleaned_wardrobe = slot_cfg["attire"]
                else:
                    intimate_idx = master_seed % len(self.TIER2_INTIMATE_VAULT)
                    cleaned_wardrobe = self.TIER2_INTIMATE_VAULT[intimate_idx]
            elif is_tier_3:
                if slot_cfg and slot_cfg.get("attire"):
                    cleaned_wardrobe = slot_cfg["attire"]
                else:
                    cleaned_wardrobe = "Wearing an impeccably tailored velvet evening gown"
            elif is_tier_4:
                if slot_cfg and slot_cfg.get("attire"):
                    cleaned_wardrobe = slot_cfg["attire"]
                else:
                    cleaned_wardrobe = "Wearing a tailored charcoal wool overcoat and fitted trousers"
            elif is_tier_1:
                if slot_cfg and slot_cfg.get("attire"):
                    cleaned_wardrobe = slot_cfg["attire"]
                else:
                    cleaned_wardrobe = "Wearing an elegant high-neck tailored silk knit top"
            else:
                cleaned_wardrobe = "chic tailored blazer, buttoned silk blouse, fitted trousers"

        if is_tier_2 and not is_tier_5:
            cleaned_wardrobe = re.sub(
                r'with (dewy specular highlights across collarbone and thighs|subtle micro-perspiration sheen and biological texture)|catching ray-traced reflections on hip curvature|glistening under soft ambient light with translucent skin depth',
                'with natural raw epidermal pore structure, authentic biological micro-textures, realskin authentic dermal warmth artifacts',
                cleaned_wardrobe,
                flags=re.IGNORECASE
            )
            cleaned_wardrobe = re.sub(r'\boiled\s+golden-olive\s+skin\b', 'warm golden-olive skin', cleaned_wardrobe, flags=re.IGNORECASE)

        if is_close_up and cleaned_wardrobe:
            garment_parts = [p.strip() for p in cleaned_wardrobe.split(",") if p.strip()]
            upper_garment_parts = []
            for gp in garment_parts:
                gp_lower = gp.lower()
                if any(skip_kw in gp_lower for skip_kw in [
                    "trousers", "pants", "skirt", "heels", "shoes", "boots", "stilettos", "pumps", "leggings", "sneakers", "sandals", "loafers", "oxford"
                ]):
                    continue
                upper_garment_parts.append(gp)
            if upper_garment_parts:
                cleaned_wardrobe = ", ".join(upper_garment_parts)
            elif any(nw in cleaned_wardrobe.lower() for nw in ["bare shoulders", "bare neck", "bralette", "lingerie", "corset"]):
                cleaned_wardrobe = "elegant high-neck silk collar, subtle shoulder contour"

        # 3. Pose & Subject Sanitization
        active_pose = pose_prompt.strip() if pose_prompt else ""
        active_core = subject_core.strip() if subject_core else ""
        if active_core:
            if is_natural_eye or "no makeup" in eye_makeup_override.lower() or "bare" in eye_makeup_override.lower():
                active_core = re.sub(r'soft-smudged smoky eyeliner,?\s*', '', active_core, flags=re.IGNORECASE)
                active_core = re.sub(r'soft-smudged smoky eyeliner shadow eyeshadow with diffused winged edges,?\s*', '', active_core, flags=re.IGNORECASE)
            active_core = re.sub(r'knowing sensual smirk revealing ivory teeth,?\s*', '', active_core, flags=re.IGNORECASE)
            active_core = re.sub(r'subtle knowing asymmetrical half-smirk,?\s*(clean ivory teeth slightly visible,?)?\s*', '', active_core, flags=re.IGNORECASE)
            active_core = re.sub(r'with\s+(dewy\s+|delicate\s+)?specular\s+highlights\s+(on|along|across)\s+cheekbones\s+and\s+collarbones,?\s*', 'with refined natural micro-texture and subtle subcutaneous warmth, ', active_core, flags=re.IGNORECASE)
            active_core = re.sub(r'retaining\s+photorealistic\s+micro-pores,\s*skin\s+texture,\s*and\s+golden\s+undertones', 'with refined natural skin texture and delicate subcutaneous warmth', active_core, flags=re.IGNORECASE)
            active_core = re.sub(r'\bplump\s+soft\b', 'full soft', active_core, flags=re.IGNORECASE)
            active_core = re.sub(r'\s+', ' ', active_core).strip(', ')

        if is_close_up:
            if active_pose:
                active_pose = re.sub(r'\bbare\s+(left\s+|right\s+)?(shoulder|shoulders|neck|chest|back|spine|skin|midriff)\b', r'\1\2', active_pose, flags=re.IGNORECASE)
                active_pose = re.sub(r'\bbare\b', '', active_pose, flags=re.IGNORECASE)
                active_pose = re.sub(r'\s+', ' ', active_pose).strip(', ')

            if active_core:
                active_core = re.sub(
                    r',?\s*with\s+(athletic|voluptuous)\s+narrow\s+(cinched\s+)?waist[^.]*?(bust|thighs|hips|contours)[^,]*',
                    '',
                    active_core,
                    flags=re.IGNORECASE
                )
                active_core = re.sub(
                    r'\b((athletic|voluptuous)\s+narrow\s+(cinched\s+)?waist|vertical\s+navel|navel|wide\s+hips|full\s+perfectly\s+rounded\s+gluteal\s+contours|gluteal\s+contours|toned\s+thighs|thick\s+\d+-inch\s+thighs|natural\s+firm\s+high-set\s+D-cup\s+bust|D-cup\s+bust|bare\s+shoulders?)\b',
                    '',
                    active_core,
                    flags=re.IGNORECASE
                )
                active_core = re.sub(r',?\s*(and\s*,?|with\s*,?)+', ',', active_core, flags=re.IGNORECASE)
                active_core = re.sub(r',\s*,+', ',', active_core)
                active_core = re.sub(r'\s+', ' ', active_core).strip(', ')
        elif not is_tier_2:
            if active_core:
                active_core = re.sub(
                    r'with\s+(athletic|voluptuous)\s+narrow\s+(cinched\s+)?waist,\s*wide\s+hips\s+with\s+full\s+perfectly\s+rounded\s+gluteal\s+contours,\s*toned\s+thighs,\s*and\s+natural\s+firm\s+high-set\s+D-cup\s+bust',
                    'with a proportioned hourglass fashion silhouette, tailored waist, and poised athletic posture',
                    active_core,
                    flags=re.IGNORECASE
                )
                active_core = re.sub(
                    r'\b(full\s+perfectly\s+rounded\s+gluteal\s+contours|gluteal\s+contours|toned\s+thighs|natural\s+firm\s+high-set\s+D-cup\s+bust|D-cup\s+bust|vertical\s+navel)\b',
                    '',
                    active_core,
                    flags=re.IGNORECASE
                )
                active_core = re.sub(r',?\s*(and\s*,?|with\s*,?)+', ',', active_core, flags=re.IGNORECASE)
                active_core = re.sub(r',\s*,+', ',', active_core)
                active_core = re.sub(r'\s+', ' ', active_core).strip(', ')


        # PURE AGNOSTIC BENCHMARK DETECTION:
        # If the user did not provide a detailed biometric character description in subject_core,
        # completely purge all biometric prompt injections (cosmetics, hair colors, eye makeup, facial framing).
        is_pure_agnostic = not bool(re.search(r'mediterranean\s+heritage|french-levantine|subtle\s+asymmetrical\s+half-smirk', subject_core, re.IGNORECASE))
        if is_pure_agnostic:
            eye_makeup = ""
            hair = ""
            lip = ""
            nail = ""
            active_expression = ""
            forensic_framing = "authentic human skin texture, sharp ocular catchlights, clean facial and anatomical geometry"

        parts = []
        if cleaned_wardrobe:
            if is_close_up:
                clean_attire = re.sub(r'^wearing\s+', '', cleaned_wardrobe.strip(), flags=re.IGNORECASE)
                parts.append(f"wearing {clean_attire.rstrip(',')}")
            elif not is_tier_2:
                clean_attire = re.sub(r'^wearing\s+', '', cleaned_wardrobe.strip(), flags=re.IGNORECASE)
                parts.append(f"wearing {clean_attire.rstrip(',')}, intact tailored full-coverage garment construction")
            else:
                parts.append(cleaned_wardrobe.rstrip(","))

        if active_core:
            parts.append(active_core.rstrip(","))

        if eye_makeup:
            parts.append(eye_makeup.rstrip(","))
        parts.append(hair)
        parts.append(lip)
        if nail:
            parts.append(nail)

        if active_pose:
            parts.append(active_pose.rstrip(","))
        if active_expression and active_expression.lower() not in active_pose.lower():
            parts.append(active_expression.rstrip(","))

        forensic_base = "authentic un-retouched editorial photographic rendering with true-to-life light absorption, balanced tonal depth, and clean micro-contrast"

        if is_close_up:
            forensic_framing = (
                "clean sculpted jawline contour, crisp iris topography with clear corneal catchlights, "
                "sharp individual eyelash definition, realskin authentic biological micro-textures, "
                "natural epidermal pore structure, soft subcutaneous dermal warmth"
            )
        elif is_tier_2:
            forensic_framing = (
                "lean sculpted facial bone structure with defined high cheekbones and razor-sharp heart-oval jawline, "
                "crisp ocular iris focus with clear catchlights, natural lip contour, realskin authentic biological micro-textures, "
                "natural epidermal pore structure, soft subcutaneous dermal warmth, authentic fabric drape"
            )
        else:
            forensic_framing = (
                "razor-sharp full-figure facial and garment fidelity, sculpted facial bone structure with defined high cheekbones and clean heart-oval jawline, "
                "crisp ocular iris focus with clear catchlights, natural lip contour, realskin authentic biological micro-textures, "
                "natural epidermal pore structure, soft subcutaneous dermal warmth, crisp tailored textile weave, structured seam geometry, "
                "and intact garment hemline physics"
            )

        active_scene = scene_lighting_prompt.strip() if scene_lighting_prompt and scene_lighting_prompt.strip() else ""
        if not active_scene and slot_cfg and slot_cfg.get("env"):
            active_scene = slot_cfg["env"]

        forensic_env = (
            "even diffused studio and environmental lighting with soft directional fall-off and natural skin texture"
            if active_scene
            else "clean diffused studio lighting with balanced shadows and natural dermal contrast"
        )

        if is_close_up:
            optical_physics = (
                "shot on 85mm prime portrait lens at f/2.8 aperture, tack-sharp focal plane across eyes and facial features, "
                "clean background separation, distinct ocular catchlights, realskin authentic biological micro-textures"
            )
        elif is_tier_2:
            optical_physics = (
                "shot on 50mm medium-format prime lens at f/4.0 aperture, crisp edge-to-edge optical fidelity, "
                "authentic spatial compression, true optical glass mechanics, realskin authentic biological micro-textures"
            )
        else:
            optical_physics = (
                "shot on 50mm Phase One IQ4 150MP medium-format prime lens at f/5.6 deep focus aperture, "
                "tack-sharp head-to-toe optical acutance, crisp fabric weave resolution, zero motion blur, "
                "zero depth-of-field softness on body, realskin authentic biological micro-textures"
            )

        sensor_chemistry = (
            "uncompressed medium-format digital capture, high acutance, natural dermal grain pattern, "
            "authentic epidermal texture fidelity, natural skin texture visible at close inspection"
        )

        parts.append(f"{forensic_base}, {forensic_framing}, {forensic_env}, {optical_physics}, {sensor_chemistry}")

        if active_scene:
            parts.append(active_scene.rstrip(","))

        if custom_prompt and custom_prompt.strip():
            clean_custom = custom_prompt.strip()
            clean_custom = re.sub(r'\b(subsurface\s+scattering|subsurface\s+dermal\s+scattering|epidermal\s+pores?|micro-pores?|film\s+grain|analog\s+grain|shallow\s+depth\s+of\s+field|shallow\s+dof|bokeh)\b', '', clean_custom, flags=re.IGNORECASE)
            clean_custom = re.sub(r',\s*,+', ',', clean_custom).strip(', ')
            if clean_custom:
                parts.append(clean_custom.rstrip(","))

        # Context-Aware Pelvic / Anatomical Exposure Detection
        pelvic_exposure_keywords = [
            "parted wide", "spread wide", "thigh spread", "legs parted", "wide straddle",
            "inverted v-shape", "butterfly", "knees wide", "knees opened", "pelvis tilted",
            "dropped towel", "completely nude front", "straddle", "crotch", "pelvic",
            "spread", "supine stretch", "all-fours", "thighs parted", "bare glutes", "nude",
            "splay", "legs dangling", "uninhibited explicit", "parted knees", "buttocks"
        ]
        full_pose_attire_text = (tag_lower + " " + active_pose.lower() + " " + cleaned_wardrobe.lower())
        is_pelvic_exposed = (is_tier_2 or is_tier_5) and any(kw in full_pose_attire_text for kw in pelvic_exposure_keywords)

        if is_pelvic_exposed:
            anatomical_prompt = "fully exposed natural female genitalia, anatomically precise vulva with defined labia majora and minora, natural pinkish-rose inner labial folds, subtle mucosal moisture highlight, clean hairless mons pubis, authentic pelvic creases"
            if not any("anatomically precise vulva" in p.lower() for p in parts):
                parts.append(anatomical_prompt)

        fused = ", ".join(parts)
        negative = custom_negative.strip() if custom_negative and custom_negative.strip() else self.DEFAULT_NEGATIVE
        
        essential_negatives = [
            "chubby face", "round face", "puffy cheeks", "double chin", "bloated face", "soft round jawline",
            "overfilled lips", "duck lips", "lip filler", "water droplets on skin", "sweat beads",
            "specular beads", "skin glitter", "white dots on skin", "stretch marks", "thigh striations",
            "facial hair", "beard", "stubble", "jawline fuzz", "peach fuzz", "vellus hair", "excessive coarse pores", "pitted acne scars", "diseased skin",
            "hair dust", "dandruff", "white specks in hair", "gold flecks in hair", "hair pins", "floating dust particles",
            "dappled light spots on skin", "blotchy skin shadows", "oily skin", "greasy sheen", "plastic skin",
            "hip crease", "double hip line", "phantom thong", "tan lines"
        ]
        for tok in essential_negatives:
            if tok.lower() not in negative.lower():
                negative = f"{negative}, {tok}"

        if is_natural_eye:
            anti_makeup_tokens = [
                "smoky eyes", "smoky eyeliner", "heavy eyeliner", "black eyeliner", "eyeliner",
                "kohl", "cat-eye", "cateye", "winged eyeliner", "eyeshadow", "dark eyeshadow",
                "mascara", "heavy makeup", "glam makeup", "cosmetics", "lipstick"
            ]
            for tok in anti_makeup_tokens:
                if tok.lower() not in negative.lower():
                    negative = f"{negative}, {tok}"

        if is_tier_2 or is_tier_5:
            modesty_tokens = [
                "nsfw", "nudity", "nude", "naked", "exposed cleavage", "cleavage", "lingerie",
                "phantom thong", "leotard", "bodysuit", "booty shorts", "micro shorts",
                "cutout clothing", "butt cutout", "exposed buttocks", "torn pants", "missing trousers",
                "sheer lower garment", "bikini bottoms", "underwear showing", "hip crease", "double hip line"
            ]
            for tok in modesty_tokens:
                negative = re.sub(rf'\b{re.escape(tok)}\b,?\s*', '', negative, flags=re.IGNORECASE)
            negative = re.sub(r',\s*,+', ',', negative).strip(', ')

            # Comprehensive Anti-Barbie Shield
            anti_barbie_tokens = [
                "fleshy panties", "skin-colored underwear", "blurred groin", "melted crotch",
                "featureless barbie doll groin", "censored pelvic area", "phantom pantie line",
                "deformed labia", "unnatural groin smoothing"
            ]
            for ab_tok in anti_barbie_tokens:
                if ab_tok.lower() not in negative.lower():
                    negative = f"{negative}, {ab_tok}"
        else:
            anti_nudity = "nude, naked, topless, bare breasts, nipples, unclothed, leotard, bodysuit, booty shorts, micro shorts, cutout clothing, butt cutout, exposed buttocks, torn pants, missing trousers, sheer lower garment, bikini bottoms, underwear showing"
            for tok in anti_nudity.split(", "):
                if tok.lower() not in negative.lower():
                    negative = negative + ", " + tok

        pose_slug = active_tier_tag.strip() if active_tier_tag and active_tier_tag.strip() else "pose_unknown"
        tag_clean = f"{pose_slug}_s{master_seed}"

        if is_amy:
            base_detailer = self.DEFAULT_AMY_FACE_DETAILER
            image_prefix = f"amy_{tag_clean}"
            mask_prefix = f"dataset_masks/amy_{tag_clean}"
            upscale_prefix = f"dataset_upscaled/amy_{tag_clean}"
            telemetry = f"[Agnostic Engine] Seed: {master_seed} | Tag: {pose_slug} | Amy Forensic Face Locked | CloseUp: {is_close_up}"
        else:
            base_detailer = self.DEFAULT_FACE_DETAILER
            image_prefix = f"vespera_{tag_clean}"
            mask_prefix = f"dataset_masks/vespera_{tag_clean}"
            upscale_prefix = f"dataset_upscaled/vespera_{tag_clean}"
            telemetry = f"[Agnostic Engine] Seed: {master_seed} | Tag: {pose_slug} | Sultry Face Locked | CloseUp: {is_close_up}"

        prefix_folder = "Phase_4_Studio"
        if "phase_1" in pose_slug.lower() or "fabrication" in pose_slug.lower():
            prefix_folder = "Phase_1_Fabrication"
        elif "phase_2" in pose_slug.lower() or "calibration" in pose_slug.lower():
            prefix_folder = "Phase_2_Calibration"
        
        image_prefix = f"{prefix_folder}/{image_prefix}"
        mask_prefix = f"{prefix_folder}/masks/{mask_prefix}"
        upscale_prefix = f"{prefix_folder}/upscaled/{upscale_prefix}"

        face_detailer = f"{base_detailer}, {active_expression}, {eye_makeup}, {lip}, chiseled sculpted jawline, high Mediterranean cheekbones, subtle cheek hollows, lean refined bone structure, raw unedited skin texture, visible natural micro-pores, realskin authentic biological dermal warmth, natural eye catchlights"

        return (
            fused,
            negative,
            face_detailer,
            image_prefix,
            mask_prefix,
            upscale_prefix,
            telemetry
        )

