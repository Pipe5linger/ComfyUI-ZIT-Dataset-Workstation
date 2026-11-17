with open('zit_hyper_lora_loader_node.py', 'r', encoding='utf-8') as f:
    lines = f.readlines()
for i in range(360, 395):
    print(f"{i+1}: {lines[i]}", end='')
