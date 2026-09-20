# 🏛️ 系统架构全景与技术蓝图 (ARCHITECTURE.md)

> **核心定位**：全局系统架构、网络拓扑与关键参数的**单一真理源**。  
> 避免跨模块查找与参数臆造，所有实操与配置均以此蓝图为基准。

---

## 一、 企业级混合网络与运维一体化全景架构

本项目将**华为 eNSP 网络硬件仿真**与 **VirtualBox 真实操作系统虚拟机**深度融合，构建一套具备“双边界防御、跨地域分支加密互联、虚实穿透、集中域认证与全栈自动化监控”的现代中小企业 IT 基础设施。

```mermaid
flowchart TB
    subgraph HQ ["企业总部 (HQ 深圳中心机房)"]
        AR_HQ["【出口路由器 AR2220】\nWAN接入 / NAT Easy-IP / IPSec VPN 网关\n公网 IP: 200.1.1.2/24"]
        FW_HQ["【下一代防火墙 USG6000V】\n安全区域 (Untrust/Trust/DMZ)\n状态检测 / 访客隔离 / 安全策略"]
        CoreSW["【三层核心交换机 S5700】\n全网网关 (Vlanif 10/20/30/40/100/900)\nVLAN间线速路由 / DHCP Server / SNMP"]
        
        subgraph AccessZone ["接入与无线覆盖区 (Access & WLAN)"]
            CoreSW <--> LSW1["S3700 接入交换 1\n技术部 PC1 + Client1"]
            CoreSW <--> LSW2["S3700 接入交换 2\n市场部 PC2 + 财务部 PC3"]
            CoreSW <--> AC["AC6005 控制器 (旁挂)\nCAPWAP 管理隧道"]
            AC <--> AP1["AP2050DN (办公区AP)\nSSID: Tech / Market / Finance"]
            AC <--> AP2["AP2050DN (访客区AP)\nSSID: Guest (隔离内网)"]
        end

        subgraph ServerFarm ["服务器与系统运维区 (VLAN 40 DMZ/Server)"]
            CoreSW <--> Cloud["【eNSP Cloud 云网桥】\n绑定 VirtualBox Host-Only #1 网卡"]
            
            Cloud <--> DC["【Windows Server 2019/2022 域控】\nIP: 192.168.40.10\nAD DS / 全局 DNS / 文件共享 / NPS"]
            Cloud <--> Server1["【业务服务器 Server1】\nIP: 192.168.40.20\nHTTP 门户 / FTP 软件库"]
            Cloud <--> LinuxOps["【Linux 运维中枢 Ops-Linux01】\nIP: 192.168.40.30\nZabbix 统一监控 + Ansible 自动化巡检"]
        end

        AR_HQ <-->|10.0.0.0/30 （Untrust）| FW_HQ
        FW_HQ <-->|10.0.1.0/30 （Trust）| CoreSW
    end

    ISP((模拟外网 ISP 运营商\n200.1.1.0/24 & 200.1.2.0/24))

    subgraph Branch ["分公司 (Branch 北京办事处)"]
        AR_BR["【分部出口路由 AR1220】\nWAN接入 / NAT / IPSec 对端\n公网 IP: 200.1.2.2/24\n内网网关: 172.16.1.1/24"]
        PC_BR["分公司员工 PC\nIP: 172.16.1.100\n(经 IPSec 跨公网加入总部 AD 域)"]
        AR_BR <--> PC_BR
    end

    AR_HQ <==>|公网接入 200.1.1.0/24| ISP
    ISP <==>|公网接入 200.1.2.0/24| AR_BR
    AR_HQ <-.->|【IPSec 加密隧道 VPN】\n总部 192.168.0.0/16 <==> 分部 172.16.1.0/24| AR_BR
```

---

## 二、 全网规划与核心参数矩阵（Single Source of Truth）

### 1. 业务网段与 VLAN 规范
| 区域 | VLAN ID | 网段 (CIDR) | 部门 / 用途 | 网关 IP (SVI) | DHCP 分配源 | DNS 服务器 | 安全互通策略 |
| :--- | :---: | :--- | :--- | :--- | :--- | :--- | :--- |
| **总部** | **VLAN 10** | `192.168.10.0/24` | 技术部 (Tech) | `192.168.10.1` | S5700 核心交换 | `192.168.40.10` | 允许访问服务器区、外网、分公司 |
| **总部** | **VLAN 20** | `192.168.20.0/24` | 市场部 (Market) | `192.168.20.1` | S5700 核心交换 | `192.168.40.10` | 允许访问公共共享、外网、分公司 |
| **总部** | **VLAN 30** | `192.168.30.0/24` | 财务部 (Finance) | `192.168.30.1` | S5700 核心交换 | `192.168.40.10` | 部门强隔离，禁止跨部门随意访问 |
| **总部** | **VLAN 40** | `192.168.40.0/24` | 服务器区 (Server/DMZ) | `192.168.40.1` | 静态固定分配 | `127.0.0.1` | 集中部署 DC(`.10`), Web(`.20`), Linux(`.30`) |
| **总部** | **VLAN 100**| `192.168.100.0/24`| 访客区 (Guest WiFi) | `192.168.100.1` | S5700 核心交换 | `223.5.5.5` | 仅限访问公网，严禁访问内网任何资源 |
| **总部** | **VLAN 999**| `192.168.99.0/24` | 运维管理 (Management) | `192.168.99.1` | 静态固定分配 | - | 网络设备带内 SSH/HTTPS 管理 |
| **分部** | **-** | `172.16.1.0/24` | 分公司办公区 | `172.16.1.1` | AR1220 路由 | `192.168.40.10` | 经 IPSec VPN 访问总部 AD 域与共享 |

### 2. 设备间互联链路规划
| 互联区间 | 互联网段 | 本端设备与端口 | 对端设备与端口 | 协议 / 模式 |
| :--- | :--- | :--- | :--- | :--- |
| **总部 WAN** | `200.1.1.0/24` | AR2220 `GE 0/0/0` (`200.1.1.2`) | ISP `GE 0/0/0` (`200.1.1.1`) | 静态路由 + NAT Easy-IP |
| **分部 WAN** | `200.1.2.0/24` | AR1220 `GE 0/0/0` (`200.1.2.2`) | ISP `GE 0/0/1` (`200.1.2.1`) | 静态路由 + NAT Easy-IP |
| **出口路由-防火墙** | `10.0.0.0/30` | AR2220 `GE 0/0/1` (`10.0.0.1`) | USG6000V `G1/0/1` (`10.0.0.2`) | Untrust 安全区域 |
| **防火墙-核心交换** | `10.0.1.0/30` | USG6000V `G1/0/2` (`10.0.1.1`) | S5700 `Vlanif 900` (`10.0.1.2`) | Trust 安全区域 |

### 3. IPSec VPN 对称互联参数
* **感兴趣流 ACL**：总部 `192.168.0.0/16` $\longleftrightarrow$ 分部 `172.16.1.0/24`（对称互为镜像）。
* **NAT 豁免**：去往对端私网的数据流**严格豁免 NAT 转换**，直接压入 ESP 隧道。
* **安全提议**：IKE Phase 1 (AES-256 / SHA256 / DH Group 2)；IPSec Phase 2 (ESP / AES-256 / SHA256)。

---

## 三、 SQL 关系型数据库底层执行模型

SQL 模块以《SQL必知必会（第5版）》为核心，其架构逻辑围绕**关系模型声明式范式**与**底层物理执行流水线**：

```mermaid
flowchart LR
    S1["1. FROM (加载基表)"] --> S2["2. ON / JOIN (笛卡尔积与关联过滤)"]
    S2 --> S3["3. WHERE (逐行条件过滤)"]
    S3 --> S4["4. GROUP BY (多维度聚合分组)"]
    S4 --> S5["5. HAVING (分组后聚合指标过滤)"]
    S5 --> S6["6. SELECT (列投射与函数运算)"]
    S6 --> S7["7. DISTINCT (行排重)"]
    S7 --> S8["8. ORDER BY (游标物理排序)"]
    S8 --> S9["9. LIMIT (偏移量切片截取)"]
```

* **三值逻辑 (Three-Valued Logic)**：`True`、`False`、`Unknown`。任何包含 `NULL` 的比较运算符结果均为 `Unknown`，必须使用 `IS NULL` / `IS NOT NULL`。
* **GROUP BY 语法铁律**：`SELECT` 列中若包含未在聚合函数内的列，必须显式声明在 `GROUP BY` 中。

---

## 四、 华为 HCIA-Datacom V2.0 认证知识域架构全景

HCIA-Datacom V2.0（`H12-811`）立足于现代通用数据通信网络，其技术栈拓扑与考点边界涵盖八大领域：

```mermaid
flowchart TD
    HCIA["华为 HCIA-Datacom V2.0\n(H12-811 / 1000分 / 600分及格)"]
    
    subgraph CoreRoutes ["核心分值区 (55%)"]
        IP["IP 技术基础 (25%)\n• IPv4/IPv6 编址 & VLSM\n• 最长匹配 & 静态/浮动路由\n• OSPF 单区域 / 状态机 / DR/BDR"]
        Eth["以太网技术基础 (20%)\n• 交换机原理 & MAC表\n• VLAN / Trunk / Hybrid 端口规则\n• STP/RSTP 选举机制 & Eth-Trunk"]
        Sec["网络安全与服务 (15%)\n• ACL 步长规则 & NAT\n• AAA / RADIUS 认证\n• DHCP 租约 & DHCP Snooping"]
    end

    subgraph Expansion ["扩展与无线 (20%)"]
        WLAN["WLAN 技术 (10%)\n• 802.11 协议族 / Wi-Fi 6\n• CAPWAP 隧道建立 (5246/5247)\n• STA 关联与上线流程"]
        DC["数据中心基础 (5%)\n• Spine-Leaf 脊叶架构\n• TOR / EOR 部署\n• 大二层 & VXLAN 概念"]
        Campus["典型园区网络 (5%)\n• 核心-汇聚-接入三层设计\n• iStack 盒式 / CSS 框式堆叠"]
    end

    subgraph Practice ["运维排错与基石 (25%)"]
        Ops["网络运维与排障 (10%)\n• 结构化排障流程\n• display 关键行解读\n• 环路/冲突/邻接中断定位"]
        Basic["数通网络基础 (10%)\n• OSI vs TCP/IP / 封装解封装\n• ARP / 免费 ARP / 代理 ARP\n• VRP 视图 / 权限级别 / 文件系统"]
        Drag["V2.0 独门重点：拖拽题专项\n• 状态机转换顺序\n• 命令与排错目标匹配\n• 端口 Tag/Untag 行为匹配"]
    end

    HCIA --> CoreRoutes
    HCIA --> Expansion
    HCIA --> Practice
```

---

## 五、 架构边界与分层约束

1. **防配置漂移原则**：当在 eNSP 中调整了网络拓扑或配置时，必须同步更新 `demo/device_configs/` 下的 `.cfg` 备份与本架构图。
2. **安全隔离原则**：
   - 访客区 (VLAN 100) 流量由防火墙做状态隔离，严禁路由至内网 VLAN 10~40；
   - 财务部 (VLAN 30) 需通过防火墙/核心交换 ACL 进行强访问控制；
   - Linux 运维服务器 (VLAN 40) 通过带内网络对设备进行只读 SNMP 轮询与受限 SSH 纳管。
3. **认证备考与工程实战互通原则**：
   - HCIA-Datacom 理论与协议状态（如 STP 选举、OSPF 邻接、端口模式）优先在现有 `network/demo/demo.topo` 华为拓扑中进行抓包与状态验证（`display stp brief`、`display ospf peer`），实现“理论验证于实战，实战沉淀为真题解题力”。

