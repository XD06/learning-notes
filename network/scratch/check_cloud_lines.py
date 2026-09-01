with open(r"c:\Users\dsk\Desktop\Study records\network\demo\demo.topo", "rb") as f:
    text = f.read().decode("gbk", errors="ignore")

import re
lines = re.findall(r'<line.*?</line>', text, re.DOTALL)
for l in lines:
    if "Cloud" in l:
        print(l)

