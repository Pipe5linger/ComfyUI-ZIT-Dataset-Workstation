import json

template_path = "data/phase1_api_prompt_template.json"
with open(template_path, "r", encoding="utf-8") as f:
    graph = json.load(f)

updated = False
for nid, ninfo in graph.items():
    if ninfo.get("class_type") == "ZITHyperLoRALoader":
        inputs = ninfo.get("inputs", {})
        inputs["set_exploration_mode"] = "Locked Active Set"
        updated = True

if updated:
    with open(template_path, "w", encoding="utf-8") as f:
        json.dump(graph, f, indent=2)
    print("Updated data/phase1_api_prompt_template.json to 'Locked Active Set'!")
else:
    print("No ZITHyperLoRALoader found in template!")
