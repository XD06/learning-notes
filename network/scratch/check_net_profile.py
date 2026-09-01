import subprocess

ps = """
Get-NetConnectionProfile | Select-Object InterfaceAlias, NetworkCategory, IPv4Connectivity
"""
p = subprocess.Popen(["powershell", "-Command", ps], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
out, _ = p.communicate()
print(out.decode('gbk', errors='ignore'))

