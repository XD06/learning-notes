import subprocess

ps = """
sc.exe query npf
"""
p = subprocess.Popen(["powershell", "-Command", ps], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
out, _ = p.communicate()
print(out.decode('gbk', errors='ignore'))

