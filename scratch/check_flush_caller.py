with open("tools/curation/curation_studio_webui.py", "r", encoding="utf-8") as f:
    text = f.read()

idx = text.find("skipped renders purged with batch")
if idx != -1:
    print(text[max(0, idx-2000):idx+500])
    # Also search where this function is called
    func_start = text.rfind("def ", 0, idx)
    func_name = text[func_start:text.find("(", func_start)]
    print("\nFunction definition:", func_name)
    fname_only = func_name.replace("def ", "").strip()
    c_idx = text.find(fname_only)
    while c_idx != -1:
        print(f"Call at {c_idx}:", text[max(0, c_idx-100):min(len(text), c_idx+200)])
        c_idx = text.find(fname_only, c_idx + 100)
