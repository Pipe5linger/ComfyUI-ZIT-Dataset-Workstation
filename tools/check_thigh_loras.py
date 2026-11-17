import os

lora_dir = r"D:\AI\Projects\ComfyUI\models\loras"
candidates = [
    "Body-Thick_Thighs.safetensors",
    "Body-Hips_Slider.safetensors",
    "Body-Voluptuous_Curves.safetensors",
    "Body-PAWG.safetensors",
    "Body-Hourglass_Figure.safetensors"
]

for c in candidates:
    p = os.path.join(lora_dir, c)
    exists = os.path.exists(p)
    size = os.path.getsize(p) if exists else 0
    print(f"{c}: exists={exists}, size={size / (1024*1024):.2f} MB")
