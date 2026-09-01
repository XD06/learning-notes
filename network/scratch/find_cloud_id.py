with open(r"c:\Users\dsk\Desktop\Study records\network\demo\demo.topo", "rb") as f:
    text = f.read().decode("gbk", errors="ignore")

import re
devs = re.findall(r'<dev id="(.*?)".*?name="(.*?)"', text)
for dev_id, name in devs:
    if "Cloud" in name or "cloud" in name.lower():
        print(f"Cloud Device: {name} -> {dev_id}")
        lines = re.findall(r'<line [^>]*?' + dev_id + r'[^>]*?>.*?</line>', text, re.DOTALL)
        for l in lines:
            print(f"  Line: {l}")

