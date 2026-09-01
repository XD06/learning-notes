import subprocess

ps = """
Get-Service | Where-Object { $_.Name -like "*pcap*" -or $_.Name -like "*npf*" }
"""
p = subprocess.Popen(["powershell", "-Command", ps], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
out, _ = p.communicate()
print(out.decode('gbk', errors='ignore'))

