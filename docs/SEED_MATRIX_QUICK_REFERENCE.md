# Vespera ZIT 40-Round Matrix Sweep :: Seed Quick Reference Guide
================================================================================
> **Total Capacity**: 2,600 Deterministic Batch Images (40 Rounds × 65 Poses per Round)  
> **Golden Rule**: Every single seed number maps deterministically to a specific **Round**, **Tier**, **Slot**, **Pose**, **Wardrobe**, and **Cinematography Rig** across all five tiers (`T1` through `T5`).

---

## 1. Quick Mathematical Formula
To find any exact slot or jump directly to a round/tier:
* **Round Number ($R$)**: `Round = ((Seed - 1) // 65) + 1` *(from R1 to R40)*
* **Round Start Seed**: `Seed_Start = (R - 1) * 65 + 1`
* **Tier 1 (Portraits)**: `Seeds (R - 1)*65 + 1` through `(R - 1)*65 + 15` *(15 Slots)*
* **Tier 2 (Anatomy/Boudoir)**: `Seeds (R - 1)*65 + 16` through `(R - 1)*65 + 25` *(10 Slots)*
* **Tier 3 (Couture Wardrobe)**: `Seeds (R - 1)*65 + 26` through `(R - 1)*65 + 40` *(15 Slots)*
* **Tier 4 (Spatial Awareness)**: `Seeds (R - 1)*65 + 41` through `(R - 1)*65 + 50` *(10 Slots)*
* **Tier 5 (Explicit After-Hours)**: `Seeds (R - 1)*65 + 51` through `(R - 1)*65 + 65` *(15 Slots per Round)*  
  *(Cycled across all 150 explicit & bondage poses in 10-round archetype blocks)*

---

### 1.1 Generating Fresh Takes & Re-rolling Flawed Seeds (The Anti-Artifact Law)
If a render suffers from a random diffusion fluke (e.g. merged fingers, extra limbs, or imperfect pupil gaze), you never need to alter the prompt, lighting, or wardrobe:

* **The Take Formula**: To generate a brand-new take of the exact same slot with fresh latent noise, add the **Cycle Capacity** to the seed:
  * In **1-Round Sweep (65 Poses)**: Add **65** (Seed + 65 = Take 2, Seed + 130 = Take 3).
    - *Example*: If Seed 18 has a hand artifact, running Seed 83 generates the identical pose, outfit, and lighting with a clean noise roll (T2_03_R1_Take2_Standing_Frontal_Contrapposto).
  * In **5-Round Mega Sweep (325 Poses)**: Add **325** (Seed + 325 = Take 2).
  * In **40-Round Matrix Sweep (2,600 Poses)**: Add **2,600** (Seed + 2600 = Take 2).
* **Automatic Take Tagging**: The engine automatically tags output files with _Take2_, _Take3_, etc., so files are never overwritten and you can pick the best render!

---

## 2. 40-Round Master Matrix Lookup Table (All 5 Tiers)

| Round | Theme / Lighting Rig | Tier 1: Portraits | Tier 2: Anatomy | Tier 3: Couture | Tier 4: Spatial | Tier 5: Explicit & Bondage |
|:---:|:---|:---:|:---:|:---:|:---:|:---|
| **R01** | Pristine Haussmannian Studio (Deakins daylight) | `1 – 15` | `16 – 25` | `26 – 40` | `41 – 50` | `51 – 65` *(Archetype 1: Bondage Lingerie & Arched Boudoir)* |
| **R02** | Chiaroscuro & Low-Key Drama (Rembrandt tungsten) | `66 – 80` | `81 – 90` | `91 – 105` | `106 – 115` | `116 – 130` *(Archetype 2: All-Fours & Lumbar Arches)* |
| **R03** | Cool High-Key Daylight (Marais atelier windows) | `131 – 145` | `146 – 155` | `156 – 170` | `171 – 180` | `181 – 195` *(Archetype 3: Reclining & Luxury Fur Throws)* |
| **R04** | Warm Golden Hour & Sunset Rake (Balcony zinc roofs) | `196 – 210` | `211 – 220` | `221 – 235` | `236 – 245` | `246 – 260` *(Archetype 4: Standing & Wall-Supported Kink)* |
| **R05** | Wong Kar-Wai Neon Nocturne (Saint-Germain 2 AM) | `261 – 275` | `276 – 285` | `286 – 300` | `301 – 310` | `311 – 325` *(Archetype 5: Furniture Contacts & Straddles)* |
| **R06** | Stanley Kubrick Candlelit Opulence (Beeswax flames) | `326 – 340` | `341 – 350` | `351 – 365` | `366 – 375` | `376 – 390` *(Archetype 6: POV & Direct Intimacy)* |
| **R07** | Pont Alexandre III Blue Hour Mist (Gaslamps) | `391 – 405` | `406 – 415` | `416 – 430` | `431 – 440` | `441 – 455` *(Archetype 7: Latex, Leather & Harnesses)* |
| **R08** | Helmut Newton Direct Flash (Opera marble foyer) | `456 – 470` | `471 – 480` | `481 – 495` | `496 – 505` | `506 – 520` *(Archetype 8: Mirror Reflections & Doubling)* |
| **R09** | Denis Villeneuve Volumetric Fog (Brutalist concrete) | `521 – 535` | `536 – 545` | `546 – 560` | `561 – 570` | `571 – 585` *(Archetype 9: Extreme Kneeling & Submissions)* |
| **R10** | Midnight Rain & Sodium Vapor (Rue de l'Abreuvoir) | `586 – 600` | `601 – 610` | `611 – 625` | `626 – 635` | `636 – 650` *(Archetype 10: High-Drama & Apex Tension)* |
| **R11** | Belle Époque Covered Arcade (Passage Panoramas) | `651 – 665` | `666 – 675` | `676 – 690` | `691 – 700` | `701 – 715` *(Archetype 1: Bondage Lingerie & Arched Boudoir (V2))* |
| **R12** | Grand Palais Glass Dome Daylight (Steel canopy) | `716 – 730` | `731 – 740` | `741 – 755` | `756 – 765` | `766 – 780` *(Archetype 2: All-Fours & Lumbar Arches (V2))* |
| **R13** | Michael Mann Cobalt Cyber Sanctuary (Penthouse) | `781 – 795` | `796 – 805` | `806 – 820` | `821 – 830` | `831 – 845` *(Archetype 3: Reclining & Luxury Throws (V2))* |
| **R14** | Tuileries Autumn Golden Afternoon (Chestnut trees) | `846 – 860` | `861 – 870` | `871 – 885` | `886 – 895` | `896 – 910` *(Archetype 4: Standing & Wall-Pins (V2))* |
| **R15** | Roger Deakins Solitary Window Key (Marais loft) | `911 – 925` | `926 – 935` | `936 – 950` | `951 – 960` | `961 – 975` *(Archetype 5: Furniture Contacts (V2))* |
| **R16** | Opulent Opera Garnier Loge (Velvet box drapes) | `976 – 990` | `991 – 1000` | `1001 – 1015` | `1016 – 1025` | `1026 – 1040` *(Archetype 6: POV & Direct Intimacy (V2))* |
| **R17** | Morning Café de Flore Terrace (Woven rattan chairs) | `1041 – 1055` | `1056 – 1065` | `1066 – 1080` | `1081 – 1090` | `1091 – 1105` *(Archetype 7: Latex, Leather & Straps (V2))* |
| **R18** | Seine Embankment Fog & Gaslight (Quai Tournelle) | `1106 – 1120` | `1121 – 1130` | `1131 – 1145` | `1146 – 1155` | `1156 – 1170` *(Archetype 8: Mirror Reflections (V2))* |
| **R19** | Contemporary Concrete Art Pavilion (Geometric louvers) | `1171 – 1185` | `1186 – 1195` | `1196 – 1210` | `1211 – 1220` | `1221 – 1235` *(Archetype 9: Kneeling & Floor Arches (V2))* |
| **R20** | Montmartre Vineyard Twilight (Bistro lanterns) | `1236 – 1250` | `1251 – 1260` | `1261 – 1275` | `1276 – 1285` | `1286 – 1300` *(Archetype 10: Apex Shibari Suspension (V2))* |
| **R21** | David Fincher Clinical Precision (Smoked glass) | `1301 – 1315` | `1316 – 1325` | `1326 – 1340` | `1341 – 1350` | `1351 – 1365` *(Archetype 1: Bondage Lingerie & Arched Boudoir (V3))* |
| **R22** | Sun-Drenched Marais Courtyard (White limestone) | `1366 – 1380` | `1381 – 1390` | `1391 – 1405` | `1406 – 1415` | `1416 – 1430` *(Archetype 2: All-Fours & Lumbar Arches (V3))* |
| **R23** | Midnight Louvre Pyramid (Caustic glass reflections) | `1431 – 1445` | `1446 – 1455` | `1456 – 1470` | `1471 – 1480` | `1481 – 1495` *(Archetype 3: Reclining & Luxury Throws (V3))* |
| **R24** | Vintage Parisian Library Sanctuary (Oak ladders) | `1496 – 1510` | `1511 – 1520` | `1521 – 1535` | `1536 – 1545` | `1546 – 1560` *(Archetype 4: Standing & Wall-Pins (V3))* |
| **R25** | Rainy Place Vendôme Reflections (Classical square) | `1561 – 1575` | `1576 – 1585` | `1586 – 1600` | `1601 – 1610` | `1611 – 1625` *(Archetype 5: Furniture Contacts (V3))* |
| **R26** | Nocturnal Rooftop Panorama (Eiffel Tower bokeh) | `1626 – 1640` | `1641 – 1650` | `1651 – 1665` | `1666 – 1675` | `1676 – 1690` *(Archetype 6: POV & Direct Intimacy (V3))* |
| **R27** | Canal Saint-Martin Iron Footbridge (Dappled sun) | `1691 – 1705` | `1706 – 1715` | `1716 – 1730` | `1731 – 1740` | `1741 – 1755` *(Archetype 7: Latex, Leather & Straps (V3))* |
| **R28** | Gilded Palais Garnier Grand Staircase (Carved marble) | `1756 – 1770` | `1771 – 1780` | `1781 – 1795` | `1796 – 1805` | `1806 – 1820` *(Archetype 8: Mirror Reflections (V3))* |
| **R29** | Moody Saint-Germain Jazz Basement (Limestone vault) | `1821 – 1835` | `1836 – 1845` | `1846 – 1860` | `1861 – 1870` | `1871 – 1885` *(Archetype 9: Kneeling & Floor Arches (V3))* |
| **R30** | Musée Rodin Sculptural Garden (Bronze masterworks) | `1886 – 1900` | `1901 – 1910` | `1911 – 1925` | `1926 – 1935` | `1936 – 1950` *(Archetype 10: Apex Shibari Suspension (V3))* |
| **R31** | Pont des Arts Dawn Horizon (Lavender sunrise) | `1951 – 1965` | `1966 – 1975` | `1976 – 1990` | `1991 – 2000` | `2001 – 2015` *(Archetype 1: Bondage Lingerie & Arched Boudoir (V4))* |
| **R32** | Haute Joaillerie Velvet Atelier (Surgical key light) | `2016 – 2030` | `2031 – 2040` | `2041 – 2055` | `2056 – 2065` | `2066 – 2080` *(Archetype 2: All-Fours & Lumbar Arches (V4))* |
| **R33** | Rainy Boulevard Montparnasse (Neon-slicked street) | `2081 – 2095` | `2096 – 2105` | `2106 – 2120` | `2121 – 2130` | `2131 – 2145` *(Archetype 3: Reclining & Luxury Throws (V4))* |
| **R34** | Bois de Boulogne Misty Trail (Misty oak canopy) | `2146 – 2160` | `2161 – 2170` | `2171 – 2185` | `2186 – 2195` | `2196 – 2210` *(Archetype 4: Standing & Wall-Pins (V4))* |
| **R35** | Étoile Sunset Traffic Light Trails (Arc de Triomphe) | `2211 – 2225` | `2226 – 2235` | `2236 – 2250` | `2251 – 2260` | `2261 – 2275` *(Archetype 5: Furniture Contacts (V4))* |
| **R36** | Private Île Saint-Louis Courtyard (Amber gaslamps) | `2276 – 2290` | `2291 – 2300` | `2301 – 2315` | `2316 – 2325` | `2326 – 2340` *(Archetype 6: POV & Direct Intimacy (V4))* |
| **R37** | Grand Palais Vernissage (Gallery track spotlights) | `2341 – 2355` | `2356 – 2365` | `2366 – 2380` | `2381 – 2390` | `2391 – 2405` *(Archetype 7: Latex, Leather & Straps (V4))* |
| **R38** | Pont Neuf Equestrian Promenade (Oldest stone bridge) | `2406 – 2420` | `2421 – 2430` | `2431 – 2445` | `2446 – 2455` | `2456 – 2470` *(Archetype 8: Mirror Reflections (V4))* |
| **R39** | Sultry Paris Rainstorm Behind Glass (Bistro table) | `2471 – 2485` | `2486 – 2495` | `2496 – 2510` | `2511 – 2520` | `2521 – 2535` *(Archetype 9: Kneeling & Floor Arches (V4))* |
| **R40** | Apex Cybernetic Sanctuary Sunrise (Pure morning gold) | `2536 – 2550` | `2551 – 2560` | `2561 – 2575` | `2576 – 2585` | `2586 – 2600` *(Archetype 10: Apex Shibari Suspension (V4))* |

---

## 3. Granular Slot Catalog (Round 1 Baseline Reference)

### 🎯 Tier 1: Identity Anchors & Editorial Portraits (Slots 01 – 15)
*Camera: 85mm Portrait Prime (f/1.4 - f/1.8) | Focus: Eyelashes, Iris Striations & Cheekbone Architecture*

| Slot | Seed (R1) | Pose / Framing Name | Expression & Head Angle | Attire (Round 1) |
|:---:|:---:|:---|:---|:---|
| **T1_01** | `1` | Direct Frontal Portrait | Intense direct eye contact, parted satin lips | Ivory high-neck cashmere sweater |
| **T1_02** | `2` | Three-Quarter Profile Right | Sultry gaze, angled 30° to key light | Black wool boatneck top |
| **T1_03** | `3` | Three-Quarter Profile Left | Playful knowing half-smile, head turned left | Poplin button-down shirt |
| **T1_04** | `4` | Chin On Hand Thoughtful Lean | Knuckles framing jawline, upward gaze | Emerald green fluid silk blouse |
| **T1_05** | `5` | Full Profile Right Silhouette | Pure 90° razor profile, button nose & lips | Charcoal wool blazer over silk knit |
| **T1_06** | `6` | Full Profile Left Silhouette | Pure 90° profile left, elongated neck curve | Navy merino mock-neck top |
| **T1_07** | `7` | Dramatic Low-Angle Head Tilt | Head tilted back, looking down into lens | Ivory French linen blazer |
| **T1_08** | `8` | High-Angle Upward Gaze | Looking up toward camera, bright catchlights | Espresso-brown fine ribbed turtleneck |
| **T1_09** | `9` | Left Shoulder Sidelong Look-Back | Torso turned away, looking over shoulder | Tailored crimson velvet jacket |
| **T1_10** | `10` | Right Shoulder 45-Deg Glance | Looking back over right shoulder | Heather-grey fine cashmere crewneck |
| **T1_11** | `11` | Tilted Head Natural Smile | Head tilted 15°, spiral curls spilling over | Obsidian black silk buttoned shirt |
| **T1_12** | `12` | Hands Framing Face | Fingers lightly touching temple & jawline | Camel-hair blazer over fine knit |
| **T1_13** | `13` | Reclining Pillow Overhead | Bird's-eye overhead, curls fanned out | Off-shoulder black ribbed sweater |
| **T1_14** | `14` | Sarcastic Asymmetrical Half-Smirk | Arched sable brow, wicked witty smirk | Fluid champagne silk charmeuse blouse |
| **T1_15** | `15` | Chiaroscuro Rim-Lit Profile | Deep shadow, rim light tracing nose & lips | Tailored houndstooth wool jacket |

---

### 🔥 Tier 2: Raw Anatomy & Intimate Boudoir (Slots 16 – 25)
*Camera: 50mm Prime (f/1.4 - f/1.8) | Silhouette: 0.66 Waist-to-Hip Hourglass & Natural Dermal Realism*

| Slot | Seed (R1) | Slot Name & Pose | Key Anatomical Feature | Slot Attire |
|:---:|:---:|:---|:---|:---|
| **T2_01** | `16` | Kneeling Frontal Proportions | Spine erect, hands on thighs, 24" waist | Completely nude, bare unblemished Natural Skin |
| **T2_02** | `17` | Reclining Torso 3/4 Hip Curve | Reclining on elbow across satin pillows | Sheer black micro-lace bralette & silk thong |
| **T2_03** | `18` | Standing Frontal Contrapposto | Full body head-to-toe, weight on right hip | Completely nude, natural biological Natural Skin |
| **T2_04** | `19` | Standing 3/4 Rear Arch | Arched spine silhouette, looking back | Minimalist high-cut silk brief |
| **T2_05** | `20` | Steamy Bath Reclining | Reclining in clawfoot marble tub | Completely nude, wet bare Natural Skin & amber mist |
| **T2_06** | `21` | Seated Cross-Legged Torso | Sitting cross-legged on polished floor | Minimalist charcoal silk slip unbuttoned |
| **T2_07** | `22` | Side Lying Hip Curve | Lying on side across chaise lounge | Completely nude, bare unblemished Natural Skin |
| **T2_08** | `23` | Athletic Stretch Overhead | Arms interlaced overhead, elongated torso | Minimalist black silk micro-harness top |
| **T2_09** | `24` | All-Fours Arched Spine | Propped on hands & knees, arched spine | Completely nude, bare Natural Skin |
| **T2_10** | `25` | Seated Forward Lean | Elbows on knees, resting chin on palm | Open silk robe draped off bare shoulders |

---

### 👗 Tier 3: High-Fashion Couture & Streetwear (Slots 26 – 40)
*Camera: 50mm Prime (f/1.4 - f/2.8) | Focus: Textile Weave, Fluid Fabric Drapery & Editorial Stance*

| Slot | Seed (R1) | Slot Name | Garment & Material Description | Setting |
|:---:|:---:|:---|:---|:---|
| **T3_01** | `26` | Emerald Velvet Gown | Liquid emerald-green backless gown, cowl neck, trailing train | Grand Paris Opera marble staircase |
| **T3_02** | `27` | Ivory Power Suit | Impeccably tailored cream linen double-breasted suit | Modern glass-walled penthouse suite |
| **T3_03** | `28` | Cobalt Moto Jacket & Denim | Cobalt distressed leather moto jacket & ripped selvedge denim | Montmartre sidewalk cafe bistro |
| **T3_04** | `29` | Scarlet Latex & Cigarette Pants | High-gloss scarlet-red latex corset top & charcoal trousers | Neo-Paris cyber corridor |
| **T3_05** | `30` | Lace Corset & Gold Palazzo | French chantilly lace corset & champagne-gold palazzo pants | Marais boudoir marble fireplace |
| **T3_06** | `31` | Champagne Silk Slip | Champagne fluid silk charmeuse slip dress, open back | Luxury penthouse rain-streaked glass |
| **T3_07** | `32` | Camel Cashmere & Shorts | Slouchy camel cable-knit sweater & heather-grey shorts | Haussmann loft sheepskin rug |
| **T3_08** | `33` | Crimson Kimono & Lace | Vibrant crimson silk jacquard kimono with gold dragon embroidery | Candlelit mahogany luxury suite |
| **T3_09** | `34` | Gothic Frock Coat & Leather | Charcoal brocade frock coat & tight lambskin leather pants | Pont Alexandre III mist over Seine |
| **T3_10** | `35` | White Linen & Cutoffs | Crisp white linen button-down & tailored pleated shorts | Sunlit Haussmann zinc-roof balcony |
| **T3_11** | `36` | Black Vinyl Trench | High-gloss black vinyl belted trench coat & patent boots | Rainy Boulevard Saint-Germain |
| **T3_12** | `37` | Sapphire Velvet Bustier | Royal sapphire silk velvet bustier & black silk midi skirt | 1920s Art Deco cocktail lounge |
| **T3_13** | `38` | Ribbed Crop Top & Cargoes | Sleeveless ribbed athletic crop top & olive cargo trousers | Industrial brick alleyway with mist |
| **T3_14** | `39` | Gold Lamé Gown | Liquid metallic molten-gold lamé asymmetrical gown | Minimalist marble gallery hall |
| **T3_15** | `40` | Breton Stripe & Scarf | Navy-and-cream Breton striped jersey & red silk neck scarf | Parisian cafe corner red awning |

---

### 🌐 Tier 4: Dynamic Spatial Awareness & Perspective (Slots 41 – 50)
*Camera: 35mm / 50mm Prime | Focus: Full-Body Spatial Compression, Movement & Footwear*

| Slot | Seed (R1) | Slot Name | Spatial Action & Framing | Attire |
|:---:|:---:|:---|:---|:---|
| **T4_01** | `41` | Dynamic Walking Forward | Walking forward in mid-stride, ringlets swaying, head-to-toe | Tailored charcoal wool trench & boots |
| **T4_02** | `42` | Back View Ringlet Volume | Viewed directly from behind, curls cascading down spine | Backless black silk gown, exposed spine |
| **T4_03** | `43` | Walk Away Look Back | Walking away, looking directly back over bare shoulder | Black ribbed knit midi dress & ankle boots |
| **T4_04** | `44` | Dynamic Feline Crouch | Crouching low on floor in athletic stance, hand touching floor | Fitted black technical bodysuit |
| **T4_05** | `45` | Bird's Eye Overhead | Looking down from directly overhead onto round daybed | Emerald silk slip dress draped on cushions |
| **T4_06** | `46` | Worm's Eye Upward | Dramatic floor-level upward angle, authoritative stance | Tailored black double-breasted power suit |
| **T4_07** | `47` | Full Contrapposto Standing | Classic contrapposto against architectural double-height glass | Cashmere turtleneck & wool trousers |
| **T4_08** | `48` | Knees Drawn to Chest | Seated on parquet floor with knees hugged to chest | Oversized white French linen button-down |
| **T4_09** | `49` | Mid-Motion Dynamic Turn | Caught in rapid motion turning around, curls swirling | Leather biker jacket & crimson slip |
| **T4_10** | `50` | Floor Reclining Horizon | Lying flat on back on dark hardwood at ground level | Black silk slip with delicate lace trim |

---

### ⛓️ Tier 5: Explicit After-Hours & Haute Bondage (Slots 01 – 150)
*Camera: 50mm Prime (f/0.7 - f/1.8) | Focus: Uninhibited Poses, Tactile Latex/Leather/Shibari Strapping & Anatomical Realism*

> **Master 40-Round Sweep Mapping**: In Full Master / Mega Dataset Sweeps, Slots T5_01 through T5_15 correspond to **Round 1 Seeds 51 – 65**, Slots T5_16 through T5_30 to **Round 2 Seeds 116 – 130**, and so on across all 10 Archetypes!
> **Single-Tier Sequential Mode**: Set Node 5 (`Pose & Action Prompt Generator`) to **`⛓️ Tier 5: Sequential Sweep (150 Explicit & Bondage Poses)`**.  
> Master Seed `0` to `149` maps directly to Slots `T5_01` through `T5_150`.


#### Archetype 1: Bondage Lingerie & Arched Boudoir (Slots 01 – 15)

| Slot | Seed | Pose / Action Name | Explicit Choreography & Framing | Attire & Hardware | Camera Rig |
|:---:|:---:|:---|:---|:---|:---|
| **T5_01** | `0` | Kneeling Bondage Arch | Kneeling tall on silk sheets with knees parted wide and hips pushed forward, hands on outer thighs, chest thrust forward... | Intricate crimson strappy leather bondage harness with silver O-rings around bare chest, ribcage, & hips | Helmut Newton |
| **T5_02** | `1` | Arched Torso Leather Cincher | Seated on heels with thighs spread wide, palms braced on floor behind her pushing hips & pelvis upward toward ceiling... | Structured black leather underbust waist cincher with silver buckles & open-front cage harness | Stanley Kubrick |
| **T5_03** | `2` | Reclining Thigh Spread Boudoir | Reclining on velvet bedding with knees bent and thighs parted wide, hands gripping headboard, hips tilted upward... | Sheer black lace choker with connected silver O-ring & strappy leather garter harness | Wong Kar-Wai |
| **T5_04** | `3` | Prone Lumbar Arch Presentation | Lying on stomach propped on forearms, lower back arched deeply elevating glutes toward camera, looking back over shoulder... | Minimalist black leather thong harness with dual hip O-rings & bare back | Roger Deakins |
| **T5_05** | `4` | Standing Wall Arch Restraint | Standing tall against dark stone pillar, arms raised overhead, wrists in soft leather cuffs, pelvis pushed forward... | Sheer backseam thigh-high stockings, 5-inch patent heels, & open-cup leather bondage harness | David Fincher |
| **T5_06** | `5` | Lotus Floor Splay Harness | Seated cross-legged on dark silk rug, hands resting flat on knees, spine arched completely erect, head tilted back... | Elaborate emerald green strap chest harness with gold O-rings & thin waist chain | Denis Villeneuve |
| **T5_07** | `6` | Side-Lying Seductive Hip Flare | Lying on side on velvet chaise, top leg bent and pulled toward chest with hand on inner thigh, exposing hip curve... | Sheer micro-mesh underwire bra with open cups & strappy black leather hip garters | Gordon Willis |
| **T5_08** | `7` | Bedpost Seductive Rear Arch | Standing facing bed with palms on brass bedposts, back deeply arched pushing glutes toward camera, looking back... | Strappy black patent leather garter harness with bare glutes & stiletto mules | Quentin Tarantino |
| **T5_09** | `8` | Tall Kneeling Chest Thrust | Kneeling tall on silk sheets, hands laced behind neck, elbows flared wide, arching spine thrusting cleavage forward... | Wet-look patent vinyl neck corset, minimal string thong, & gold strap accents | Michael Mann |
| **T5_10** | `9` | Arched All-Fours Cat Arch | On hands & knees on polished dark parquet, lower spine curved down into deep lordosis arch, hips elevated high... | Wide buckled leather waist cincher & strappy thigh cuffs over bare skin | Stanley Kubrick |
| **T5_11** | `10` | Straddling Chair Reverse Arch | Straddling wooden chair backwards, knees spread wide past legs, chest leaning on backrest, hands on top rail... | Open-front velvet bolero jacket, bare breasts, & sheer lace-top stay-ups | Roger Deakins |
| **T5_12** | `11` | Pelvic Elevation Velvet Bolster | Torso on mattress with plush velvet bolster elevating hips 18 inches off bed, knees parted wide, arms overhead... | Sheer obsidian chantilly lace stockings & dual leather wrist cuffs | Helmut Newton |
| **T5_13** | `12` | Standing Rear Arch Glance | Standing with back arched gracefully, hands clasped lightly at small of back, looking back over shoulder... | Minimalist elastic cage bra with open centers & matching strappy bikini briefs | David Fincher |
| **T5_14** | `13` | Kneeling Diamond Harness Present | Kneeling upright on silk cushions with knees together and hips erect, hands on hips, chest thrust forward with regal posture... | Intricate diamond-patterned crimson strap bondage harness framing curves | Wong Kar-Wai |
| **T5_15** | `14` | Floor Splay Supine Stretch | Lying flat on back on plush mat, arms extended overhead, legs parted in inverted V-shape on floor, pelvis tilted upward... | Sheer black micro-thong, posture collar, & thin silver body chain | Denis Villeneuve |

#### Archetype 2: All-Fours & Lumbar Arches (Slots 16 – 30)

| Slot | Seed | Pose / Action Name | Explicit Choreography & Framing | Attire & Hardware | Camera Rig |
|:---:|:---:|:---|:---|:---|:---|
| **T5_16** | `15` | Arched All-Fours Look-Back | Positioned on hands and knees on dark silk sheets, lower spine deeply arched to thrust 38-inch hips and full r... | Wearing a cupless black patent leather bondage harness with silver O-rings and a stra... | Stanley Kubrick |
| **T5_17** | `16` | Deep Cat-Cow Spine Arch | On hands and knees with palms flat on the floor, pushing chest toward the ground while tipping pelvis all the ... | Wearing a translucent wet-look vinyl plunge teddy with high-neck collar and exposed c... | Roger Deakins |
| **T5_18** | `17` | All-Fours Forearm Plant | Resting on forearms with elbows tucked, chest lowered close to mattress, hips raised high into the air with 30... | Completely nude with dewy skin finish, bare glutes, and thin gold body chain around w... | Wong Kar-Wai |
| **T5_19** | `18` | Prone Bolster Hip Elevation | Lying on stomach with a cylindrical velvet bolster wedged under hips elevating her rounded gluteal contours, f... | Wearing a minimalist wine-red leather thong harness with dual hip O-rings and bare ba... | Helmut Newton |
| **T5_20** | `19` | One-Leg Elevated All-Fours | On hands and knees, lifting one knee completely off the bed extending the leg straight back and slightly upwar... | Wearing black lace-up thigh-high stiletto boots and a cupless leather balconette bra | David Fincher |
| **T5_21** | `20` | Kneeling Torso Bow Arch | Kneeling with forehead and chest resting on the mattress while hips remain elevated high in the air, arms stre... | Wearing an open-back sheer chantilly lace bodysuit with scalloped edges across bare h... | Gordon Willis |
| **T5_22** | `21` | All-Fours Hip Sway Look-Back | On hands and knees, cocking hips aggressively to the left to emphasize the full flare of her 38-inch hip conto... | Wearing a strappy elastic bondage cage bodysuit with open décolletage and chrome stud... | Quentin Tarantino |
| **T5_23** | `22` | Crawling Forward Low Stance | Mid-crawl toward the camera on hands and knees, one hand reaching forward, chest close to ground, hazel eyes l... | Wearing liquid black latex underwire corset with chrome eyelets and bare thighs | Michael Mann |
| **T5_24** | `23` | Tabletop Spine Extension | Balanced on hands and knees on a long rustic wooden dining table, spine arched taut, knees parted wide, head h... | Wearing a black leather posture collar, sheer micro-lace thong, and 5-inch dagger hee... | Denis Villeneuve |
| **T5_25** | `24` | Over-the-Couch Pillow Arch | Kneeling on sofa cushions while leaning upper body over the backrest, hips thrust outward into the room with s... | Wearing a sheer tulle plunge teddy with satin ribbon ties and open rear framing | Roger Deakins |
| **T5_26** | `25` | High-Hip Downward Arch | Hands planted on the floor with hips pushed straight up into an erotic downward-facing posture, heels lifted, ... | Wearing a minimal metallic chainmail bralette and sheer fishnet garter briefs | David Fincher |
| **T5_27** | `26` | Mattress Edge All-Fours Hang | Kneeling at the very edge of the mattress with hips hanging right over the perimeter, weight supported on hand... | Wearing a cupless patent leather corset, leather wrist cuffs, and sheer black stockin... | Wong Kar-Wai |
| **T5_28** | `27` | Wide-Knee Prone Arch | Kneeling with knees opened to the edges of the bed, feet touching behind, chest pressed down while lower back ... | Bare golden-olive Natural Skin with dewy micro-perspiration sheen across bare hips | Stanley Kubrick |
| **T5_29** | `28` | Arched Backward Hand Reach | On hands and knees, reaching one hand back to grasp the crest of her own curved hip, torso twisted to display ... | Wearing a structured black PVC underbust waist cincher with steel boning and bare che... | Helmut Newton |
| **T5_30** | `29` | Low-Angle All-Fours Approach | Camera positioned at floor level looking up at her crawling forward, chest lowered between shoulders, deep cle... | Wearing a sheer burgundy mesh bodysuit with open keyhole cleavage and strappy leather... | Quentin Tarantino |

#### Archetype 3: Reclining, Bed & Fur Throws (Slots 31 – 45)

| Slot | Seed | Pose / Action Name | Explicit Choreography & Framing | Attire & Hardware | Camera Rig |
|:---:|:---:|:---|:---|:---|:---|
| **T5_31** | `30` | Spread Reclining POV | POV intimate perspective from between parted thighs, reclining back against velvet bolsters with knees bent an... | Wearing an open-crotch black French chantilly lace bodysuit with a locked silver post... | Wong Kar-Wai |
| **T5_32** | `31` | Supine Legs Raised Arch | Lying flat on her back on a plush fur throw, lifting both legs high and parted in the air with hands gripping ... | Wearing a translucent wet-look vinyl plunge micro-teddy unfastened at the base with c... | Gordon Willis |
| **T5_33** | `32` | Bed Edge Legs Dangling Spread | Lying back right at the edge of a high four-poster bed, hips positioned at the very edge with legs parted wide... | Wearing a sheer black micro-mesh babydoll completely open in the front over bare skin... | Wong Kar-Wai |
| **T5_34** | `33` | Butterfly Leg Recline | Lying supine with soles of feet pressed together and knees dropped wide open to each side in a relaxed butterf... | Completely nude with glistening oiled golden-olive Natural Skin and natural biological wa... | Roger Deakins |
| **T5_35** | `34` | Diagonal Fur Throw Lounging | Reclining diagonally across an oversized white polar bear fur throw, head resting on one bent arm, bottom leg ... | Wearing a cupless black satin bustier, lace garter belt, and sheer black stockings | Stanley Kubrick |
| **T5_36** | `35` | Pelvic Thrust Pillow Lift | Lying on back with two plush pillows elevating hips, knees bent and spread wide, hands gripping ankles to wide... | Wearing an open-front leather cage bra, silver O-rings, and sheer lace thigh-highs | Helmut Newton |
| **T5_37** | `36` | Overhead Full-Length Recline | Bird's-eye overhead angle looking directly down at her lying flat on dark sheets, arms splayed wide, legs part... | Completely nude, bare unblemished Natural Skin with fine analog grain and micro-pores | David Fincher |
| **T5_38** | `37` | Side-Lying Double Hip Flare | Lying on her side with torso twisted 45 degrees, both knees drawn up toward chest with top knee sliding forwar... | Wearing a scandalous open-cup burgundy leather cage bra and matching strappy harness | Quentin Tarantino |
| **T5_39** | `38` | Headboard Handcuff Stretch | Reclining on back with wrists cuffed to the carved wooden headboard above her, arching chest upward to pull ag... | Wearing a structured black patent leather waist cincher and open-crotch lace thong | Michael Mann |
| **T5_40** | `39` | Asymmetrical Leg Drop Recline | Lying back with one leg bent with foot planted on bed, other leg draped completely over the side of the mattre... | Wearing a sheer obsidian tulle chemise unbuttoned completely over bare breasts and hi... | Denis Villeneuve |
| **T5_41** | `40` | Cross-Legged Supine Tease | Lying on back with one ankle crossed over the opposite knee, creating a triangular window between thighs, hand... | Wearing a minimal gold chainmail chest harness and sheer black string thong | David Fincher |
| **T5_42** | `41` | Silk Sheet Entanglement Recline | Lying on stomach with dark satin sheet tangled tightly between thighs and waist, leaving bare glutes and curve... | Bare golden-olive Natural Skin with natural morning sunbeams illuminating skin texture | Roger Deakins |
| **T5_43** | `42` | Knee-To-Chest Single Leg Pull | Lying on back, pulling one knee tightly to chest with interlaced fingers while other leg rests straight and re... | Wearing a sheer micro-lace bralette and matching high-cut silk garter thong | Wong Kar-Wai |
| **T5_44** | `43` | Torso Arch Off Bed Edge | Lying with upper back and head hanging backward off the edge of the mattress toward the floor, chest arched up... | Wearing a cupless black PVC underwire corset and sheer black stay-up stockings | Stanley Kubrick |
| **T5_45** | `44` | Propped-Up Reclining Seduction | Reclining propped up on two fluffy pillows, both hands running through dense indigo curls lifting them off nec... | Wearing a minimalist black leather chest harness over bare breasts and sheer lace bri... | Helmut Newton |

#### Archetype 4: Chairs, Stools & Chaise Lounges (Slots 46 – 60)

| Slot | Seed | Pose / Action Name | Explicit Choreography & Framing | Attire & Hardware | Camera Rig |
|:---:|:---:|:---|:---|:---|:---|
| **T5_46** | `45` | Straddling Chair Reverse | Straddling a vintage wooden bistro chair backwards, thighs spread wide gripping the seat sides, leaning chest ... | Completely nude except for a studded black leather bondage collar with chrome leash r... | Roger Deakins |
| **T5_47** | `46` | Chaise Lounge Side-Leg Lift | Reclining sideways across a tufted leather chaise lounge, lifting her top leg high to rest her stiletto heel o... | Wearing a scandalous open-cup burgundy leather cage bra, matching strappy pelvic cage... | Quentin Tarantino |
| **T5_48** | `47` | Velvet Armchair Knee Tuck Spread | Sitting in an oversized deep velvet armchair with one foot tucked under thigh, other knee pulled wide over the... | Wearing an unbuttoned black silk smoking jacket with bare breasts and sheer lace gart... | Helmut Newton |
| **T5_49** | `48` | Bar Stool Forward Lean Spread | Seated high on a round leather bar stool, knees spread wide past the stool perimeter, leaning forward with elb... | Wearing a liquid black latex plunge bra, matching latex micro-skirt, and 5-inch heels | Wong Kar-Wai |
| **T5_50** | `49` | Draped Over Chaise Armrest | Lying stomach-down across the curved arm of a chaise lounge, hips elevated, feet dangling, torso draped toward... | Wearing a cupless patent leather balconette bra, thong harness, and backseam stocking... | Stanley Kubrick |
| **T5_51** | `50` | Chesterfield Sofa Leg Hook | Reclining across a tufted leather chesterfield, hooking both knees over the sofa back while upper body rests o... | Wearing a translucent wet-look vinyl micro-teddy unzipped to the navel | Gordon Willis |
| **T5_52** | `51` | Director's Chair Slouch Spread | Slouching low in a canvas director's chair with hips pushed forward to seat edge, legs spread wide with heels ... | Wearing an open black leather motorcycle jacket over bare breasts and sheer lace boy-... | Quentin Tarantino |
| **T5_53** | `52` | Antique French Settee Recline | Lying on her back across a gilded antique settee with hips at the center, letting legs drape casually over bot... | Completely nude with a thin platinum body chain resting on hips and bare breasts | Denis Villeneuve |
| **T5_54** | `53` | Leather Stool Rear Arch | Kneeling on a leather ottoman facing away from camera, bending chest down to rest on seat while arching lower ... | Wearing a high-gloss black vinyl waist cincher and matching strappy leg holsters | David Fincher |
| **T5_55** | `54` | Swivel Chair Spin Seduction | Perched on a mid-century swivel armchair with legs draped over one arm, spinning slowly toward camera with one... | Wearing a tailored pinstripe waistcoat unbuttoned over bare skin and sheer stockings | Michael Mann |
| **T5_56** | `55` | Chaise Lounge Prone Look-Back | Lying on stomach along the length of a velvet chaise, propping chest on elbows, parting thighs slightly, looki... | Wearing an intricate crimson shibari silk rope harness over bare Natural Skin | Roger Deakins |
| **T5_57** | `56` | Throne Chair Regal Spread | Seated tall in an ornate carved high-back throne chair, knees spread wide apart, hands resting flat on armrest... | Wearing a cupless black PVC corset with steel boning, posture collar, and stiletto bo... | Helmut Newton |
| **T5_58** | `57` | Low Footstool Kneeling Arch | Kneeling on a low velvet footstool with knees wide, leaning chest forward onto a coffee table while arching hi... | Wearing a sheer black mesh long-sleeve bodysuit with open bust and strappy thong | Stanley Kubrick |
| **T5_59** | `58` | Vanity Stool Mirror Lean | Seated backwards on a circular vanity stool, leaning chest against the marble dressing table, gazing into mirr... | Wearing a sheer lace chemise slipping completely off shoulders exposing bare spine | Wong Kar-Wai |
| **T5_60** | `59` | Office Chair Backward Arch | Sitting backwards in a high-back leather executive chair, leaning all the way back over the headrest, chest th... | Wearing an open silk blouse, bare breasts, and tailored cigarette trousers unzipped a... | David Fincher |

#### Archetype 5: Wall, Partition & Mirror Encounters (Slots 61 – 75)

| Slot | Seed | Pose / Action Name | Explicit Choreography & Framing | Attire & Hardware | Camera Rig |
|:---:|:---:|:---|:---|:---|:---|
| **T5_61** | `60` | Mirror Reflection Chest Press | Pressed chest-first against a full-length gilded mirror, hands braced high against the glass, bare breasts fla... | Wearing only a strappy black elastic body cage with nickel O-rings tracing her bare s... | Denis Villeneuve |
| **T5_62** | `61` | Wall Pin Hands Above Head | Backed against a dark textured plaster wall, both wrists held together high above her head against the wall in... | Wearing a cupless black PVC corset with exposed steel boning and open-front leather g... | Michael Mann |
| **T5_63** | `62` | Wall-Facing Rear Arch Press | Facing a dark stone wall with palms flat against surface at shoulder height, chest pressed close while arching... | Wearing high-gloss liquid latex thigh-high boots, minimal garter thong, and studded c... | Helmut Newton |
| **T5_64** | `63` | Corner Pin Deep Silhouette | Pinned into the corner of two dark plaster walls, one hand bracing each wall at head height, hips angled forwa... | Wearing an open-cup floral lace corset with black leather strapping and silver buckle... | Wong Kar-Wai |
| **T5_65** | `64` | Mirror Straddle Low Angle | Squatting low directly over a large floor mirror, looking down at her own reflection while camera shoots from ... | Completely nude with glistening oiled golden-olive Natural Skin and dewy highlights | David Fincher |
| **T5_66** | `65` | Glass Partition Breath Press | Pressed against a floor-to-ceiling glass partition, breath misting the glass in front of her parted lips, bare... | Wearing a sheer micro-lace bralette unhooked in front and strappy leather hip harness | Denis Villeneuve |
| **T5_67** | `66` | Wall-Mounted Single Leg Lift | Standing sideways against a white plaster wall, lifting one leg straight up along the wall surface to rest hee... | Wearing 5-inch patent leather stiletto pumps and a minimalist black body cage harness | Helmut Newton |
| **T5_68** | `67` | Bathroom Steamy Tile Lean | Leaning back against steamy dark subway tile wall in shower, condensation running down tiles and bare skin, ar... | Completely nude, glistening wet bare Natural Skin with authentic micro-droplets | Stanley Kubrick |
| **T5_69** | `68` | Column Hug Reverse Glance | Wrapping arms around a smooth marble architectural column, chest pressed to stone, arching lower spine to disp... | Wearing a sheer black mesh bodysuit with open back and lace garter straps | Roger Deakins |
| **T5_70** | `69` | Wall Sliding Seductive Drop | Caught in motion sliding back down a dark wall into a deep squat, hands trailing down wall surface leaving lig... | Wearing a wet-look patent vinyl plunge monokini with geometric hip cutouts | Wong Kar-Wai |
| **T5_71** | `70` | Dual Mirror Infinity Reflection | Positioned between two opposing full-length mirrors, creating infinite repeating reflections of her front and ... | Wearing a strappy leather bondage harness, silver O-rings, and sheer stockings | David Fincher |
| **T5_72** | `71` | Wooden Doorframe Body Block | Standing in a doorway gripping both sides of the heavy oak frame at shoulder height, hips pushed forward into ... | Wearing an open silk kimono robe falling off shoulders over bare chest and thong | Gordon Willis |
| **T5_73** | `72` | Brutalist Concrete Splay | Leaning back against rough brutalist board-formed concrete, arms spread wide along wall, legs parted in wide s... | Wearing a micro-coverage metallic chainmail top and black leather wrist cuffs | Denis Villeneuve |
| **T5_74** | `73` | Mirror Lean Lip Trace | Leaning one hand against bathroom mirror while other hand traces a fingertip across her own parted lower lip, ... | Wearing a sheer silk camisole slipping off one breast and lace string panties | Roger Deakins |
| **T5_75** | `74` | Window Sill Seductive Perch | Perched sideways on a deep stone window sill, one leg tucked under, other foot braced against the opposite fra... | Wearing a sheer chantilly lace corset top with flexible steel boning and bare legs | Quentin Tarantino |

#### Archetype 6: Kneeling & Floor Devotions (Slots 76 – 90)

| Slot | Seed | Pose / Action Name | Explicit Choreography & Framing | Attire & Hardware | Camera Rig |
|:---:|:---:|:---|:---|:---|:---|
| **T5_76** | `75` | Kneeling Floor Arch Overhead | High-angle shot looking down as she kneels on a Persian rug, leaning far back until her shoulders nearly touch... | Completely nude, glistening oiled golden-olive Natural Skin with a thin gold body chain a... | Stanley Kubrick |
| **T5_77** | `76` | Low Squat Provocative Gaze | Crouching in a deep, wide-kneed erotic squat close to the floor, heels lifted in high stilettos, elbows restin... | Wearing a micro-coverage metallic chainmail chest harness draped over bare breasts, s... | David Fincher |
| **T5_78** | `77` | Seated Wide-Leg Floor Lean | Seated directly on polished dark parquet flooring with legs spread wide in a V-shape, leaning backward on both... | Wearing a wet-look patent leather micro-bikini harness with buckled thigh straps and ... | Quentin Tarantino |
| **T5_79** | `78` | Upright Tall Kneeling Presentation | Kneeling tall on both knees with spine perfectly straight, hands resting flat on outer thighs, 24-inch waist a... | Completely nude, unblemished bare Natural Skin with soft subcutaneous dermal warmth | Roger Deakins |
| **T5_80** | `79` | Kneeling Thigh-Spread Lean-Back | Kneeling with knees parted as wide as possible, sitting back between heels, leaning torso back onto palms plan... | Wearing a cupless black leather balconette bra and sheer black thigh-high stockings | Helmut Newton |
| **T5_81** | `80` | Floor Crawl Low Seduction | Crawling low across dark floorboards directly toward camera, elbows brushing floor, breasts nearly touching gr... | Wearing a sheer black fishnet bodysuit with integrated leather posture collar | Michael Mann |
| **T5_82** | `81` | Seated Diamond-Leg Floor Bow | Seated on floor with soles of feet together, leaning chest forward until head touches feet, hands gripping ank... | Wearing a minimalist silk strappy lingerie set with rose-gold hardware | Denis Villeneuve |
| **T5_83** | `82` | Single-Knee Tall Athletic Pose | Kneeling on right knee while left foot is planted flat in front with knee bent 90 degrees, hands resting on le... | Wearing a structured black PVC underbust corset and sheer stay-up stockings | David Fincher |
| **T5_84** | `83` | Floor Splay Asymmetrical Stretch | Seated on floor with one leg extended straight sideways and other leg tucked in, reaching arm overhead toward ... | Bare Natural Skin with dewy micro-perspiration sheen across bare collarbone and hips | Roger Deakins |
| **T5_85** | `84` | Kneeling Handcuff Floor Bow | Kneeling with knees apart, wrists handcuffed behind back, bending forward until forehead touches dark silk pil... | Wearing a locked silver posture collar, leather wrist cuffs, and bare Natural Skin | Stanley Kubrick |
| **T5_86** | `85` | Seated Heel-Sit Breast Hold | Sitting on heels with spine erect, cupping the undersides of her own bare breasts with manicured hands, liftin... | Completely nude, bare golden-olive skin with subtle dewy specular highlights | Helmut Newton |
| **T5_87** | `86` | Floor Split Stiletto Perch | Sitting in near-full floor split with hands braced between thighs on floorboards, wearing 5-inch dagger stilet... | Wearing glossy red patent leather stiletto boots and a minimalist leather chest harne... | Quentin Tarantino |
| **T5_88** | `87` | Kneeling Back-Bend Hand Plant | Kneeling upright, arching spine all the way backward until both hands plant firmly on the floor behind feet (c... | Wearing a translucent wet-look vinyl plunge teddy unzipped at front | Denis Villeneuve |
| **T5_89** | `88` | Floor Splay Torso Twist | Seated with legs parted in wide V, twisting entire torso 90 degrees to plant both hands outside right hip, cre... | Wearing a sheer floral lace bodysuit with plunging neckline and open sides | Wong Kar-Wai |
| **T5_90** | `89` | Kneeling Pelvic Cradle | Kneeling on both knees with thighs apart, resting one palm flat against lower abdomen while other hand touches... | Wearing an intricate crimson shibari silk rope harness knotted across bare chest and ... | Stanley Kubrick |

#### Archetype 7: Standing, Contrapposto & Balcony (Slots 91 – 105)

| Slot | Seed | Pose / Action Name | Explicit Choreography & Framing | Attire & Hardware | Camera Rig |
|:---:|:---:|:---|:---|:---|:---|
| **T5_91** | `90` | Standing Rear Bend Over | Viewed from behind, bending deeply forward over the padded arm of a leather chesterfield sofa, legs straight a... | Wearing a high-gloss liquid black latex underbust waist cincher, strappy leather thig... | Ridley Scott |
| **T5_92** | `91` | Standing Leg-Up Balcony Rail | Standing inside open French balcony doors at night, resting one foot high up on the wrought-iron railing to sp... | Wearing a sheer chantilly lace garter belt, backseam stockings, and a minimalist leat... | Helmut Newton |
| **T5_93** | `92` | Standing Extreme Contrapposto | Full standing portrait from head to toe, shifting all weight onto right hip causing right hip to jut out drama... | Completely nude, bare Natural Skin with natural biological dermal tones and micro-pores | David Fincher |
| **T5_94** | `93` | Standing 3/4 Rear Arch | Full body three-quarter rear silhouette, standing with arched lower spine, one hand on hip, head turned back o... | Bare Natural Skin, minimalist high-cut silk brief accentuating hip contour | Denis Villeneuve |
| **T5_95** | `94` | Balcony Doorframe Draped Robe | Standing centered in open French balcony doorway, holding lapels of an open silk robe wide apart to fully disp... | Wearing an open black silk robe draped loosely off shoulders over completely bare bod... | Roger Deakins |
| **T5_96** | `95` | Standing Thigh-Garter Trace | Standing tall facing camera, sliding both hands slowly up the lace tops of her sheer black thigh-high stocking... | Wearing a cupless black lace bustier, garter straps, and sheer black stockings | Wong Kar-Wai |
| **T5_97** | `96` | Standing Tip-Toe Overhead Reach | Standing on tiptoes with arms reaching straight overhead, fingers interlaced, stretching entire abdominal wall... | Completely nude with glistening oiled golden-olive skin and dewy highlights | Denis Villeneuve |
| **T5_98** | `97` | Standing Hands-Behind-Back Arch | Standing with feet shoulder-width apart, clasping hands behind lower back, pushing chest forward and pulling s... | Wearing a micro-coverage metallic chainmail top and sheer lace string thong | David Fincher |
| **T5_99** | `98` | Standing Sidelong Coat Flash | Standing in three-quarter profile wearing a heavy wool trench coat, holding one side wide open to reveal compl... | Open tailored charcoal wool coat over completely bare golden-olive Natural Skin and heels | Helmut Newton |
| **T5_100** | `99` | Balcony Railing Bend-Over | Standing on balcony leaning forward over the wrought-iron railing, elbows on rail, arching rounded glutes and ... | Wearing high-waisted sheer lace garter panties and 5-inch patent heels | Ridley Scott |
| **T5_101** | `100` | Standing Mirror Double Check | Standing in front of a tall dressing mirror with hands resting on hips, turning torso 45 degrees to inspect he... | Wearing an intricate black strapping harness over bare breasts and sheer thong | Stanley Kubrick |
| **T5_102** | `101` | Standing Wall-Lean High Slit | Leaning one shoulder casually against a textured wall, crossing one leg over the other, one hand toying with a... | Wearing an unbuttoned velvet dinner jacket over completely bare torso and black heels | Michael Mann |
| **T5_103** | `102` | Standing Rear Glute Clench | Full body shot viewed directly from behind, standing tall with heels together, tensing gluteal muscles and arc... | Completely nude with a thin gold body chain resting on hips and bare spine | David Fincher |
| **T5_104** | `103` | Standing Rain-Soaked Balcony | Standing outside in warm summer rain on balcony, head tilted back, rain soaking into ringlet curls, water stre... | Completely nude, glistening wet bare Natural Skin with authentic rain droplets | Wong Kar-Wai |
| **T5_105** | `104` | Standing Dynamic Heel Turn | Caught mid-spin on 5-inch stiletto heels, curls flying in dynamic ringlet arcs, body angled toward camera with... | Wearing a sheer silk kimono flying wide open over completely bare body | Quentin Tarantino |

#### Archetype 8: Bathtub, Steamy Shower & Water Sheen (Slots 106 – 120)

| Slot | Seed | Pose / Action Name | Explicit Choreography & Framing | Attire & Hardware | Camera Rig |
|:---:|:---:|:---|:---|:---|:---|
| **T5_106** | `105` | Steamy Bath Reclining | Medium close shot, reclining in marble clawfoot tub, arms resting along rim, bare wet collarbone and shoulders... | completely nude, smooth bare golden-olive skin under warm ambient light | Stanley Kubrick |
| **T5_107** | `106` | Tub Rim Straddle Wet Look | Straddling the rim of a deep clawfoot tub with wet thighs spread, one foot inside tub water, other foot on til... | Completely nude with glistening wet Natural Skin and beads of water rolling down torso | Roger Deakins |
| **T5_108** | `107` | Shower Glass Palm Press | Inside a steamy glass walk-in shower, pressing both wet palms against the fogged glass, clearing streaks to ga... | Completely nude, water streaming down bare skin with realistic hydro-reflections | David Fincher |
| **T5_109** | `108` | Submerged Torso Water Horizon | Lying flat in deep bath water with only face, throat, breasts, and crest of hips breaking the water surface, w... | Completely nude under crystal-clear water with refractive optical distortion | Denis Villeneuve |
| **T5_110** | `109` | Tub Edge Lean-Back Arch | Sitting on the edge of a marble bathtub with back arched over the water, wet hair trailing into the bath, ches... | Wearing a soaking-wet sheer white silk camisole clinging transparently to skin | Wong Kar-Wai |
| **T5_111** | `110` | Kneeling in Shallow Water | Kneeling upright in shallow bath water, hands scooping water to pour over bare breasts and collarbone, water c... | Bare wet golden-olive skin with dewy water beads catching warm tungsten rim light | Gordon Willis |
| **T5_112** | `111` | Shower Wall Slump Seduction | Sitting on the tiled shower bench with water cascading over shoulders, head leaned back against wet tiles, thi... | Completely nude with authentic biological dermal flush and natural warmth | Helmut Newton |
| **T5_113** | `112` | Toweling-Off Thigh Exposure | Standing beside tub holding a plush white towel behind back, using it to dry shoulders while leaving front of ... | Bare Natural Skin with plush white bath towel draped casually behind shoulders | Roger Deakins |
| **T5_114** | `113` | Over-Tub Edge Rear Glance | Kneeling on bathmat facing into clawfoot tub, leaning upper body into the tub while arching rounded glutes and... | Completely nude with wet water droplets tracing down back and thighs | Quentin Tarantino |
| **T5_115** | `114` | Rainfall Shower Center Stance | Standing directly beneath an oversized rainfall showerhead, arms outstretched catching falling water, breasts ... | Completely nude with hyper-detailed wet skin shaders and glistening reflections | Michael Mann |
| **T5_116** | `115` | Steamy Mirror Towel Drop | Standing in front of a steamy vanity mirror having just dropped towel to the floor, hands lightly resting on n... | Completely nude, bare Natural Skin with warm thermal glow and dewy micro-pores | Stanley Kubrick |
| **T5_117** | `116` | Bathtub Side-Lying Rim Hug | Lying on her side along the wide marble ledge of a soaking tub, one arm dangling into water, top leg bent with... | Wearing only a wet sheer black lace choker and bare glistening Natural Skin | Denis Villeneuve |
| **T5_118** | `117` | Wet Ringlet Hair Flip in Bath | Sitting upright in clawfoot tub, flipping heavy wet ringlet curls backward in an explosive arc of glistening w... | Bare wet shoulders and collarbone emerging from warm bathwater | Quentin Tarantino |
| **T5_119** | `118` | Shower Corner Restraint Mock | Backed into shower corner with arms held high touching the chrome shower pipe overhead, water streaming down c... | Wearing a black leather posture collar that stays dry while body glistens with water | Helmut Newton |
| **T5_120** | `119` | Bubble Bath Leg Emergence | Reclining deep in a mountain of fluffy white soap suds, lifting one long toned leg high out of bubbles, soap s... | Bare wet skin partially veiled by airy white bubbles with iridescent highlights | Roger Deakins |

#### Archetype 9: POV Intimate & Close Perspectives (Slots 121 – 135)

| Slot | Seed | Pose / Action Name | Explicit Choreography & Framing | Attire & Hardware | Camera Rig |
|:---:|:---:|:---|:---|:---|:---|
| **T5_121** | `120` | POV Between Parted Knees | POV camera angle looking directly between her parted knees, looking up along her thighs and flat stomach towar... | Wearing a cupless black lace corset with satin ribbon laces and sheer stockings | Stanley Kubrick |
| **T5_122** | `121` | POV Overhead Pillow Gaze | POV looking directly down from above her face, her head tilted back on pillows, hands gripping viewer's wrists... | Wearing a locked silver choker necklace, bare breasts with rosy tips, and indigo curl... | Wong Kar-Wai |
| **T5_123** | `122` | POV Lap Straddle Close-Up | POV sitting directly in the viewer's lap, thighs straddling viewer's hips, her hands resting on viewer's chest... | Wearing an open silk robe draped off bare shoulders and deep cleavage | Roger Deakins |
| **T5_124** | `123` | POV Standing Look-Down | POV looking straight down at her as she kneels between viewer's feet, hands resting on viewer's knees, tilting... | Wearing a studded black leather bondage collar with attached silver leash ring | Helmut Newton |
| **T5_125** | `124` | POV Bed Pull-In Seduction | POV lying in bed beside her, she reaches one arm across to grasp viewer's hand, pulling viewer closer while tw... | Bare golden-olive Natural Skin tangled in white linen sheets with morning sunbeams | Denis Villeneuve |
| **T5_126** | `125` | POV Hand on Hip Guide | POV looking down along her curved hip profile as her manicured hand guides the camera closer, resting fingerti... | Wearing a minimal black leather thong harness with polished chrome O-rings | David Fincher |
| **T5_127** | `126` | POV Dressing Room Reveal | POV pushing open velvet dressing room curtain to find her standing bare-chested in front of mirror, turning ar... | Holding a black lace bralette in hand against bare chest, wearing garter briefs | Quentin Tarantino |
| **T5_128** | `127` | POV Collar Leash Hold | POV holding the chrome chain leash attached to her leather bondage collar, she walks on all fours across the r... | Wearing a wide patent leather posture collar, connected chain, and sheer thong | Michael Mann |
| **T5_129** | `128` | POV Balcony Midnight Whisper | POV standing close behind her on balcony railing, her back pressed against viewer's chest, head turned back ov... | Wearing a sheer silk slip dress slipping completely off one breast in night breeze | Gordon Willis |
| **T5_130** | `129` | POV Breakfast in Bed Nude | POV sitting up in bed as she straddles the sheets holding a coffee cup, bare breasts catching morning light, i... | Completely nude with unretouched natural skin texture and micro-pores | Roger Deakins |
| **T5_131** | `130` | POV Car Backseat Seduction | POV inside the leather backseat of a luxury vintage car, she reclines across the seat with heels planted on do... | Wearing a tailored black blazer, cupless lace bra, and sheer backseam tights | Wong Kar-Wai |
| **T5_132** | `131` | POV Elevator Door Jam | POV backed against the brass mirror of a private elevator, she braces her palms against viewer's shoulders, pi... | Wearing an unbuttoned trench coat revealing bare breasts and leather waist cincher | Helmut Newton |
| **T5_133** | `132` | POV Lingerie Unfastening | POV extreme close-up looking at her chest as her hands slowly unfasten the front closure of her black lace bra... | Front-clasp chantilly lace balconette bra opening over bare golden-olive breasts | Stanley Kubrick |
| **T5_134** | `133` | POV Thigh Pillow Recline | POV camera resting on her bare thighs looking up at her torso and face as she leans over to stroke viewer's ha... | Wearing a sheer silk kimono draped open over bare chest and narrow waist | Denis Villeneuve |
| **T5_135** | `134` | POV Blindfold Unveiling | POV as she reaches up with both hands to untie a black silk blindfold from her eyes, revealing dilated hazel i... | Wearing a black silk blindfold slipping off temples, cupless corset, and thong | David Fincher |

#### Archetype 10: Haute Bondage & Leather Restraints (Slots 136 – 150)

| Slot | Seed | Pose / Action Name | Explicit Choreography & Framing | Attire & Hardware | Camera Rig |
|:---:|:---:|:---|:---|:---|:---|
| **T5_136** | `135` | Leather Bodysuit Full Zip Down | Standing tall slowly pulling down the front industrial chrome zipper of a skin-tight liquid latex catsuit, pee... | Skin-tight liquid black latex catsuit unzipped completely from throat to navel | Helmut Newton |
| **T5_137** | `136` | Spreader Bar Ankle Restraint | Reclining on back with ankles locked into padded leather cuffs on a 36-inch chrome spreader bar, keeping thigh... | Wearing a locked chrome posture collar, cupless lace corset, and sheer stockings | David Fincher |
| **T5_138** | `137` | Latex Posture Collar Chin Lift | Standing rigid with a 4-inch tall molded black latex posture collar forcing chin up and neck extended, arching... | High-gloss molded black latex neck corset, cupless balconette, and garter skirt | Denis Villeneuve |
| **T5_139** | `138` | Leather Armbinder Seduction | Kneeling with arms encased in a tight black leather armbinder behind back, forcing shoulders back and thrustin... | Wearing a heavy black leather armbinder, open-front garter belt, and patent stilettos | Stanley Kubrick |
| **T5_140** | `139` | O-Ring Harness Triple Anchor | Standing in three-quarter profile with an elaborate leather harness centered on a heavy 3-inch brass O-ring be... | Wide vegetable-tanned black leather straps, heavy brass O-rings, and bare Natural Skin | Roger Deakins |
| **T5_141** | `140` | Cupless PVC Corset Tightlace | Standing with both hands pulling tight the satin laces of a steel-boned underbust corset behind her back, cinc... | High-gloss black PVC underbust corset with steel eyelets, bare breasts, and thong | Quentin Tarantino |
| **T5_142** | `141` | Suspension Ring Wrist Hang | Standing on tiptoes with wrists cuffed to a ceiling-mounted chrome suspension ring, body elongated in full ver... | Wearing a sheer mesh open-cup bra, strappy pelvic harness, and 5-inch heels | Michael Mann |
| **T5_143** | `142` | Gag Ring Parted Lip Tease | Extreme close-up of face wearing a polished silver O-ring gag held by leather cheek straps, full satin lips pa... | Polished silver open ring gag with thin patent leather buckled head straps | David Fincher |
| **T5_144** | `143` | Thigh Holster Dagger Draw | Standing in contrapposto with dual leather thigh holsters strapped over sheer fishnet stockings, fingers resti... | Tailored leather thigh holsters, cupless bustier, and 5-inch stiletto ankle boots | Wong Kar-Wai |
| **T5_145** | `144` | Bondage Bench Forward Arch | Lying chest-down on an angled padded leather bondage bench, hips strapped to the crest, hands gripped into pad... | Wearing a sheer black lace thong, backseam stockings, and leather wrist cuffs | Helmut Newton |
| **T5_146** | `145` | Locking Wrist-To-Ankle Hobble | Kneeling with short chrome chains connecting leather wrist cuffs to matching ankle cuffs, keeping posture inti... | Padded black leather cuffs, polished chrome links, and bare golden-olive skin | Stanley Kubrick |
| **T5_147** | `146` | Patent Leather Monokini Unlace | Seated with knees apart slowly untying the criss-cross satin cords running down the front of a patent leather ... | High-gloss patent leather monokini with silver grommets and loosened satin lacing | Denis Villeneuve |
| **T5_148** | `147` | Padded Leather Head Harness | Close portrait wearing an intricate high-fashion leather head harness framing jaw and cheekbones with silver b... | Sculpted black calfskin head harness, silver buckles, and bare collarbone | Helmut Newton |
| **T5_149** | `148` | Chainmail Hip Draped Arch | Standing in three-quarter profile wearing draped sterling silver chainmail across hips and glutes, chains sway... | Sterling silver chainmail skirt, matching micro-bralette, and bare Natural Skin | Roger Deakins |
| **T5_150** | `149` | Velvet Leash Kneeling Present | Kneeling on heels holding the handle of her own crimson velvet leash, offering the loop toward the camera with... | Wearing a crimson velvet and brass bondage collar with matching leash, bare breasts | Quentin Tarantino |

---

## 5. ZITMatrixSequencerNode Modes (v2 sequencer)
* **Full 65-Pose Master Matrix** — slot = seed % 65. T5 block = (seed // 65) % 10.
* **Tier 5 sweep** — slot = 50 + seed % 15, block = (seed // 15) % 10; 150 consecutive seeds visit all 150 poses once.
* **Single Slot Direct Index** (0–64) — for slots 50–64 the archetype block is seed % 10.
* The legacy **Full 50-Pose** mode is unchanged and never emits T5.

