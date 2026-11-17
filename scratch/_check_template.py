import json
with open('data/phase1_api_prompt_template.json', 'r') as f:
    d = json.load(f)
for k, v in d.items():
    if isinstance(v, dict) and 'inputs' in v:
        if 'weight_jitter_bracket' in v['inputs']:
            print(f"Node {k}: weight_jitter_bracket = {v['inputs']['weight_jitter_bracket']}")
