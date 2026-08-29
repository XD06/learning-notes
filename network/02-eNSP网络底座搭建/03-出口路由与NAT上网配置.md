# 03 - 出口路由与 NAT 上网配置实战

> **实战目标**：配置 **模拟 ISP 运营商路由器**、**总部出口路由器（AR2220）** 与 **分部出口路由器（AR1220）**。掌握默认路由、回程静态路由、**NAT 豁免（NAT Exemption）** 与 **Easy-IP 出口转换**，实现全网内网 PC 访问模拟外网（`8.8.8.8`）。

---

## 一、 模拟 ISP 运营商路由器配置

使用一台 AR 路由器模拟公网 ISP 运营商骨干网，并配置 `Loopback 0`（`8.8.8.8`）作为公网 DNS/互联网测试节点：

```huawei
<Huawei> system-view
[Huawei] sysname ISP-Internet

# 1. 配置连接总部 AR2220 的公网接口
[ISP-Internet] interface GigabitEthernet 0/0/0
[ISP-Internet-GigabitEthernet0/0/0] description WAN-Link-To-HQ
[ISP-Internet-GigabitEthernet0/0/0] ip address 200.1.1.1 255.255.255.0
[ISP-Internet-GigabitEthernet0/0/0] quit

# 2. 配置连接分部 AR1220 的公网接口
[ISP-Internet] interface GigabitEthernet 0/0/1
[ISP-Internet-GigabitEthernet0/0/1] description WAN-Link-To-Branch
[ISP-Internet-GigabitEthernet0/0/1] ip address 200.1.2.1 255.255.255.0
[ISP-Internet-GigabitEthernet0/0/1] quit

# 3. 创建 Loopback 接口模拟外网公共服务 (如 8.8.8.8)
[ISP-Internet] interface LoopBack 0
[ISP-Internet-LoopBack0] description Simulated-Internet-DNS
[ISP-Internet-LoopBack0] ip address 8.8.8.8 255.255.255.255
[ISP-Internet-LoopBack0] quit
```

---

## 二、 总部出口路由器（AR2220）完整配置

### 1. 接口 IP 配置
```huawei
<Huawei> system-view
[Huawei] sysname AR2220-HQ-Gateway

# WAN 外网接口 (连接 ISP)
[AR2220-HQ-Gateway] interface GigabitEthernet 0/0/0
[AR2220-HQ-Gateway-GigabitEthernet0/0/0] description WAN-To-ISP
[AR2220-HQ-Gateway-GigabitEthernet0/0/0] ip address 200.1.1.2 255.255.255.0
[AR2220-HQ-Gateway-GigabitEthernet0/0/0] quit

# LAN 内网接口 (连接 USG6000V 防火墙 Untrust 口)
[AR2220-HQ-Gateway] interface GigabitEthernet 0/0/1
[AR2220-HQ-Gateway-GigabitEthernet0/0/1] description Link-To-Firewall-Untrust
[AR2220-HQ-Gateway-GigabitEthernet0/0/1] ip address 10.0.0.1 255.255.255.252
[AR2220-HQ-Gateway-GigabitEthernet0/0/1] quit
```

### 2. 配置 NAT 豁免与 Easy-IP 上网 ACL 3001
> **重点原理**：去往分公司 `172.16.1.0/24` 的流量通过 `deny` 豁免 NAT（保持私网 IP 进入 IPSec 隧道）；去往公网的私网流量通过 `permit` 执行 Easy-IP 转换。

```huawei
# 创建高级 ACL 3001
[AR2220-HQ-Gateway] acl number 3001
[AR2220-HQ-Gateway-acl-adv-3001] description HQ-NAT-Exemption-And-Internet
# 规则 5: 去往分公司私网严禁做 NAT 转换 (NAT 豁免)
[AR2220-HQ-Gateway-acl-adv-3001] rule 5 deny ip source 192.168.0.0 0.0.255.255 destination 172.16.1.0 0.0.0.255
# 规则 10: 允许总部各业务网段访问互联网进行 NAT 转换
[AR2220-HQ-Gateway-acl-adv-3001] rule 10 permit ip source 192.168.0.0 0.0.255.255 destination any
[AR2220-HQ-Gateway-acl-adv-3001] quit

# 在 WAN 接口应用 Easy-IP
[AR2220-HQ-Gateway] interface GigabitEthernet 0/0/0
[AR2220-HQ-Gateway-GigabitEthernet0/0/0] nat outbound 3001
[AR2220-HQ-Gateway-GigabitEthernet0/0/0] quit
```

### 3. 配置双向静态与默认路由
```huawei
# 默认路由：所有上网与未知流量送往运营商 ISP
[AR2220-HQ-Gateway] ip route-static 0.0.0.0 0.0.0.0 200.1.1.1

# 内网回程汇总路由：送往 USG6000V 防火墙 (10.0.0.2)
[AR2220-HQ-Gateway] ip route-static 192.168.0.0 255.255.0.0 10.0.0.2
```

---

## 三、 分部出口路由器（AR1220）NAT 与路由配置

### 1. 接口与 NAT 配置
```huawei
# WAN 外网接口 (连接 ISP)
[AR1220-Branch] interface GigabitEthernet 0/0/0
[AR1220-Branch-GigabitEthernet0/0/0] description WAN-To-ISP
[AR1220-Branch-GigabitEthernet0/0/0] ip address 200.1.2.2 255.255.255.0
[AR1220-Branch-GigabitEthernet0/0/0] quit

# 配置分部 NAT 豁免 ACL 3001
[AR1220-Branch] acl number 3001
[AR1220-Branch-acl-adv-3001] description Branch-NAT-Exemption
# 规则 5: 去往总部私网不做 NAT (NAT 豁免)
[AR1220-Branch-acl-adv-3001] rule 5 deny ip source 172.16.1.0 0.0.0.255 destination 192.168.0.0 0.0.255.255
# 规则 10: 允许分部访问外网做 NAT
[AR1220-Branch-acl-adv-3001] rule 10 permit ip source 172.16.1.0 0.0.0.255 destination any
[AR1220-Branch-acl-adv-3001] quit

# WAN 口应用 Easy-IP
[AR1220-Branch] interface GigabitEthernet 0/0/0
[AR1220-Branch-GigabitEthernet0/0/0] nat outbound 3001
[AR1220-Branch-GigabitEthernet0/0/0] quit

# 分部默认路由指向 ISP
[AR1220-Branch] ip route-static 0.0.0.0 0.0.0.0 200.1.2.1
```

---

## 四、 S5700 核心交换机上行默认路由配置

在 **S5700-CoreSW** 上配置一条默认路由，将所有出网流量送给防火墙：

```huawei
[S5700-CoreSW] ip route-static 0.0.0.0 0.0.0.0 10.0.1.1
```

---

## 五、 NAT 与外网连通性验证

1. **查看路由器 NAT 配置与运行命中状态**：
   ```huawei
   display nat outbound
   display nat session all
   ```

2. **在分部 PC（`172.16.1.100`）上 Ping 互联网模拟节点**：
   ```cmd
   ping 8.8.8.8
   ```
   *预期结果*：收到 `8.8.8.8` 的回包，证明分部 NAT Easy-IP 上网完全打通！

