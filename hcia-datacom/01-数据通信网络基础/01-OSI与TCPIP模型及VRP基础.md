# 01 - OSI 与 TCP/IP 模型及华为 VRP 系统基础

> **考点权重**：数据通信网络基础（10%） ｜ **对应阶段**：Day 01 启动攻坚  
> **核心目标**：掌握网络分层模型与报文封装/解封装流程、透彻理解 ARP 运行机理、熟练掌握华为 VRP 操作系统视图层级与高频操作命令。

---

## 一、 网络协议分层模型对比（OSI vs TCP/IP）

### 1. 架构映射关系与各层 PDU（协议数据单元）

```mermaid
flowchart LR
    subgraph OSI ["OSI 七层参考模型 (ISO)"]
        O7["应用层 (Application)"]
        O6["表示层 (Presentation)"]
        O5["会话层 (Session)"]
        O4["传输层 (Transport)"]
        O3["网络层 (Network)"]
        O2["数据链路层 (Data Link)"]
        O1["物理层 (Physical)"]
        O7 --- O6 --- O5 --- O4 --- O3 --- O2 --- O1
    end

    subgraph TCPIP ["TCP/IP 四层实用模型"]
        T4["应用层\n(HTTP, FTP, DNS, Telnet)"]
        T3["传输层\n(TCP, UDP)"]
        T2["网络层 / 网际层\n(IP, ICMP, ARP, OSPF)"]
        T1["网络接口层\n(Ethernet, Wi-Fi, PPP)"]
        T4 --- T3 --- T2 --- T1
    end

    subgraph PDU ["各层数据封装形态 (PDU)"]
        P4["上层数据 (Data / Stream)"]
        P3["数据段 (Segment)"]
        P2["数据包 (Packet / Datagram)"]
        P1["数据帧 (Frame)"]
        P0["比特流 (Bit)"]
        P4 --- P3 --- P2 --- P1 --- P0
    end

    O7 & O6 & O5 --> T4 --> P4
    O4 --> T3 --> P3
    O3 --> T2 --> P2
    O2 & O1 --> T1
    O2 --> P1
    O1 --> P0
```

### 2. 报文逐层封装与解封装过程
- **封装（Encapsulation，发送端从上往下）**：
  $$\text{Data} \xrightarrow{+\text{TCP/UDP头}} \text{Segment} \xrightarrow{+\text{IP头}} \text{Packet} \xrightarrow{+\text{MAC头+FCS尾}} \text{Frame} \xrightarrow{\text{物理编码}} \text{Bits}$$
- **解封装（Decapsulation，接收端从下往上）**：
  物理层收光/电信号 $\to$ 链路层校验 FCS 并根据 Type 分发 $\to$ 网络层核对目标 IP 并根据 Protocol 字段分发 $\to$ 传输层根据 Port 端口号交付应用。

---

## 二、 以太网数据帧结构与 ARP 协议

### 1. Ethernet II 帧结构（现代网络主流）
```text
+-------------------+-------------------+-------------+-------------------+---------------+
| 目的 MAC 地址 (DMAC)| 源 MAC 地址 (SMAC) | 类型 (Type) | 数据载荷 (Payload) | 帧校验序列 (FCS)|
|      6 字节       |      6 字节       |   2 字节    |   46 ~ 1500 字节  |     4 字节    |
+-------------------+-------------------+-------------+-------------------+---------------+
```
- **Type 常见字段（必背）**：
  - `0x0800`：上层协议为 **IPv4**
  - `0x0806`：上层协议为 **ARP**
  - `0x86DD`：上层协议为 **IPv6**

### 2. ARP 工作机制与类型全景
1. **正向 ARP（Address Resolution Protocol）**：
   - **机制**：已知目标 IP，求解目标 MAC。
   - **流程**：ARP Request 以**广播（`FF:FF:FF:FF:FF:FF`）**发出；目标主机识别后，以**单播**发送 ARP Reply 回应。
2. **免费 ARP（Gratuitous ARP）**：
   - 主机查询自己的 IP 地址（源 IP 与目的 IP 相同）。
   - **两大核心作用（必考选择题）**：
     1. **检测 IP 地址冲突**（若收到回复则说明 IP 已被占用）；
     2. **通告新的 MAC 地址**（如网关主备倒换或更换网卡后，刷新下游交换机的 MAC 地址表）。
3. **代理 ARP（Proxy ARP）**：
   - 处于同一网段但被物理隔离的两个广播域，由路由器在收到 ARP 请求后代为回应自身接口 MAC，使得通信得以透明穿透。

---

## 三、 华为 VRP 操作系统基础与命令规范

### 1. 视图层级结构与切换命令
```text
<Huawei>                       # 用户视图 (User View)：仅用于查看基本状态、测试 (ping/tracert)
   |
   +-- system-view
   |
[Huawei]                       # 系统视图 (System View)：全局参数配置 (sysname/vlan等)
   |
   +-- interface GE 0/0/1
   |
[Huawei-GigabitEthernet0/0/1]  # 接口视图 (Interface View)：端口属性配置
   |
   +-- ospf 1
   |
[Huawei-ospf-1]                # 协议视图 (Protocol View)：动态路由配置
```

- **快捷键规范**：
  - `quit`：退回到上一级视图；
  - `return` 或 **`Ctrl + Z`**：直接一键退回到**用户视图 `<Huawei>`**；
  - **`Tab` 键**：命令自动补齐；
  - **`?` 键**：上下文帮助（在任意位置敲 `?` 显示候选命令或参数语法）；
  - `display this`：查看当前所在视图下的已生效配置。

### 2. VRP 命令级别（0 ~ 3 级）
| 级别名称 | 级别数字 | 允许执行的命令类型 |
| :--- | :---: | :--- |
| **参观级 (Visit)** | **0** | 网络诊断命令（ping, tracert）、从本设备出发的访问（telnet/ssh） |
| **监控级 (Monitor)** | **1** | 系统维护命令（display 系列命令、debugging 命令） |
| **配置级 (Config)** | **2** | 业务配置命令（接口配置、路由配置、VLAN 等） |
| **管理级 (Management)** | **3** | 系统基本运行与安全管理命令（文件系统管理、FTP/TFTP、用户密码权限） |

### 3. VRP 核心文件系统操作速查
- `dir`：列出当前存储介质（如 flash:）中的文件目录；
- `display current-configuration`：查看当前内存中正在运行的临时配置；
- `display saved-configuration`：查看下次开机加载的已保存配置；
- `save`：将当前运行配置写入非易失存储（flash）；
- `delete /unreserved <filename>`：**永久删除**文件（不放入回收站）；
- `reset recycle-bin`：清空回收站；
- `startup saved-configuration <filename.cfg>`：指定下次启动加载的配置文件。

