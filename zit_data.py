"""
File    : zit_data.py
Purpose : High-Fidelity Data Vault with Biometrically Locked Facial Anchors for Vespera ZIT Suite.
"""

DEFAULT_VESPERA_PROMPT_PREFIX = (
    "Amateur raw photography, unretouched, zero makeup, visible skin micro-pores, natural asymmetry. "
    "vespera woman, curvaceous hourglass figure, wide hips, defined narrow waist, soft feminine curves, voluptuous silhouette, (full voluptuous D-cup bust:1.1), "
    "a 5'5\" French woman of French-Levantine and Mediterranean heritage. "
    "Distinctive facial bone structure with full sensual cheeks, a soft youthful heart-oval facial contour, high sculpted cheekbones, and a cute refined soft-tapered button nose with a delicate bridge. "
    "Deep-set captivating almond-shaped hazel-green eyes with amber-gold flecks and a positive canthal tilt, framed by clean bare natural eyelids and arched dark-natural eyebrows. "
    "full soft bare natural lips with a defined philtrum and sharp cupid's bow, natural white teeth, and an exact 1mm beauty mark positioned just above the left corner of her upper lip. "
    "Luminous natural neutral-olive Mediterranean skin with authentic biological micro-pore texture, soft subcutaneous dermal warmth, and a dewy specular sheen. "
    "Heavy, tousled 3B/3C spiral ringlet curls in jet-black interwoven with vibrant electric indigo highlights, cascading mid-back framing her jaw and collarbones with no bangs. "
    "Athletic hourglass silhouette with a narrow 24-inch waist, 38-inch flared hips (0.66 waist-to-hip ratio), and thick 30-inch muscular thighs."
)

VESPERA_VARIATIONS = [
    (
        "vespera woman, curvaceous hourglass figure, wide hips, defined narrow waist, soft feminine curves, voluptuous silhouette, (full voluptuous D-cup bust:1.1), "
        "A hyper-realistic photographic capture of Vespera, a 5'5\" French woman of French-Levantine and Mediterranean descent. "
        "Full sensual cheeks, a cute refined soft-tapered button nose with delicate bridge, soft heart-oval jawline contour, sculpted cheekbones. "
        "Deep-set almond hazel-green eyes with amber-gold striations and clean bare natural eyelids. "
        "soft bare natural lips with defined cupid's bow, 1mm mole above left upper lip corner, radiant olive skin with natural epidermal pores. "
        "Voluminous 3B/3C jet-black spiral ringlets with electric indigo highlights falling to mid-back, narrow 24-inch waist, flared 38-inch hips, thick 30-inch muscular thighs."
    ),
    (
        "vespera woman, curvaceous hourglass figure, wide hips, defined narrow waist, soft feminine curves, voluptuous silhouette, (full voluptuous D-cup bust:1.1), "
        "A 35mm raw cinematic still of Vespera, a 5'5\" French woman with authentic Levantine and Mediterranean facial architecture and Mediterranean olive complexion. "
        "High sculpted cheekbones with full youthful cheeks, cute refined button-tapered nose, soft jawline contour. "
        "Almond hazel-green eyes with amber flecks and natural untreated lash line, defined soft bare natural lips with sharp cupid's bow, 1mm beauty mark at left lip corner. "
        "Authentic natural biological skin texture with dewy specular highlights. Heavy tousled jet-black 3B/3C curls with indigo strands framing face, athletic 0.66 waist-to-hip hourglass proportions."
    ),
    (
        "vespera woman, curvaceous hourglass figure, wide hips, defined narrow waist, soft feminine curves, voluptuous silhouette, (full voluptuous D-cup bust:1.1), "
        "An editorial high-fashion photographic capture of Vespera, a 5'5\" French woman with distinctive Levantine and Mediterranean bone structure. "
        "High sculpted cheekbones, cute refined button-tapered nose, full sensual cheeks, deep-set hazel-green eyes with positive canthal tilt and winged liner. "
        "full soft bare natural lips, 1mm upper left beauty mark, luminous olive skin with subsurface dermal warmth and micro-perspiration sheen. "
        "Dense springy jet-black 3B/3C spiral curls with electric indigo highlights cascading past shoulders, narrow 24-inch waist and thick 30-inch muscular thighs."
    )
]

# Dedicated micro-prompt blueprint for FaceDetailer
VESPERA_FACE_MICROPACK = (
    "realskin, high-fidelity macro 8k photographic portrait of Vespera, authentic Levantine and Mediterranean facial structure, "
    "cute refined soft-tapered button nose with delicate bridge, full sensual cheeks and soft youthful jaw contour, high cheekbones, deep-set almond hazel-green eyes with amber-gold flecks, "
    "clean bare natural eyelids, defined soft bare natural lips with cupid's bow, 1mm beauty mark near left corner of upper lip, "
    "natural clean white teeth, authentic epidermal skin pores, subsurface dermal scattering, "
    "3B/3C jet-black and electric indigo curls framing face and jawline"
)

HAIR_CONFLICTS = [
    r'\bblonde(?:\s+hair)?\b', r'\bblond(?:\s+hair)?\b', r'\bbrown\s+hair\b', r'\bred\s+hair\b',
    r'\bblack\s+hair\b', r'\bwhite\s+hair\b', r'\bsilver\s+hair\b', r'\bpink\s+hair\b',
    r'\bblue\s+hair\b', r'\bgreen\s+hair\b', r'\bpurple\s+hair\b', r'\bgolden\s+hair\b',
    r'\bshort\s+hair\b', r'\blong\s+hair\b', r'\bstraight\s+hair\b', r'\bcurly\s+hair\b',
    r'\bwavy\s+hair\b', r'\bponytail\b', r'\bpigtails\b', r'\bbraids?\b', r'\bbob\s+cut\b',
    r'\bbangs\b', r'\btwintails\b'
]

EYE_CONFLICTS = [
    r'\bblue\s+eyes?\b', r'\bgreen\s+eyes?\b', r'\bbrown\s+eyes?\b', r'\bhazel\s+eyes?\b',
    r'\bred\s+eyes?\b', r'\bamber\s+eyes?\b', r'\byellow\s+eyes?\b', r'\bblack\s+eyes?\b',
    r'\bgrey\s+eyes?\b', r'\bgray\s+eyes?\b', r'\bpurple\s+eyes?\b', r'\bdark\s+eyes?\b'
]

BODY_SUBJECT_CONFLICTS = [
    r'\b1girl\b', r'\b1woman\b', r'\b1female\b', r'\bsolo\b', r'\ba\s+girl\b', r'\ba\s+woman\b',
    r'\bflat\s+chest\b', r'\bsmall\s+breasts?\b', r'\blarge\s+breasts?\b', r'\bhuge\s+breasts?\b',
    r'\bpetite\b', r'\bslim\b', r'\bchubby\b', r'\btall\b', r'\bshort\s+stature\b',
    r'\bfemale\b', r'\bwoman\b', r'\bgirl\b'
]

DIRECTOR_RIG_CONFIGS = {
    "Denis Villeneuve (Alexa 65 Anamorphic 50mm)": {
        "director": "cinematography inspired by Denis Villeneuve and Greig Fraser",
        "camera": "shot on Arri Alexa 65 Large Format with Ultra Vista Anamorphic 50mm lens at f/2.0, signature oval bokeh, horizontal streak flare, vast spatial compression",
        "lighting": "soft diffused volumetric light shafts, neutral rim lighting, balanced ambient illumination",
        "lut": "pristine cinematic 65mm master grade with neutral shadow density, high dynamic range, and clean color separation"
    },
    "Roger Deakins (Arri LF 32mm Tungsten)": {
        "director": "cinematography in the masterclass style of Roger Deakins",
        "camera": "shot on Arri Alexa Mini LF with Zeiss Master Prime 32mm lens at f/1.8, razor-sharp subject isolation, natural human eye perspective, subtle micro-contrast",
        "lighting": "single high-contrast warm tungsten key light from window side, soft ambient bounce fill, realistic shadow falloff",
        "lut": "organic film-print emulation LUT with authentic Kodachrome color response, deep neutral blacks, and natural luminous skin highlights"
    },
    "Wong Kar-Wai (Cooke 40mm f/1.4 Neon)": {
        "director": "cinematography in the legendary style of Wong Kar-wai and Christopher Doyle",
        "camera": "shot on 35mm Arriflex 535 with vintage Cooke Speed Panchro 40mm lens at f/1.4, distinctive warm lens flare, creamy edge falloff, tactile halation",
        "lighting": "moody neon practicals, vibrant emerald green and amber street reflections, dramatic color bleed, atmospheric haze",
        "lut": "In the Mood for Love vintage celluloid color grade, lush saturated reds, deep atmospheric cyan shadows, high-temperature tungsten warmth"
    },
    "David Fincher (Red 8K Leica 27mm Monochromatic)": {
        "director": "cinematography in the meticulous clinical style of David Fincher and Jeff Cronenweth",
        "camera": "shot on Red V-Raptor XL 8K VV with Leica Summilux-C 27mm lens at f/2.2, hyper-precise edge-to-edge optical resolution, zero chromatic aberration",
        "lighting": "surgical low-key side lighting with precise softbox grids, cool cyan edge light, strict tonal separation",
        "lut": "cold desaturated corporate thriller color grade with signature green-yellow tint in midtones and deep pitch-black shadows"
    },
    "Helmut Newton (Hasselblad 80mm B&W High-Fashion)": {
        "director": "high-fashion erotic editorial photography in the iconic style of Helmut Newton and Guy Bourdin",
        "camera": "shot on medium-format Hasselblad 503CW with Carl Zeiss Planar 80mm f/2.8 lens on Ilford Pan F Plus 50 black-and-white film stock",
        "lighting": "hard directional direct flash with crisp defined drop shadows, high-contrast specular sheen on skin and leather, theatrical rim lighting",
        "lut": "timeless black and white high-contrast silver gelatin print grade with deep ink blacks, radiant metallic speculars, and sculpted tonal midtones"
    },
    "Ridley Scott (Panavision 50mm f/1.4 Anamorphic)": {
        "director": "cinematography in the legendary style of Ridley Scott and Jordan Cronenweth",
        "camera": "shot on 35mm Panavision Panaflex with C-Series 50mm Anamorphic lens at f/1.4, distinct cyan-blue horizontal streak flare and cylindrical optical falloff",
        "lighting": "high-contrast neon noir split lighting with moving Venetian blind beam projections and dense atmospheric smoke haze",
        "lut": "Technicolor neo-noir LUT with deep cyan shadow fill, glowing magenta accents, and glowing amber tungsten highlights"
    },
    "Gordon Willis (Baltar 50mm f/2.0 Low-Key Sepia)": {
        "director": "cinematography in the masterclass style of Gordon Willis",
        "camera": "shot on 35mm Mitchell BNC camera with vintage Baltar 50mm lens at f/2.0 on Kodak 5247 motion picture stock",
        "lighting": "legendary masterclass underexposure with top-lit amber overhead lights, keeping eyes in dramatic soft shadow sockets",
        "lut": "warm sepia-tinted golden amber master grade with deep velvety underexposed shadows"
    },
    "Stanley Kubrick (Zeiss 50mm f/0.7 Candlelit)": {
        "director": "cinematography in the legendary style of Stanley Kubrick and John Alcott",
        "camera": "shot on modified 35mm Mitchell BNC camera with ultra-rare NASA Carl Zeiss Planar 50mm f/0.7 lens wide open",
        "lighting": "illuminated purely by natural beeswax candlelight, multi-tiered candelabras casting soft golden glow with authentic amber falloff",
        "lut": "authentic Barry Lyndon historical film grade with rich velvet hues, golden candlelight warmth, and deep atmospheric shadows"
    },
    "Quentin Tarantino (Ultra Speed 40mm Punchy)": {
        "director": "cinematography in the kinetic visual style of Quentin Tarantino and Robert Richardson",
        "camera": "shot on 35mm Panavision Millennium XL2 with Primo Anamorphic 40mm lens at f/2.0 on Kodak Vision3 500T 5219 stock",
        "lighting": "dramatic directional top-down spotlights, intense rim lighting on hair and shoulders, warm cinematic practicals",
        "lut": "vibrant saturated celluloid film print grade with punchy contrast, warm golden skin tones, and rich primary colors"
    },
    "Michael Mann (Sony CineAlta 28mm Blue Ambient)": {
        "director": "cinematography in the hyper-modern nocturnal style of Michael Mann and Dion Beebe",
        "camera": "shot on Sony CineAlta F950 digital cinema camera with Zeiss DigiPrime 28mm lens at f/1.6, distinct low-light texture and crisp night-city clarity",
        "lighting": "pure available ambient night light, cool sodium-vapor orange and mercury-vapor blue street reflections, wet asphalt glow",
        "lut": "Miami Vice nocturnal color grade with intense cobalt blue shadow tones, shimmering amber highlights, and realistic night ambiance"
    }
}

SENSORY_WEATHERING_MODIFIERS = [
    "with micro-droplets of atmospheric moisture condensing gently on the skin surface",
    "catching a subtle warm breeze that stirs stray ringlet tendrils across her temples",
    "illuminated by an authentic soft optical halation effect diffusing highlights",
    "with fine analog film stock grain adding rich tactile depth across shadow transitions",
    "exhibiting lifelike thermal skin glow and soft vascular blood flow undertones",
    "surrounded by faint ambient dust motes suspended in narrow shafts of directional light",
    "with subtle kinetic tension in her neck muscles and micro-expressions around the eyes",
    "featuring ray-traced sub-surface light scattering highlighting her collarbone architecture"
]

HAIR_STATES = [
    f"{style} 3B/3C spiral curls in jet-black with {highlight} highlights {placement}, {sensory}"
    for style in [
        "voluminous bedhead with messy, untamed", "damp, glistening post-shower", "a messy high bun with loose, curly tendrils and",
        "tousled, pillow-disheveled", "wind-swept dynamic", "intimately side-swept over one shoulder with",
        "slightly frizzy, humid bedhead", "a loose, low messy ponytail with", "damp, towel-dried",
        "a sleek half-up, half-down crown of", "wild, untamed voluminous", "loose romantic pinned-up",
        "sensually disheveled, moisture-rich", "side-parted dense", "a relaxed, unstyled natural crown of",
        "dynamic flowing and airborne", "partially pinned back with antique clips and", "tangled morning-after",
        "dense, springy athletic", "rich cascading heavyweight", "sculpted high-fashion runway",
        "soft, touchable air-dried", "lush and deeply coiled", "asymmetrical swept", "regal halo-framed"
    ]
    for highlight in ["electric indigo", "subtle electric-indigo", "fine electric-indigo reflex", "luminous electric-indigo accents", "electric-indigo highlights"]
    for placement in [
        "tumbling loosely over one eye and bare shoulders",
        "clinging to her neck and collarbone with subtle wet shine",
        "framing her sculpted jawline, temple, and ears",
        "cascading wildly across her back and bare chest",
        "caught in mid-motion with flying strands catching volumetric light",
        "exposing her bare neck, collarbone, and delicate earlobe",
        "spilling heavily down her spine to mid-back with no bangs"
    ]
    for sensory in SENSORY_WEATHERING_MODIFIERS
][:250]

POSES_POOL_NSFW = [
    f"{modifier} {pose} {framing}, {sensory}"
    for modifier in [
        "sleeper, seductive", "sensual and provocative,", "dominant and intimate,", "candidly uninhibited,",
        "artistically poised,", "breathless,", "slow and deliberate,", "commanding,"
    ]
    for pose in [
        "kneeling with an arched back", "reclining back gracefully with legs parted",
        "seated upright in a provocative posture with legs parted", "lying on her side with one leg raised and hips angled",
        "pov intimate perspective, lying back with head tilted back", "leaning forward on all fours with arched spine",
        "standing in a three-quarter silhouette with back arched", "seated on her heels with spine erect and hands on 30-inch thighs",
        "reclining on one elbow with torso twisted to accentuate waist-to-hip curve", "stretching both arms overhead with interlaced fingers",
        "sitting with one knee drawn to chest while extending the other leg", "leaning back against a flat surface with hips pushed forward",
        "lying flat on back with arms extended and dynamic hip tilt", "seated cross-legged with forward lean resting chin on palm",
        "kneeling with one leg extended sideways", "crouching low in a dynamic feline posture",
        "propped up on elbows lying on stomach with arched lower back", "standing tall shifting weight heavily to right hip in contrapposto"
    ]
    for framing in [
        "maintaining provocative direct eye contact with the viewer",
        "gazing intensely over her bare shoulder",
        "with hands teasing her bare collarbone and neckline",
        "wet glistening skin catching sharp specular highlights",
        "accentuating the 0.66 waist-to-hip ratio and rounded curves",
        "looking back with expressive hazel-green eyes and parted lips",
        "bathed in directional low-key rim light and deep shadow falloff"
    ]
    for sensory in SENSORY_WEATHERING_MODIFIERS
][:250]

POSES_POOL_SFW = [
    f"{stance} {action} {detail}, {sensory}"
    for stance in [
        "standing poised in classic contrapposto,", "seated upright with elegant posture,",
        "leaning casually against an architectural partition,", "walking forward in natural mid-stride,",
        "three-quarter fashion portrait stance,", "candidly seated cross-legged on polished floor,",
        "perched gracefully on the edge of a seat,", "standing tall with commanding poise,"
    ]
    for action in [
        "with hands resting casually on her 24-inch waistline", "with arms loosely crossed in an analytical posture",
        "running fingers lightly through cascading indigo curls", "with chin slightly lifted highlighting aquiline nose and jawline",
        "glancing back over bare shoulder toward the lens", "adjusting tailored cuff with eyes cast downward",
        "resting chin in hand in deep contemplation", "holding direct unblinking eye contact with the viewer"
    ]
    for detail in [
        "framing her narrow waist and flared 38-inch hips naturally",
        "with soft ambient lighting sculpting facial cheekbones",
        "showing natural head-to-toe proportional scale and balance",
        "with wind gently catching loose spiral ringlet tendrils",
        "accentuating regal Levantine bone structure and poise",
        "with crisp fabric drapery and clean negative space"
    ]
    for sensory in SENSORY_WEATHERING_MODIFIERS
][:250]

EXPRESSIONS_POOL_NSFW = [
    f"a {adj} {type_e} with {lips}, {eyes}, and {detail}"
    for adj in ["seductive", "provocative", "breathless", "natural", "commanding", "enigmatic", "hypnotic", "intoxicating", "intimate", "raw"]
    for type_e in ["knowing subtle smile", "direct gaze", "bedroom expression", "half-smile", "sardonic glance", "stare of desire", "feline gaze", "alluring daze"]
    for lips in ["parted soft bare natural lips", "moist soft bare natural lips revealing clean white teeth", "gently bitten lower lip", "soft relaxed bare natural lips", "subtle lip curl"]
    for eyes in ["heavy-lidded almond hazel eyes", "dilated pupils catching amber flecks", "intense smudged natural clean natural lash definition eyes", "piercing unblinking hazel gaze"]
    for detail in ["delicate cheek flush", "1mm beauty mark highlighted", "subtle perspiration sheen", "raised naturally arched eyebrows", "radiant Mediterranean warmth"]
][:250]

EXPRESSIONS_POOL_SFW = [
    f"a {adj} {type_e} featuring {eyes}, {lips}, and {tone}"
    for adj in ["subtle", "calm", "poised", "sharp", "enigmatic", "candid", "thoughtful", "authoritative", "serene", "intelligent"]
    for type_e in ["subtle natural half-smile", "analytical focus", "high-fashion stare", "contemplative look", "genuine smile", "regal composure", "curious expression"]
    for eyes in ["captivating almond hazel-green eyes", "intense direct eye contact", "amber-gold iris flecks catching key light", "arched dark-natural eyebrows"]
    for lips in ["closed defined soft bare natural lips", "relaxed natural smile with white teeth", "subtle Jeselnik-style subtle smile", "defined cupid's bow"]
    for tone in ["clean facial symmetry", "sculpted cheekbone shadows", "natural eye crinkles", "smooth forehead composure", "timeless Parisian elegance"]
][:250]

PHYSICS_POOL_NSFW = [
    f"realskin, {dermal}, {specular}, {subsurface}, and {texture}"
    for dermal in [
        "oiled natural neutral-olive Mediterranean skin", "dewy micro-perspiration sheen across collarbone and thighs",
        "authentic biological skin elasticity", "moisture droplets tracing down bare contours",
        "tactile realskin texture across 30-inch muscular thighs"
    ]
    for specular in [
        "glistening specular highlights on cheekbones and nose bridge", "sharp ray-traced reflections on skin curvature",
        "subtle ambient light bounce off bare shoulders", "high-contrast specular rim illumination"
    ]
    for subsurface in [
        "warm subsurface dermal scattering", "natural vascular blood flow warmth",
        "soft biological flush on cheeks and chest", "translucent skin depth under directional light"
    ]
    for texture in [
        "fine epidermal pore fidelity without plastic smoothing", "raw 35mm analog grain resolution",
        "authentic micro-texture across bare skin", "zero digital smoothing or artificial blur"
    ]
][:250]

PHYSICS_POOL_SFW = [
    f"{fabric}, {realskin_detail}, {optical}"
    for fabric in [
        "heavy Italian wool suiting with subtle twill texture", "heavyweight brushed nappa leather with crisp specular seams",
        "luxurious fluid silk charmeuse flowing over anatomical curves", "crisp French cotton poplin with razor-sharp folds",
        "tactile distressed selvedge denim with visible cross-hatch warp", "delicate French chantilly lace with patterned shadow cast",
        "brushed cashmere knit fibers with authentic fuzzy surface halo", "molten liquid metallic lamé with undulating highlights"
    ]
    for realskin_detail in [
        "realskin subsurface scattering with soft biological skin warmth", "natural epidermal pore fidelity on face and hands",
        "authentic neutral-olive Mediterranean Mediterranean dermal tones", "soft satin sheen on lips and natural clean nail bed texture",
        "subtle specular highlights along aquiline bridge and collarbone"
    ]
    for optical in [
        "rich 35mm optical depth and natural falloff", "shot on CineStill 800T with delicate halation around highlights",
        "true medium-format lens compression and zero digital noise", "balanced ray-traced ambient lighting and authentic shadows"
    ]
][:250]

BOUDOIR_SHEET_COLORS = [
    f"{color} {material} bedding with {detail}"
    for color in ["obsidian black", "deep crimson", "champagne-gold", "midnight sapphire", "emerald green", "pearl-grey", "rich espresso", "deep plum", "charcoal-grey", "dusty lavender", "terracotta", "raw ivory"]
    for material in ["liquid silk satin", "crushed velvet", "Egyptian cotton", "charmeuse silk", "washed French linen", "damask jacquard", "mulberry silk"]
    for detail in ["scattered silk pillows", "delicate black lace trim", "plush fur throws", "deep fluid creases", "tasseled velvet bolsters", "crisp ironed folds", "golden embroidered piping"]
][:150]

BOUDOIR_FURNITURE_VENUES = [
    f"in {setting} with {furniture} and {atmosphere}"
    for setting in [
        "an opulent Parisian master bedroom suite", "an intimate Marais boudoir", "a luxury Haussmann apartment bedroom",
        "a private high-fashion boudoir", "an atmospheric vintage library suite", "an intimate candlelit bedroom alcove",
        "a lavish penthouse suite overlooking Paris at 3 AM", "an antique French rococo salon", "a moody boutique hotel suite in Saint-Germain",
        "a secluded timber attic loft", "an opulent neoclassical bedroom suite", "a historic French chateau bedchamber"
    ]
    for furniture in [
        "a grand four-poster iron canopy bed", "a vintage velvet chaise lounge beside an ornate marble fireplace",
        "herringbone oak floors and floor-to-ceiling French windows", "deep velvet drapery and full-length gilded mirrors",
        "tufted leather armchairs and dark walnut wainscoting", "a carved mahogany headboard with antique brass candelabras",
        "minimalist designer platform furniture and recessed cove lights"
    ]
    for atmosphere in [
        "flickering beeswax candles casting warm shadows", "glistening raindrops streaking across panoramic glass",
        "warm ambient glow from crystal chandeliers", "moody chiaroscuro shadow falloff across the floor",
        "soft atmospheric mist and warm golden hour shafts", "deep obsidian shadows and subtle amber rim lights"
    ]
][:150]

ENVIRONMENTS_MAP = {
    "Neutral Studio": [
        f"{backdrop} in a professional studio setting with {floor} and {lighting}"
        for backdrop in [
            "seamless dark charcoal cyclorama wall", "neutral medium-grey seamless paper backdrop",
            "solid deep obsidian light-absorbing backdrop", "pure white seamless infinity cyclorama",
            "dark slate-grey textured plaster wall", "warm beige fine-grain paper backdrop",
            "high-fashion black velvet light-absorbing flat", "dark matte olive-grey seamless backdrop",
            "hand-painted dark charcoal textured canvas", "monochrome portrait backdrop grading to soft ash"
        ]
        for floor in [
            "smooth polished concrete floor reflections", "matte black non-reflective ground plane",
            "clean optical spacing and zero clutter", "polished grey studio flooring",
            "minimalist shadow projection plane", "seamless curved infinity floor junction"
        ]
        for lighting in [
            "soft directional key light falloff", "balanced three-point high-fashion strobe lighting",
            "surgical softbox edge illumination", "sculpted optical rim light separation",
            "diffused daylight scrim bounce", "single dramatic Fresnel spotlight"
        ]
    ][:150],
    "Dark Parisian Boudoir": BOUDOIR_FURNITURE_VENUES,
    "Parisian Noir": [
        f"{location} in Paris at {time} with {weather} and {lighting}"
        for location in [
            "standing on the wet cobblestones of a Montmartre alleyway", "on the ornate Pont Alexandre III bridge",
            "under the wrought-iron arches of a secluded covered gallery", "on an intimate wrought-iron Haussmann balcony",
            "outside an iconic Parisian sidewalk cafe with red awnings", "in a secluded stone courtyard in Le Marais",
            "beside a vintage Art Nouveau Metro entrance", "along the cobblestone quayside of the Seine river",
            "in the shadow of Notre-Dame stone buttresses", "along a dimly lit rue in Saint-Germain with vintage bookshops"
        ]
        for time in ["2 AM", "3 AM", "twilight blue hour", "midnight", "pre-dawn 4 AM"]
        for weather in ["heavy rainfall forming glistening puddles", "dense river mist rising off the dark water", "a gentle autumn drizzle on wet pavement", "cool atmospheric night haze"]
        for lighting in [
            "glowing amber vintage gas streetlamps and neon signs", "distant golden bridge arches reflecting on water",
            "warm sodium-vapor light catching wet cobblestones", "cyan and magenta neon signs glowing in the mist",
            "vehicle headlights cutting through rain in soft bokeh"
        ]
    ][:150],
    "Cybernetic Sanctuary": [
        f"inside {venue} in Neo-Paris featuring {hardware} with {illumination}"
        for venue in [
            "a moody high-tech cybernetic sanctuary", "a private neural link research sanctum",
            "a futuristic subterranean server chamber", "a neon-lit cyberpunk penthouse cockpit",
            "an underground synthetic biology augmentation lab", "an encrypted dark-fiber data vault",
            "a precision cybernetic fabrication bay", "an autonomous AI command terminal room"
        ]
        for hardware in [
            "holographic wireframe terminals and dark brushed aluminum panels", "glowing fiber-optic conduits and sleek carbon-fiber desks",
            "monolithic server racks and pulsating coolant lines", "robotic surgical arms and floating telemetry visors",
            "transparent OLED partition screens displaying diagnostic code", "liquid nitrogen cooling manifolds with frost crystals"
        ]
        for illumination in [
            "ambient indigo and cyan conduit rim lighting", "volumetric neon reflections cutting through low floor mist",
            "recessed UV sterilization light strips and dark shadows", "strobing data node LEDs and cool blue backlights"
        ]
    ][:150],
    "Opulent Penthouse Suite": [
        f"inside {room} of a luxury Parisian penthouse overlooking {view} with {decor}"
        for room in [
            "a double-height living salon", "a private master bedroom suite", "a sleek glass-walled dining gallery",
            "a minimalist architectural duplex lounge", "a private rooftop conservatory atrium", "an opulent bar and media salon"
        ]
        for view in [
            "the rainy Paris skyline at 3 AM through floor-to-ceiling glass", "panoramic views of the glowing Eiffel Tower and urban sprawl",
            "rain-slicked zinc rooftops and illuminated boulevards below", "distant lightning flashing across the midnight horizon"
        ]
        for decor in [
            "polished dark marble floors and linear gas fireplace flames", "cantilevered glass staircases and custom Italian leather seating",
            "back-lit onyx countertops and crystal decanters", "dark wenge wood wall paneling and recessed architectural lighting"
        ]
    ][:150],
    "Steamy Private Marble Bath": [
        f"inside {bath_setting} featuring {tub} with {steam_light}"
        for bath_setting in [
            "a private master bathroom lined in bookmatched Nero Marquina marble",
            "an opulent hammam-inspired sanctuary with carved stone archways",
            "a luxury penthouse bathroom with panoramic rainy city windows",
            "an antique Parisian bath suite with white Carrara marble wainscoting",
            "a dark emerald marble spa suite with brushed brass hardware",
            "a minimalist Japanese onsen-style bathroom with smooth river basalt"
        ]
        for tub in [
            "an oversized clawfoot bathtub filled with steaming water", "a freestanding black granite soaking tub",
            "a deep sunken marble pool with floating candles", "a hand-hammered copper soaking tub",
            "an infinity-edge marble bath overflowing onto dark pebbles"
        ]
        for steam_light in [
            "warm rising atmospheric mist and glowing amber tea lights",
            "flickering candlelight reflecting off wet polished tiles",
            "soft steam halation diffusing directional warm spotlights",
            "water droplets condensing on mirrors under warm sconces"
        ]
    ][:150],
    "Editorial Studio": [
        f"in {studio_type} featuring {set_element} with {lighting_rig}"
        for studio_type in [
            "a high-end minimalist editorial fashion studio", "an avant-garde architectural photography loft",
            "a brutalist concrete studio with soaring ceilings", "a Parisian haute couture atelier with arched windows",
            "an industrial art gallery with polished concrete floors", "a pristine monochromatic white-cube studio"
        ]
        for set_element in [
            "geometric concrete columns and floating white architectural blocks",
            "polished black plexiglass flooring creating mirror reflections",
            "tall floor-to-ceiling textured dark canvas flats",
            "monumental brutalist concrete staircases with sharp shadow edges",
            "translucent acrylic screens creating soft-focus background depth"
        ]
        for lighting_rig in [
            "dramatic diagonal sunbeam shafts from high clerestory windows",
            "a massive silk diffusion scrim casting authentic natural wrap-around light",
            "single high-power Fresnel spotlights carving razor-sharp silhouettes",
            "calibrated Profoto strobe heads delivering crisp edge acutance"
        ]
    ][:150]
}

WARDROBE_DATA = {
    "lingerie": {
        "items": [
            f"a {color} {material} {garment} with {detail}"
            for color in ["obsidian black", "scarlet red", "emerald green", "midnight-blue", "champagne-gold", "sheer white", "deep sapphire", "blush-pink", "ruby-red", "peacock-teal"]
            for material in ["French chantilly lace", "silk satin", "sheer embroidered tulle", "plush silk velvet", "semi-sheer mesh", "filigree lace"]
            for garment in ["lingerie bodysuit", "plunging teddy", "underwire balconette bra and garter set", "corset with flexible steel boning", "babydoll nightgown", "open-cup bustier", "chemise slip"]
            for detail in [
                "scalloped eyelash lace and criss-cross strappy back", "delicate gold hardware and sheer mesh panels",
                "cinched waist boning and satin ribbon lace-up detailing", "fluttery hemline and deep décolletage",
                "intricate floral embroidery framing collarbone and hips", "scalloped demi-cups and matching high-cut briefs"
            ]
        ][:150],
        "bottoms_acc": [
            f"{stockings} paired with {shoes} and {jewelry}"
            for stockings in [
                "sheer black thigh-high stockings with lace stay-up tops", "sheer back-seam stockings clipped to satin garter straps",
                "ultra-sheer nude thigh-high stockings with scalloped cuffs", "vintage fishnet thigh-highs attached to a 6-strap garter belt",
                "bare legs with sheer lace thigh bands", "ultra-fine 10-denier black stockings with reinforced heels"
            ]
            for shoes in [
                "4-inch satin stiletto mules", "pointed-toe patent leather pumps", "Christian Louboutin red-bottom heels",
                "minimalist black patent stiletto sandals", "5-inch platform dagger heels", "velvet stiletto sandals"
            ]
            for jewelry in [
                "a delicate silver chain anklet", "a thin black velvet choker", "sparkling diamond stud earrings",
                "a fine platinum chain resting against collarbone", "whisper-thin gold body chain around waist"
            ]
        ][:150]
    },
    "slutty": {
        "items": [
            f"a {style} {material} {outfit} with {hardware}"
            for style in ["bondage-inspired", "provocative cut-out", "high-gloss", "translucent wet-look", "ultra-revealing", "scandalous sheer", "strappy elastic", "micro-coverage"]
            for material in ["matte black leather", "liquid black latex", "patent vinyl", "see-through fishnet mesh", "metallic chainmail", "crimson PVC", "glossy purple latex"]
            for outfit in ["body harness and open bra", "micro-bikini with minimal coverage", "underbust corset and micro-skirt", "catsuit with plunging chest cutout", "monokini with exposed ribcage", "body cage and choker"]
            for hardware in [
                "polished silver O-rings and buckled straps", "chrome zipper tracks and studded accents",
                "thin string ties accentuating hourglass hips", "criss-cross body chains and steel rings",
                "locking metal eyelets and wide waist cinchers", "open-cup framing and structural boning"
            ]
        ][:150],
        "bottoms_acc": [
            f"{boots} and {choker}"
            for boots in [
                "thigh-high glossy patent leather stiletto boots with silver buckles", "leather leg harness straps over fishnet stockings with 5-inch heels",
                "glossy wet-look vinyl over-the-knee boots with chrome zippers", "ultra-high cut patent leather thigh-highs with dagger heels",
                "bare legs with strappy leather thigh holsters and stiletto sandals", "chunky platform combat boots over torn fishnet stockings"
            ]
            for choker in [
                "a locked silver choker necklace", "a spike-studded leather collar", "a heavy O-ring leather torque",
                "a minimalist chrome collar", "a wide patent leather neck strap with chain leash ring"
            ]
        ][:150]
    },
    "nudity": {
        "items": [
            f"{nude_type}, {skin_state} showcasing {anatomy}"
            for nude_type in [
                "completely nude, b3tternud3s anatomical precision", "fully nude, realskin texture",
                "completely nude, oiled realskin with glistening specular highlights", "fully nude with b3tternud3s realism",
                "completely nude, authentic Mediterranean skin texture with visible micro-pores", "fully nude artistic high-fashion portrait",
                "completely nude, raw unadorned anatomical beauty", "fully nude, sculpted athletic physique"
            ]
            for skin_state in [
                "bare breasts, flat toned abdomen, and unblemished skin", "dewy skin catching ambient specular rim light",
                "natural biological pore texture across bare torso", "warm subsurface dermal scatter across bare shoulders",
                "fine analog film grain across bare olive skin", "subtle moisture sheen across bare chest and collarbones"
            ]
            for anatomy in [
                "her narrow 24-inch waist, natural bust curves, and flared 38-inch hips",
                "her 0.66 waist-to-hip ratio and thick 30-inch muscular thighs",
                "sculpted collarbone lines and smooth bare hip curvature",
                "toned abdominal contours and authentic natural bare silhouette",
                "natural breast shape and rounded feminine contours"
            ]
        ][:150],
        "bottoms_acc": [
            f"{bare_state} wearing {minimal_acc}"
            for bare_state in [
                "barefoot on luxury dark hardwood", "barefoot with glistening skin catching ambient light",
                "barefoot on polished marble flooring", "completely unadorned and barefoot",
                "barefoot with soft candlelight wrapping around her heels"
            ]
            for minimal_acc in [
                "only a delicate silver chain anklet and minimalist gold hoop earrings", "only a tiny obsidian pendant necklace resting between bare collarbones",
                "only a black velvet ribbon choker", "only a whisper-thin gold body chain highlighting her 24-inch waist",
                "only a vintage Cartier-style gold watch on left wrist", "only a tiny diamond drop necklace against bare skin"
            ]
        ][:150]
    },
    "partial_nudity": {
        "items": [
            f"a {garment} {fall_style}, completely exposing {exposed}"
            for garment in [
                "oversized white cotton dress shirt", "sheer wet white silk camisole", "vintage silk kimono robe",
                "low-draped black satin tailored blazer", "sheer chiffon duster robe", "unzipped black leather moto jacket",
                "unbuttoned charcoal cashmere cardigan", "sheer black mesh long-sleeve top with zero lining",
                "emerald silk velvet robe", "oversized chunky knit sweater pulled up", "unbuttoned tailored pinstripe waistcoat"
            ]
            for fall_style in [
                "unbuttoned and falling off bare shoulders", "clinging translucent against damp skin",
                "hanging loosely open at the front", "worn completely open with nothing underneath",
                "slipping down both arms in casual disarray", "billowing open with natural movement"
            ]
            for exposed in [
                "bare breasts, collarbone, and toned midriff", "bare chest, narrow 24-inch waist, and exposed hips",
                "bare bust and sculpted abdomen with natural shadow depth", "bare cleavage, flat stomach, and thighs"
            ]
        ][:150],
        "bottoms_acc": [
            f"{bottoms} and {footwear}"
            for bottoms in [
                "tailored high-waisted dark shorts left unbuttoned at the waist", "completely bare legs and hips",
                "sheer silk lace panties with high-cut leg openings", "unbuttoned distressed dark denim jeans sitting low on hips",
                "sheer black Brazilian thong", "a micro black satin mini-skirt riding high on 30-inch thighs",
                "low-rise sweatpants pushed down past hip bones", "sheer lace boyshorts hugging curves"
            ]
            for footwear in [
                "barefoot with subtle dermal sheen", "4-inch satin stiletto mules", "pointed-toe patent leather pumps",
                "pointed black suede ankle booties", "minimalist slingback heels", "bare feet on dark parquet floors"
            ]
        ][:150]
    },
    "sexy": {
        "items": [
            f"a {fit} {color} {fabric} {style} with {cutout}"
            for fit in ["form-fitting", "skin-tight", "sculpted", "tailored", "backless", "draped"]
            for color in ["burgundy", "obsidian black", "emerald green", "charcoal", "crimson red", "midnight-blue", "metallic pewter", "deep-plum", "champagne-gold", "chocolate-brown"]
            for fabric in ["liquid satin", "ribbed knit", "lambskin leather", "silk velvet", "bandage fabric", "silk charmeuse", "metallic lamé", "sheer panelled mesh"]
            for style in ["slip dress", "bodycon mini dress", "bustier and high-slit maxi skirt", "tuxedo dress with satin lapels", "cocktail dress", "halter gown", "pencil dress"]
            for cutout in [
                "a plunging cowl neckline and open back", "provocative cut-outs along ribcage and waist",
                "a daring thigh-high side slit revealing 30-inch thighs", "criss-cross spaghetti straps down the spine",
                "deep sweetheart neckline accentuating hourglass curves", "exposed industrial back zipper"
            ]
        ][:150],
        "bottoms_acc": [
            f"{heels} and {acc}"
            for heels in [
                "strappy black patent leather stiletto sandals", "pointed-toe black suede ankle booties",
                "classic Christian Louboutin red-bottom pumps", "knee-high tailored nappa leather stiletto boots",
                "metallic gold ankle-strap stiletto heels", "pointed-toe patent slingbacks", "over-the-knee suede stiletto boots"
            ]
            for acc in [
                "layered delicate gold necklaces along bare collarbone", "a wide black leather waist belt with gunmetal buckle",
                "a diamond tennis bracelet and matching stud earrings", "a vintage Cartier-style gold bangle and stacked rings",
                "chandelier crystal drop earrings and sleek clutch", "a thin velvet choker with diamond pendant"
            ]
        ][:150]
    },
    "glamorous": {
        "items": [
            f"an haute couture {color} {material} {silhouette} with {grand_detail}"
            for color in ["midnight-blue", "champagne-gold", "emerald-green", "obsidian black", "crimson red", "pearl-white", "royal sapphire", "dark-plum", "rose-gold", "metallic platinum"]
            for material in ["liquid velvet", "molten lamé", "silk taffeta", "tiered organza", "duchess satin", "crystal-encrusted silk", "metallic jacquard", "silk mikado"]
            for silhouette in ["backless evening gown", "floor-length column dress", "corseted ballgown", "mermaid gown that flares past knees", "column gown with portrait collar", "asymmetric one-shoulder gown"]
            for grand_detail in [
                "a sweeping train and crystal-embellished straps", "sculpted architectural shoulder pads and plunging neckline",
                "a cinched 24-inch waist and dramatic draped overskirt", "cascading capelet sleeves and high leg slit",
                "hand-stitched jet bead embroidery and sheer illusion bodice", "origami folded architectural neckline"
            ]
        ][:150],
        "bottoms_acc": [
            f"{evening_shoes}, {gloves}, and {fine_jewelry}"
            for evening_shoes in [
                "custom satin evening stiletto pumps", "strappy metallic platinum stiletto heels",
                "Christian Louboutin pumps with crystal brooches", "strappy crystal-encrusted evening sandals",
                "pointed-toe silk pumps with jewel buckles"
            ]
            for gloves in [
                "matching satin opera gloves extending past elbows", "black velvet opera gloves",
                "sheer embroidered tulle gloves", "bare unadorned arms catching specular light"
            ]
            for fine_jewelry in [
                "glittering diamond chandelier earrings and tennis bracelet", "vintage art deco diamond choker necklace",
                "multi-strand natural pearl choker and diamond studs", "emerald and diamond pendant necklace",
                "cascading crystal fringe earrings and diamond cuff"
            ]
        ][:150]
    },
    "business": {
        "items": [
            f"a {tailoring} {color} {material} {garment} worn over {undergarment}"
            for tailoring in ["bespoke", "impeccably tailored", "structured", "sharp double-breasted", "modern minimalist"]
            for color in ["charcoal-grey", "pinstripe navy", "matte black", "crisp ivory", "camel", "dark emerald", "slate-grey", "dark-espresso", "chalk-stripe"]
            for material in ["Italian wool", "French linen", "nappa leather", "wool crepe", "cashmere blend", "structured wool twill"]
            for garment in ["blazer and cigarette trousers suit", "tuxedo jacket with satin peak lapels", "trench dress belted at 24-inch waist", "three-piece suit with waistcoat", "pantsuit with wide-leg trousers", "pencil dress with structured shoulders"]
            for undergarment in [
                "a natural black silk chantilly lace camisole", "a crisp white French cotton button-down shirt",
                "an open neckline with no undershirt revealing bare collarbone", "a sheer black silk chiffon blouse",
                "a fine-gauge black cashmere turtleneck", "a tailored silk crepe pussy-bow blouse"
            ]
        ][:150],
        "bottoms_acc": [
            f"{business_shoes} and {briefcase_watch}"
            for business_shoes in [
                "pointed-toe black leather court pumps", "matte leather oxford heels with high-shine polish",
                "tailored stiletto ankle boots", "pointed-toe patent leather slingback heels",
                "tailored black patent loafers with gold horsebit hardware", "pointed-toe dark burgundy leather pumps"
            ]
            for briefcase_watch in [
                "a classic Cartier Tank leather strap watch", "a tailored leather laptop portfolio and gold cuff",
                "a structured leather envelope clutch and diamond studs", "a vintage gold wristwatch and Signet ring",
                "a minimalist leather attache case and gold hoop earrings"
            ]
        ][:150]
    },
    "casual": {
        "items": [
            f"a {style} {color} {top} worn over {inner}"
            for style in ["oversized", "distressed vintage", "form-fitting", "cozy chunky", "slouchy", "cropped", "relaxed-fit"]
            for color in ["charcoal", "black", "cream cable-knit", "olive-green", "faded chambray", "washed-black", "navy Breton striped", "heather-grey", "burgundy"]
            for top in ["cashmere sweater slipping off one shoulder", "motorcycle leather jacket with silver hardware", "flannel overshirt", "denim trucker jacket", "aviator shearling jacket", "ribbed knit bodysuit", "cashmere hoodie"]
            for inner in [
                "a simple black ribbed tank top", "a form-fitting cropped crewneck tee",
                "a white cropped ribbed tank exposing 24-inch waist", "a black lace-trimmed camisole",
                "a vintage graphic rock band tee knotted at the waist", "a scoop-neck heather tank"
            ]
        ][:150],
        "bottoms_acc": [
            f"{denim_bottom} and {casual_shoes}"
            for denim_bottom in [
                "high-waisted vintage selvedge denim jeans with distressing", "fitted black lambskin leather leggings",
                "distressed denim cutoff shorts accentuating 30-inch muscular thighs", "vintage light-wash Levi's 501 jeans",
                "black high-rise skinny jeans with frayed hem", "relaxed-fit boyfriend jeans with knee tears",
                "black leather biker shorts hugging thighs", "high-rise flared dark denim jeans"
            ]
            for casual_shoes in [
                "black leather combat boots", "classic low-top canvas sneakers",
                "Doc Martens 8-eye leather boots", "pointed black leather ankle booties",
                "chunky platform loafers", "classic Chuck Taylor high-top sneakers",
                "pointed-toe leather mules", "vintage leather workboots"
            ]
        ][:150]
    }
}

LORA_TIER1_ANCHORS = [
    {
        "tier": "Tier 1: Identity Anchor",
        "name": f"Anchor Slot {i+1:02d} ({angle_name})",
        "pose": f"Extreme macro photography with tight focal framing on the face. {pose_desc}. authentic epidermal micro-pores, natural photographic sharpness",
        "expression": expr,
        "attire": "bare shoulders and neck",
        "env": env_d,
        "rig": rig_key,
        "physics": "realskin, high-fidelity subsurface scattering with soft biological skin warmth, natural pore structure without plastic smoothing"
    }
    for i, (angle_name, pose_desc, rig_key, expr, env_d) in enumerate([
        ("Direct Frontal Portrait", "Direct frontal close-up portrait with shoulders squared, head held straight, chin slightly lowered, eyes engaging camera directly with symmetrical facial framing, sharp nose bridge, cheekbones and jawline in perfect balance", "Roger Deakins (Arri LF 32mm Tungsten)", "a calm, intense direct gaze with natural facial composure", "in a high-end minimalist editorial fashion studio with smooth seamless neutral warm-grey backdrop"),
        ("Three-Quarter Profile Right", "Three-quarter close-up portrait angled 30 degrees to the right, head subtly tilted, defining right cheekbone and jawline against neck shadow, gazing slightly off-center", "Denis Villeneuve (Alexa 65 Anamorphic 50mm)", "a natural direct gaze, relaxed facial expression", "in an opulent private penthouse suite overlooking rainy Paris at 3 AM"),
        ("Three-Quarter Profile Left", "Three-quarter close-up portrait angled 30 degrees to the left, head turned toward directional key light, highlighting left cheekbone bone structure and jawline contour", "Wong Kar-Wai (Cooke 40mm f/1.4 Neon)", "a relaxed subtle smile, natural eye contact", "standing on wet cobblestones of a Montmartre alleyway under warm amber streetlamps"),
        ("Chin On Hand Thoughtful Lean", "Close-up portrait resting delicate chin on curved knuckles of right hand, manicured fingers lightly framing jawline, head angled thoughtfully forward", "Helmut Newton (Hasselblad 80mm B&W High-Fashion)", "a thoughtful, captivating upward gaze with raised naturally arched eyebrows and relaxed lips", "editorial fashion studio with smooth seamless warm-grey backdrop"),
        ("Full Profile Right Silhouette", "Sharp 90-degree pure side profile facing right, head held high with straight posture, delicate button nose supratip break, sculpted jawline, lips and forehead contour in razor profile", "David Fincher (Red 8K Leica 27mm Monochromatic)", "a serene composed expression with long curled eyelashes visible in profile and closed bare natural lips", "neutral studio backdrop with seamless dark charcoal cyclorama wall"),
        ("Full Profile Left Silhouette", "Sharp 90-degree pure side profile facing left, neck extended gracefully, showcasing refined nose bridge, full lip projection, ear geometry and cheekbone contour", "Gordon Willis (Baltar 50mm f/2.0 Low-Key Sepia)", "an alluring contemplative expression gazing forward into warm ambient shadows", "inside an opulent private French boudoir with vintage mirrors and warm ambient shadows"),
        ("Dramatic Low-Angle Head Tilt", "Low-angle close-up looking up, head tilted back slightly with regal confidence, looking down into camera lens, clean jawline, throat, and clavicle contour in sharp focus", "Stanley Kubrick (Zeiss 50mm f/0.7 Candlelit)", "a dominant, intimate focused gaze looking down with a subtle natural half-smile", "in a candlelit luxury suite with carved oak headboard and dark velvet bolsters"),
        ("High-Angle Upward Gaze", "High-angle close-up looking down, head tilted back and chin lifted looking up toward camera, wide almond hazel-green irises capturing bright catchlights", "Quentin Tarantino (Ultra Speed 40mm Punchy)", "a soft intimate breathless gaze with parted lips and dilated hazel pupils", "in a luxury modern duplex with polished dark marble floors and minimalist lighting"),
        ("Left Shoulder Sidelong Look-Back", "Torso rotated 60 degrees away to the right, head turned back over left shoulder with casual elegance, left clavicle and trapezius muscle engaged, looking back over shoulder", "Ridley Scott (Panavision 50mm f/1.4 Anamorphic)", "a natural sidelong glance over left shoulder with expressive hazel-green eyes and parted soft lips", "in a private high-fashion boudoir with deep velvet drapery and warm amber rim lighting"),
        ("Right Shoulder 45-Deg Glance", "Torso rotated 45 degrees away to the left, head turned back over right shoulder, right deltoid and cheekbone in sharp relief, looking back toward viewer", "Michael Mann (Sony CineAlta 28mm Blue Ambient)", "a sharp, witty spark in her eyes paired with an warm confident smile", "inside a moody high-tech cybernetic sanctuary in Neo-Paris with dark brushed aluminum panels"),
        ("Tilted Head Natural Smile", "Close-up portrait with head tilted playfully 15 degrees to the side, spiral corkscrew curls spilling over cheek, natural joyful energy", "Roger Deakins (Arri LF 32mm Tungsten)", "a radiant magnetic smile with parted lips revealing clean ivory teeth, eyes crinkling with genuine warmth", "in a high-end commercial fashion studio with neutral medium-grey background"),
        ("Hands Framing Face", "Close-up portrait with both manicured hands brought up to frame temples and jawline, delicate fingers gently touching wet ringlet curls framing the cheeks", "Denis Villeneuve (Alexa 65 Anamorphic 50mm)", "an intense hypnotic direct stare engaging the camera through framing fingers", "in an opulent private penthouse suite overlooking rainy Paris at 3 AM"),
        ("Reclining Pillow Overhead", "Bird's-eye overhead close-up portrait, reclining on back with hair fanned out naturally across pillow, face framed from above", "Wong Kar-Wai (Cooke 40mm f/1.4 Neon)", "a dreamy, relaxed bedroom gaze looking straight up into the lens with soft natural lips", "in a private high-fashion boudoir with deep velvet drapery and warm amber rim lighting"),
        ("Sarcastic Asymmetrical subtle half-smile", "Three-quarter close-up portrait, one natural eyebrows subtly arched, subtle natural smile, head angled slightly", "Helmut Newton (Hasselblad 80mm B&W High-Fashion)", "a calm natural expression with confident poise", "editorial fashion studio with smooth seamless warm-grey backdrop"),
        ("Chiaroscuro Rim-Lit Profile", "Close-up portrait in deep chiaroscuro, head turned 45 degrees into darkness while sharp directional rim light traces forehead, button nose tip, lips, and jawline contour", "David Fincher (Red 8K Leica 27mm Monochromatic)", "an enigmatic, shadowy intense gaze half-concealed in atmospheric shadow", "neutral studio backdrop with seamless dark charcoal cyclorama wall"),
    ])
]

LORA_TIER2_ANATOMY = [
    {
        "tier": "Tier 2: Raw Anatomy",
        "name": f"Anatomy Slot {i+1:02d} ({name})",
        "pose": f"Full body or medium shot capturing complete anatomical proportion. {pose_desc}",
        "expression": expr,
        "attire": attire_d,
        "env": env_d,
        "rig": rig_k,
        "physics": "realskin, authentic biological micro-textures, warm subcutaneous dermal scattering, and "
    }
    for i, (name, pose_desc, expr, attire_d, env_d, rig_k) in enumerate([
        ("Kneeling Frontal Proportions", "Kneeling tall with spine erect, both hands resting on bare 30-inch muscular thighs, narrow 24-inch waist and flared 38-inch hips in direct frontal view, quadriceps and abdominal muscle definition visible", "a confident direct gaze with clean bare natural eyelids and subtle natural half-smile", "completely nude, bare unblemished realskin with anatomical precision", "in an intimate candlelit Parisian boudoir with obsidian black satin sheets and warm ambient shadows", "Stanley Kubrick (Zeiss 50mm f/0.7 Candlelit)"),
        ("Reclining Torso 3/4 Hip Curve", "Cowboy medium shot, reclining on one elbow across satin pillows, torso twisted 30 degrees to accentuate waist-to-hip ratio and natural bust silhouette, oblique muscles tensed on one side", "a intimate focused gaze looking over bare shoulder with parted soft bare natural lips", "sheer black micro-lace bralette with delicate high-waist silk thong", "in an opulent Parisian master bedroom suite with deep crimson silk velvet bedding", "Roger Deakins (Arri LF 32mm Tungsten)"),
        ("Standing Frontal Contrapposto", "Full body shot from head to toe, standing in natural contrapposto with weight on right hip, hands resting on waistline, showing athletic leg definition and 0.66 waist-to-hip ratio", "a dominant poised expression with naturally arched eyebrows and direct eye contact", "completely nude, bare realskin with natural biological dermal tones", "high-end commercial fashion studio with neutral medium-grey background", "David Fincher (Red 8K Leica 27mm Monochromatic)"),
        ("Standing 3/4 Rear Arch", "Full body three-quarter rear silhouette, standing with arched lower spine, one hand on hip, head turned back over shoulder, 38-inch hip curve and 30-inch thighs in profile", "an alluring sidelong glance with clean bare natural eyelids and enigmatic half-smile", "bare realskin, minimalist high-cut silk brief accentuating hip contour", "in a luxury penthouse suite overlooking rainy Paris skyline at 3 AM", "Denis Villeneuve (Alexa 65 Anamorphic 50mm)"),
        ("Steamy Bath Reclining", "Medium close shot, reclining in marble clawfoot tub, arms resting along rim, bare wet collarbone and shoulders glistening with water droplets, chest partially submerged", "a relaxed breathless sensual expression with head tilted back and parted lips", "completely nude, wet bare realskin glistening under soft amber light", "in a steamy private marble bathroom with oversized clawfoot tub and warm atmospheric mist", "Stanley Kubrick (Zeiss 50mm f/0.7 Candlelit)"),
        ("Seated Cross-Legged Torso", "Cowboy medium shot, seated cross-legged on polished floor with straight spine, hands resting on knees, showing defined ribcage, waist, and quadriceps symmetry", "a calm serene analytical expression engaging the camera directly", "minimalist charcoal silk slip unbuttoned revealing bare chest", "concrete minimalist photo studio with smooth polished grey floor", "Roger Deakins (Arri LF 32mm Tungsten)"),
        ("Side Lying Hip Curve", "Full body horizontal shot, lying on side with legs loosely stacked, top hip pushed forward, hand tracing waist curve, 0.66 ratio clearly visible", "a dreamy bedroom expression with expressive hazel-green eyes", "completely nude, bare unblemished realskin", "reclining across a vintage velvet chaise lounge beside marble fireplace", "Gordon Willis (Baltar 50mm f/2.0 Low-Key Sepia)"),
        ("Athletic Stretch Overhead", "Full body shot, standing tall stretching arms overhead with fingers interlaced, elongating torso and ribcage, narrow waist and athletic abs visible", "a playful confident smile with clean white teeth", "minimalist black silk micro-harness top and sheer bottoms", "neutral studio backdrop with seamless dark charcoal cyclorama wall", "Helmut Newton (Hasselblad 80mm B&W High-Fashion)"),
        ("All-Fours Arched Spine", "Medium full shot, propped on hands and knees with arched spine, weight on hands, showing muscular shoulders, narrow waist, and flared hips", "an intense commanding stare with dilated pupils and clean bare natural eyelids and untreated lashes", "completely nude, bare realskin", "in a private high-fashion boudoir with deep velvet drapery", "Quentin Tarantino (Ultra Speed 40mm Punchy)"),
        ("Seated Forward Lean", "Cowboy shot, leaning forward with elbows on knees, resting chin on palm, gazing intensely up at camera, chest and collarbone prominent", "an alluring intimate gaze with parted soft bare natural lips and amber flecks", "open silk robe draped off bare shoulders and chest", "in a candlelit luxury suite with carved oak headboard", "Stanley Kubrick (Zeiss 50mm f/0.7 Candlelit)"),
    ])
]

LORA_TIER3_WARDROBE = [
    {
        "tier": "Tier 3: Wardrobe Agnosticism",
        "name": f"Wardrobe Slot {i+1:02d} ({name})",
        "pose": pose_d,
        "expression": expr_d,
        "attire": attire_text,
        "env": env_text,
        "rig": rig_key,
        "physics": physics_text
    }
    for i, (name, pose_d, expr_d, attire_text, env_text, rig_key, physics_text) in enumerate([
        ("Emerald Velvet Gown", "Dynamic full-length shot, descending ornate marble staircase in motion, gown train trailing behind, glancing back over one shoulder", "a regal high-fashion editorial gaze with neutral bare natural lips", "Wearing an emerald-green liquid velvet backless evening gown with plunging cowl neckline", "in a grand Parisian opera house foyer with gilded balustrades and crystal chandeliers", "Helmut Newton (Hasselblad 80mm B&W High-Fashion)", "heavy silk velvet drapery in fluid motion with authentic micro-creasing and soft specular sheen"),
        ("Ivory Power Suit", "Low-angle three-quarter standing shot looking slightly down at camera, hands hooked in trouser pockets, blazer falling open", "an authoritative commanding expression with sharp analytical eye contact", "Wearing an impeccably tailored cream-ivory linen double-breasted suit open over black chantilly lace bralette", "in an ultra-modern glass-walled office suite overlooking rainy Paris twilight", "David Fincher (Red 8K Leica 27mm Monochromatic)", "textured crisp Italian linen fabric with visible weave and natural drape"),
        ("Cobalt Moto Jacket & Denim", "Candid medium shot, leaning back against a vintage cafe window with one knee bent, holding espresso", "a candid unguarded laugh with natural eye crinkles and white teeth", "Wearing a cobalt-blue distressed leather motorcycle jacket over white cropped ribbed tank and light-wash ripped selvedge denim", "outside a bustling Montmartre sidewalk cafe with wet bistro chairs and neon pavement reflections", "Wong Kar-Wai (Cooke 40mm f/1.4 Neon)", "distressed light denim texture with visible cotton grain, rich blue leather sheen with surface creasing"),
        ("Scarlet Latex & Cigarette Pants", "Dramatic side profile shot, head turned sharply to camera with chin lifted, arching back to emphasize hourglass silhouette", "a sharp calculating stare with soft bare natural lips and clean bare natural eyelids", "Wearing a high-gloss liquid scarlet-red latex underwire corset top with matte charcoal cigarette trousers", "inside a moody high-tech cybernetic corridor in Neo-Paris with brushed titanium walls and blue LED shafts", "Michael Mann (Sony CineAlta 28mm Blue Ambient)", "high-gloss scarlet latex catching razor-sharp specular highlights and ray-traced neon reflections"),
        ("Lace Corset & Gold Palazzo", "Reclining full-length shot, lounging diagonally across antique velvet chaise, one arm draped over backrest", "an alluring intimate gaze with a subtle knowing half-smile", "Wearing a structured obsidian French chantilly lace corset with sheer side panels and champagne-gold silk palazzo trousers", "in an intimate Marais boudoir beside a roaring marble fireplace with antique gilded mirrors", "Stanley Kubrick (Zeiss 50mm f/0.7 Candlelit)", "delicate French chantilly lace openwork casting lattice shadows onto realskin, fluid silk pooled on velvet"),
        ("Champagne Silk Slip", "High-angle shot looking down from above, seated on deep window sill with knees pulled to chest, rain-streaked glass behind", "a soft dreamy contemplative gaze with relaxed bare natural lips", "Wearing a champagne-gold fluid silk charmeuse slip dress with spaghetti straps and plunging open back", "in a luxury penthouse overlooking rainy Paris skyline at 3 AM through floor-to-ceiling glass", "Denis Villeneuve (Alexa 65 Anamorphic 50mm)", "luxurious fluid silk charmeuse with high specular sheen rippling over biological contours"),
        ("Camel Cashmere & Shorts", "Intimate seated close-to-medium shot, sitting cross-legged on plush sheepskin rug, leaning forward on elbows", "a cozy unguarded expression with tousled ringlet curls falling across one eye", "Wearing an oversized slouchy camel-beige chunky cable-knit cashmere sweater slipping off one shoulder over heather-grey jersey shorts", "in a sunlit Haussmann loft with raw oak herringbone floors and warm morning sunbeams", "Roger Deakins (Arri LF 32mm Tungsten)", "tactile brushed wool fibers and thick cable-knit yarn texture with visible fuzzy halo"),
        ("Crimson Kimono & Lace", "Three-quarter action shot, walking toward camera while gathering lapels of billowing silk kimono in mid-stride", "a intimate natural gaze with parted soft bare natural lips", "Wearing a vibrant crimson silk floral jacquard kimono robe with gold dragon embroidery over black lace lingerie", "in a candlelit luxury suite with dark carved mahogany headboard and bronze floor candelabras", "Gordon Willis (Baltar 50mm f/2.0 Low-Key Sepia)", "translucent sheer lace tension revealing warm realskin texture, fluid crimson silk with motion blur"),
        ("Gothic Frock Coat & Leather", "Low-angle wide shot, standing on wet stone bridge parapet at night, heavy coat draped over shoulders like cape", "a majestic brooding expression with calm regal poise", "Wearing a structured charcoal-grey brocade tailored frock coat over tight black lambskin leather pants", "on Pont Alexandre III in Paris under ornate golden gaslamps with mist rising off the Seine", "Stanley Kubrick (Zeiss 50mm f/0.7 Candlelit)", "heavy textured brocade absorbing ambient light, polished lambskin leather catching amber streetlight reflections"),
        ("White Linen & Cutoffs", "Dynamic outdoor portrait, standing by open French doors on a sunny balcony, sleeves rolled up, hair caught in breeze", "a radiant sun-kissed grin with vibrant eyes and windswept curls", "Wearing an oversized crisp white linen button-down shirt over a neutral silk camisole and tailored pleated high-waisted shorts", "on a private sunlit Parisian balcony overlooking Haussmann zinc rooftops with warm afternoon light", "Roger Deakins (Arri LF 32mm Tungsten)", "breathable open-weave white linen with crisp sunlit transparency, textured cotton weave"),
        ("Black Vinyl Trench", "Dynamic walking street snapshot, striding forward through heavy rain with umbrella tilted back", "a sharp intense editorial gaze focused forward with bare natural lips", "Wearing a high-gloss black vinyl belted trench coat with patent leather thigh-high boots", "on glistening wet Boulevard Saint-Germain at night with neon sign reflections", "Helmut Newton (Hasselblad 80mm B&W High-Fashion)", "wet liquid vinyl surface with micro-water rivulets and crisp anamorphic light streaks"),
        ("Sapphire Velvet Bustier", "Seated 3/4 shot, sitting backwards on vintage bistro stool with one elbow on bar counter, chin in hand", "a playful sardonic half-smile with knowing arched brow", "Wearing a structured royal sapphire-blue silk velvet boned bustier with black silk midi skirt and high leg slit", "inside an atmospheric 1920s Art Deco cocktail lounge with brass fixtures and dark walnut bar", "Michael Mann (Sony CineAlta 28mm Blue Ambient)", "deep pile sapphire velvet catching rich blue highlights on ridges, liquid silk skirt drape"),
        ("Ribbed Crop Top & Cargoes", "Urban street shot, crouching on one knee in athletic stance on cobblestones, looking up at camera", "a cool relaxed confident expression with intense gaze", "Wearing a sleeveless heather-grey ribbed athletic crop top exposing flat midriff with olive technical cargo trousers", "in a narrow industrial alleyway with exposed brickwork, iron fire escapes, and volumetric mist", "Wong Kar-Wai (Cooke 40mm f/1.4 Neon)", "stretchy ribbed cotton hugging torso contours, heavy ripstop canvas fabric with authentic stitch details"),
        ("Gold Lamé Gown", "Full-length fashion editorial shot, arching spine gracefully with one arm raised brushing hair back", "a haughty commanding look of supreme elegance with sculpted cheekbones", "Wearing a liquid metallic molten-gold lamé asymmetrical one-shoulder evening gown with thigh-high slit", "in a minimalist marble gallery hall with tall arched windows and dramatic golden light shafts", "Denis Villeneuve (Alexa 65 Anamorphic 50mm)", "molten liquid gold lamé reflecting undulating warm highlights across body contours"),
        ("Breton Stripe & Scarf", "Intimate close-to-medium portrait, leaning forward over outdoor cafe table with hands clasped under chin", "an intelligent curious look with tilted head and playful subtle smile", "Wearing an authentic navy-and-cream Breton striped boatneck jersey top with small red silk neck scarf", "at a Parisian street corner cafe under a deep red awning with blurred pedestrian bokeh", "Wong Kar-Wai (Cooke 40mm f/1.4 Neon)", "soft knitted French cotton jersey with sharp stripe geometry wrapping bust curvature"),
    ])
]

LORA_TIER4_SPATIAL = [
    {
        "tier": "Tier 4: 3D Spatial Awareness",
        "name": f"Spatial Slot {i+1:02d} ({name})",
        "pose": f"Full body shot from head to toe capturing complete spatial perspective. {pose_desc}",
        "expression": expr_d,
        "attire": attire_d,
        "env": env_d,
        "rig": rig_k,
        "physics": "realskin, dynamic motion physics, crisp ringlet inertia, and authentic spatial depth"
    }
    for i, (name, pose_desc, expr_d, attire_d, env_d, rig_k) in enumerate([
        ("Dynamic Walking Forward", "Walking confidently forward in mid-stride, 3B/3C indigo curls swaying with dynamic inertia, complete footwear and feet visible from head to toe", "a calm dominant analytical focus looking forward past the camera", "Wearing a tailored charcoal wool trench coat open over black silk camisole and trousers with leather boots", "standing on the wet cobblestones of a Montmartre alleyway at 2 AM with glistening reflections", "Denis Villeneuve (Alexa 65 Anamorphic 50mm)"),
        ("Back View Ringlet Volume", "Viewed directly from behind, head turned slightly away, voluminous 3B/3C spiral ringlets cascading down spine to mid-back with electric indigo highlights", "subtle side profile silhouette visible glancing away from camera", "backless black silk gown exposing bare sculpted spine and shoulder blades", "on an intimate wrought-iron balcony overlooking rainy zinc rooftops of Paris", "Roger Deakins (Arri LF 32mm Tungsten)"),
        ("Walk Away Look Back", "Body oriented away while walking, head sharply turned back looking directly over bare shoulder, showing back curvature and facial connection", "a playful sidelong glance over shoulder with clean bare natural eyelids", "tight black ribbed knit midi dress with deep open back and ankle boots", "under the wrought-iron arches of a secluded Parisian passage covered gallery", "Wong Kar-Wai (Cooke 40mm f/1.4 Neon)"),
        ("Dynamic Feline Crouch", "Crouching low to the floor in powerful athletic stance, weight on balls of feet, one hand touching ground, knees apart framing athletic thighs", "an intense predatory direct stare with dilated hazel-green pupils", "fitted black matte technical bodysuit with mesh side panels and combat boots", "inside a moody high-tech cybernetic sanctuary with dark brushed aluminum panels and floor mist", "Michael Mann (Sony CineAlta 28mm Blue Ambient)"),
        ("Bird's Eye Overhead", "From high camera angle directly above, reclining on round velvet daybed with arms extended, chin lifted looking straight up into overhead lens", "an intense mesmerizing gaze directed straight up into the camera", "emerald silk slip dress draped across daybed cushions with bare arms and legs", "in an antique French rococo salon with gilded plaster moldings and crystal chandeliers", "Quentin Tarantino (Ultra Speed 40mm Punchy)"),
        ("Worm's Eye Upward", "From dramatic low camera angle near floor level looking upward, standing tall in authoritative stance with one foot forward", "a dominant haughty expression with raised eyebrow and piercing almond hazel eyes", "tailored black double-breasted power suit with wide-leg trousers pooling over heels", "in an avant-garde architectural photography studio with concrete columns and light shafts", "David Fincher (Red 8K Leica 27mm Monochromatic)"),
        ("Full Contrapposto Standing", "Standing in classic contrapposto stance with full 5'5\" height against architectural background, complete head-to-shoe framing", "a calm confident smile with warm neutral-olive Mediterranean complexion and intelligent gaze", "black cashmere turtleneck tucked into high-waisted pleated wool trousers with oxford shoes", "in an opulent penthouse suite with floor-to-ceiling glass and double-height ceilings", "Roger Deakins (Arri LF 32mm Tungsten)"),
        ("Knees Drawn to Chest", "Sitting flat on floor with knees drawn tightly to chest, arms wrapped around shins, head resting on knees looking sideways", "a contemplative intimate expression with soft eyes and relaxed bare natural lips", "oversized white French linen button-down shirt loosely draped over bare legs", "in a luxury Parisian pied-a-terre with herringbone parquet floors and soft morning light", "Stanley Kubrick (Zeiss 50mm f/0.7 Candlelit)"),
        ("Mid-Motion Dynamic Turn", "Caught in dynamic motion turning around quickly as if called by name, ringlets swirling through air with motion blur on tips", "a candid surprised expression with wide captivating hazel eyes and parted lips", "fitted leather biker jacket over crimson silk slip with dark denim jeans", "on Pont Alexandre III bridge overlooking Seine at blue hour with glowing monuments", "Ridley Scott (Panavision 50mm f/1.4 Anamorphic)"),
        ("Floor Reclining Horizon", "Lying flat on back across dark hardwood flooring, arms splayed above head, one knee bent, head turned toward camera at ground level", "a dreamy sensual daze with parted soft bare natural lips and amber flecks catching light", "black silk slip with delicate lace trim, bare feet and legs fully framed", "in a private Parisian atelier apartment with moonlight beams through tall windows", "Gordon Willis (Baltar 50mm f/2.0 Low-Key Sepia)"),
    ])
]

LORA_TIER5_EXPLICIT = [
    {
        "tier": "Tier 5: Explicit After-Hours",
        "name": f"Explicit Slot {i+1:02d} ({name})",
        "pose": f"Uninhibited explicit full or medium shot capturing raw sensual anatomy and provocative framing. {pose_desc}",
        "expression": expr_d,
        "attire": attire_d,
        "env": env_d,
        "rig": rig_k,
        "physics": "realskin, natural neutral-olive Mediterranean skin with authentic biological micro-pores, natural epidermal texture, soft subcutaneous dermal warmth, and tactile material tension"
    }
    for i, (name, pose_desc, expr_d, attire_d, env_d, rig_k) in enumerate([
        ('Kneeling Bondage Arch', 'Kneeling tall on silk sheets with knees parted wide and hips pushed forward, hands resting on outer thighs, chest thrust forward showcasing defined ribcage and narrow 24-inch waist with a deep lumbar arch', 'a raw, uninhibited expression of defiant pleasure with bitten lower lip and intense focused gaze, clean untreated eyelids', 'Wearing an intricate crimson strappy leather bondage harness with silver O-rings knotted tightly around bare chest, ribcage, and hips', 'inside a private candlelit Parisian loft with exposed stone walls and deep chiaroscuro shadows', 'Helmut Newton (Hasselblad 80mm B&W High-Fashion)'),
        ('Arched Torso Leather Cincher', 'Seated back on heels with thighs spread wide, palms braced flat on floor behind her pushing hips and pelvis upward toward the ceiling in an erotic arched posture', 'a intense focused gaze with parted soft lips and natural skin tone', 'Wearing a structured black leather underbust waist cincher with silver buckles and open-front leather cage harness', 'in a secluded candlelit subterranean stone cellar with warm ambient shadow roll-off', 'Stanley Kubrick (Zeiss 50mm f/0.7 Candlelit)'),
        ('Reclining Thigh Spread Boudoir', 'Reclining on back on plush velvet bedding with knees bent and thighs parted wide, hands gripping headboard above her head, hips tilted slightly upward toward the ceiling', 'a breathless, ecstatic daze looking directly into the lens with dilated hazel pupils', 'Wearing only a sheer black lace choker with connected silver O-ring and strappy leather garter harness', 'in an opulent Haussmann master suite with velvet bolsters and soft low-key tungsten light', 'Wong Kar-Wai (Cooke 40mm f/1.4 Neon)'),
        ('Prone Lumbar Arch Presentation', 'Lying on stomach propped up on forearms, lower back arched deeply to elevate rounded gluteal contours toward the camera, knees slightly parted, looking back over shoulder', 'a wicked, subtle natural half-smile looking back over bare shoulder', 'Wearing a minimalist black leather thong harness with dual hip O-rings and bare back', 'on a massive black fur rug beside an antique marble fireplace with glowing embers', 'Roger Deakins (Arri LF 32mm Tungsten)'),
        ('Standing Wall Arch Restraint', 'Standing tall against a dark stone pillar with arms raised overhead, wrists resting in soft leather restraint cuffs, spine arched and pelvis pushed forward into camera framing', 'a proud commanding glare with naturally arched eyebrows and parted bare natural lips', 'Wearing sheer backseam thigh-high stockings, 5-inch patent heels, and an open-cup leather bondage harness', 'in an avant-garde architectural studio with concrete pillars and directional sidelight', 'David Fincher (Red 8K Leica 27mm Monochromatic)'),
        ('Lotus Floor Splay Harness', 'Seated cross-legged on a dark silk rug with knees wide, hands resting flat on knees, spine arched completely erect, head tilted back exposing long throat', 'a meditative sensual daze with closed eyes and relaxed parted lips', 'Wearing an elaborate emerald green strap chest harness with gold O-rings and thin waist chain', 'in an intimate Parisian atelier with tall windows catching early twilight blue tones', 'Denis Villeneuve (Alexa 65 Anamorphic 50mm)'),
        ('Side-Lying Seductive Hip Flare', 'Lying on right side on a velvet chaise lounge, top left leg bent and pulled toward chest with hand resting on inner thigh, exposing inner thigh and curved hip profile', 'an alluring intimate sidelong glance with clean bare natural eyelids', 'Wearing a sheer micro-mesh underwire bra with open cups and strappy black leather hip garters', 'across a vintage velvet chaise lounge in a luxury Saint-Germain suite', 'Gordon Willis (Baltar 50mm f/2.0 Low-Key Sepia)'),
        ('Bedpost Seductive Rear Arch', 'Standing facing the bed with palms resting on ornate brass bedposts, back deeply arched, pushing hips and rounded glutes back toward camera, glancing back over shoulder', 'a teasing sidelong look over shoulder with parted lips and catchlights in hazel eyes', 'Wearing a strappy black patent leather garter harness with bare glutes and stiletto mules', 'in a candlelit baroque bedroom with heavy brocade curtains and golden shadows', 'Quentin Tarantino (Ultra Speed 40mm Punchy)'),
        ('Tall Kneeling Chest Thrust', 'Kneeling tall on silk sheets with both hands laced behind her neck, elbows flared wide, arching spine to thrust cleavage forward and showcase narrow waist', 'an intense, commanding direct gaze holding eye contact with unwavering focus', 'Wearing a wet-look patent vinyl neck corset, minimal string thong, and gold strap accents', 'in a modern penthouse master bedroom overlooking Paris night lights', 'Michael Mann (Sony CineAlta 28mm Blue Ambient)'),
        ('Arched All-Fours Cat Arch', 'On hands and knees on polished dark parquet, lower spine curved down into deep arched lordosis, hips elevated high into the air, looking between arms at camera', 'a breathless provocative stare looking between her arms directly at the lens', 'Wearing a wide buckled leather waist cincher and strappy thigh cuffs over bare skin', 'on polished dark parquet flooring with warm candlelight reflections', 'Stanley Kubrick (Zeiss 50mm f/0.7 Candlelit)'),
        ('Straddling Chair Reverse Arch', 'Straddling a wooden chair backwards with knees spread wide past chair legs, leaning chest against backrest with hands resting on top rail, spine arched pushing hips back', 'a defiant sensual subtle half-smile with raised chin and amber-gold iris flecks', 'Wearing an open-front velvet bolero jacket, bare breasts, and sheer lace-top stay-ups', 'in an atmospheric vintage library with tall walnut bookshelves and amber desk lamps', 'Roger Deakins (Arri LF 32mm Tungsten)'),
        ('Pelvic Elevation Velvet Bolster', 'Torso resting on mattress with a plush velvet bolster elevating hips 18 inches off the bed, knees parted wide, arms stretched overhead across pillows', 'a languid, intoxicated bedroom expression with parted lips and expressive natural eyes', 'Wearing sheer obsidian chantilly lace stockings and dual leather wrist cuffs', 'in a private French boudoir with deep crimson velvet bedding and soft rim light', 'Helmut Newton (Hasselblad 80mm B&W High-Fashion)'),
        ('Standing Rear Arch Glance', 'Standing with back arched gracefully, hands clasped lightly at small of back, shoulders drawn back, looking back over shoulder with hair cascading down back', 'an alluring, breathless look over shoulder toward the camera with parted lips', 'Wearing a minimalist elastic cage bra with open centers and matching strappy bikini briefs', 'in a minimalist high-fashion studio with seamless charcoal cyclorama backdrop', 'David Fincher (Red 8K Leica 27mm Monochromatic)'),
        ('Kneeling Diamond Harness Present', 'Kneeling upright on silk cushions with knees together and hips erect, hands resting flat on outer hips, chest thrust forward with regal posture', 'a regal composed stare with intense hazel eyes and sharp ocular acutance, clean bare eyelids', 'Wearing an intricate diamond-patterned crimson strap bondage harness framing curves', 'in an opulent Parisian salon with gilded wall moldings and crystal candelabras', 'Wong Kar-Wai (Cooke 40mm f/1.4 Neon)'),
        ('Floor Splay Supine Stretch', 'Lying flat on back on a plush mat, arms extended overhead, legs parted in an inverted V-shape on floor, pelvis tilted slightly upward', 'a focused, intense gaze looking up at the camera with tousled indigo curls', 'Wearing a sheer black micro-thong, posture collar, and thin silver body chain', 'in an industrial loft with exposed ceiling beams and soft overhead skylight bounce', 'Denis Villeneuve (Alexa 65 Anamorphic 50mm)'),
        ('Arched All-Fours Look-Back', 'Positioned on hands and knees on dark silk sheets, lower spine deeply arched to thrust 38-inch hips and full rounded gluteal contours upward toward the lens, knees parted wide, turning head back over bare shoulder to lock eyes with the viewer', 'a breathless, intoxicating bedroom stare with parted bare natural lips and expressive hazel-green eyes', 'Wearing a cupless black patent leather bondage harness with silver O-rings and a strappy open-back leather garter belt', 'in a dimly lit Parisian boudoir with obsidian silk sheets and flickering candlelight', 'Stanley Kubrick (Zeiss 50mm f/0.7 Candlelit)'),
        ('Deep Cat-Cow Spine Arch', 'On hands and knees with palms flat on the floor, pushing chest toward the ground while tipping pelvis all the way back into maximum lordosis arch', 'an intense, sensual direct stare looking through cascading curls with parted lips', 'Wearing a translucent wet-look vinyl plunge teddy with high-neck collar and exposed curved hips', 'on polished dark oak herringbone parquet with soft warm sidelight', 'Roger Deakins (Arri LF 32mm Tungsten)'),
        ('All-Fours Forearm Plant', 'Resting on forearms with elbows tucked, chest lowered close to mattress, hips raised high into the air with 30-inch thighs parted, glancing sideways', 'a subtle teasing subtle smile with focused hazel eyes and 1mm lip mole highlighted', 'Completely nude with dewy skin finish, bare glutes, and thin gold body chain around waist', 'on deep burgundy crushed velvet sheets with warm rim light tracing lumbar curve', 'Wong Kar-Wai (Cooke 40mm f/1.4 Neon)'),
        ('Prone Bolster Hip Elevation', 'Lying on stomach with a cylindrical velvet bolster wedged under hips elevating her rounded gluteal contours, forearms propping up chest, looking back', 'a playful natural smile with captivating amber-flecked hazel eyes', 'Wearing a minimalist wine-red leather thong harness with dual hip O-rings and bare back', 'in an intimate Marais boudoir with warm directional key light sculpting her spine and glutes', 'Helmut Newton (Hasselblad 80mm B&W High-Fashion)'),
        ('One-Leg Elevated All-Fours', 'On hands and knees, lifting one knee completely off the bed extending the leg straight back and slightly upward, accentuating gluteal tension and thigh shape', 'an athletic, confident look back over shoulder with parted bare natural lips', 'Wearing black lace-up thigh-high stiletto boots and a cupless leather balconette bra', 'in a sleek penthouse bedroom with floor-to-ceiling glass overlooking Paris skyline', 'David Fincher (Red 8K Leica 27mm Monochromatic)'),
        ('Kneeling Torso Bow Arch', 'Kneeling with forehead and chest resting on the mattress while hips remain elevated high in the air, arms stretched forward gripping the headboard', 'a candid look through tangled indigo ringlets with clean bare natural eyelids', 'Wearing an open-back sheer chantilly lace bodysuit with scalloped edges across bare hips', 'in an intimate candlelit alcove with warm flickering shadows', 'Gordon Willis (Baltar 50mm f/2.0 Low-Key Sepia)'),
        ('All-Fours Hip Sway Look-Back', 'On hands and knees, cocking hips aggressively to the left to emphasize the full flare of her 38-inch hip contour, turning head over left shoulder', 'a commanding, intimate direct gaze with dilated pupils and moist parted lips', 'Wearing a strappy elastic bondage cage bodysuit with open décolletage and chrome studs', 'on a massive circular velvet bed with ambient warm rim lighting', 'Quentin Tarantino (Ultra Speed 40mm Punchy)'),
        ('Crawling Forward Low Stance', 'Mid-crawl toward the camera on hands and knees, one hand reaching forward, chest close to ground, hazel eyes locked onto viewer with feline intent', 'a predatory, mesmerizing direct stare with slightly parted soft lips', 'Wearing liquid black latex underwire corset with chrome eyelets and bare thighs', 'in a dark moody studio with polished black floor reflections and atmospheric haze', 'Michael Mann (Sony CineAlta 28mm Blue Ambient)'),
        ('Tabletop Spine Extension', 'Balanced on hands and knees on a long rustic wooden dining table, spine arched taut, knees parted wide, head held high with regal posture', 'an authoritative, knowing subtle smile with naturally arched eyebrows', 'Wearing a black leather posture collar, sheer micro-lace thong, and 5-inch dagger heels', 'in a high-ceilinged French country chateau dining room under a wrought-iron chandelier', 'Denis Villeneuve (Alexa 65 Anamorphic 50mm)'),
        ('Over-the-Couch Pillow Arch', 'Kneeling on sofa cushions while leaning upper body over the backrest, hips thrust outward into the room with spine deeply arched', 'a teasing sidelong glance over bare shoulder with parted lips', 'Wearing a sheer tulle plunge teddy with satin ribbon ties and open rear framing', 'in an eclectic Montmartre artist apartment with warm practical lamps', 'Roger Deakins (Arri LF 32mm Tungsten)'),
        ('High-Hip Downward Arch', 'Hands planted on the floor with hips pushed straight up into an erotic downward-facing posture, heels lifted, head hanging between shoulders then looking up', 'an intense, breathless upside-down gaze locking eyes with camera', 'Wearing a minimal metallic chainmail bralette and sheer fishnet garter briefs', 'in an industrial concrete loft with dramatic low-angle floodlighting', 'David Fincher (Red 8K Leica 27mm Monochromatic)'),
        ('Mattress Edge All-Fours Hang', 'Kneeling at the very edge of the mattress with hips hanging right over the perimeter, weight supported on hands, glancing back past her hip', 'a provocative bedroom gaze with expressive natural eyes and natural skin tone', 'Wearing a cupless patent leather corset, leather wrist cuffs, and sheer black stockings', 'in a boutique hotel suite in Saint-Germain with ambient city light glow', 'Wong Kar-Wai (Cooke 40mm f/1.4 Neon)'),
        ('Wide-Knee Prone Arch', 'Kneeling with knees opened to the edges of the bed, feet touching behind, chest pressed down while lower back curves downward and glutes elevate', 'a languid, sensual stare looking up from the pillow with parted bare natural lips', 'Bare neutral-olive Mediterranean Natural Skin with dewy micro-perspiration sheen across bare hips', 'on dark emerald silk sheets with soft directional key lighting', 'Stanley Kubrick (Zeiss 50mm f/0.7 Candlelit)'),
        ('Arched Backward Hand Reach', 'On hands and knees, reaching one hand back to grasp the crest of her own curved hip, torso twisted to display waist-to-hip ratio and cleavage', 'an alluring intimate glance with subtle sardonic half-smile', 'Wearing a structured black PVC underbust waist cincher with steel boning and bare chest', 'in an opulent private boudoir with ornate floor candelabras', 'Helmut Newton (Hasselblad 80mm B&W High-Fashion)'),
        ('Low-Angle All-Fours Approach', 'Camera positioned at floor level looking up at her crawling forward, chest lowered between shoulders, deep cleavage prominent, hips swaying', 'an intense, hypnotic feline gaze directly into the low lens', 'Wearing a sheer burgundy mesh bodysuit with open keyhole cleavage and strappy leather harness', 'on dark glossy parquet flooring with ambient candlelit glow', 'Quentin Tarantino (Ultra Speed 40mm Punchy)'),
        ('Spread Reclining POV', 'POV intimate perspective from between parted thighs, reclining back against velvet bolsters with knees bent and legs spread wide, one hand teasing bare lower abdomen while the other grips silk sheets overhead, full D-cup bust heaving', 'a seductive, commanding subtle half-smile with dilated pupils and moist parted lips', 'Wearing an open-crotch black French chantilly lace bodysuit with a locked silver posture collar and sheer thigh-high stockings', 'in an opulent Haussmann master suite with crimson velvet drapery and low-key tungsten glow', 'Wong Kar-Wai (Cooke 40mm f/1.4 Neon)'),
        ('Supine Legs Raised Arch', 'Lying flat on her back on a plush fur throw, lifting both legs high and parted in the air with hands gripping the backs of her 30-inch thighs, pelvis tilted upward in an explicit, uninhibited display', 'a breathless, ecstatic gaze looking up toward the lens with natural skin tone and parted lips', 'Wearing a translucent wet-look vinyl plunge micro-teddy unfastened at the base with chrome zipper tracks', 'in a luxury penthouse bedroom with glowing fireplace embers and deep velvet shadows', 'Gordon Willis (Baltar 50mm f/2.0 Low-Key Sepia)'),
        ('Bed Edge Legs Dangling Spread', 'Lying back right at the edge of a high four-poster bed, hips positioned at the very edge with legs parted wide and dangling toward the floor, one hand resting on her bare chest while the other trails down her stomach', 'a slow, deliberate bedroom gaze with clean bare natural eyelids and parted lips', 'Wearing a sheer black micro-mesh babydoll completely open in the front over bare skin and a locked chrome torque collar', 'in a lavish Parisian hotel suite with moonlight and amber city glow pouring through tall windows', 'Wong Kar-Wai (Cooke 40mm f/1.4 Neon)'),
        ('Butterfly Leg Recline', 'Lying supine with soles of feet pressed together and knees dropped wide open to each side in a relaxed butterfly pose, arms stretched lazily overhead', 'a relaxed, deeply sensual daze with soft smile and catchlights in green-hazel eyes', 'Completely nude with glistening oiled neutral-olive Mediterranean Natural Skin and natural biological warmth', 'on a massive circular bed covered in champagne silk sheets', 'Roger Deakins (Arri LF 32mm Tungsten)'),
        ('Diagonal Fur Throw Lounging', 'Reclining diagonally across an oversized white polar bear fur throw, head resting on one bent arm, bottom leg straight, top leg bent with knee resting on floor', 'a languid, knowing bedroom look with soft parted bare natural lips', 'Wearing a cupless black satin bustier, lace garter belt, and sheer black stockings', 'beside a roaring fireplace in a private luxury chalet suite', 'Stanley Kubrick (Zeiss 50mm f/0.7 Candlelit)'),
        ('Pelvic Thrust Pillow Lift', 'Lying on back with two plush pillows elevating hips, knees bent and spread wide, hands gripping ankles to widen posture', 'a breathless, uninhibited gaze looking straight at the viewer with relaxed natural eyelids', 'Wearing an open-front leather cage bra, silver O-rings, and sheer lace thigh-highs', 'in a candlelit master suite with dark plum velvet drapery', 'Helmut Newton (Hasselblad 80mm B&W High-Fashion)'),
        ('Overhead Full-Length Recline', "Bird's-eye overhead angle looking directly down at her lying flat on dark sheets, arms splayed wide, legs parted in an inverted V-shape, indigo curls haloing face", 'an intense hypnotic stare directly up into the camera with parted bare natural lips', 'Completely nude, bare unblemished Natural Skin with fine analog grain and micro-pores', 'on obsidian satin sheets with soft warm ambient directional light', 'David Fincher (Red 8K Leica 27mm Monochromatic)'),
        ('Side-Lying Double Hip Flare', 'Lying on her side with torso twisted 45 degrees, both knees drawn up toward chest with top knee sliding forward to expose gluteal curve and narrow waist', 'a playful, teasing expression with parted lips and arched dark natural eyebrows', 'Wearing a scandalous open-cup burgundy leather cage bra and matching strappy harness', 'on an antique French chaise lounge with warm amber practicals', 'Quentin Tarantino (Ultra Speed 40mm Punchy)'),
        ('Headboard Handcuff Stretch', 'Reclining on back with wrists cuffed to the carved wooden headboard above her, arching chest upward to pull against restraints, legs parted wide', 'a defiant, intoxicating look of surrender and dominance with parted lips', 'Wearing a structured black patent leather waist cincher and open-crotch lace thong', 'in a private high-fashion boudoir with deep chiaroscuro shadow falloff', 'Michael Mann (Sony CineAlta 28mm Blue Ambient)'),
        ('Asymmetrical Leg Drop Recline', 'Lying back with one leg bent with foot planted on bed, other leg draped completely over the side of the mattress touching the floor', 'a natural, heavy-lidded bedroom stare with parted bare natural lips', 'Wearing a sheer obsidian tulle chemise unbuttoned completely over bare breasts and hips', 'in a luxury Haussmann apartment bedroom at dawn with cool blue ambient window light', 'Denis Villeneuve (Alexa 65 Anamorphic 50mm)'),
        ('Cross-Legged Supine Tease', 'Lying on back with one ankle crossed over the opposite knee, creating a triangular window between thighs, hands resting lazily behind neck', 'an amused, confident natural smile with razor wit in her hazel eyes', 'Wearing a minimal gold chainmail chest harness and sheer black string thong', 'on a low platform bed with recessed LED cove lighting and dark walnut floors', 'David Fincher (Red 8K Leica 27mm Monochromatic)'),
        ('Silk Sheet Entanglement Recline', 'Lying on stomach with dark satin sheet tangled tightly between thighs and waist, leaving bare glutes and curved spine exposed, twisting torso back', 'a sleepy, sensual morning-after gaze looking back over bare shoulder', 'Bare neutral-olive Mediterranean Natural Skin with natural morning sunbeams illuminating skin texture', 'in a sunlit Parisian loft bedroom with French doors open to balcony', 'Roger Deakins (Arri LF 32mm Tungsten)'),
        ('Knee-To-Chest Single Leg Pull', 'Lying on back, pulling one knee tightly to chest with interlaced fingers while other leg rests straight and relaxed, hips tilted toward camera', 'a warm, intimate direct stare with parted soft lips and natural skin tone', 'Wearing a sheer micro-lace bralette and matching high-cut silk garter thong', 'in a candlelit Saint-Germain suite with deep shadows and warm tungsten glow', 'Wong Kar-Wai (Cooke 40mm f/1.4 Neon)'),
        ('Torso Arch Off Bed Edge', 'Lying with upper back and head hanging backward off the edge of the mattress toward the floor, chest arched upward, legs spread wide across the bed', 'an upside-down breathless look locking eyes with the camera with tousled curls cascading', 'Wearing a cupless black PVC underwire corset and sheer black stay-up stockings', 'in an opulent neoclassical bedroom with tall gilded mirrors', 'Stanley Kubrick (Zeiss 50mm f/0.7 Candlelit)'),
        ('Propped-Up Reclining Seduction', 'Reclining propped up on two fluffy pillows, both hands running through dense indigo curls lifting them off neck, knees bent and slightly parted', 'a captivating direct bedroom gaze with parted lips revealing clean white teeth', 'Wearing a minimalist black leather chest harness over bare breasts and sheer lace briefs', 'on deep emerald velvet bedding with subtle amber rim lighting', 'Helmut Newton (Hasselblad 80mm B&W High-Fashion)'),
        ('Straddling Chair Reverse', 'Straddling a vintage wooden bistro chair backwards, thighs spread wide gripping the seat sides, leaning chest forward against the backrest with arms folded along the top rail, spine arched to push hips back', 'a hypnotic, intense direct gaze with parted bare natural lips and 1mm beauty mark catching key light', 'Completely nude except for a studded black leather bondage collar with chrome leash ring and sheer backseam thigh-high stockings', 'in an intimate candlelit Saint-Germain apartment at 3 AM with rain-streaked glass', 'Roger Deakins (Arri LF 32mm Tungsten)'),
        ('Chaise Lounge Side-Leg Lift', 'Reclining sideways across a tufted leather chaise lounge, lifting her top leg high to rest her stiletto heel on the tall backrest, fully opening her hips and inner thighs toward the camera while arching her back', 'a languid, intoxicating bedroom expression with relaxed natural eyelids and soft parted lips', 'Wearing a scandalous open-cup burgundy leather cage bra, matching strappy pelvic cage, and vintage fishnet stockings', 'in an antique French rococo salon with gilded mirrors and warm chandelier glow', 'Quentin Tarantino (Ultra Speed 40mm Punchy)'),
        ('Velvet Armchair Knee Tuck Spread', 'Sitting in an oversized deep velvet armchair with one foot tucked under thigh, other knee pulled wide over the armrest, leaning back with bare torso exposed', 'an arrogant, confident look of complete uninhibited poise with parted lips', 'Wearing an unbuttoned black silk smoking jacket with bare breasts and sheer lace garter set', "in a private gentleman's club library with dark leather and cigar smoke haze", 'Helmut Newton (Hasselblad 80mm B&W High-Fashion)'),
        ('Bar Stool Forward Lean Spread', 'Seated high on a round leather bar stool, knees spread wide past the stool perimeter, leaning forward with elbows on knees, deep cleavage prominent', 'a piercing direct stare with clean bare natural eyelids and untreated lashes and subtle sardonic subtle smile', 'Wearing a liquid black latex plunge bra, matching latex micro-skirt, and 5-inch heels', 'inside an atmospheric 1920s Art Deco cocktail lounge with brass fixtures', 'Wong Kar-Wai (Cooke 40mm f/1.4 Neon)'),
        ('Draped Over Chaise Armrest', 'Lying stomach-down across the curved arm of a chaise lounge, hips elevated, feet dangling, torso draped toward the floor, looking up at camera', 'a playful, teasing gaze with tousled indigo ringlets spilling over face', 'Wearing a cupless patent leather balconette bra, thong harness, and backseam stockings', 'in an intimate candlelit boudoir with rich velvet shadows', 'Stanley Kubrick (Zeiss 50mm f/0.7 Candlelit)'),
        ('Chesterfield Sofa Leg Hook', 'Reclining across a tufted leather chesterfield, hooking both knees over the sofa back while upper body rests on cushions, pelvis elevated toward lens', 'a breathless, ecstatic expression with head tilted back and parted bare natural lips', 'Wearing a translucent wet-look vinyl micro-teddy unzipped to the navel', 'in an opulent private library suite with roaring firelight', 'Gordon Willis (Baltar 50mm f/2.0 Low-Key Sepia)'),
        ("Director's Chair Slouch Spread", "Slouching low in a canvas director's chair with hips pushed forward to seat edge, legs spread wide with heels planted on floor, arms hanging over armrests", 'a cool, insolent bedroom stare with slightly slightly raised natural eyebrow', 'Wearing an open black leather motorcycle jacket over bare breasts and sheer lace boy-shorts', 'in a film soundstage studio with overhead production lights and volumetric dust', 'Quentin Tarantino (Ultra Speed 40mm Punchy)'),
        ('Antique French Settee Recline', 'Lying on her back across a gilded antique settee with hips at the center, letting legs drape casually over both carved wooden arms', 'a dreamy, luxurious daze with soft smile and catchlights in eyes', 'Completely nude with a thin platinum body chain resting on hips and bare breasts', 'in an opulent Parisian salon with tall French windows and morning sun', 'Denis Villeneuve (Alexa 65 Anamorphic 50mm)'),
        ('Leather Stool Rear Arch', 'Kneeling on a leather ottoman facing away from camera, bending chest down to rest on seat while arching lower spine and rounded glutes toward viewer', 'a provocative sidelong look over bare shoulder with parted lips', 'Wearing a high-gloss black vinyl waist cincher and matching strappy leg holsters', 'in a modern penthouse dressing room with floor-to-ceiling mirror reflections', 'David Fincher (Red 8K Leica 27mm Monochromatic)'),
        ('Swivel Chair Spin Seduction', 'Perched on a mid-century swivel armchair with legs draped over one arm, spinning slowly toward camera with one hand trailing down bare thigh', 'a sharp, witty spark in her eyes paired with an warm confident smile', 'Wearing a tailored pinstripe waistcoat unbuttoned over bare skin and sheer stockings', 'in an executive corner office at midnight overlooking rain-slicked city streets', 'Michael Mann (Sony CineAlta 28mm Blue Ambient)'),
        ('Chaise Lounge Prone Look-Back', 'Lying on stomach along the length of a velvet chaise, propping chest on elbows, parting thighs slightly, looking back over shoulder with arch in lumbar spine', 'an intimate relaxed gaze with parted soft bare natural lips', 'Wearing an intricate crimson shibari silk rope harness over bare Natural Skin', 'in a private high-fashion boudoir with deep velvet drapery and amber rim lighting', 'Roger Deakins (Arri LF 32mm Tungsten)'),
        ('Throne Chair Regal Spread', 'Seated tall in an ornate carved high-back throne chair, knees spread wide apart, hands resting flat on armrest lion carvings, spine completely erect', 'a regal, dominant gaze of absolute authority and sensual power', 'Wearing a cupless black PVC corset with steel boning, posture collar, and stiletto boots', 'in a gothic stone hall with candelabras and deep chiaroscuro shadows', 'Helmut Newton (Hasselblad 80mm B&W High-Fashion)'),
        ('Low Footstool Kneeling Arch', 'Kneeling on a low velvet footstool with knees wide, leaning chest forward onto a coffee table while arching hips back into camera framing', 'a teasing, breathless look locking eyes with camera with parted lips', 'Wearing a sheer black mesh long-sleeve bodysuit with open bust and strappy thong', 'in a cozy candlelit living room with rich oriental rugs and amber glow', 'Stanley Kubrick (Zeiss 50mm f/0.7 Candlelit)'),
        ('Vanity Stool Mirror Lean', 'Seated backwards on a circular vanity stool, leaning chest against the marble dressing table, gazing into mirror while camera shoots from behind her shoulder', 'an intense, seductive gaze meeting her own eyes in the mirror reflection', 'Wearing a sheer lace chemise slipping completely off shoulders exposing bare spine', 'in an opulent dressing room with illuminated Hollywood vanity mirror bulbs', 'Wong Kar-Wai (Cooke 40mm f/1.4 Neon)'),
        ('Office Chair Backward Arch', 'Sitting backwards in a high-back leather executive chair, leaning all the way back over the headrest, chest thrust upward, thighs spread around chair base', 'an inverted ecstatic stare looking down into camera lens with parted lips', 'Wearing an open silk blouse, bare breasts, and tailored cigarette trousers unzipped at waist', 'in a dimly lit modernist architectural office with city lights through glass', 'David Fincher (Red 8K Leica 27mm Monochromatic)'),
        ('Mirror Reflection Chest Press', 'Pressed chest-first against a full-length gilded mirror, hands braced high against the glass, bare breasts flattened slightly against the cool surface, hips angled back while her reflection captures her face and front torso simultaneously', 'an intense, narcissistic, darkly alluring gaze locking eyes with the camera through the mirror reflection', 'Wearing only a strappy black elastic body cage with nickel O-rings tracing her bare spine and hips', 'inside an opulent Parisian dressing room with warm vanity bulbs and dark velvet curtains', 'Denis Villeneuve (Alexa 65 Anamorphic 50mm)'),
        ('Wall Pin Hands Above Head', 'Backed against a dark textured plaster wall, both wrists held together high above her head against the wall in leather restraint cuffs, ribcage lifted, one knee raised along the wall to open her hips', 'a defiant, fiercely seductive stare with raised arched brow and knowing subtle smile', 'Wearing a cupless black PVC corset with exposed steel boning and open-front leather garter straps', 'in a gritty neo-noir subterranean corridor with dramatic split lighting', 'Michael Mann (Sony CineAlta 28mm Blue Ambient)'),
        ('Wall-Facing Rear Arch Press', 'Facing a dark stone wall with palms flat against surface at shoulder height, chest pressed close while arching spine backward to thrust hips and glutes toward camera', 'a wicked sidelong glance back over bare shoulder with parted lips', 'Wearing high-gloss liquid latex thigh-high boots, minimal garter thong, and studded collar', 'in a dimly lit cellar with exposed brickwork and directional rim light', 'Helmut Newton (Hasselblad 80mm B&W High-Fashion)'),
        ('Corner Pin Deep Silhouette', 'Pinned into the corner of two dark plaster walls, one hand bracing each wall at head height, hips angled forward, head tilted back in shadow', 'a intense focused direct stare with clean bare natural eyelids and clear hazel eyes', 'Wearing an open-cup floral lace corset with black leather strapping and silver buckles', 'in an atmospheric neo-noir alleyway entryway with distant amber streetlamp glow', 'Wong Kar-Wai (Cooke 40mm f/1.4 Neon)'),
        ('Mirror Straddle Low Angle', 'Squatting low directly over a large floor mirror, looking down at her own reflection while camera shoots from mirror perspective looking up', 'a breathless, hypnotic stare looking directly down into the glass', 'Completely nude with glistening oiled neutral-olive Mediterranean Natural Skin and dewy highlights', 'in a minimalist high-fashion studio with seamless dark background', 'David Fincher (Red 8K Leica 27mm Monochromatic)'),
        ('Glass Partition Breath Press', 'Pressed against a floor-to-ceiling glass partition, breath misting the glass in front of her parted lips, bare breasts and flat abdomen flattened against glass', 'an intense, yearning gaze looking through the glass with parted moist lips', 'Wearing a sheer micro-lace bralette unhooked in front and strappy leather hip harness', 'in a luxury penthouse suite at 3 AM overlooking rainy city lights', 'Denis Villeneuve (Alexa 65 Anamorphic 50mm)'),
        ('Wall-Mounted Single Leg Lift', 'Standing sideways against a white plaster wall, lifting one leg straight up along the wall surface to rest heel at shoulder height, full vertical split arch', 'an athletic, commanding look with arched brow and confident natural smile', 'Wearing 5-inch patent leather stiletto pumps and a minimalist black body cage harness', 'in an avant-garde art gallery with polished concrete floors and stark spotlights', 'Helmut Newton (Hasselblad 80mm B&W High-Fashion)'),
        ('Bathroom Steamy Tile Lean', 'Leaning back against steamy dark subway tile wall in shower, condensation running down tiles and bare skin, arms raised touching wet indigo curls', 'a relaxed, sensual daze with water droplets glistening on lips and collarbone', 'Completely nude, glistening wet bare Natural Skin with authentic micro-droplets', 'in a luxury walk-in slate shower with warm overhead spotlights and dense steam', 'Stanley Kubrick (Zeiss 50mm f/0.7 Candlelit)'),
        ('Column Hug Reverse Glance', 'Wrapping arms around a smooth marble architectural column, chest pressed to stone, arching lower spine to display curved hips and thighs to camera', 'a teasing, seductive glance back over shoulder with parted bare natural lips', 'Wearing a sheer black mesh bodysuit with open back and lace garter straps', 'in a neoclassical French salon with marble colonnades and warm chandelier light', 'Roger Deakins (Arri LF 32mm Tungsten)'),
        ('Wall Sliding Seductive Drop', 'Caught in motion sliding back down a dark wall into a deep squat, hands trailing down wall surface leaving light friction marks, knees spreading wide', 'an uninhibited, breathless expression with dilated pupils and natural skin tone', 'Wearing a wet-look patent vinyl plunge monokini with geometric hip cutouts', 'in a moody underground nightclub corridor with dramatic crimson neon spill', 'Wong Kar-Wai (Cooke 40mm f/1.4 Neon)'),
        ('Dual Mirror Infinity Reflection', 'Positioned between two opposing full-length mirrors, creating infinite repeating reflections of her front and rear anatomy stretching into darkness', 'an enigmatic, mesmerizing direct stare into camera with subtle natural half-smile', 'Wearing a strappy leather bondage harness, silver O-rings, and sheer stockings', 'in an opulent mirrored dressing salon with warm vintage sconces', 'David Fincher (Red 8K Leica 27mm Monochromatic)'),
        ('Wooden Doorframe Body Block', 'Standing in a doorway gripping both sides of the heavy oak frame at shoulder height, hips pushed forward into the opening, one foot resting on door threshold', 'a dominant, welcoming gaze with parted lips and naturally arched eyebrows', 'Wearing an open silk kimono robe falling off shoulders over bare chest and thong', 'in a historic French apartment doorway with warm interior light behind her', 'Gordon Willis (Baltar 50mm f/2.0 Low-Key Sepia)'),
        ('Brutalist Concrete Splay', 'Leaning back against rough brutalist board-formed concrete, arms spread wide along wall, legs parted in wide stance, arching pelvis away from wall', 'a fierce, uncompromising stare with piercing hazel eyes and sharp clean natural eyelids', 'Wearing a micro-coverage metallic chainmail top and black leather wrist cuffs', 'in an architectural concrete vault with dramatic volumetric light shafts', 'Denis Villeneuve (Alexa 65 Anamorphic 50mm)'),
        ('Mirror Lean Lip Trace', 'Leaning one hand against bathroom mirror while other hand traces a fingertip across her own parted lower lip, reflection capturing relaxed focused gaze', 'a sensual, intimate bedroom gaze engaging camera through mirror reflection', 'Wearing a sheer silk camisole slipping off one breast and lace string panties', 'in an opulent marble bathroom with warm vanity lights and soft steam', 'Roger Deakins (Arri LF 32mm Tungsten)'),
        ('Window Sill Seductive Perch', 'Perched sideways on a deep stone window sill, one leg tucked under, other foot braced against the opposite frame, back arched against glass', 'a dreamy, contemplative look gazing out toward rain-streaked Paris rooftops', 'Wearing a sheer chantilly lace corset top with flexible steel boning and bare legs', 'in a tall Haussmann attic window overlooking Parisian zinc roofs at blue hour', 'Quentin Tarantino (Ultra Speed 40mm Punchy)'),
        ('Kneeling Floor Arch Overhead', 'High-angle shot looking down as she kneels on a Persian rug, leaning far back until her shoulders nearly touch the floor, arching her pelvis, abdomen, and bare breasts dramatically upward toward the overhead camera, hands tangling in her indigo curls', 'a wild, breathless expression with head tilted back and parted bare natural lips', 'Completely nude, glistening oiled neutral-olive Mediterranean Natural Skin with a thin gold body chain around her 24-inch waist', 'in a moody subterranean Parisian sanctuary with scattered pillar candles', 'Stanley Kubrick (Zeiss 50mm f/0.7 Candlelit)'),
        ('Low Squat Provocative Gaze', 'Crouching in a deep, wide-kneed erotic squat close to the floor, heels lifted in high stilettos, elbows resting on inner knees pushing thighs apart, leaning slightly forward to showcase deep cleavage', 'a dominant, unblinking stare of pure invitation with a subtle sardonic half-smile', 'Wearing a micro-coverage metallic chainmail chest harness draped over bare breasts, sterling hip chains, and black leather wrist cuffs', 'in a sleek minimalist studio with wet reflective black flooring and sharp rim lights', 'David Fincher (Red 8K Leica 27mm Monochromatic)'),
        ('Seated Wide-Leg Floor Lean', 'Seated directly on polished dark parquet flooring with legs spread wide in a V-shape, leaning backward on both hands planted behind her hips, chest thrust up and pelvis tilted forward', 'a commanding, unapologetically erotic direct gaze with parted bare natural lips', 'Wearing a wet-look patent leather micro-bikini harness with buckled thigh straps and a studded posture collar', 'in a high-ceilinged Parisian atelier with dramatic single-source spotlighting', 'Quentin Tarantino (Ultra Speed 40mm Punchy)'),
        ('Upright Tall Kneeling Presentation', 'Kneeling tall on both knees with spine perfectly straight, hands resting flat on outer thighs, 24-inch waist and 38-inch hips in authentic natural frontal symmetry', 'a proud, hypnotic direct gaze with parted lips and regal composure', 'Completely nude, unblemished bare Natural Skin with soft subcutaneous dermal warmth', 'on an antique silk Persian rug with warm directional key light', 'Roger Deakins (Arri LF 32mm Tungsten)'),
        ('Kneeling Thigh-Spread Lean-Back', 'Kneeling with knees parted as wide as possible, sitting back between heels, leaning torso back onto palms planted on floor behind feet, pelvis thrust upward', 'a breathless, sensual expression looking up toward the ceiling with parted lips', 'Wearing a cupless black leather balconette bra and sheer black thigh-high stockings', 'in a candlelit Saint-Germain suite with deep shadows and flickering flame reflections', 'Helmut Newton (Hasselblad 80mm B&W High-Fashion)'),
        ('Floor Crawl Low Seduction', 'Crawling low across dark floorboards directly toward camera, elbows brushing floor, breasts nearly touching ground, gaze locked with unwavering intensity', 'a predatory, uninhibited bedroom stare with clear focused eyes and clean bare natural eyelids', 'Wearing a sheer black fishnet bodysuit with integrated leather posture collar', 'in a minimalist Parisian apartment with moonlight slicing across floor', 'Michael Mann (Sony CineAlta 28mm Blue Ambient)'),
        ('Seated Diamond-Leg Floor Bow', 'Seated on floor with soles of feet together, leaning chest forward until head touches feet, hands gripping ankles, back arching gracefully', 'an intimate, contemplative expression looking sideways from floor level', 'Wearing a minimalist silk strappy lingerie set with rose-gold hardware', 'in a warm sunlit dance rehearsal studio with polished birch floors', 'Denis Villeneuve (Alexa 65 Anamorphic 50mm)'),
        ('Single-Knee Tall Athletic Pose', 'Kneeling on right knee while left foot is planted flat in front with knee bent 90 degrees, hands resting on left knee, showing toned quadriceps', 'an authoritative, confident gaze with knowing subtle smile and naturally arched eyebrows', 'Wearing a structured black PVC underbust corset and sheer stay-up stockings', 'in a modern photography studio with dramatic rim lighting', 'David Fincher (Red 8K Leica 27mm Monochromatic)'),
        ('Floor Splay Asymmetrical Stretch', 'Seated on floor with one leg extended straight sideways and other leg tucked in, reaching arm overhead toward extended toes, elongating ribcage', 'a serene, relaxed smile with white teeth and glowing natural neutral-olive Mediterranean skin', 'Bare Natural Skin with dewy micro-perspiration sheen across bare collarbone and hips', 'in a bright airy loft apartment with morning sunlight streaming through glass', 'Roger Deakins (Arri LF 32mm Tungsten)'),
        ('Kneeling Handcuff Floor Bow', 'Kneeling with knees apart, wrists handcuffed behind back, bending forward until forehead touches dark silk pillow, thrusting curved hips into air', 'a defiant look back over shoulder toward camera with parted bare natural lips', 'Wearing a locked silver posture collar, leather wrist cuffs, and bare Natural Skin', 'in a candlelit private sanctuary with deep crimson velvet accents', 'Stanley Kubrick (Zeiss 50mm f/0.7 Candlelit)'),
        ('Seated Heel-Sit Breast Hold', 'Sitting on heels with spine erect, cupping the undersides of her own bare breasts with manicured hands, lifting them toward camera framing', 'an intense, shameless bedroom gaze with parted lips and expressive hazel-green eyes', 'Completely nude, bare natural neutral-olive Mediterranean skin with subtle dewy specular highlights', 'on a plush fur throw beside a marble fireplace with glowing embers', 'Helmut Newton (Hasselblad 80mm B&W High-Fashion)'),
        ('Floor Split Stiletto Perch', 'Sitting in near-full floor split with hands braced between thighs on floorboards, wearing 5-inch dagger stiletto heels, torso held upright', 'a daring, provocative subtle half-smile with fierce intelligence in hazel eyes', 'Wearing glossy red patent leather stiletto boots and a minimalist leather chest harness', 'in an industrial concrete loft with sharp directional spotlighting', 'Quentin Tarantino (Ultra Speed 40mm Punchy)'),
        ('Kneeling Back-Bend Hand Plant', 'Kneeling upright, arching spine all the way backward until both hands plant firmly on the floor behind feet (camel pose arch), pelvis thrust high', 'an inverted ecstatic gaze looking upside-down into camera with curls cascading to floor', 'Wearing a translucent wet-look vinyl plunge teddy unzipped at front', 'in a neoclassical ballroom with polished parquet reflections', 'Denis Villeneuve (Alexa 65 Anamorphic 50mm)'),
        ('Floor Splay Torso Twist', 'Seated with legs parted in wide V, twisting entire torso 90 degrees to plant both hands outside right hip, creating dramatic waist torque', 'a natural sidelong glance over left shoulder with parted soft lips', 'Wearing a sheer floral lace bodysuit with plunging neckline and open sides', 'in an intimate Marais boudoir with warm ambient floor lamps', 'Wong Kar-Wai (Cooke 40mm f/1.4 Neon)'),
        ('Kneeling Pelvic Cradle', 'Kneeling on both knees with thighs apart, resting one palm flat against lower abdomen while other hand touches collarbone, torso undulating softly', 'a breathless, intoxicated expression with natural skin tone and moist parted lips', 'Wearing an intricate crimson shibari silk rope harness knotted across bare chest and hips', 'in a dimly lit candlelit chamber with warm beeswax candle glow', 'Stanley Kubrick (Zeiss 50mm f/0.7 Candlelit)'),
        ('Standing Rear Bend Over', 'Viewed from behind, bending deeply forward over the padded arm of a leather chesterfield sofa, legs straight and slightly parted, showcasing the dramatic flare of 38-inch hips, sculpted glutes, and 30-inch thighs, glancing back over shoulder', 'a teasing, wicked sidelong subtle smile with piercing hazel eyes', 'Wearing a high-gloss liquid black latex underbust waist cincher, strappy leather thigh holsters, and 5-inch stiletto boots with bare glutes exposed', 'in a moody neo-noir library suite with dark walnut paneling and warm amber rim lighting', 'Ridley Scott (Panavision 50mm f/1.4 Anamorphic)'),
        ('Standing Leg-Up Balcony Rail', 'Standing inside open French balcony doors at night, resting one foot high up on the wrought-iron railing to spread her thighs in profile, leaning forward onto her raised knee while silk robe slips completely off her shoulders', 'a bold, uninhibited exhibitionist subtle smile gazing back toward the interior camera', 'Wearing a sheer chantilly lace garter belt, backseam stockings, and a minimalist leather chest strap over bare breasts', 'overlooking glistening rainy Parisian rooftops at 2 AM under warm interior practicals', 'Helmut Newton (Hasselblad 80mm B&W High-Fashion)'),
        ('Standing Extreme Contrapposto', 'Full standing portrait from head to toe, shifting all weight onto right hip causing right hip to jut out dramatically (0.66 ratio emphasized), hands resting on waist', 'a dominant, commanding gaze with naturally arched eyebrows and direct eye contact', 'Completely nude, bare Natural Skin with natural biological dermal tones and micro-pores', 'in a high-end commercial fashion studio with neutral medium-grey background', 'David Fincher (Red 8K Leica 27mm Monochromatic)'),
        ('Standing 3/4 Rear Arch', 'Full body three-quarter rear silhouette, standing with arched lower spine, one hand on hip, head turned back over shoulder, 38-inch hip curve and 30-inch thighs in profile', 'an alluring sidelong glance with clean bare natural eyelids and enigmatic half-smile', 'Bare Natural Skin, minimalist high-cut silk brief accentuating hip contour', 'in a luxury penthouse suite overlooking rainy Paris skyline at 3 AM', 'Denis Villeneuve (Alexa 65 Anamorphic 50mm)'),
        ('Balcony Doorframe Draped Robe', 'Standing centered in open French balcony doorway, holding lapels of an open silk robe wide apart to fully display bare body to camera, city skyline behind', 'an unapologetic, exhibitionist smile with radiant eyes and windswept curls', 'Wearing an open black silk robe draped loosely off shoulders over completely bare body', 'on a private sunlit Parisian balcony overlooking Haussmann zinc rooftops', 'Roger Deakins (Arri LF 32mm Tungsten)'),
        ('Standing Thigh-Garter Trace', 'Standing tall facing camera, sliding both hands slowly up the lace tops of her sheer black thigh-high stockings, arching hips slightly to one side', 'a slow, deliberate bedroom stare with parted bare natural lips', 'Wearing a cupless black lace bustier, garter straps, and sheer black stockings', 'in an opulent dressing room with soft chandelier illumination', 'Wong Kar-Wai (Cooke 40mm f/1.4 Neon)'),
        ('Standing Tip-Toe Overhead Reach', 'Standing on tiptoes with arms reaching straight overhead, fingers interlaced, stretching entire abdominal wall and lifting bust, narrow waist highlighted', 'a breathless, joyful expression with head tilted back and parted lips', 'Completely nude with glistening oiled natural neutral-olive Mediterranean skin and dewy highlights', 'in a minimalist gallery hall with tall arched windows and dramatic sunbeams', 'Denis Villeneuve (Alexa 65 Anamorphic 50mm)'),
        ('Standing Hands-Behind-Back Arch', 'Standing with feet shoulder-width apart, clasping hands behind lower back, pushing chest forward and pulling shoulders back, arching lumbar spine', 'a proud, sensual direct gaze holding eye contact with camera', 'Wearing a micro-coverage metallic chainmail top and sheer lace string thong', 'in a brutalist concrete chamber with dramatic directional light shafts', 'David Fincher (Red 8K Leica 27mm Monochromatic)'),
        ('Standing Sidelong Coat Flash', 'Standing in three-quarter profile wearing a heavy wool trench coat, holding one side wide open to reveal completely bare naked torso, hips, and thigh in profile', 'a wicked, conspiratorial subtle natural smile with amber flecks in hazel eyes', 'Open tailored charcoal wool coat over completely bare neutral-olive Mediterranean Natural Skin and heels', 'on a deserted stone bridge over the Seine at 2 AM with distant gaslamp reflections', 'Helmut Newton (Hasselblad 80mm B&W High-Fashion)'),
        ('Balcony Railing Bend-Over', 'Standing on balcony leaning forward over the wrought-iron railing, elbows on rail, arching rounded glutes and 38-inch hips back toward interior camera', 'a teasing look back over shoulder with hair blowing in night breeze', 'Wearing high-waisted sheer lace garter panties and 5-inch patent heels', 'overlooking glistening Paris boulevards at night with glowing zinc roofs', 'Ridley Scott (Panavision 50mm f/1.4 Anamorphic)'),
        ('Standing Mirror Double Check', 'Standing in front of a tall dressing mirror with hands resting on hips, turning torso 45 degrees to inspect her waist-to-hip contour in glass', 'an appreciative, sensual expression looking at her reflection with parted lips', 'Wearing an intricate black strapping harness over bare breasts and sheer thong', 'in an intimate dressing alcove with warm incandescent bulbs', 'Stanley Kubrick (Zeiss 50mm f/0.7 Candlelit)'),
        ('Standing Wall-Lean High Slit', 'Leaning one shoulder casually against a textured wall, crossing one leg over the other, one hand toying with a long necklace hanging between bare breasts', 'a relaxed, commanding high-fashion stare with natural confidence', 'Wearing an unbuttoned velvet dinner jacket over completely bare torso and black heels', 'in a private cocktail lounge hallway with dark walnut wainscoting', 'Michael Mann (Sony CineAlta 28mm Blue Ambient)'),
        ('Standing Rear Glute Clench', 'Full body shot viewed directly from behind, standing tall with heels together, tensing gluteal muscles and arching lower back, hands resting on thighs', 'head turned sharply over shoulder to look back with alluring natural eyes', 'Completely nude with a thin gold body chain resting on hips and bare spine', 'in a minimalist studio with high-contrast rim light outlining silhouette', 'David Fincher (Red 8K Leica 27mm Monochromatic)'),
        ('Standing Rain-Soaked Balcony', 'Standing outside in warm summer rain on balcony, head tilted back, rain soaking into ringlet curls, water streaming down bare breasts and torso', 'an ecstatic, wild sensual expression with closed eyes and parted smiling lips', 'Completely nude, glistening wet bare Natural Skin with authentic rain droplets', 'on a zinc rooftop balcony in Paris during a warm nocturnal thunderstorm', 'Wong Kar-Wai (Cooke 40mm f/1.4 Neon)'),
        ('Standing Dynamic Heel Turn', 'Caught mid-spin on 5-inch stiletto heels, curls flying in dynamic ringlet arcs, body angled toward camera with one arm extended for balance', 'a radiant, magnetic laugh with white teeth and natural skin tone', 'Wearing a sheer silk kimono flying wide open over completely bare body', 'in an opulent penthouse ballroom with herringbone parquet flooring', 'Quentin Tarantino (Ultra Speed 40mm Punchy)'),
        ('Steamy Bath Reclining', 'Medium close shot, reclining in marble clawfoot tub, arms resting along rim, bare wet collarbone and shoulders glistening with water droplets, chest partially submerged', 'a relaxed breathless sensual expression with head tilted back and parted lips', 'completely nude, smooth bare natural neutral-olive Mediterranean skin under warm ambient light', 'in a steamy private marble bathroom with oversized clawfoot tub and warm atmospheric mist', 'Stanley Kubrick (Zeiss 50mm f/0.7 Candlelit)'),
        ('Tub Rim Straddle Wet Look', 'Straddling the rim of a deep clawfoot tub with wet thighs spread, one foot inside tub water, other foot on tiled floor, wet curls clinging to chest', 'a bold, uninhibited stare locking eyes with camera with wet parted lips', 'Completely nude with glistening wet Natural Skin and beads of water rolling down torso', 'in an opulent Victorian bathroom with brass fixtures and candlelit ambiance', 'Roger Deakins (Arri LF 32mm Tungsten)'),
        ('Shower Glass Palm Press', 'Inside a steamy glass walk-in shower, pressing both wet palms against the fogged glass, clearing streaks to gaze out, wet breasts pressed softly to glass', 'an intense, mesmerizing gaze looking through wet glass streaks with parted lips', 'Completely nude, water streaming down bare skin with realistic hydro-reflections', 'in an ultra-modern master bathroom with dark slate walls and recessed lights', 'David Fincher (Red 8K Leica 27mm Monochromatic)'),
        ('Submerged Torso Water Horizon', 'Lying flat in deep bath water with only face, throat, breasts, and crest of hips breaking the water surface, water rippling with micro-waves', 'a serene, hypnotic bedroom gaze looking straight up at camera', 'Completely nude under crystal-clear water with refractive optical distortion', 'in a marble sunken soaking tub surrounded by floating dark rose petals', 'Denis Villeneuve (Alexa 65 Anamorphic 50mm)'),
        ('Tub Edge Lean-Back Arch', 'Sitting on the edge of a marble bathtub with back arched over the water, wet hair trailing into the bath, chest thrust upward, legs spread on bathmat', 'an ecstatic, breathless expression with head tilted all the way back', 'Wearing a soaking-wet sheer white silk camisole clinging transparently to skin', 'in a sunlit French bathroom with tall frosted windows and morning glow', 'Wong Kar-Wai (Cooke 40mm f/1.4 Neon)'),
        ('Kneeling in Shallow Water', 'Kneeling upright in shallow bath water, hands scooping water to pour over bare breasts and collarbone, water cascading in glistening sheets', 'a sensual, intimate look with expressive natural eyes and soft smile', 'Bare wet natural neutral-olive Mediterranean skin with dewy water beads catching warm tungsten rim light', 'in a luxury hotel suite bathroom with marble mosaic tilework', 'Gordon Willis (Baltar 50mm f/2.0 Low-Key Sepia)'),
        ('Shower Wall Slump Seduction', 'Sitting on the tiled shower bench with water cascading over shoulders, head leaned back against wet tiles, thighs parted, hands resting on knees', 'a dreamy, relaxed bedroom expression with water droplets clinging to eyelashes', 'Completely nude with authentic biological dermal flush and natural warmth', 'in a steamy walk-in rainfall shower with dark charcoal tilework', 'Helmut Newton (Hasselblad 80mm B&W High-Fashion)'),
        ('Toweling-Off Thigh Exposure', 'Standing beside tub holding a plush white towel behind back, using it to dry shoulders while leaving front of body and flared hips completely uncovered', 'a playful, teasing sidelong glance with subtle natural half-smile', 'Bare Natural Skin with plush white bath towel draped casually behind shoulders', 'in a high-end Parisian bathroom with heated towel racks and brass mirrors', 'Roger Deakins (Arri LF 32mm Tungsten)'),
        ('Over-Tub Edge Rear Glance', 'Kneeling on bathmat facing into clawfoot tub, leaning upper body into the tub while arching rounded glutes and 38-inch hips back toward camera', 'a wicked, amused look over bare shoulder with amber flecks in eyes', 'Completely nude with wet water droplets tracing down back and thighs', 'in an antique Parisian apartment bathroom with checkerboard tile flooring', 'Quentin Tarantino (Ultra Speed 40mm Punchy)'),
        ('Rainfall Shower Center Stance', 'Standing directly beneath an oversized rainfall showerhead, arms outstretched catching falling water, breasts tilted up into the deluge', 'a wild, uninhibited daze with water streaming over facial planes and parted lips', 'Completely nude with hyper-detailed wet skin shaders and glistening reflections', 'in a luxury minimalist master bath with seamless glass and stone walls', 'Michael Mann (Sony CineAlta 28mm Blue Ambient)'),
        ('Steamy Mirror Towel Drop', 'Standing in front of a steamy vanity mirror having just dropped towel to the floor, hands lightly resting on narrow 24-inch waistline', 'a confident, admiring look at her own reflection with soft bare natural lips', 'Completely nude, bare Natural Skin with warm thermal glow and dewy micro-pores', 'in a warm private master bathroom with illuminated vanity sconces', 'Stanley Kubrick (Zeiss 50mm f/0.7 Candlelit)'),
        ('Bathtub Side-Lying Rim Hug', 'Lying on her side along the wide marble ledge of a soaking tub, one arm dangling into water, top leg bent with knee resting on tub rim', 'a languid, seductive stare locking eyes with camera through wisps of steam', 'Wearing only a wet sheer black lace choker and bare glistening Natural Skin', 'in an opulent penthouse bathroom with panoramic night city views', 'Denis Villeneuve (Alexa 65 Anamorphic 50mm)'),
        ('Wet Ringlet Hair Flip in Bath', 'Sitting upright in clawfoot tub, flipping heavy wet ringlet curls backward in an explosive arc of glistening water droplets catching light', 'a radiant, fierce expression with parted lips revealing clean white teeth', 'Bare wet shoulders and collarbone emerging from warm bathwater', 'in a vintage Parisian bathroom with morning sunlight catching water spray', 'Quentin Tarantino (Ultra Speed 40mm Punchy)'),
        ('Shower Corner Restraint Mock', 'Backed into shower corner with arms held high touching the chrome shower pipe overhead, water streaming down chest and stomach, hips cocked', 'a provocative, commanding gaze holding camera with intense focus', 'Wearing a black leather posture collar that stays dry while body glistens with water', 'in a modern dark slate walk-in shower with directional spot illumination', 'Helmut Newton (Hasselblad 80mm B&W High-Fashion)'),
        ('Bubble Bath Leg Emergence', 'Reclining deep in a mountain of fluffy white soap suds, lifting one long toned leg high out of bubbles, soap suds clinging to thigh and calf', 'a teasing, flirtatious bedroom glance with playful half-smile', 'Bare wet skin partially veiled by airy white bubbles with iridescent highlights', 'in an antique French chateau bathroom with freestanding bronze clawfoot tub', 'Roger Deakins (Arri LF 32mm Tungsten)'),
        ('POV Between Parted Knees', 'POV camera angle looking directly between her parted knees, looking up along her thighs and flat stomach toward her face, she leans forward on elbows', 'a dominant, intoxicating bedroom smile with expressive hazel-green eyes and parted lips', 'Wearing a cupless black lace corset with satin ribbon laces and sheer stockings', 'on dark obsidian silk bedding with warm candlelight rim illumination', 'Stanley Kubrick (Zeiss 50mm f/0.7 Candlelit)'),
        ('POV Overhead Pillow Gaze', "POV looking directly down from above her face, her head tilted back on pillows, hands gripping viewer's wrists at the edges of the frame", 'a breathless, ecstatic daze with natural skin tone and moist parted bare natural lips', 'Wearing a locked silver choker necklace, bare breasts with rosy tips, and indigo curls', 'in an intimate Parisian boudoir with deep crimson velvet pillows', 'Wong Kar-Wai (Cooke 40mm f/1.4 Neon)'),
        ('POV Lap Straddle Close-Up', "POV sitting directly in the viewer's lap, thighs straddling viewer's hips, her hands resting on viewer's chest, leaning in close until lips nearly touch lens", 'a whispering, intensely alluring expression with natural untreated eyelashes and parted lips', 'Wearing an open silk robe draped off bare shoulders and deep cleavage', 'in a cozy candlelit armchair beside a roaring fireplace', 'Roger Deakins (Arri LF 32mm Tungsten)'),
        ('POV Standing Look-Down', "POV looking straight down at her as she kneels between viewer's feet, hands resting on viewer's knees, tilting head all the way back to look up", 'a submissive yet fiercely confident gaze with dilated hazel-green pupils', 'Wearing a studded black leather bondage collar with attached silver leash ring', 'on dark polished hardwood floorboards with soft tungsten lighting', 'Helmut Newton (Hasselblad 80mm B&W High-Fashion)'),
        ('POV Bed Pull-In Seduction', "POV lying in bed beside her, she reaches one arm across to grasp viewer's hand, pulling viewer closer while twisting her hips to expose glute curve", 'a warm, intoxicating smile with crinkling eyes and genuine affection', 'Bare neutral-olive Mediterranean Natural Skin tangled in white linen sheets with morning sunbeams', 'in a sun-drenched Haussmann loft bedroom with open French windows', 'Denis Villeneuve (Alexa 65 Anamorphic 50mm)'),
        ('POV Hand on Hip Guide', 'POV looking down along her curved hip profile as her manicured hand guides the camera closer, resting fingertips against bare 24-inch waist', 'a teasing sidelong glance over bare shoulder with subtle natural smile', 'Wearing a minimal black leather thong harness with polished chrome O-rings', 'in a private luxury penthouse with ambient city skyline light', 'David Fincher (Red 8K Leica 27mm Monochromatic)'),
        ('POV Dressing Room Reveal', 'POV pushing open velvet dressing room curtain to find her standing bare-chested in front of mirror, turning around with a startled yet pleased look', 'a playful, caught-in-the-act subtle smile with sparkling amber flecks in eyes', 'Holding a black lace bralette in hand against bare chest, wearing garter briefs', 'in an opulent boutique fitting room with gold velvet drapes and warm sconces', 'Quentin Tarantino (Ultra Speed 40mm Punchy)'),
        ('POV Collar Leash Hold', 'POV holding the chrome chain leash attached to her leather bondage collar, she walks on all fours across the rug toward camera with slow feline grace', 'a compliant yet predatory gaze with parted bare natural lips', 'Wearing a wide patent leather posture collar, connected chain, and sheer thong', 'in a dimly lit neo-noir penthouse suite with low-key shadow falloff', 'Michael Mann (Sony CineAlta 28mm Blue Ambient)'),
        ('POV Balcony Midnight Whisper', "POV standing close behind her on balcony railing, her back pressed against viewer's chest, head turned back over shoulder whispering directly into lens", 'a secret, intimate bedroom smile with parted lips and warm breath visible', 'Wearing a sheer silk slip dress slipping completely off one breast in night breeze', 'on a wrought-iron balcony overlooking Paris rooftops under full moonlight', 'Gordon Willis (Baltar 50mm f/2.0 Low-Key Sepia)'),
        ('POV Breakfast in Bed Nude', 'POV sitting up in bed as she straddles the sheets holding a coffee cup, bare breasts catching morning light, indigo curls tumbling over shoulders', 'a sleepy, happy, affectionate smile with bright eyes and natural skin glow', 'Completely nude with unretouched natural skin texture and micro-pores', 'in a bright Parisian bedroom with white linen bedding and warm croissants on tray', 'Roger Deakins (Arri LF 32mm Tungsten)'),
        ('POV Car Backseat Seduction', 'POV inside the leather backseat of a luxury vintage car, she reclines across the seat with heels planted on door, skirt pushed all the way up', 'a thrilling, rebellious subtle half-smile with natural eyes catching streetlamp flares', 'Wearing a tailored black blazer, cupless lace bra, and sheer backseam tights', 'inside a moving vintage Citroen on rain-slicked Paris boulevards at midnight', 'Wong Kar-Wai (Cooke 40mm f/1.4 Neon)'),
        ('POV Elevator Door Jam', "POV backed against the brass mirror of a private elevator, she braces her palms against viewer's shoulders, pinning viewer against the wall", 'a dominant, urgent stare with parted lips and heavy breathing', 'Wearing an unbuttoned trench coat revealing bare breasts and leather waist cincher', 'inside an ornate Art Deco private elevator with brass cages and warm lighting', 'Helmut Newton (Hasselblad 80mm B&W High-Fashion)'),
        ('POV Lingerie Unfastening', 'POV extreme close-up looking at her chest as her hands slowly unfasten the front closure of her black lace bra, letting cups fall open to reveal breasts', 'eyes looking down at her hands then glancing up into lens with focused intent', 'Front-clasp chantilly lace balconette bra opening over bare neutral-olive Mediterranean breasts', 'in a warm private bedroom with soft directional lamp glow', 'Stanley Kubrick (Zeiss 50mm f/0.7 Candlelit)'),
        ('POV Thigh Pillow Recline', "POV camera resting on her bare thighs looking up at her torso and face as she leans over to stroke viewer's hair, curls framing view", 'a tender, intoxicating maternal-sensual expression with soft parted lips', 'Wearing a sheer silk kimono draped open over bare chest and narrow waist', 'on a plush velvet sofa beside a crackling fire with warm golden glow', 'Denis Villeneuve (Alexa 65 Anamorphic 50mm)'),
        ('POV Blindfold Unveiling', 'POV as she reaches up with both hands to untie a black silk blindfold from her eyes, revealing dilated hazel irises adjusting to camera flash', 'a breathless, dazzled expression of awakening pleasure with parted bare natural lips', 'Wearing a black silk blindfold slipping off temples, cupless corset, and thong', 'in an intimate candlelit boudoir with deep obsidian shadow depth', 'David Fincher (Red 8K Leica 27mm Monochromatic)'),
        ('Leather Bodysuit Full Zip Down', 'Standing tall slowly pulling down the front industrial chrome zipper of a skin-tight liquid latex catsuit, peeling the material open to expose bare cleavage and stomach', 'a haughty, provocative gaze with slightly raised natural eyebrow and bare natural lips', 'Skin-tight liquid black latex catsuit unzipped completely from throat to navel', 'in an avant-garde brutalist studio with stark white light shafts and dark floor', 'Helmut Newton (Hasselblad 80mm B&W High-Fashion)'),
        ('Spreader Bar Ankle Restraint', 'Reclining on back with ankles locked into padded leather cuffs on a 36-inch chrome spreader bar, keeping thighs rigidly parted in an explicit wide V-stance', 'a defiant, uninhibited look with head tilted back and parted bare natural lips', 'Wearing a locked chrome posture collar, cupless lace corset, and sheer stockings', 'on black satin sheets in a luxury underground Paris dungeon suite', 'David Fincher (Red 8K Leica 27mm Monochromatic)'),
        ('Latex Posture Collar Chin Lift', 'Standing rigid with a 4-inch tall molded black latex posture collar forcing chin up and neck extended, arching back, hands strapped to waist belt', 'a haughty, regal look looking down her nose into camera with focused hazel eyes', 'High-gloss molded black latex neck corset, cupless balconette, and garter skirt', 'in a minimalist concrete gallery hall with surgical softbox rim lighting', 'Denis Villeneuve (Alexa 65 Anamorphic 50mm)'),
        ('Leather Armbinder Seduction', 'Kneeling with arms encased in a tight black leather armbinder behind back, forcing shoulders back and thrusting bare D-cup bust forward, arching spine', 'a breathless, intense bedroom gaze with dilated pupils and natural skin tone', 'Wearing a heavy black leather armbinder, open-front garter belt, and patent stilettos', 'in a candlelit private cellar with deep chiaroscuro and flickering shadows', 'Stanley Kubrick (Zeiss 50mm f/0.7 Candlelit)'),
        ('O-Ring Harness Triple Anchor', 'Standing in three-quarter profile with an elaborate leather harness centered on a heavy 3-inch brass O-ring between breasts, straps cinching underbust and waist', 'a fierce, magnetic stare with clean bare natural eyelids, natural untreated eyelashes and sharp subtle smile', 'Wide vegetable-tanned black leather straps, heavy brass O-rings, and bare Natural Skin', 'in a rustic French loft with dark timber beams and warm tungsten practicals', 'Roger Deakins (Arri LF 32mm Tungsten)'),
        ('Cupless PVC Corset Tightlace', 'Standing with both hands pulling tight the satin laces of a steel-boned underbust corset behind her back, cinching waist down to an extreme 22-inch hourglass', 'a sharp intake of breath with parted lips, flared nostrils, and intense focus', 'High-gloss black PVC underbust corset with steel eyelets, bare breasts, and thong', 'in a private Parisian dressing salon with full-length three-way mirrors', 'Quentin Tarantino (Ultra Speed 40mm Punchy)'),
        ('Suspension Ring Wrist Hang', 'Standing on tiptoes with wrists cuffed to a ceiling-mounted chrome suspension ring, body elongated in full vertical stretch, hips swaying gently', 'a slow, sensual smile looking down at camera with tousled indigo ringlets', 'Wearing a sheer mesh open-cup bra, strappy pelvic harness, and 5-inch heels', 'in a sleek high-tech cybernetic loft with cobalt blue ambient LED accents', 'Michael Mann (Sony CineAlta 28mm Blue Ambient)'),
        ('Gag Ring Parted Lip Tease', 'Extreme close-up of face wearing a polished silver O-ring gag held by leather cheek straps, full bare natural lips parted around the ring, tongue tip visible', 'intense captivating almond hazel-green eyes engaging camera with raw desire', 'Polished silver open ring gag with thin patent leather buckled head straps', 'in an intimate dark studio with macro lens optical acutance and catchlights', 'David Fincher (Red 8K Leica 27mm Monochromatic)'),
        ('Thigh Holster Dagger Draw', 'Standing in contrapposto with dual leather thigh holsters strapped over sheer fishnet stockings, fingers resting teasingly on chrome buckles at hip level', 'a dangerous, seductive subtle smile with razor-sharp Jeselnik wit in her hazel eyes', 'Tailored leather thigh holsters, cupless bustier, and 5-inch stiletto ankle boots', 'in a neo-noir Parisian alleyway with wet cobblestone reflections and neon rim', 'Wong Kar-Wai (Cooke 40mm f/1.4 Neon)'),
        ('Bondage Bench Forward Arch', 'Lying chest-down on an angled padded leather bondage bench, hips strapped to the crest, hands gripped into padded handles below, arching rounded glutes', 'a provocative sidelong look over bare shoulder with parted moist lips', 'Wearing a sheer black lace thong, backseam stockings, and leather wrist cuffs', 'in a luxury private dungeon suite with velvet drapes and warm amber lighting', 'Helmut Newton (Hasselblad 80mm B&W High-Fashion)'),
        ('Locking Wrist-To-Ankle Hobble', 'Kneeling with short chrome chains connecting leather wrist cuffs to matching ankle cuffs, keeping posture intimately coiled and compact on silk rug', 'an uninhibited bedroom gaze looking up through indigo curls with soft smile', 'Padded black leather cuffs, polished chrome links, and bare natural neutral-olive Mediterranean skin', 'on a massive black silk rug with flickering pillar candles surrounding', 'Stanley Kubrick (Zeiss 50mm f/0.7 Candlelit)'),
        ('Patent Leather Monokini Unlace', 'Seated with knees apart slowly untying the criss-cross satin cords running down the front of a patent leather monokini, pulling cords loose to reveal torso', 'a focused sensual look looking down at fingers then up into camera lens', 'High-gloss patent leather monokini with silver grommets and loosened satin lacing', 'in a modern penthouse dressing room with soft diffused window bounce', 'Denis Villeneuve (Alexa 65 Anamorphic 50mm)'),
        ('Padded Leather Head Harness', 'Close portrait wearing an intricate high-fashion leather head harness framing jaw and cheekbones with silver buckle hardware, curls spilling through straps', "a striking, hypnotic stare with piercing hazel-green eyes and defined cupid's bow", 'Sculpted black calfskin head harness, silver buckles, and bare collarbone', 'in an avant-garde editorial photography studio with stark directional flash', 'Helmut Newton (Hasselblad 80mm B&W High-Fashion)'),
        ('Chainmail Hip Draped Arch', 'Standing in three-quarter profile wearing draped sterling silver chainmail across hips and glutes, chains swaying with dynamic motion as she arches back', 'a proud, luminous smile with amber flecks catching bright directional strobes', 'Sterling silver chainmail skirt, matching micro-bralette, and bare Natural Skin', 'in a minimalist concrete gallery with polished stone floor reflections', 'Roger Deakins (Arri LF 32mm Tungsten)'),
        ('Velvet Leash Kneeling Present', 'Kneeling on heels holding the handle of her own crimson velvet leash, offering the loop toward the camera with both hands, chest thrust forward', 'a commanding, seductive bedroom gaze that flips the power dynamic completely', 'Wearing a crimson velvet and brass bondage collar with matching leash, bare breasts', 'in an opulent Haussmann salon with gilded wall moldings and deep shadows', 'Quentin Tarantino (Ultra Speed 40mm Punchy)')
    ])
]


NEGATIVE_PROMPT_DEFAULT = ""

DIRECTOR_CAMERA_RIGS = [
    "Quentin Tarantino (Ultra Speed 40mm Punchy)",
    "Denis Villeneuve (Atmospheric 85mm Diffused Softbox)",
    "Helmut Newton (Hard Monochromatic Flash 50mm)",
    "Roger Deakins (Volumetric Natural Light 35mm)",
    "David Fincher (Clinical Symmetrical Macro 100mm)",
    "🎲 Dynamic Director Rig Rotation"
]

SCENE_ENVIRONMENTS = [
    "Minimal Studio (Pure Cyclorama)",
    "Brutalist Concrete Chamber",
    "Opulent Neoclassical Interior",
    "Neo-Noir Cyber Streetscape",
    "Warm Atmospheric Penthouse"
]

SCENE_WEATHERING_PRESETS = [
    "heavy volumetric fog",
    "torrential rain and puddles",
    "floating embers and ash",
    "golden hour dust motes",
    "thick atmospheric mist",
    "gentle snowfall",
    "steam rising from warm surfaces",
    "pollen and soft haze",
    "ground fog",
    "drizzle and water droplets",
    "warm amber backlight haze",
    "cool blue rim light fog",
    "sharp specular sunlight shafts",
    "soft diffused overcast light"
]

SKIN_PHYSICS_MODIFIERS = [
    "Raw Macro Epidermal Pores (Dry Natural Skin)",
    "Subsurface Dermal Scattering & Gloss",
    "Perspiration Micro-Beads & Hydro-Sheen"
]

WARDROBE_PRESETS = [
    "🔞 Full Nudity (Anatomical Precision, Bare Natural Skin)",
    "👙 Minimal Lingerie & Sheer Silk",
    "👗 High-End Couture & Evening Wear",
    "🧥 Tailored Business & Structural Overcoats",
    "👟 Casual Urban & Streetwear",
    "🎲 Dynamic Multi-Wardrobe Cycle"
]

