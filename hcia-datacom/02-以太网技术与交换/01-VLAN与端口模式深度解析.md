# 01 - VLAN 原理与端口模式（Access/Trunk/Hybrid）深度解析

> **考点权重**：以太网技术基础（20%） ｜ **题型定位**：单选题、多选题、拖拽题必考  
> **核心目标**：彻底吃透 802.1Q 标签结构、Access/Trunk/Hybrid 端口出入方向 Tag/Untag 处理铁律、VLAN 间路由（单臂路由与三层 SVI）。

---

## 🎯 一、 802.1Q 帧格式与字段考点（选择题常考）

标准以太网帧插入 **4 字节的 802.1Q Tag**（位于源 MAC 与 Type 之间）：

```text
+-------------------+-------------------+--------------------+-------------+-------------------+---------------+
| 目的 MAC (6B)     | 源 MAC (6B)       | 802.1Q Tag (4B)    | 类型 (2B)   | 数据载荷 (46-1500)| 帧校验 FCS(4B)|
+-------------------+-------------------+--------------------+-------------+-------------------+---------------+
                                           |
    +-----------------------------+--------+--------+----------------------------+
    | TPID (标签协议标识符, 2 字节)  | PRI (优先级, 3 位) | CFI/DEI (丢弃标记, 1 位) | VID (VLAN ID, 12 位)       |
    +-----------------------------+-----------------+--------------------------+----------------------------+
```

| 字段名称 | 长度 | 固定值 / 范围 | 核心考点 |
| :--- | :---: | :---: | :--- |
| **TPID** | 2 字节 (16 位) | **`0x8100`** | 标识此帧为带 802.1Q 标签的以太网帧（必考固定值） |
| **PRI (Priority)** | 3 位 | 0 ~ 7 (共 8 级) | 用于 QoS 服务质量，数值越大优先级越高（语音 > 视频 > 普通数据） |
| **CFI / DEI** | 1 位 | 0 或 1 | 规范格式指示器（以太网中固定为 0） |
| **VID (VLAN ID)** | **12 位** | **0 ~ 4095 (共 4096 个)** | • **可用范围：1 ~ 4094**<br>• `0` 和 `4095` 为保留，不能由管理员配置<br>• **VLAN 1** 为华为设备默认系统 VLAN |

---

## ⚡ 二、 Access / Trunk / Hybrid 端口转发决策神表（拖拽题与场景题救命表）

无论题目拓扑如何变化，严格套用“入方向打 Tag、出方向剥 Tag”的两步法则：

```mermaid
flowchart TD
    subgraph Inbound ["数据帧进入交换机端口 (Inbound)"]
        InFrame{"帧是否带 Tag?"}
        InFrame -- "裸帧 (Untagged)" --> TagPVID["打上本端口 PVID"]
        InFrame -- "带 Tag" --> CheckPass{"Tag 是否在允许通过列表中?"}
        TagPVID --> CheckPass
        CheckPass -- "在允许列表中" --> Accept["接收并进入交换机内部交换"]
        CheckPass -- "不在允许列表中" --> DropIn["丢弃 (Drop)"]
    end

    subgraph Outbound ["数据帧离开交换机端口 (Outbound)"]
        OutMode{"端口类型?"}
        OutMode -- Access --> StripAcc["强制剥掉 Tag，以裸帧发出"]
        OutMode -- Trunk --> CheckPVID{"Tag == 本端口 PVID?"}
        CheckPVID -- 是 --> StripTrk["剥掉 Tag，以裸帧发出"]
        CheckPVID -- 否 --> KeepTrk["保留原始 Tag，原样发出"]
        OutMode -- Hybrid --> CheckRule{"查 Hybrid 规则配置"}
        CheckRule -- "在 untagged 列表" --> StripHyb["剥掉 Tag 发出"]
        CheckRule -- "在 tagged 列表" --> KeepHyb["保留 Tag 发出"]
    end
```

### 极速对比速查矩阵：

| 端口类型 | 常见应用场景 | 默认 PVID | 发送是否剥除 Tag？ | 华为典型配置命令 |
| :--- | :--- | :---: | :--- | :--- |
| **Access** | 连接终端 PC、服务器、打印机 | 1 | **必剥**（永远只发无 Tag 裸帧） | `port link-type access`<br>`port default vlan 10` |
| **Trunk** | 交换机与交换机互联、交换机连路由器 | 1 | • **Tag == PVID**：剥 Tag 发出<br>• **Tag != PVID**：带 Tag 发出 | `port link-type trunk`<br>`port trunk pvid vlan 10`<br>`port trunk allow-pass vlan 10 20` |
| **Hybrid** | 灵活控制互通隔离（如两部门互通打印机但彼此隔离） | 1 | • 属于 `untagged`：剥 Tag<br>• 属于 `tagged`：带 Tag | `port link-type hybrid`<br>`port hybrid pvid vlan 10`<br>`port hybrid untagged vlan 10 100`<br>`port hybrid tagged vlan 20` |

> ⚠️ **高频陷阱警示**：
> 1. Trunk 端口**不是只能发带 Tag 帧**！当 Trunk 端口发送与自身 PVID 相同的 VLAN 帧时，**会自动剥除 Tag 变成裸帧发出**！
> 2. 华为交换机所有接口默认模式是 **Hybrid**，默认 PVID 都是 **1**。

---

## 🛠️ 三、 VLAN 间路由技术对比（必考选择题）

| 实现方式 | 物理拓扑特征 | 核心配置与工作原理 | 优缺点与应用 |
| :--- | :--- | :--- | :--- |
| **单臂路由 (Router-on-a-Stick)** | 路由器单个物理口连交换机 Trunk 口 | 路由器物理口划分**逻辑子接口**（如 `GE 0/0/1.10`），配置 `dot1q termination vid 10` 与 `arp broadcast enable` | 缺点：易造成物理链路单点拥塞；适用于小型无三层交换机网络 |
| **三层交换机 (SVI / Vlanif)** | 交换机内部硬件线速转发 | 为每个 VLAN 创建逻辑三层虚接口：`interface Vlanif 10`，直接配置 IP 作为该 VLAN 的网关 | **企业主流方案**，背板总线线速转发，性能高 |

> 💡 **单臂路由必考考点**：华为路由器子接口配置完 802.1Q 封装后，必须显式开启 **`arp broadcast enable`**（ARP 广播终结使能），否则由于无法处理 ARP 请求导致网络无法通信！

