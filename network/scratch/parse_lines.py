with open(r"c:\Users\dsk\Desktop\Study records\network\demo\demo.topo", "rb") as f:
    text = f.read().decode("gbk", errors="ignore")

import re
devs = re.findall(r'<dev id="(.*?)".*?name="(.*?)".*?model="(.*?)"', text)
dev_map = {d[0]: f"{d[1]} ({d[2]})" for d in devs}

lines = re.findall(r'<line srcDeviceID="(.*?)" destDeviceID="(.*?)">(.*?)</line>', text, re.DOTALL)
for src, dst, body in lines:
    s_name = dev_map.get(src, src)
    d_name = dev_map.get(dst, dst)
    ports = re.findall(r'name="(.*?)"', body)
    print(f"{s_name} <---> {d_name} | Ports: {ports}")

