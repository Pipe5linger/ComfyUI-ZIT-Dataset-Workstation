from pathlib import Path

p = Path("tools/curation/curation_studio_webui.py")
text = p.read_text(encoding="utf-8")

lines = text.splitlines()
dossier_lines = [l for l in lines if "DOSSIER_PATH" in l or "OLLAMA_URL" in l]
other_lines = [l for l in lines if "DOSSIER_PATH" not in l and "OLLAMA_URL" not in l]

new_lines = []
for l in other_lines:
    new_lines.append(l)
    if "HTML_PATH = " in l:
        new_lines.extend(dossier_lines)

p.write_text("\n".join(new_lines), encoding="utf-8")
print("Reordered lines successfully!")
