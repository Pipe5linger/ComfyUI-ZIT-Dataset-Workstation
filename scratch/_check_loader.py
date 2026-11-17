with open('zit_hyper_lora_loader_node.py', 'r', encoding='utf-8') as f:
    for i, line in enumerate(f):
        if 'jitter' in line.lower():
            print(f"{i+1}: {line.strip()}")
