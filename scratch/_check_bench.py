with open('tools/trigger_golden_master_benchmark.py', 'r', encoding='utf-8') as f:
    lines = f.readlines()
for i, line in enumerate(lines[:80]):
    print(f"{i+1}: {line}", end='')
