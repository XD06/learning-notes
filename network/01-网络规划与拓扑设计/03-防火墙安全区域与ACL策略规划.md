# 03 - 防火墙安全区域与 ACL 访问控制策略规划

> **规划目标**：基于华为 **USG6000V 下一代防火墙** 与 **AR2220 / AR1220 路由器**，构建现代多分支企业级安全防御与跨地域互联体系。通过划分安全区域（Security Zones）、制定精细化安全策略（Security Policies）、配置 **NAT 豁免与 NAT Easy-IP**，以及 **IPSec VPN 感兴趣流**，实现**分部安全互通、访客彻底隔离、财务安全合规、服务器区域保护与外网防御**。

---

## 一、 防火墙安全区域（Security Zones）规划

```mermaid
graph TD
    classDef untrust fill:#ffebee,stroke:#c62828,stroke-width:2px;
    classDef trust fill:#e8f5e9,stroke:#2e7d32,stroke-width:2px;
    classDef dmz fill:#f3e5f5,stroke:#6a1b9a,stroke-width:2px;
    classDef guest fill:#fff8e1,stroke:#f57f17,stroke-width:2px;

    Untrust["【Untrust 非信任区】(安全级别: 5)<br>连接 AR2220 路由 / IPSec VPN / Internet"]:::untrust
    Trust["【Trust 信任区】(安全级别: 85)<br>总部办公区 (技术部/市场部/财务部)"]:::trust
    DMZ["【DMZ 隔离区 / 服务器区】(安全级别: 50)<br>Windows Server 域控 / DNS / 文件共享"]:::dmz
    Guest["【Guest 访客区】(安全级别: 20)<br>无线访客 / 临时外来人员"]:::guest

    Trust -->|策略放行: 员工上网 & 访问分部| Untrust
    Trust -->|策略放行: 域认证/共享/DNS| DMZ
    Untrust -->|策略放行: 分部VPN访问域控/共享| DMZ
    Guest -->|策略放行: 仅限上网| Untrust
    Guest -.->|【强制阻断 DENY】| Trust
    Guest -.->|【强制阻断 DENY】| DMZ
```

### 区域映射与安全行为表：
| 安全区域 (Zone) | 安全优先级 (Priority) | 绑定接口 / 网段 | 业务范围 | 默认安全行为 |
| :--- | :--- | :--- | :--- | :--- |
| **Untrust** | `5` (低) | `GigabitEthernet 1/0/1` (`10.0.0.2/30`) | 出口路由器、互联网、分部 VPN 流量入口 | 默认禁止主动向内网发起连接，除 VPN 授权流量外 |
| **Trust** | `85` (高) | `GigabitEthernet 1/0/2` (VLAN 10/20/30) | 总部办公区（技术、市场、财务） | 允许访问外网、服务器区及分部 |
| **DMZ** | `50` (中) | `GigabitEthernet 1/0/2` (VLAN 40) | 服务器区（AD域控、文件服务器） | 仅响应内网与分部 VPN 授权请求 |
| **Guest** | `20` (低) | `GigabitEthernet 1/0/2` (VLAN 100) | 访客无线网段 | 仅允许访问 Internet，严禁触碰任何内网与分部资产 |

---

## 二、 防火墙安全策略矩阵（Security Policy Matrix）

| 规则名称 | 源区域 | 源地址 | 目的区域 | 目的地址 | 服务/协议 | 动作 | 策略说明 |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **rule_trust_to_untrust** | `Trust` | `192.168.0.0/16` | `Untrust` | `any` | `HTTP/HTTPS/DNS` 等 | **PERMIT** | 允许内部员工正常上网与访问分部 |
| **rule_branch_to_dmz** | `Untrust` | `172.16.1.0/24` (分部) | `DMZ` | `192.168.40.10` | `DNS/Kerberos/LDAP/SMB/RDP` | **PERMIT** | **跨地域办公**：允许分部员工跨 VPN 访问域控与共享 |
| **rule_guest_to_untrust** | `Guest` | `192.168.100.0/24` | `Untrust` | `any` | `HTTP/HTTPS/DNS` | **PERMIT** | 允许外来访客仅使用标准网页协议上网 |
| **rule_guest_deny_all** | `Guest` | `192.168.100.0/24` | `Trust`<br>`DMZ` | `192.168.0.0/16`<br>`172.16.1.0/24` | `any` | **DENY** | **访客隔离**：严禁访客访问总部内网与分公司 |
| **rule_trust_to_dmz** | `Trust` | `192.168.0.0/16` | `DMZ` | `192.168.40.10` | `DNS/Kerberos/LDAP/SMB/RDP` | **PERMIT** | 允许总部员工加域认证与文件共享 |
| **rule_finance_protect** | `Trust` (非财务) | `192.168.10.0/24`<br>`192.168.20.0/24` | `Trust` (财务) | `192.168.30.0/24` | `any` | **DENY** | **财务部保护**：其他部门电脑严禁直连财务部 |
| **default_deny_all** | `any` | `any` | `any` | `any` | `any` | **DENY** | 其余未匹配流量全部默认丢弃 |

---

## 三、 出口路由器 NAT 豁免 与 Easy-IP 规划

在配置出口 NAT 时，**必须配置 NAT 豁免（NAT Exemption）**：去往 Internet 的流量进行 NAT 转换；去往对端分公司私网的流量**严禁做 NAT 转换**，必须保持原始私网 IP 送入 IPSec 隧道加密！

```mermaid
flowchart TD
    Packets["内网数据包 (源: 192.168.10.100)"]
    Decision{"目的 IP 是什么？"}
    
    Packets --> Decision
    Decision -->|目的: 分公司 172.16.1.x| NoNAT["【NAT 豁免 (Deny NAT)】\n保持私网 IP -> 送入 IPSec 隧道加密"]
    Decision -->|目的: 互联网 200.1.1.x / 百度等| DoNAT["【执行 NAT Easy-IP】\n替换为公网 IP 200.1.1.2 出外网"]
```

### 1. 总部 AR2220 的 NAT ACL 3001 配置规划：
- `rule 5 deny ip source 192.168.0.0 0.0.255.255 destination 172.16.1.0 0.0.0.255` （**NAT豁免**：去往分部不做NAT）
- `rule 10 permit ip source 192.168.0.0 0.0.255.255 destination any` （去往互联网做 NAT）
- WAN 接口应用：`nat outbound 3001`

### 2. 分部 AR1220 的 NAT ACL 3001 配置规划：
- `rule 5 deny ip source 172.16.1.0 0.0.0.255 destination 192.168.0.0 0.0.255.255` （**NAT豁免**：去往总部不做NAT）
- `rule 10 permit ip source 172.16.1.0 0.0.0.255 destination any` （去往互联网做 NAT）
- WAN 接口应用：`nat outbound 3001`

---

## 四、 IPSec VPN 策略与参数规划

### 1. 感兴趣流 ACL 3000（触发 IPSec 加密的数据流）
- **总部 AR2220**：
  `rule 5 permit ip source 192.168.0.0 0.0.255.255 destination 172.16.1.0 0.0.0.255`
- **分部 AR1220**：
  `rule 5 permit ip source 172.16.1.0 0.0.0.255 destination 192.168.0.0 0.0.255.255`

### 2. IKE 与 IPSec 协商参数
| 协商阶段 | 协议 / 参数 | 总部 AR2220 | 分部 AR1220 | 状态与要求 |
| :--- | :--- | :--- | :--- | :--- |
| **Phase 1 (IKE 提议)** | 协商模式 | `Main Mode` (主模式) | `Main Mode` (主模式) | 两端一致 |
| | 身份认证算法 | `SHA2-256` | `SHA2-256` | 两端一致 |
| | 加密算法 | `AES-256` | `AES-256` | 两端一致 |
| | DH 密钥组 | `Group 2` (或 Group 14) | `Group 2` (或 Group 14) | 两端一致 |
| | 预共享密钥 (PSK) | `Huawei@Vpn2026!` | `Huawei@Vpn2026!` | 两端一致 |
| | 对端 IP (Peer) | `200.1.2.2` | `200.1.1.2` | 指向对方公网 IP |
| **Phase 2 (IPSec 提议)**| 安全封装协议 | `ESP` | `ESP` | 两端一致 |
| | 加密算法 | `AES-256` | `AES-256` | 两端一致 |
| | 认证算法 | `SHA2-256` | `SHA2-256` | 两端一致 |
| | 封装模式 | `Tunnel` (隧道模式) | `Tunnel` (隧道模式) | 两端一致 |

---

## 五、 全网静态与默认路由规划

```mermaid
flowchart LR
    SW["S5700 核心交换"] -->|默认路由 0.0.0.0/0| FW["USG6000V 防火墙"]
    FW -->|默认路由 0.0.0.0/0| AR_HQ["AR2220 总部路由"]
    AR_HQ -->|默认路由 0.0.0.0/0| ISP((ISP 运营商))
    
    AR_BR["AR1220 分部路由"] -->|默认路由 0.0.0.0/0| ISP

    AR_HQ -.->|IPSec 触发路由: 172.16.1.0/24 指向 GE0/0/0| AR_BR
    AR_BR -.->|IPSec 触发路由: 192.168.0.0/16 指向 GE0/0/0| AR_HQ
```

| 设备 | 路由类型 | 目的网络 / 掩码 | 下一跳 IP / 出接口 | 作用说明 |
| :--- | :--- | :--- | :--- | :--- |
| **S5700 核心** | 默认路由 | `0.0.0.0 0.0.0.0` | `10.0.1.1` (防火墙 Trust 口) | 上网及去往分部流量送往防火墙 |
| **USG6000V 防火墙** | 默认路由 | `0.0.0.0 0.0.0.0` | `10.0.0.1` (总部路由 LAN 口) | 防火墙过滤后将流量送往总部路由 |
| **USG6000V 防火墙** | 回程路由 | `192.168.0.0 255.255.0.0` | `10.0.1.2` (S5700 核心) | 回程流量送回核心交换机 |
| **AR2220 总部路由** | 默认路由 | `0.0.0.0 0.0.0.0` | `200.1.1.1` (ISP 网关) | 上网与 VPN 发起默认出口 |
| **AR2220 总部路由** | 内网回程路由 | `192.168.0.0 255.255.0.0` | `10.0.0.2` (防火墙 Untrust 口)| 互联网回包与 VPN 解密数据送回防火墙 |
| **AR1220 分部路由** | 默认路由 | `0.0.0.0 0.0.0.0` | `200.1.2.1` (ISP 网关) | 分部上网与 VPN 发起默认出口 |
| **ISP 运营商路由** | 静态路由 | `200.1.1.0 255.255.255.0`<br>`200.1.2.0 255.255.255.0` | 对应接口直连 | 提供两端公网 IP 路由可达 |
