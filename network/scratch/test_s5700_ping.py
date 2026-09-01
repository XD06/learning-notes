import socket
import time

s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
s.connect(("127.0.0.1", 2002))
time.sleep(0.3)

def ping_test(ip):
    s.sendall(f"ping {ip}\r\n".encode("ascii"))
    time.sleep(2.5)
    out = s.recv(4096).decode("gbk", errors="ignore")
    print(f"=== Ping {ip} ===\n{out}\n")

ping_test("192.168.40.10")
ping_test("192.168.10.254")
s.close()

