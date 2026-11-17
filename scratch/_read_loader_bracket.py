with open('zit_hyper_lora_loader_node.py', 'r', encoding='utf-8') as f:
    lines = f.readlines()
for i in range(509, 545):
    if i < len(lines):
        print(f"{i+1}: {lines[i]}", end='')
