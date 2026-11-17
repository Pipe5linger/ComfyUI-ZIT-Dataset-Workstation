import urllib.request
import json

with urllib.request.urlopen("http://127.0.0.1:8188/history") as resp:
    hist = json.loads(resp.read().decode("utf-8"))

print("Total history entries:", len(hist))
for pid, pdata in hist.items():
    outputs = pdata.get("outputs", {})
    out_str = json.dumps(outputs)
    if "R408" in out_str or "407" in json.dumps(pdata.get("prompt", {})):
        print(f"Found prompt ID {pid}!")
        prompt_tuple = pdata.get("prompt", [])
        if len(prompt_tuple) >= 3:
            graph = prompt_tuple[2]
            for nid, node in graph.items():
                if node.get("class_type") == "ZITMatrixSequencerNode":
                    print("  MatrixSequencer inputs:", node.get("inputs"))
                elif node.get("class_type") == "KSampler":
                    print("  KSampler inputs:", node.get("inputs"))
        # Save this exact graph so we can re-execute it deterministically!
        with open("scratch/r408_exact_graph.json", "w", encoding="utf-8") as f:
            json.dump(prompt_tuple[2], f, indent=2)
        print("  Saved exact graph to scratch/r408_exact_graph.json")
