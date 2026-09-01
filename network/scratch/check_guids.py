import subprocess

ps = """
Get-NetAdapter | Select-Object Name, InterfaceDescription, InterfaceGuid, Status
"""
p = subprocess.Popen(["powershell", "-Command", ps], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
out, _ = p.communicate()
print(out.decode('gbk', errors='ignore'))

