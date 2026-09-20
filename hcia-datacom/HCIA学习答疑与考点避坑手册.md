# 💡 HCIA-Datacom V2.0 考点答疑与核心避坑手册

> **核心定位**：收录 HCIA-Datacom 考试中最高频出现的**陷阱题、易混淆概念、参数默认值、特殊状态机转换与解题口诀**。  
> 结合官方真题规律，持续补充与迭代。

---

## 知识点一：路由优选原则与华为协议优先级（Preference）避坑

### 🚨 考题高频陷阱：
题目经常给出多个去往同一网段的路由来源，故意混淆“掩码长度”、“协议优先级”和“开销值（Cost）”。

### ⚖️ 判别顺序三步走（不可颠倒）：
1. **第一看：子网掩码长度（最长匹配原则）**
   - 只要掩码不同，直接看掩码长度！**掩码越长（数值越大）越先匹配**。
   - 例：`192.168.1.0/24` 和 `192.168.1.0/25`，访问 `192.168.1.1` 时，毫不犹豫选择 `/25`，无论另一条路由是 OSPF 还是 Direct！
2. **第二看：协议优先级（Preference）**
   - 当掩码长度完全相同时，比较协议优先级。**数值越小，优先级越高**。
3. **第三看：开销值（Cost/Metric）**
   - 只有当“掩码相同”且“协议优先级相同”（通常来自同一种路由协议）时，才比较 Cost。**Cost 越小越优**。

### 📌 华为常见路由协议默认优先级对照表（必背！）
| 路由协议 / 路由类型 | 华为默认优先级 (Preference) | Cisco 默认管理距离 (AD) 对照 |
| :--- | :---: | :---: |
| **直连路由 (Direct)** | **0** | 0 |
| **OSPF 内部路由** | **10** | 110 |
| **IS-IS** | **15** | 115 |
| **静态路由 (Static)** | **60** | 1 |
| **RIP** | **100** | 120 |
| **OSPF 外部路由 (ASE / NSSA)** | **150** | 110 |
| **BGP (EBGP / IBGP)** | **255** | 20 / 200 |

> ⚠️ **避坑警示**：
> 华为的 OSPF 内部路由是 **10**，外部路由是 **150**！而静态路由是 **60**。  
> 因此在华为设备中：**OSPF 内部 (10) > 静态路由 (60) > OSPF 外部路由 (150)**。如果静态路由与 OSPF 外部路由竞争相同前缀，生效的是静态路由！

---

## 知识点二：以太网交换机三种端口模式（Access/Trunk/Hybrid）收发规则表

### 🔄 端口数据帧处理核心机制（解题神器）：

| 端口类型 | 接收数据帧（Inbound） | 发送数据帧（Outbound） |
| :--- | :--- | :--- |
| **Access** | 1. 若为**无 Tag 裸帧**：打上本端口的 PVID，接收。<br>2. 若为**带 Tag 帧**：比较 Tag 与 PVID，相同接收，不同直接丢弃。 | 剥掉 Tag，以**裸帧（Untagged）**形式发送出去。 |
| **Trunk** | 1. 若为**无 Tag 裸帧**：打上本端口的 PVID，若 PVID 在允许列表则接收，不在则丢弃。<br>2. 若为**带 Tag 帧**：检查 Tag 是否在允许列表中（`port trunk allow-pass vlan`），在则接收，不在则丢弃。 | 1. 若 Tag == PVID：**剥掉 Tag**，以裸帧发送出去。<br>2. 若 Tag != PVID：保留原始 Tag 原样发送（前提是在允许通过列表中）。 |
| **Hybrid (华为独有特色)** | 接收逻辑与 Trunk 完全一致（判断 PVID 与 Untagged/Tagged 允许列表）。 | 由管理员显式指定：<br>• 在 `port hybrid untagged vlan` 列表中：**剥掉 Tag** 发送。<br>• 在 `port hybrid tagged vlan` 列表中：**保留 Tag** 发送。 |

> 💡 **解题口诀**：
> - 进交换机必须有 Tag（没有就贴 PVID）；
> - 出交换机看规则（Access 必剥，Trunk 看是不是 PVID，Hybrid 查管理员配置表）。

---

## 知识点三：OSPF 五类报文、七种状态机与 DR/BDR 选举全景

### 1. 五种 OSPF 报文类型（Protocol 89）
1. **Hello 报文**：周期性发送，用于发现、建立和维护邻居关系（广播网默认 10s，Dead 40s）。
2. **DD (Database Description) 报文**：描述本地 LSDB 数据库的摘要信息（目录）。
3. **LSR (Link State Request) 报文**：向对端请求自己缺失或更新的 LSA 具体信息。
4. **LSU (Link State Update) 报文**：真正包含完整 LSA 链路状态详情的报文（真正的数据包）。
5. **LSAck (Link State Acknowledgment) 报文**：对收到的 LSU 报文进行显式确认。

### 2. 七大邻居状态机（状态转移题必考）
$$\text{Down} \xrightarrow{\text{收到Hello}} \text{Init} \xrightarrow{\text{Hello中包含自己Router-ID}} \text{2-Way} \xrightarrow{\text{选DR/BDR后协商主从}} \text{ExStart} \xrightarrow{\text{交换DD目录}} \text{Exchange} \xrightarrow{\text{请求与加载LSU}} \text{Loading} \xrightarrow{\text{LSDB完全同步}} \text{Full}$$

- **2-Way 状态标志**：双向通信建立，**完成 DR/BDR 选举**。如果两个路由器都是 DROther，状态**永久停留在此状态**（建立邻居关系而非邻接关系）！
- **ExStart 状态标志**：发送空的 DD 报文，选举 Master/Slave（Router-ID 大的为主），确定初始序列号。
- **Full 状态标志**：两端 LSDB 完全一致，形成完全的“邻接关系（Adjacency）”。

### 3. DR/BDR 选举规则与特性
1. **比较顺序**：
   - 先比接口优先级（`ospf dr-priority`，范围 0~255，默认 1）：越大越优；**优先级为 0 则放弃选举权（永不成为 DR/BDR）**。
   - 优先级相同时，比 Router-ID：**Router-ID 越大越优**。
2. **非抢占性（Non-preemptive）**：
   - 一旦 DR/BDR 选举完成，即使网络中加入了一台优先级更高或 Router-ID 更大的路由器，也**绝不重新选举**，直到当前 DR 故障或重启！

---

## 知识点四：STP 与 RSTP 核心状态机与端口角色比对

### 1. STP (802.1D) 5 种状态 vs RSTP (802.1w) 3 种状态
| STP 端口状态 | RSTP 端口状态 | 端口是否转发数据帧？ | 端口是否学习 MAC 地址？ | 备注 |
| :---: | :---: | :---: | :---: | :--- |
| **Disabled** | **Discarding** | 否 | 否 | 端口关闭或链路不可用 |
| **Blocking** | **Discarding** | 否 | 否 | 逻辑阻塞，仅被动接收 BPDU |
| **Listening** | **Discarding** | 否 | 否 | 决定端口角色（收敛中） |
| **Learning** | **Learning** | 否 | **是** | 学习 MAC 地址表，防止广播风暴 |
| **Forwarding** | **Forwarding** | **是** | **是** | 正常转发业务数据 |

### 2. RSTP 优化核心机制
1. **增加两种端口角色**：
   - **Alternate 端口**：作为根端口（RP）的备份，一旦根端口故障，瞬间切换为根端口进入 Forwarding。
   - **Backup 端口**：作为指定端口（DP）的备份。
2. **边缘端口（Edge Port）**：
   - 连接终端 PC/服务器的端口，配置为边缘端口后**不参与 RSTP 计算，直接进入 Forwarding 状态**，链路 UP 时无需等待 30 秒。
3. **P/A 快速协商机制（Proposal/Agreement）**：
   - 采用主动握手协商，在几毫秒至几秒内完成端口状态转换，彻底摒弃了传统 STP 依赖 2 个 Forward Delay（30秒）的被动定时器等待。

