import urllib.request, json, copy

COMFY_URL = "http://127.0.0.1:8188"
req = urllib.request.Request(f"{COMFY_URL}/history", headers={"User-Agent": "VesperaCurationStudio"})
with urllib.request.urlopen(req, timeout=5.0) as resp:
    hist = json.loads(resp.read().decode("utf-8"))

last_prompt = None
for pid in reversed(list(hist.keys())):
    p = hist[pid].get("prompt")
    if p and len(p) >= 3 and isinstance(p[2], dict):
        cand = p[2]
        if any(n.get("class_type") == "ZITMatrixSequencerNode" for n in cand.values()):
            last_prompt = copy.deepcopy(cand)
            break

if not last_prompt:
    print("Could not find prompt in history!")
    exit(1)

# Configure for Full 65-Pose Master Sweep
for nid, ninfo in last_prompt.items():
    ctype = ninfo.get("class_type")
    inputs = ninfo.get("inputs", {})
    if ctype == "ZITMatrixSequencerNode":
        inputs["sweep_mode"] = "👑 Full 65-Pose Master Matrix (1 Round: T1->T5)"
    if ctype == "ZITHyperLoRALoader":
        inputs["tier_override"] = "Auto (From Tag)"
        inputs["set_exploration_mode"] = "Auto-Cycle Sets (Modulo Seed)"

# Clear workspace for clean 65 benchmark
req_clear = urllib.request.Request("http://127.0.0.1:8885/api/clear_workspace", data=json.dumps({"force": True}).encode("utf-8"), headers={"Content-Type": "application/json"})
urllib.request.urlopen(req_clear, timeout=10)
print("Cleared curation workspace.")

# Queue exactly 65 sequential prompts: seeds 0 through 64 (representing Slots 0 to 64 in Round 1!)
for seed in range(65):
    p_graph = copy.deepcopy(last_prompt)
    for nid, ninfo in p_graph.items():
        inputs = ninfo.get("inputs", {})
        if "seed" in inputs and isinstance(inputs["seed"], int):
            inputs["seed"] = seed
        if "master_seed" in inputs and isinstance(inputs["master_seed"], int):
            inputs["master_seed"] = seed
    
    payload = {"prompt": p_graph, "client_id": "vespera_master_sweep"}
    req_queue = urllib.request.Request(f"{COMFY_URL}/prompt", data=json.dumps(payload).encode("utf-8"), headers={"Content-Type": "application/json"})
    urllib.request.urlopen(req_queue, timeout=10)

print("🎉 Successfully queued the Full 65-Pose Master Benchmark Sweep (Seeds 0..64)!")
