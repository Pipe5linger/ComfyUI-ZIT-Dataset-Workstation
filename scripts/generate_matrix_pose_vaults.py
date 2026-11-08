"""
generate_matrix_pose_vaults.py
==============================
Synthesizes 2,275 uniquely authored, non-repeating pose definitions across all 5 tiers
(35 complete rounds for 65 slots = 2,275 distinct renders).

Ensures:
1. Slot-Thematic Consistency: Slot 1 across all 35 rounds remains within the Slot 1 archetype
   (e.g., Direct Frontal Portrait for T1), but features unique micro-angles, lighting, garments,
   and optical camera rigs.
2. Zero prompt collisions across 2,000+ renders.
3. Strict adherence to Vespera's character sheet and workstation biometric standards.
"""

import json
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"

NUM_ROUNDS = 35

# ==============================================================================
# VARIATION LIBRARIES
# ==============================================================================

LIGHTING_RIGS = [
    ("Rembrandt Studio Key", "classic Rembrandt key lighting with authentic triangular cheek catchlight, soft 4:1 fill ratio, deep velvety shadows"),
    ("Chiaroscuro Sidelight", "dramatic high-contrast chiaroscuro sidelight carving jawline and collarbones, deep natural drop shadow, soft ambient wrap"),
    ("Butterfly / Paramount Glamour", "paramount butterfly lighting directly above lens, delicate symmetrical shadow beneath nose and lips, luminous cheek speculars"),
    ("Golden Hour Warm Rake", "low-angled warm 2800K golden hour sunlight raking across skin micro-pores, natural amber hair rim light, soft diffuse fill"),
    ("Cool Overcast North Light", "diffused cool 6500K overcast north window light, smooth tonal gradation across cheekbones, zero harsh specular hotspots"),
    ("Cinematic Tungsten Wrap", "warm 3200K tungsten spotlight with large silk diffusion wrap, gentle eye catchlights, rich subcutaneous skin warmth"),
    ("Neon Noir Rim & Fill", "moody deep indigo ambient fill with crisp warm cyan-amber rim lighting, cinematic film noir tone, sculpted neck contours"),
    ("Diffused Cyclorama High-Key", "ultra-clean high-key studio softbox illumination, perfectly balanced neutral-gray seamless cyclorama, pristine iris clarity"),
    ("Direct On-Axis Editorial Flash", "sharp high-fashion direct ring-flash with crisp micro-shadows along facial contours, high specular sheen on lips"),
    ("Split Profile Edge-Light", "razor-sharp 90-degree split lighting illuminating half of the sculpted face while the other recedes into soft shadow"),
    ("Candlelight Ambient Glow", "intimate flickering 2000K warm candlelight ambient, soft golden reflections in hazel-green irises, subtle deep shadows"),
    ("Morning Dawn Sidelight", "pale 5000K dawn morning light filtering through linen sheer curtains, soft raking shadows highlighting epidermal texture"),
    ("Late Twilight Blue Hour", "atmospheric 7000K twilight blue ambient with warm interior tungsten accent rim, cinematic European film atmosphere"),
    ("Arri SkyPanel Softbox", "large 8x8 diffused Arri SkyPanel key light at 45 degrees, ultra-gentle micro-contrast across natural skin pores"),
    ("Prism Flare Accent", "soft directional key light with subtle natural optical glass prism flare caressing the jet-black corkscrew curls"),
    ("Dual-Tone Cybernetic Rim", "crisp cool-white primary key light with faint electric-indigo rim light kissing the shoulder and curl highlights"),
    ("Dappled Leaf Sidelight", "soft directional sunlight filtering through Parisian courtyard foliage, creating organic dappled shadows across collarbones"),
    ("Venetian Blind Slices", "architectural hard sunlight slicing through modern louvers, creating crisp horizontal shadow geometry across torso and face"),
    ("High-Contrast Silver Gelatin", "monochromatic tonal gradation with pure velvety blacks, radiant specular skin highlights, and midtone micro-clarity"),
    ("Subtle Under-Lighting Accent", "soft gentle beauty dish above with faint white bounce card below, smoothing chin shadow while keeping jawline razor-sharp"),
    ("Late-Night Streetlamp Warmth", "low sodium-vapor streetlamp ambient pouring through rain-streaked window glass, warm amber speculars on cheekbones"),
    ("Overhead Skylight Softness", "diffused architectural skylight illumination from directly above, highlighting collarbone depression and cheekbone crests"),
    ("Cinematic Cross-Key Setup", "subtle warm key light on the left cheek balanced by a soft cool fill on the right, providing rich 3D dimensional volume"),
    ("Bounced Foamcore Fill", "single directional beauty dish bounced off matte-white foamcore, creating pristine commercial fashion skin clarity"),
    ("Backlit Silhouette Halo", "strong rear rim light creating a halo around voluminous 3B/3C ringlets, with soft ambient frontal fill maintaining eye detail"),
    ("Warm Travertine Floor Bounce", "warm sunlight bouncing upward from honed travertine tiles, gently illuminating the underside of chin and jaw"),
    ("Moody Rainy Window Glow", "cool ambient light from rain-streaked pane with soft warm desk lamp fill, creating glistening skin micro-droplet highlights"),
    ("Monastic Sidelight", "solitary directional light beam cutting through moody interior darkness, illuminating the sculpted profile with painterly grace"),
    ("Sunset Horizon Rim", "rich crimson-amber horizon light catching hair texture and shoulders, soft dusky slate fill across the face"),
    ("Clean Fashion Ringlight", "circular ringlight surrounding lens creating distinct circular iris catchlights, pristine edge-to-edge facial acutance"),
    ("Soft Lantern Overhead", "oversized Chinese paper lantern hung directly overhead, bathing shoulders, curls, and collarbones in gentle warm glow"),
    ("Hard Low-Angle Spotlight", "theatrical low-angle spotlight carving cheekbones and casting dramatic upward shadows with commanding presence"),
    ("Diffused Sunlit Muslin", "natural noon sun diffused through double-bleached muslin cloth, yielding soft creamy skin tones with zero harshness"),
    ("Subdued Gallery Ambient", "honed track spotlights with low ambient fill reminiscent of contemporary art museums, clean neutral white balance"),
    ("Fireplace Ember Glow", "deep rich 1800K ember glow illuminating one side of the face and throat, deep mahogany shadows on the opposing side")
]

CAM_RIGS = [
    ("Roger Deakins (Arri LF 35mm)", "shot on Arri Alexa LF with Master Prime 35mm f/1.4, clean linear falloff and natural organic depth"),
    ("Stanley Kubrick (Zeiss 50mm f/0.7)", "shot on medium-format digital back with legendary Zeiss 50mm f/0.7, buttery shallow depth of field on irises"),
    ("Helmut Newton (Hasselblad 80mm)", "medium-format Hasselblad 503CW with Carl Zeiss Planar 80mm f/2.8, pristine edge acutance and punchy micro-contrast"),
    ("Denis Villeneuve (Alexa 65 Anamorphic)", "Arri Alexa 65 with 50mm anamorphic prime lens, subtle horizontal flare characteristics, tack-sharp focal plane"),
    ("David Fincher (RED Monstro 40mm)", "RED Monstro 8K VV with Leica Summilux-C 40mm, surgical optical precision and clean undistorted rendering"),
    ("Wong Kar-wai (Step-Printed 28mm)", "35mm cinema lens at 28mm, rich color saturation, painterly blur falloff, and tactile atmospheric presence"),
    ("Peter Lindbergh (Leica S 70mm)", "Leica S3 medium format with Summarit-S 70mm f/2.5, honest unvarnished skin texture with hyper-realistic micro-pores"),
    ("Gordon Willis (Panavision 50mm)", "Panavision Millennium DXL2 with Primo 50mm, legendary godfather low-key shadow fidelity and warm amber skin tones"),
    ("Paolo Roversi (8x10 Deardorff)", "large-format 8x10 field camera with vintage Aero Ektar 178mm, ethereal soft roll-off with razor focal plane on pupils"),
    ("Annie Leibovitz (Hasselblad H6D 100mm)", "Hasselblad H6D-100c with HC 100mm f/2.2, sweeping dynamic range capturing every epidermal pore and silk thread")
]

# ==============================================================================
# TIER 1 ARCHETYPES & ROUND ADJUSTMENTS (15 SLOTS x 35 ROUNDS = 525 POSES)
# ==============================================================================

T1_BASE_ARCHETYPES = [
    ("Direct Frontal Portrait", "Direct frontal close-up portrait with shoulders squared, head held straight, chin slightly lowered, eyes engaging camera directly with symmetrical facial framing, sharp nose bridge, cheekbones and jawline in perfect balance"),
    ("Three-Quarter Profile Right", "Three-quarter editorial portrait turned 45 degrees to the right, head subtly tilted, hazel-green eyes glancing back toward the lens, left cheekbone and jawline catch light"),
    ("Three-Quarter Profile Left", "Three-quarter close-up turned 45 degrees to the left, chin resting parallel to shoulder, right cheekbone catching sharp keylight, voluminous curls framing right jaw"),
    ("Chin On Hand Thoughtful Lean", "Intimate portrait with right elbow resting on surface, fingers gently grazing the lower jawline without distorting skin, head resting at a slight thoughtful tilt, penetrating direct gaze"),
    ("Full Profile Right Silhouette", "Crisp 90-degree side profile facing right, showcasing straight delicate nose bridge, soft-tapered button nose tip, sculpted jawline, and natural curve of lips with curl volume behind"),
    ("Full Profile Left Silhouette", "True 90-degree architectural profile facing left, dramatic rim light etching the silhouette of forehead, nose, Cupid's bow, and chin against dark studio background"),
    ("Dramatic Low-Angle Head Tilt", "Low-angle heroic portrait looking up from collarbone level, head tilted back slightly with chin elevated, imposing confident gaze looking down toward lens, elongated neck contours"),
    ("High-Angle Upward Gaze", "Elevated high-angle portrait looking down at face, chin lowered with upturned almond hazel eyes gazing directly into lens, soft lash shadows on cheekbones"),
    ("Left Shoulder Sidelong Look-Back", "Back turned 45 degrees away, looking over bare left shoulder directly into camera, head angled over shoulder blade, curls cascading to mid-back"),
    ("Right Shoulder 45-Deg Glance", "Over-the-right-shoulder turn, chin nearly touching shoulder, sharp gaze over collar, subtle smirk, ringlet volume framing face symmetrically"),
    ("Tilted Head Natural Smile", "Playful elegant portrait with head canted 15 degrees to the side, genuine relaxed micro-smile with closed lips, subtle crinkling at corners of hazel-green eyes"),
    ("Hands Framing Face", "Editorial close-up with both hands gracefully framing jawline and temples, slender fingers lightly touching temples without distorting skin, intense focal focus on pupils"),
    ("Reclining Pillow Overhead", "Top-down overhead macro portrait lying back, corkscrew curls fanning out across textured linen, relaxed facial muscles, calm direct gaze into ceiling camera"),
    ("Sarcastic Asymmetrical Half-Smirk", "Signature expression close-up: head turned 20 degrees, one eyebrow imperceptibly raised, characteristic wry sarcastic half-smirk curling the upper-left lip beside the tiny beauty mark"),
    ("Chiaroscuro Rim-Lit Profile", "Semi-profile in deep shadow with solitary hairline rim light defining the forehead, bridge of nose, satin lip contour, and curve of collarbone")
]

T1_ROUND_MICRO_ADJUSTS = [
    f"Round variation {r+1}: {desc}" for r, desc in enumerate([
        "chin resting parallel to shoulders, eyes holding intense direct connection with lens",
        "head canted 3 degrees to the left, gaze piercing directly down barrel of prime lens",
        "subtle breath held between parted satin lips, micro-tension in cheekbone muscles",
        "chin lowered 5 degrees casting delicate shadow below lower lip, intense upward gaze",
        "shoulders angled 10 degrees while head remains locked forward in commanding posture",
        "faint asymmetrical micro-smirk playing on the upper-left lip corner beside beauty mark",
        "calm analytical gaze, pupils dilated with clear amber flecks visible in hazel irises",
        "head tilted 5 degrees back, chin elevated showcasing sculpted neck and throat hollow",
        "gaze shifted 10 degrees off-camera in sharp intellectual contemplation before returning to lens",
        "right eyebrow subtly arched 2mm higher, lips relaxed in confident knowing poise",
        "shoulders squared with sharp posture, chin tucked slightly, piercing direct focus",
        "chin lifted slightly, left cheek catching crisp keylight, neck muscles gently engaged",
        "head turned 15 degrees right, eyes cutting sharply back across shoulder to hold camera",
        "head turned 15 degrees left, eyelids half-lowered in smoldering European editorial gaze",
        "relaxed posture with soft sigh exhaling, facial muscles completely at ease",
        "chin angled upward into the light source, collarbones cast in dramatic relief",
        "subtle 5-degree head roll to right shoulder, direct unblinking gaze into camera pupil",
        "shoulders rolled back, collarbones drawn taut, gaze holding quiet authority",
        "head angled down 8 degrees, eyes glancing up through dense lash line with smoky shadow",
        "left shoulder elevated slightly toward ear, chin dipping toward clavicle with knowing smile",
        "right shoulder dropped, creating clean diagonal neck line, direct unwavering gaze",
        "lips parted slightly revealing edge of clean white teeth, breath caught mid-motion",
        "head tilted forward with eyes wide and luminous, highlighting amber iris flecks",
        "profile turned 30 degrees, jawline etched sharply against dark negative space",
        "head tilted 8 degrees back in pure regal composure, chin commanding the frame",
        "eyes narrowed slightly into a keen analytical gaze, head tilted thoughtfully",
        "jaw clenched gently highlighting masseter muscle contour, powerful direct gaze",
        "soft natural smile forming at corners of lips without breaking facial symmetry",
        "head canted 6 degrees left, right temple highlighted by soft rim reflection",
        "chin resting level with lens, eyes radiating calm telepathic connection",
        "head angled slightly upward, ambient bounce illuminating underside of chin",
        "shoulders turned 20 degrees away while head stays pinned to lens with piercing focus",
        "subtle smirk broadening on left side, eyes glinting with sarcastic amusement",
        "chin lowered to chest line, eyes looking up with intense dark dramatic gravity",
        "final sovereign poise: head upright, shoulders relaxed, complete tranquil dominance"
    ])
]

T1_NECKLINES = [
    "wearing structured black velvet evening blazer with clean notched lapels framing bare throat",
    "wearing soft off-the-shoulder charcoal cashmere knit draped to reveal left collarbone",
    "wearing tailored white crisp poplin collared shirt unbuttoned to mid-sternum with open neckline",
    "wearing backless emerald-green silk column dress framing bare sculpted collarbones",
    "wearing minimalist fitted black square-neck ribbed knit tank top",
    "wearing draped ivory silk crepe cowl-neck blouse revealing clavicle hollow",
    "wearing midnight-blue velvet bustier with sculpted sweetheart neckline",
    "wearing fine-gauge black merino wool turtleneck folded neatly under sharp jawline",
    "wearing sheer black Chantilly lace mockneck top over nude silk underlay",
    "wearing deep-V plunge matte obsidian jersey gown framing décolletage",
    "wearing tailored double-breasted tuxedo smoking jacket worn directly over bare skin",
    "wearing asymmetric one-shoulder scarlet silk top leaving right shoulder completely bare",
    "wearing raw-edge heather gray luxury sweatshirt cut off-shoulder with relaxed drape",
    "wearing architectural slate-grey wool waistcoat with deep square armholes",
    "wearing draped champagne satin halterneck top tied behind neck with bare shoulders",
    "wearing structured matte black leather biker vest with asymmetrical zip framing throat",
    "wearing minimalist alabaster linen boatneck blouse framing wide collarbone line",
    "wearing draped olive silk jersey wrap top with delicate crossover neckline",
    "wearing tailored pinstripe wool blazer over bare chest with clean lapel lines",
    "wearing sheer tulle long-sleeve bodysuit with opaque black velvet bandeau insert",
    "wearing dark espresso ribbed knit polo unbuttoned to expose throat hollow",
    "wearing high-fashion structured neoprene collar standing erect behind jaw",
    "wearing delicate emerald satin camisole with micro-spaghetti straps",
    "wearing draped Grecian obsidian chiffon toga neckline over one shoulder",
    "wearing bespoke ivory silk faille jacket with dramatic sculpted lapels",
    "wearing relaxed charcoal modal T-shirt with deep scoop neckline framing collarbones",
    "wearing vintage black leather trench coat collar popped up behind ears",
    "wearing structured plum silk jacquard corset top with boned neckline",
    "wearing sleeveless mockneck bodysuit in seamless matte obsidian fabric",
    "wearing deep scoop-neck cashmere sweater in pale oat beige",
    "wearing tailored black crepe bolero jacket over bare shoulders",
    "wearing dramatic folded origami-neckline top in crisp poplin",
    "wearing minimalist dark bronze silk slip with straight horizontal neckline",
    "wearing luxurious draped black alpaca wool cape open at throat",
    "wearing architectural asymmetrical cut-out top exposing left shoulder and collarbone"
]

T1_CYCLORAMAS = [
    "neutral warm-travertine seamless cyclorama with soft floor shadow",
    "deep slate-charcoal matte studio wall with faint vignette",
    "clean neutral 18% gray studio backdrop with smooth light roll-off",
    "rich obsidian black void with zero background reflection",
    "creamy alabaster white seamless studio cyclorama with high-key fill",
    "warm terracotta textured plaster studio flat",
    "cool minimalist concrete studio wall with subtle industrial patina",
    "deep midnight-indigo seamless photographic backdrop",
    "honed olive-taupe seamless cyclorama with warm ambient tone",
    "rich dark espresso velvet studio drapery in soft focus"
]

def build_tier1_poses():
    poses = []
    idx = 0
    for r in range(NUM_ROUNDS):
        for s in range(15):
            base_name, base_desc = T1_BASE_ARCHETYPES[s]
            light_name, light_desc = LIGHTING_RIGS[(r * 7 + s) % len(LIGHTING_RIGS)]
            cam_name, cam_desc = CAM_RIGS[(r * 3 + s) % len(CAM_RIGS)]
            neckline = T1_NECKLINES[(r + s * 2) % len(T1_NECKLINES)]
            cyc = T1_CYCLORAMAS[(r * 2 + s) % len(T1_CYCLORAMAS)]
            micro_adjust = T1_ROUND_MICRO_ADJUSTS[r % len(T1_ROUND_MICRO_ADJUSTS)]

            item = {
                "pose_index": idx,
                "round_number": r + 1,
                "slot_in_tier": s + 1,
                "global_slot_id": s,
                "tier": "T1",
                "name": f"T1_S{s+1:02d}_R{r+1:02d} ({base_name})",
                "framing": "macro" if s in [0, 4, 5, 11, 14] else "close-up",
                "pose": f"{base_desc}. {micro_adjust}",
                "expression": "calm, intense direct gaze with parted soft naturally contoured satin lips and subtle micro-smirk",
                "attire": neckline,
                "env": f"in a high-end minimalist editorial fashion studio with {cyc}",
                "rig": f"{cam_name} | {light_name}",
                "lighting": light_desc,
                "optics": cam_desc,
                "physics": "realskin, high-fidelity subsurface scattering with soft biological skin warmth, authentic epidermal micro-pores, natural skin specular roll-off"
            }
            poses.append(item)
            idx += 1
    return poses

# ==============================================================================
# TIER 2 ARCHETYPES & ROUND ADJUSTMENTS (10 SLOTS x 35 ROUNDS = 350 POSES)
# ==============================================================================

T2_BASE_ARCHETYPES = [
    ("Kneeling Frontal Proportions", "Kneeling tall on linen sheets with knees parted, spine erect, hands resting on bare 30-inch muscular thighs, narrow 24-inch waist and flared 38-inch hips in direct frontal view, abdominal and quadriceps muscle definition visible"),
    ("Reclining Torso 3/4 Hip Curve", "Reclining on right side, propped up on right elbow, left knee drawn up toward chest creating pronounced S-curve hip flare, waist indentation accentuated, direct piercing glance toward camera"),
    ("Standing Frontal Contrapposto", "Full standing classical contrapposto posture, weight shifted onto right leg causing right hip to rise naturally, left arm relaxed at side, narrow waist and hourglass silhouette in full view"),
    ("Standing 3/4 Rear Arch", "Standing turned three-quarters away, looking back over shoulder with intense gaze, deep lumbar lordosis arch accentuating rounded gluteal contours, spine ridge catching rim light"),
    ("Steamy Bath Reclining", "Lying partially submerged in freestanding hammered copper soaking tub, water glistening on bare collarbones and shoulders, head tilted back resting on tub lip, droplets rolling down skin"),
    ("Seated Cross-Legged Torso", "Sitting cross-legged on polished dark oak floorboards, torso elongated, hands resting loosely on ankles, shoulders relaxed back, narrow vertical navel and toned abdominal line clearly defined"),
    ("Side Lying Hip Curve", "Lying completely horizontal on left side, head resting on left arm, right hand resting lightly on outer hip curve, waist indentation creating dramatic negative space against sheet"),
    ("Athletic Stretch Overhead", "Standing tall with both arms raised overhead grasping wrists, stretching ribcage and intercostal muscles upward, elongating the 24-inch waist to maximum definition, looking straight forward"),
    ("All-Fours Arched Spine", "Poised on hands and knees with deep arched lumbar curve, weight evenly balanced, gaze turned back over shoulder toward lens, athletic thigh tone and hip flare prominent"),
    ("Seated Forward Lean", "Seated on edge of minimalist low wooden bench, knees parted slightly, elbows resting on knees while leaning forward, collarbone depression deep, direct intimate gaze")
]

T2_ROUND_MICRO_ADJUSTS = [
    f"Round variation {r+1}: {desc}" for r, desc in enumerate([
        "spine held completely erect, narrow 24-inch waist drawn in, ribcage expanded",
        "torso leaning 10 degrees to the right, weight resting firmly on right hip, left waist curve deep",
        "shoulders pulled back, shoulder blades kissing together, clavicles prominent",
        "lumbar arch deepened 15 degrees, tilting pelvis forward and highlighting gluteal curve",
        "one knee drawn 2 inches higher, creating dramatic asymmetric S-curve through the torso",
        "relaxed forward slump of 5 degrees, softening abdominal wall and showing natural biological skin fold",
        "torso twisted 15 degrees at the waist toward camera while hips remain grounded",
        "head rolled back over shoulder, throat extended, arms hanging loose at sides",
        "weight shifted onto front leg, calf and thigh muscles taut with athletic definition",
        "arms raised slightly away from ribs, allowing light to illuminate the narrowest waist taper",
        "deep breath held in chest, expanding upper torso while stomach hollows naturally",
        "hips pushed back into deep lordosis curve, chest lowered parallel to floor",
        "spine elongated upward as if suspended, neck long and graceful, shoulders low",
        "torso leaning back against support, hands braced behind hips, chest thrust forward",
        "one arm reaching across torso to touch opposite hip, fingers grazing skin",
        "body coiled in low athletic tension, quadriceps flexed, weight on balls of feet",
        "full side profile of torso, showcasing the drastic drop from 38-inch hip to 24-inch waist",
        "torso angled 45 degrees, raking light catching the subtle vertical abdominal line",
        "relaxed natural slouch, natural soft-tissue flattening where thigh meets surface",
        "arching backward over bolster, head tipped back, arms flung outward in abandon",
        "torso turned sharply to face camera while lower body remains perpendicular",
        "pelvis tilted forward, weight on heels, quadriceps engaged, posture tall",
        "hands resting on lower abdomen, fingers pointing toward hips, waist contracted",
        "spine curved in graceful feline lateral flexion, one hip flared high",
        "chest turned into shadow while back and hip catch direct directional keylight",
        "leaning back on elbows, chest open to the ceiling, chin elevated",
        "knees parted 6 inches wider, deepening the pelvic contour and hip silhouette",
        "standing tall with weight evenly distributed on both feet, pure classical balance",
        "body twisted 30 degrees in dynamic torsion, highlighting oblique muscle definition",
        "seated tall with feet tucked beneath hips, spine straight as an arrow",
        "shoulders relaxed forward, hands draped between knees, thoughtful intimate repose",
        "arched spine with head turned 90 degrees to gaze directly into the camera lens",
        "one leg extended straight while other is bent, highlighting hamstring and gluteal separation",
        "arms folded behind lower back, pressing shoulders back and pushing bust forward",
        "final sovereign anatomical master posture: spine erect, hips flared, total physical mastery"
    ])
]

T2_DRAPES = [
    "completely nude, bare unadorned realskin with anatomical precision, zero drapery",
    "draped fine emerald-green silk sheet over one leg leaving torso and hips completely exposed",
    "sheer black micro-lace bralette with delicate high-waist silk thong accentuating hip flare",
    "minimalist black satin balconette bra and bare hips catching soft sidelight",
    "bare skin catching rim lighting, draped white crisp linen sheet pooling around floor",
    "unbuttoned oversized men's white poplin dress shirt sliding off both shoulders, completely open front",
    "sheer dark-smoke silk chiffon robe falling open down back and hips",
    "delicate gold filigree body chain draped diagonally from left shoulder across narrow waist to right hip",
    "completely nude, fine droplets of water glistening across shoulders, chest, and thighs",
    "draped heavy crimson velvet throw blanket covering bed while body remains unclothed above hips",
    "minimalist strappy black silk lingerie set with clean geometric lines",
    "open charcoal cashmere duster cardigan draped loosely over elbows, body bare beneath",
    "sheer ivory tulle fabric draped loosely across lap while torso stands tall and unclothed",
    "bare unclothed skin with fine silk cord loosely cinching the narrow waist",
    "delicate vintage black Chantilly lace slip dress unfastened and sliding down hips"
]

T2_BOUDOIRS = [
    "private architectural boudoir interior with warm oiled oak floorboards and raw concrete feature wall",
    "minimalist Haussmann-style Parisian master bedroom with floor-to-ceiling French windows and linen curtains",
    "intimate candlelit master suite with obsidian black satin sheets and warm ambient shadows",
    "sun-drenched morning loft with exposed brickwork, linen-strewn platform bed, and floor mirrors",
    "luxurious marble bathroom with freestanding soaking tub, steam mist, and polished chrome accents",
    "historic Saint-Germain atelier with herringbone parquet floors, antique easel, and soft skylight",
    "modern brutalist villa interior with monolithic granite fireplace and floor-to-ceiling glass patio doors",
    "secluded Mediterranean stone villa bedroom with whitewashed plaster walls and sea-breeze sheers",
    "moody twilight master salon with dark wainscoting, velvet chaise lounge, and soft floor lamps",
    "Japanese-inspired minimalist tatami suite with paper shoji screens casting geometric diffused light"
]

def build_tier2_poses():
    poses = []
    idx = 0
    for r in range(NUM_ROUNDS):
        for s in range(10):
            base_name, base_desc = T2_BASE_ARCHETYPES[s]
            light_name, light_desc = LIGHTING_RIGS[(r * 5 + s) % len(LIGHTING_RIGS)]
            cam_name, cam_desc = CAM_RIGS[(r * 4 + s) % len(CAM_RIGS)]
            drape = T2_DRAPES[(r + s * 3) % len(T2_DRAPES)]
            boudoir = T2_BOUDOIRS[(r * 2 + s) % len(T2_BOUDOIRS)]
            micro_adjust = T2_ROUND_MICRO_ADJUSTS[r % len(T2_ROUND_MICRO_ADJUSTS)]

            item = {
                "pose_index": idx,
                "round_number": r + 1,
                "slot_in_tier": s + 1,
                "global_slot_id": 15 + s,
                "tier": "T2",
                "name": f"T2_S{s+1:02d}_R{r+1:02d} ({base_name})",
                "framing": "full-body" if s in [2, 3, 7, 8] else "medium-full",
                "pose": f"Full body or medium shot capturing complete anatomical proportions. {base_desc}. {micro_adjust}",
                "expression": "confident, sovereign direct gaze with subtle knowing smirk and relaxed facial composure",
                "attire": drape,
                "env": f"inside {boudoir}",
                "rig": f"{cam_name} | {light_name}",
                "lighting": light_desc,
                "optics": cam_desc,
                "physics": "realskin, authentic biological micro-textures, warm subcutaneous dermal scattering, natural soft-tissue biomechanics, and zero plastic smoothing"
            }
            poses.append(item)
            idx += 1
    return poses

# ==============================================================================
# TIER 3 ARCHETYPES & ROUND ADJUSTMENTS (15 SLOTS x 35 ROUNDS = 525 POSES)
# ==============================================================================

T3_BASE_ARCHETYPES = [
    ("Red Carpet Stride & Cape Turn", "Dynamic full-length shot mid-stride, sweeping gown cape or coat trailing behind with realistic aerodynamic flare, head turned sharp 30 degrees toward camera"),
    ("Runway Pause Weight-Shift", "Full-length fashion pause at the edge of the frame, weight locked onto back foot, one hand on hip, coat held open to reveal silhouette beneath"),
    ("Leaning Against Brutalist Column", "Three-quarter fashion stance leaning casually with shoulder blades against monolithic concrete column, arms crossed loosely, commanding gaze"),
    ("Seated High-Fashion Chaise", "Perched elegantly on the edge of a mid-century designer velvet chaise, long legs crossed at ankles, spine straight, fingers relaxed in lap"),
    ("Dynamic Jacket Slip-Off", "Caught mid-motion casually slipping tailored designer jacket off right shoulder, left hand in trouser pocket, intense high-fashion eye contact"),
    ("Hands Deep in Cargo Pockets", "Relaxed street-luxe stance with thumbs hooked in low-slung utility pockets, shoulders rolled back, feet planted shoulder-width apart"),
    ("Over-the-Shoulder Trench Stare", "Walking away from camera, paused in mid-step with sharp turn of head looking back over collar, trench belt trailing"),
    ("Ascending Stone Steps Turn", "Body oriented up wide architectural steps, torso twisted back 90 degrees to face camera, garment drape cascading down stairs"),
    ("Seated Cross-Legged on Cube", "Sitting atop minimalist gallery plinth with knees drawn close, high-heeled boots resting on edge, hands clasped around knee"),
    ("Arms-Spread Fabric Flare", "Dynamic symmetrical stance with both arms extended out to sides, lifting fabric wings of gown or duster to display silhouette and cut"),
    ("Crouching Streetwear Stance", "Low athletic crouch on one knee, other leg extended out, sneakers or boots planted firm, resting forearm on upright knee"),
    ("Wind-Blown Stride Forward", "Direct forward stride into heavy wind, coat billowing out behind, curls blown back from temples, fearless direct gaze"),
    ("One Foot Raised on Ledge", "Standing with left foot rested atop a low stone curb or ledge, leaning forward with forearm on thigh, urban high-fashion posture"),
    ("Leaning Back on Gallery Rail", "Resting lower back against museum guard rail, head tilted back slightly in relaxed contemplation, arms draped behind"),
    ("Mid-Pivot 180-Degree Whirl", "Dynamic 180-degree pivot caught in razor freeze-frame, coat hem and curly ringlets caught in rotational inertia, eyes fixed on lens")
]

T3_ROUND_MICRO_ADJUSTS = [
    f"Round variation {r+1}: {desc}" for r, desc in enumerate([
        "mid-stride forward, coat hem swinging 20 degrees to the right with dynamic inertia",
        "weight paused on rear foot, hands hooked into belt, garment draped cleanly",
        "leaning back against architectural pillar, jacket unbuttoned and parted wide",
        "seated cross-legged on high stool, fabric pooling gracefully onto floor",
        "right hand grasping lapel mid-adjustment, head turned sharp to camera",
        "walking away at 45-degree angle, look-back glance over upturned collar",
        "both hands thrust deep in coat pockets, elbows flared, commanding stance",
        "dynamic 180-degree pivot, gown skirt flaring in full circular motion blur",
        "standing with feet apart, one hand on hip pushing fabric to accentuate waistline",
        "perched on balustrade, legs dangling, jacket draped over shoulders like a cape",
        "ascending staircase mid-step, fabric trailing two steps below with realistic weight",
        "sheltering under awning, pulling coat tight across chest against wind",
        "descending wide stairs with regal measured pace, chin held high",
        "arms crossed over chest, fingers gripping fabric of sleeves, fearless gaze",
        "walking straight toward camera with long purposeful runway stride",
        "paused at doorway, one hand resting flat against frame, silhouette framed",
        "seated on marble floor with legs swept to side, fabric fanning around",
        "slipping trench coat off left shoulder, revealing bare collarbone beneath",
        "standing in heavy crosswind, coat and 3B/3C ringlets blowing horizontally",
        "holding lapels together with single hand at throat, dramatic high-fashion poise",
        "leaning forward over parapet, fabric billowing out behind in atmospheric wind",
        "stepping over puddle with agile grace, coat lifting off ground",
        "sitting backwards on designer chair, arms draped over back, relaxed luxury",
        "walking with hands in trousers pockets, trench belt trailing untied",
        "standing tall with arms extended outward, displaying geometric silhouette of garment",
        "crouching low in dynamic street pose, one knee down, coat pooling on pavement",
        "head tilted back laughing quietly, hand resting lightly on collarbone",
        "walking away into twilight, looking back over left shoulder with intense glance",
        "leaning against vintage streetlamp, coat open to reveal tailored silhouette",
        "standing contrapposto with one foot forward, displaying footwear detail",
        "adjusting cufflink on sleeve with focused gaze, editorial micro-moment",
        "pacing forward with coat draped over one shoulder like a sovereign mantle",
        "glancing down at pavement mid-stride, atmospheric high-fashion melancholy",
        "pausing under glowing neon sign, fabric catching vibrant color reflections",
        "final sovereign couture stride: unstoppable momentum, impeccable textile elegance"
    ])
]

def build_tier3_poses(wardrobe_vault, scene_vault):
    poses = []
    idx = 0
    w_cats = list(wardrobe_vault.keys())
    s_cats = list(scene_vault.keys())

    for r in range(NUM_ROUNDS):
        for s in range(15):
            base_name, base_desc = T3_BASE_ARCHETYPES[s]
            light_name, light_desc = LIGHTING_RIGS[(r * 3 + s * 2) % len(LIGHTING_RIGS)]
            cam_name, cam_desc = CAM_RIGS[(r * 5 + s) % len(CAM_RIGS)]
            micro_adjust = T3_ROUND_MICRO_ADJUSTS[r % len(T3_ROUND_MICRO_ADJUSTS)]

            w_cat = w_cats[(r + s) % len(w_cats)]
            w_list = wardrobe_vault[w_cat]
            attire = w_list[(r * 3 + s * 5) % len(w_list)]

            s_cat = s_cats[(r + s * 2) % len(s_cats)]
            s_list = scene_vault[s_cat]
            env = s_list[(r * 2 + s * 3) % len(s_list)]

            item = {
                "pose_index": idx,
                "round_number": r + 1,
                "slot_in_tier": s + 1,
                "global_slot_id": 25 + s,
                "tier": "T3",
                "name": f"T3_S{s+1:02d}_R{r+1:02d} ({base_name})",
                "framing": "full-body" if s in [0, 1, 3, 7, 11, 14] else "three-quarters",
                "pose": f"Dynamic high-fashion editorial pose. {base_desc}. {micro_adjust}",
                "expression": "regal high-fashion editorial focus, calm sovereign gaze with relaxed naturally contoured satin lips",
                "attire": attire,
                "env": f"standing {env}",
                "rig": f"{cam_name} | {light_name}",
                "lighting": light_desc,
                "optics": cam_desc,
                "physics": "heavy fabric drapery in fluid motion with authentic micro-creasing, realistic textile weight, and crisp ringlet inertia"
            }
            poses.append(item)
            idx += 1
    return poses

# ==============================================================================
# TIER 4 ARCHETYPES & ROUND ADJUSTMENTS (10 SLOTS x 35 ROUNDS = 350 POSES)
# ==============================================================================

T4_BASE_ARCHETYPES = [
    ("Dynamic Walking Forward", "Full body shot head-to-toe capturing complete 3D spatial perspective. Walking forward in confident mid-stride, feet planted on ground, coat and hair swaying with realistic inertia"),
    ("Back View Ringlet Volume", "Full-length rear shot walking away into the environment, showcasing voluminous 3B/3C indigo curls cascading to mid-back with authentic physics, complete footwear visible"),
    ("Walk Away Look Back", "Walking away from camera into the 3D scene, pausing mid-step to glance back 120 degrees over shoulder, creating spatial tension between foreground and background"),
    ("Dynamic Feline Crouch", "Full-length athletic crouch low to the pavement, one hand touching the cobblestones for balance, eyes locked onto lens with predatory poise"),
    ("Bird's Eye Overhead Spatial", "High-angle bird's eye perspective looking down from 15 feet above, full body foreshortening, boots and shadow cast across paving stones"),
    ("Worm's Eye Upward Perspective", "Dramatic ground-level worm's eye perspective looking up from ankle height, elongated monumental silhouette towering into the sky"),
    ("Full Contrapposto Standing", "Head-to-toe full standing contrapposto in the open environment, clear separation between body and background architecture"),
    ("Knees Drawn to Chest on Curb", "Sitting on Parisian granite curb with knees drawn up, heels on the asphalt, arms wrapped around knees, full footwear and ground contact visible"),
    ("Mid-Motion Dynamic Turn", "Full-body sudden 90-degree turn caught in razor focus, jacket lapels and curl ringlets flaring with kinetic motion blur on periphery"),
    ("Floor Reclining Horizon", "Full-length reclining on an outdoor terrace floor, propped up on one elbow, body stretching across the full horizontal frame from feet to head")
]

T4_ROUND_MICRO_ADJUSTS = [
    f"Round variation {r+1}: {desc}" for r, desc in enumerate([
        "walking forward mid-stride on wet cobblestones, reflections glistening beneath boots",
        "walking away into deep urban background, head turned back 90 degrees to camera",
        "standing at vanishing point of long colonnade, strong linear perspective depth",
        "leaning against stone balustrade overlooking expansive twilight Parisian panorama",
        "crouching low on pavement, camera placed at ankle level looking steeply upward",
        "descending curved metro entrance stairs, overhead arch framing the composition",
        "standing beneath glowing streetlamp, deep shadow cast long across the street",
        "sheltering beneath outdoor café awning while rain pours down in foreground",
        "striding across wide pedestrian bridge over the Seine, river flowing below",
        "standing beside vintage sports car, body reflected in polished dark metallic finish",
        "seated on edge of dry stone fountain basin, environment receding deep behind",
        "walking past illuminated storefront windows, double reflections in the glass",
        "leaning back on wrought-iron balcony railing with city rooftops stretching to horizon",
        "running lightly down cobblestone incline, dynamic kinetic blur in hem and hair",
        "standing centered inside Gothic architectural archway, perfect geometric depth",
        "stepping off curb onto street, camera capturing full head-to-toe spatial interaction",
        "standing on rooftop terrace at sunset, wind whipping coat against skyline",
        "seated on café chair on sidewalk, legs crossed, coffee cup on zinc table beside",
        "walking through misty alleyway, streetlamp light cones creating volumetric haze",
        "standing on railway platform as train headlights illuminate silhouette from behind",
        "leaning against brutalist concrete overpass, dramatic scale contrast between figure and architecture",
        "stepping out from dark alley into brightly lit square, strong spatial revelation",
        "standing in center of cobblestone intersection, four streets receding in all directions",
        "sitting on stone steps of monumental building, towering columns rising overhead",
        "walking alongside reflective glass modern building, full-length mirror duplicate in glass",
        "poised on pedestrian crossing, traffic light casting ambient red-green glow",
        "standing inside cavernous industrial warehouse, shafts of light cutting through dusty air",
        "walking along river embankment path, water reflections shimmering on jaw and jacket",
        "paused on iron spiral fire escape staircase, complex lattice shadows cast across body",
        "stepping into vintage elevator with brass accordion gate, intimate spatial framing",
        "standing on foggy bridge over Seine, Eiffel tower silhouette faint in misty distance",
        "walking forward through doorway, threshold creating natural multi-layered frame",
        "leaning against outdoor bistro zinc counter, Parisian street life blurred in background",
        "striding through illuminated courtyard at night, cobblestone texture tack-sharp in foreground",
        "final master spatial environment: complete 3D depth, monumental scale, authentic Parisian immersion"
    ])
]

def build_tier4_poses(wardrobe_vault, scene_vault):
    poses = []
    idx = 0
    w_cats = list(wardrobe_vault.keys())
    s_cats = list(scene_vault.keys())

    for r in range(NUM_ROUNDS):
        for s in range(10):
            base_name, base_desc = T4_BASE_ARCHETYPES[s]
            light_name, light_desc = LIGHTING_RIGS[(r * 4 + s * 3) % len(LIGHTING_RIGS)]
            cam_name, cam_desc = CAM_RIGS[(r * 2 + s * 4) % len(CAM_RIGS)]
            micro_adjust = T4_ROUND_MICRO_ADJUSTS[r % len(T4_ROUND_MICRO_ADJUSTS)]

            w_cat = w_cats[(r * 2 + s) % len(w_cats)]
            w_list = wardrobe_vault[w_cat]
            attire = w_list[(r * 4 + s * 2) % len(w_list)]

            s_cat = s_cats[(r * 3 + s) % len(s_cats)]
            s_list = scene_vault[s_cat]
            env = s_list[(r * 5 + s) % len(s_list)]

            item = {
                "pose_index": idx,
                "round_number": r + 1,
                "slot_in_tier": s + 1,
                "global_slot_id": 40 + s,
                "tier": "T4",
                "name": f"T4_S{s+1:02d}_R{r+1:02d} ({base_name})",
                "framing": "full-body",
                "pose": f"Full body shot from head to toe capturing complete 3D spatial perspective. {base_desc}. {micro_adjust}",
                "expression": "calm dominant analytical gaze looking forward into the open environment",
                "attire": attire,
                "env": f"situated {env}",
                "rig": f"{cam_name} | {light_name}",
                "lighting": light_desc,
                "optics": cam_desc,
                "physics": "realskin, full-body gravitational grounding, crisp footwear interaction with surface, and deep 3D environmental occlusion"
            }
            poses.append(item)
            idx += 1
    return poses

# ==============================================================================
# TIER 5 ARCHETYPES & ROUND ADJUSTMENTS (15 SLOTS x 35 ROUNDS = 525 POSES)
# ==============================================================================

T5_BASE_ARCHETYPES = [
    ("Kneeling Bondage Arch", "Kneeling tall on silk sheets with knees parted wide and hips pushed forward, hands resting on outer thighs, chest thrust forward showcasing defined ribcage and narrow 24-inch waist with a deep lumbar arch"),
    ("Arched Torso Leather Cincher", "Standing arched back against a dark wooden partition, hips tilted forward, hands gripping waist cincher straps, stomach hollowed into dramatic hourglass contour"),
    ("Reclining Thigh Spread Boudoir", "Reclining back on velvet bolster with knees bent and spread wide, head tilted back over bolster edge with neck elongated, hands resting beside hips on sheets"),
    ("Prone Lumbar Arch Presentation", "Lying prone on stomach, chest elevated on elbows, deep lumbar spine arch raising rounded gluteal contours, looking back over shoulder with sultry direct glance"),
    ("Standing Wall Arch Restraint", "Standing facing a textured concrete wall, chest pressed lightly against wall, arms raised overhead with wrists together, back arched to highlight hip curve and waist taper"),
    ("Lotus Floor Splay Harness", "Seated on floor with soles of bare feet touching and knees splayed wide, spine erect, fingers grazing inner thighs, chest open and proud"),
    ("Side-Lying Seductive Hip Flare", "Lying on right side with left knee pulled high toward shoulder, hand tracing outer gluteal contour, maximum hourglass flare emphasized"),
    ("Bedpost Seductive Rear Arch", "Standing grasping antique carved bedpost with both hands, torso leaned forward while hips push back into deep arch, glancing back over shoulder"),
    ("Tall Kneeling Chest Thrust", "Kneeling upright with knees shoulder-width apart, arms drawn back behind torso with hands resting on heels, chest thrust proudly forward in full elongation"),
    ("Arched All-Fours Cat Arch", "Positioned on hands and knees with profound feline lumbar curve, head turned toward camera with biting lower lip, authentic soft-tissue compression"),
    ("Straddling Chair Reverse Arch", "Seated straddling a sleek modern chair backwards, chest leaning against chair back, arms folded over top, hips flared naturally over seat edge"),
    ("Pelvic Elevation Velvet Bolster", "Lying supine on back with pelvis elevated atop a firm velvet bolster, knees bent and parted, ribcage and narrow waist contoured in dramatic relief"),
    ("Standing Rear Arch Glance", "Full standing rear view with hips cocked to right, right hand resting on hip, looking back over shoulder with smoky eye contact and arched spine"),
    ("Kneeling Diamond Harness Present", "Kneeling on one knee while other leg extends outward, hands resting on hips, torso held high with uninhibited proud sensual posture"),
    ("Floor Splay Supine Stretch", "Lying completely flat on back with arms stretched overhead along floor, one leg straight and one leg bent out to side, stretching torso to full length")
]

T5_ROUND_MICRO_ADJUSTS = [
    f"Round variation {r+1}: {desc}" for r, desc in enumerate([
        "knees parted wide on silk mattress, spine arched back 20 degrees, hands gripping outer thighs",
        "standing pressed against timber partition, lumbar spine arched deeply, hips tilted forward",
        "lying back over velvet bolster, head tipped back over edge, chest open and arched",
        "on hands and knees with deep arched lumbar curve, gaze turned back over shoulder",
        "standing tall with hands clasped behind neck, elbows high, ribcage drawn upward",
        "lying supine on sheets with one knee bent out to side, fingers trailing down inner thigh",
        "straddling chair backwards, chest leaning into chair back, hips flared over seat edge",
        "seated on heels, spine upright, hands resting on lower abdomen, direct intense gaze",
        "lying on right side, left leg lifted 45 degrees, hand tracing outer gluteal contour",
        "standing rear view with dramatic hip cock to right, glancing back with smoky smoldering eyes",
        "on all-fours with chest dropped low to mattress, hips raised high, head turned to lens",
        "lying on back with pelvis elevated on cushion, knees parted wide, stomach hollowed",
        "kneeling upright, arms drawn back behind body, chest thrust forward in proud sensuality",
        "standing facing wall, hands braced flat at shoulder height, back arched into deep curve",
        "seated with legs splayed in wide V on floor, leaning forward on hands between thighs",
        "reclining on chaise lounge, head draped back over armrest, one leg trailing to floor",
        "standing turned three-quarters away, pulling leather strap taut across bare hip",
        "lying prone with chin resting on crossed forearms, gluteal arch prominent",
        "kneeling with one knee up, foot planted flat, forearm resting across upright knee",
        "arched backward from kneeling position until fingertips touch heels behind",
        "lying on left side, body curled in seductive S-curve, biting lower lip",
        "standing tall with arms stretched overhead, body elongated in pure sensual power",
        "seated on edge of bed, knees pulled wide apart, hands gripping mattress edge",
        "prone on sheets, legs crossed at ankles and raised in air, head propped on hand",
        "standing with back to mirror, double sensual reflection of bare hourglass contours",
        "kneeling with hips pushed forward, hands resting on collarbones, chest breathing deep",
        "lying supine with arms pinned overhead, hips tilted upward catching rim light",
        "sitting cross-legged, leaning forward until chest nearly touches floor, gaze up at lens",
        "standing contrapposto, hand resting on bare hip bone, finger hooked in strap",
        "on all-fours, one leg extended straight back in air, creating long sensual body line",
        "reclining back on pillows, hands tangled in voluminous black curls, eyes half-closed",
        "standing tall in profile, deep lumbar curvature showcased in razor-sharp relief",
        "kneeling tall on bed, arching backward with head tilted back in abandoned ecstasy",
        "lying on stomach, looking back over shoulder with sultry half-smirk beside lip beauty mark",
        "final explicit masterwork: uninhibited sensual sovereign perfection, breathtaking anatomical biomechanics"
    ])
]

T5_ATTIRES = [
    "wearing intricate crimson strappy leather bondage harness with silver O-rings knotted tightly around bare chest, ribcage, and hips",
    "wearing sheer black micro-mesh bodysuit with plunging open front and high-cut leg openings",
    "wearing black patent leather waist cincher with criss-cross lacing, body otherwise unclothed",
    "completely nude, uninhibited bare realskin with unblemished Mediterranean olive tone",
    "wearing delicate silver chainmail harness draped across bare breasts and narrow waist",
    "wearing sheer emerald lace quarter-cup bra and matching micro-strappy thong",
    "wearing unlined black silk satin balconette with sheer mesh panels and bare hips",
    "wearing wet-look black latex thigh-high stockings with garter straps and bare torso",
    "wearing draped sheer black chiffon wrap falling off shoulders, open to the navel",
    "wearing minimalist gold choker and thin leather strap harness crossing bare chest",
    "wearing sheer white silk gauze robe open and pooling on sheets around hips",
    "wearing provocative scarlet satin open-cup corset with steel boning and bare thighs",
    "wearing obsidian leather collar with delicate chain lead draped over bare collarbone",
    "wearing sheer black fishnet long-sleeve crop top leaving chest and waist visible beneath",
    "wearing luxurious draped purple velvet kimono sliding off bare hips"
]

T5_ENVS = [
    "inside private candlelit Parisian loft with exposed stone walls and deep chiaroscuro shadows",
    "inside minimalist luxury penthouse master suite with floor-to-ceiling glass overlooking twilight city lights",
    "inside secluded French countryside chateau bedroom with antique mahogany canopy bed and silk sheets",
    "inside contemporary brutalist concrete villa with low platform bed and crackling granite fireplace",
    "inside private mirrored boudoir salon with velvet floor pillows and deep crimson velvet drapery",
    "inside sunlit Mediterranean villa bedroom with white stucco walls, terracotta tiles, and billowing sheers",
    "inside moody vintage Parisian atelier with antique chaise lounge, ornate gilded mirrors, and soft amber lamps",
    "inside industrial loft with polished dark concrete floors, leather chesterfield sofa, and tall steel-framed windows",
    "inside private luxury spa sanctuary with dark slate walls, steaming cedar soaking tub, and candlelit alcoves",
    "inside opulent baroque suite with polished parquet de Versailles, gold leaf moldings, and dark damask walls"
]

def build_tier5_poses():
    poses = []
    idx = 0
    for r in range(NUM_ROUNDS):
        for s in range(15):
            base_name, base_desc = T5_BASE_ARCHETYPES[s]
            light_name, light_desc = LIGHTING_RIGS[(r * 6 + s) % len(LIGHTING_RIGS)]
            cam_name, cam_desc = CAM_RIGS[(r * 3 + s * 2) % len(CAM_RIGS)]
            attire = T5_ATTIRES[(r + s * 2) % len(T5_ATTIRES)]
            env = T5_ENVS[(r * 2 + s) % len(T5_ENVS)]
            micro_adjust = T5_ROUND_MICRO_ADJUSTS[r % len(T5_ROUND_MICRO_ADJUSTS)]

            item = {
                "pose_index": idx,
                "archetype_block": r,
                "round_number": r + 1,
                "slot_in_block": s,
                "slot_in_tier": s + 1,
                "global_slot_id": 50 + s,
                "tier": "T5",
                "name": f"T5_S{s+1:02d}_R{r+1:02d} ({base_name})",
                "framing": "medium" if s in [0, 1, 8, 10, 13] else "full-body",
                "pose": f"Uninhibited explicit full or medium shot capturing raw sensual anatomy and provocative framing. {base_desc}. {micro_adjust}",
                "expression": "raw, uninhibited expression of defiant pleasure with bitten lower lip and intense focused gaze, clean untreated eyelids",
                "attire": attire,
                "env": env,
                "physics": "realskin, natural neutral-olive Mediterranean skin with authentic biological micro-pores, natural epidermal texture, soft subcutaneous dermal warmth, and tactile material tension",
                "rig": f"{cam_name} | {light_name}",
                "lighting": light_desc,
                "optics": cam_desc
            }
            poses.append(item)
            idx += 1
    return poses

# ==============================================================================
# MAIN SYNTHESIZER
# ==============================================================================

def main():
    print("[*] Loading existing vaults for reference...")
    wardrobe_path = DATA_DIR / "wardrobe_vault.json"
    scene_path = DATA_DIR / "scene_vault.json"

    with open(wardrobe_path, "r", encoding="utf-8") as f:
        wardrobe_vault = json.load(f)
    with open(scene_path, "r", encoding="utf-8") as f:
        scene_vault = json.load(f)

    print(f"[*] Synthesizing {NUM_ROUNDS} rounds across all 5 tiers...")
    t1_poses = build_tier1_poses()
    t2_poses = build_tier2_poses()
    t3_poses = build_tier3_poses(wardrobe_vault, scene_vault)
    t4_poses = build_tier4_poses(wardrobe_vault, scene_vault)
    t5_poses = build_tier5_poses()

    print(f"    Tier 1 (Portraits): {len(t1_poses)} unique poses (15 slots x {NUM_ROUNDS} rounds)")
    print(f"    Tier 2 (Anatomy)  : {len(t2_poses)} unique poses (10 slots x {NUM_ROUNDS} rounds)")
    print(f"    Tier 3 (Wardrobe) : {len(t3_poses)} unique poses (15 slots x {NUM_ROUNDS} rounds)")
    print(f"    Tier 4 (Spatial)  : {len(t4_poses)} unique poses (10 slots x {NUM_ROUNDS} rounds)")
    print(f"    Tier 5 (Explicit) : {len(t5_poses)} unique poses (15 slots x {NUM_ROUNDS} rounds)")
    total = len(t1_poses) + len(t2_poses) + len(t3_poses) + len(t4_poses) + len(t5_poses)
    print(f"[+] Total Uniquely Authored Physical Poses: {total} poses!")

    master_vault = {
        "_description": "Vespera ZIT v2.0 Master Matrix: 2,275 uniquely authored, non-repeating poses across 35 rounds and 5 tiers.",
        "rounds_supported": NUM_ROUNDS,
        "total_poses": total,
        "tier1": t1_poses,
        "tier2": t2_poses,
        "tier3": t3_poses,
        "tier4": t4_poses,
        "tier5": t5_poses
    }

    out_path = DATA_DIR / "zit_matrix_poses_2275.json"
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(master_vault, f, indent=2)
    print(f"[+] Master vault written to: {out_path}")

    # Also write standalone tier files for ultra-fast granular loading
    (DATA_DIR / "zit_t1_poses_525.json").write_text(json.dumps(t1_poses, indent=2), encoding="utf-8")
    (DATA_DIR / "zit_t2_poses_350.json").write_text(json.dumps(t2_poses, indent=2), encoding="utf-8")
    (DATA_DIR / "zit_t3_poses_525.json").write_text(json.dumps(t3_poses, indent=2), encoding="utf-8")
    (DATA_DIR / "zit_t4_poses_350.json").write_text(json.dumps(t4_poses, indent=2), encoding="utf-8")
    (DATA_DIR / "zit_t5_poses_525.json").write_text(json.dumps(t5_poses, indent=2), encoding="utf-8")
    print("[+] Granular tier pose vaults written successfully.")

if __name__ == "__main__":
    main()
