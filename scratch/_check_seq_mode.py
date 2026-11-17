with open('zit_matrix_sequencer_node.py', 'r', encoding='utf-8') as f:
    text = f.read()
for kw in ['single slot', 'direct index', 'sweep_mode']:
    idx = text.lower().find(kw)
    if idx != -1:
        print(f"Found '{kw}' around char {idx}:\n", text[max(0, idx-50):min(len(text), idx+200)])
