# 03 - 出口路由与 NAT 上网配置实战

> **实战目标**：配置 **模拟 ISP 运营商路由器**、**总部出口路由器（AR2220）** 与 **分部出口路由器（AR1220）**。掌握默认路由、回程静态路由、**NAT 豁免（NAT Exemption）** 与 **Easy-IP 出口转换**，实现全网内网 PC 访问模拟外网（`8.8.8.8`）。

---

## 一、 模拟 ISP 运营商路由器配置与逐行注释

使用一台 AR 路由器模拟公网 ISP 运营商骨干网，并配置 `Loopback 0`（`8.8.8.8`）作为公网 DNS/互联网测试节点：

```huawei
<Huawei> system-view                                        # 进入系统视图
[Huawei] sysname ISP-Internet                              # 设备重命名为 ISP 公网路由器

# 1. 配置连接总部 AR2220 的公网接口 (WAN-HQ)
[ISP-Internet] interface GigabitEthernet 0/0/0
[ISP-Internet-GigabitEthernet0/0/0] description WAN-Link-To-HQ # 接口描述：连接总部 WAN
[ISP-Internet-GigabitEthernet0/0/0] ip address 200.1.1.1 255.255.255.0 # 配置总部公网对端 IP (运营商端)
[ISP-Internet-GigabitEthernet0/0/0] quit

# 2. 配置连接分部 AR1220 的公网接口 (WAN-Branch)
[ISP-Internet] interface GigabitEthernet 0/0/1
[ISP-Internet-GigabitEthernet0/0/1] description WAN-Link-To-Branch # 接口描述：连接分部 WAN
[ISP-Internet-GigabitEthernet0/0/1] ip address 200.1.2.1 255.255.255.0 # 配置分部公网对端 IP (运营商端)
[ISP-Internet-GigabitEthernet0/0/1] quit

# 3. 创建 Loopback 环回接口模拟互联网公共服务 (如谷歌 DNS 8.8.8.8)
[ISP-Internet] interface LoopBack 0                         # 创建一个永远不会宕机的逻辑环回接口
[ISP-Internet-LoopBack0] description Simulated-Internet-DNS # 接口描述：模拟外网公共 DNS 节点
[ISP-Internet-LoopBack0] ip address 8.8.8.8 255.255.255.255 # 配置 /32 独立主机 IP
[ISP-Internet-LoopBack0] quit
```

---

## 二、 总部出口路由器（AR2220）完整配置与逐行注释

### 1. 接口 IP 配置
```huawei
<Huawei> system-view                                        # 进入系统视图
[Huawei] sysname AR2220-HQ-Gateway                          # 设备重命名为总部出口网关

# WAN 外网接口 (连接 ISP 运营商)
[AR2220-HQ-Gateway] interface GigabitEthernet 0/0/0
[AR2220-HQ-Gateway-GigabitEthernet0/0/0] description WAN-To-ISP # 接口描述：WAN 出口
[AR2220-HQ-Gateway-GigabitEthernet0/0/0] ip address 200.1.1.2 255.255.255.0 # 配置企业购买的公网固定 IP
[AR2220-HQ-Gateway-GigabitEthernet0/0/0] quit

# LAN 内网接口 (连接 USG6000V 防火墙 Untrust 口)
[AR2220-HQ-Gateway] interface GigabitEthernet 0/0/1
[AR2220-HQ-Gateway-GigabitEthernet0/0/1] description Link-To-Firewall-Untrust # 接口描述：对接防火墙
[AR2220-HQ-Gateway-GigabitEthernet0/0/1] ip address 10.0.0.1 255.255.255.252 # 配置 /30 互联 IP
[AR2220-HQ-Gateway-GigabitEthernet0/0/1] quit
```

---

### 2. 配置 NAT 豁免与 Easy-IP 上网 ACL 3001
> 💡 **核心原理（面试必考）**：
> - 华为路由器从上往下匹配 ACL 规则；
> - **规则 5（NAT 豁免）**：如果去往分公司私网（`172.16.1.0/24`），匹配 `deny`，路由器**跳过 NAT 转换**，保留原始私网 IP 直接送入 IPSec 加密隧道！
> - **规则 10（正常上网）**：如果去往普通外网（`destination any`），匹配 `permit`，执行 **Easy-IP** 将私网 IP 转换为公网接口 IP `200.1.1.2` 发往公网！

```huawei
# 1. 创建高级 ACL 3001
[AR2220-HQ-Gateway] acl number 3001
[AR2220-HQ-Gateway-acl-adv-3001] description HQ-NAT-Exemption-And-Internet

# 规则 5: 【NAT 豁免】总部 192.168.0.0/16 访问分部 172.16.1.0/24 时严禁做 NAT 转换
[AR2220-HQ-Gateway-acl-adv-3001] rule 5 deny ip source 192.168.0.0 0.0.255.255 destination 172.16.1.0 0.0.0.255

# 规则 10: 允许总部各网段访问任何互联网 IP 时执行 NAT 转换
[AR2220-HQ-Gateway-acl-adv-3001] rule 10 permit ip source 192.168.0.0 0.0.255.255 destination any
[AR2220-HQ-Gateway-acl-adv-3001] quit

# 2. 在 WAN 外网物理口应用 Easy-IP 出口转换
[AR2220-HQ-Gateway] interface GigabitEthernet 0/0/0
[AR2220-HQ-Gateway-GigabitEthernet0/0/0] nat outbound 3001 # 绑定 ACL 3001，启用 Easy-IP 动态多对一端口转换
[AR2220-HQ-Gateway-GigabitEthernet0/0/0] quit
```

---

### 3. 配置双向静态与默认路由

```huawei
# 默认路由：所有未知公网流量，下一跳送给 ISP 运营商路由器 (200.1.1.1)
[AR2220-HQ-Gateway] ip route-static 0.0.0.0 0.0.0.0 200.1.1.1

# 内网回程汇总路由：凡是发往总部 192.168.0.0/16 的内网流量，下一跳送给 USG 防火墙 (10.0.0.2)
[AR2220-HQ-Gateway] ip route-static 192.168.0.0 255.255.0.0 10.0.0.2
```

---

## 三、 分部出口路由器（AR1220）NAT 与路由配置与逐行注释

```huawei
# WAN 外网接口 (连接 ISP 运营商)
[AR1220-Branch] interface GigabitEthernet 0/0/0
[AR1220-Branch-GigabitEthernet0/0/0] description WAN-To-ISP
[AR1220-Branch-GigabitEthernet0/0/0] ip address 200.1.2.2 255.255.255.0 # 分部公网 IP
[AR1220-Branch-GigabitEthernet0/0/0] quit

# 1. 创建分部 NAT 豁免与上网 ACL 3001
[AR1220-Branch] acl number 3001
[AR1220-Branch-acl-adv-3001] description Branch-NAT-Exemption

# 规则 5: 【NAT 豁免】分部访问总部 192.168.0.0/16 时不执行 NAT
[AR1220-Branch-acl-adv-3001] rule 5 deny ip source 172.16.1.0 0.0.0.255 destination 192.168.0.0 0.0.255.255

# 规则 10: 允许分部访问外部互联网时执行 NAT
[AR1220-Branch-acl-adv-3001] rule 10 permit ip source 172.16.1.0 0.0.0.255 destination any
[AR1220-Branch-acl-adv-3001] quit

# 2. 在分部 WAN 口应用 Easy-IP
[AR1220-Branch] interface GigabitEthernet 0/0/0
[AR1220-Branch-GigabitEthernet0/0/0] nat outbound 3001      # 启用 NAT 动态转换
[AR1220-Branch-GigabitEthernet0/0/0] quit

# 3. 分部默认路由：所有出网流量送往运营商 (200.1.2.1)
[AR1220-Branch] ip route-static 0.0.0.0 0.0.0.0 200.1.2.1
```

---

## 四、 S5700 核心交换机上行默认路由配置

在 **S5700-CoreSW** 上配置一条默认路由，将内网所有出网/跨网段流量交给 USG 防火墙处理：

```huawei
[S5700-CoreSW] ip route-static 0.0.0.0 0.0.0.0 10.0.1.1     # 下一跳指向防火墙 Trust 接口 IP
```

---

## 五、 NAT 与外网连通性验证

1. **查看路由器 NAT 配置与运行命中状态**：
   ```huawei
   display nat outbound                                    # 查看哪些接口绑定了 NAT 及引用的 ACL
   display nat session all                                 # 查看当前实时活跃的 NAT 转换会话条目
   ```

2. **在分部 PC（`172.16.1.100`）上 Ping 互联网模拟节点**：
   ```cmd
   ping 8.8.8.8
   ```
   *预期结果*：收到 `8.8.8.8` 的回包，证明分部 NAT Easy-IP 上网完全打通！

---

## 五、 核心原理解析与拓展阅读

> 💡 **关于路由器 ACL 机制的深度答疑**：
> ACL 的核心分类（基本 ACL vs 高级 ACL）、通配符反掩码（`0.0.0.255`）的底层原理以及 NAT 抓包机制，请参阅知识库文档：[答疑知识点 - 知识点十：路由器的 ACL 到底是什么？怎么彻底搞懂？](file:///c:/Users/dsk/Desktop/Study%20records/network/答疑知识点.md#知识点十路由器的-acl-到底是什么怎么彻底搞懂通俗比喻--核心分类--通配符反掩码推演)。