import json, re
p = "data/t5_explicit_archetypes_15.json"
d = json.load(open(p, encoding="utf-8"))
for k, v in d.items():
    if "</think>" in v:
        v = v.split("</think>")[-1].strip()
    # Strip any accidental thinking prefixes
    if "<think>" in v:
        v = re.sub(r"<think>.*?</think>", "", v, flags=re.DOTALL).strip()
    # Strip leading quotes or accidental prompt leaks
    v = v.strip(' "\'\n\r')
    d[k] = v
json.dump(d, open(p, "w", encoding="utf-8"), indent=2, ensure_ascii=False)
print("Sanitized t5_explicit_archetypes_15.json! Key count:", len(d))
