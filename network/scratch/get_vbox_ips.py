import subprocess

ps = """
Get-NetIPAddress -InterfaceAlias "*VirtualBox*" | Select-Object InterfaceAlias, IPAddress, PrefixLength
"""
p = subprocess.Popen(["powershell", "-Command", ps], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
out, _ = p.communicate()
print(out.decode('gbk', errors='ignore'))

