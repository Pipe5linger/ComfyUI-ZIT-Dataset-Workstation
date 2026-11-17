from PIL import Image

im = Image.open("D:/AI/Projects/ComfyUI/output/ZIT_Phase1_Workspace/T3_S12_R404.png")
print("Info keys:", im.info.keys())
for k in im.info.keys():
    print(k, str(im.info[k])[:200])
