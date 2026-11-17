import json

with open("data/zit_50_pose_slots.json", "r", encoding="utf-8") as f:
    text = f.read()

# Replace any occurrence of 3B/3C curl descriptors with our Mediterranean physical curl geometry
text = text.replace("3B/3C indigo curls", "voluminous Mediterranean jet-black spiral ringlets with fine electric-indigo highlights")
text = text.replace("voluminous 3B/3C spiral ringlets", "voluminous Mediterranean jet-black glossy spiral ringlets and defined corkscrew curls")
text = text.replace("3B/3C", "Mediterranean spiral corkscrew")

with open("data/zit_50_pose_slots.json", "w", encoding="utf-8") as f:
    f.write(text)

print("Sanitized data/zit_50_pose_slots.json successfully!")
