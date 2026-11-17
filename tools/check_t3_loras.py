import os

lora_dir = r"D:\AI\Projects\ComfyUI\models\loras"
files = [
    "Realism-Kodak_Portra.safetensors",
    "Photo-Editorial_Photolab.safetensors",
    "Lighting-Dark_Cinematic.safetensors",
    "Realism-Instapic_Natural.safetensors",
    "Lighting-Rembrandt_Portrait.safetensors",
    "Lighting-Low_Key_Moody.safetensors"
]

for f in files:
    p = os.path.join(lora_dir, f)
    print(f"{f}: exists={os.path.exists(p)}")
