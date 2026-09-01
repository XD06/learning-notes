with open(r"c:\Users\dsk\Desktop\Study records\network\demo\demo.topo", "rb") as f:
    text = f.read().decode("gbk", errors="ignore")

import re
clouds = re.findall(r'<dev [^>]*?model="Cloud"[^>]*?>.*?</dev>', text, re.DOTALL)
for c in clouds:
    print("="*40)
    print(c)

