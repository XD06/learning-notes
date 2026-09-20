# 03 - OSPF 单区域动态路由工作原理与状态机深度剖析

> **考点权重**：IP 技术基础（25%） ｜ **题型定位**：状态机拖拽题、五大报文单选题、DR/BDR 选举题、排错综合题  
> **核心目标**：掌握 OSPF 链路状态协议底层机理、Router-ID 选举规则、五大报文与七大状态机迁移、DR/BDR 选举机制与邻居卡死排障。

---

## 一、 OSPF 协议特征与基本概念速查

- **协议属性**：链路状态路由协议（Link-State Routing Protocol），使用 **SPF（Dijkstra）最短路径树算法**，无环路、收敛快。
- **协议封装**：直接封装在 IP 层，**IP 协议号为 `89`**。
- **组播地址（必考）**：
  - **`224.0.0.5`**：发往**所有 OSPF 路由器**（All SPF Routers）；
  - **`224.0.0.6`**：发往**所有 DR/BDR 路由器**（All DR Routers，由 DROther 路由器向 DR/BDR 发送更新时使用）。
- **区域划分**：必须存在唯一的**骨干区域 Area 0**，所有非骨干区域必须直接连接 Area 0。

### Router-ID (RID) 选举铁律（32 位点分十进制）：
1. **手工配置最高优先**：`ospf 1 router-id 1.1.1.1`；
2. 若未手动配置，选择**最大的活跃 Loopback 逻辑接口 IP**；
3. 若无 Loopback，选择**最大的活跃物理接口 IP**；
4. **稳定优先原则**：一旦选定，即使后续配置了更大的 IP，也**绝不自动更改**，除非执行 `reset ospf process` 重启进程！

---

## 📨 二、 OSPF 五大报文类型（拖拽与单选重点）

```mermaid
flowchart TD
    Hello["1. Hello 报文\n周期发送 (10s/40s)\n发现、建立和维护邻居关系"]
    DD["2. DD 报文 (Database Description)\n协商 Master/Slave 序列号\n互发 LSDB 数据库摘要目录"]
    LSR["3. LSR 报文 (Link State Request)\n对比 DD 发现自己缺失条目时\n向对端索取具体的 LSA"]
    LSU["4. LSU 报文 (Link State Update)\n真正承载并分发完整 LSA 内容的更新报文"]
    LSAck["5. LSAck 报文 (Link State Ack)\n对收到的 LSU 进行显式确认\n保证数据同步的可靠性"]

    Hello --> DD --> LSR --> LSU --> LSAck
```

---

## 🔄 三、 OSPF 七大邻居状态机演进图谱（V2.0 拖拽题核心）

$$\text{Down} \xrightarrow{\text{收到Hello}} \text{Init} \xrightarrow{\text{Hello包含自身RID}} \text{2-Way} \xrightarrow{\text{选出DR/BDR，协商主从}} \text{ExStart} \xrightarrow{\text{互换DD摘要}} \text{Exchange} \xrightarrow{\text{发送LSR/LSU}} \text{Loading} \xrightarrow{\text{LSDB完全同步}} \text{Full}$$

| 状态名称 | 核心行为与判别依据 | 是否必须达到此状态？ |
| :---: | :--- | :---: |
| **Down** | 接口已开启，尚未收到对端的任何 Hello 报文 | 初始状态 |
| **Init** | 收到了对端的 Hello 报文，但**对端 Hello 的邻居列表中还没有出现自己的 Router-ID** | 中间过渡 |
| **2-Way** | 对端 Hello 的邻居列表中看到了自己的 Router-ID；**完成 DR/BDR 选举** | **DROther 之间永久停留在 2-Way**（建立邻居关系而非邻接关系） |
| **ExStart** | 发送空的 DD 报文，选举 Master/Slave（Router-ID 大者为主），协商 DD 初始序列号 | 中间过渡 |
| **Exchange** | 相互交换包含 LSDB 摘要信息的正式 DD 报文，对比发现缺失的 LSA | 中间过渡 |
| **Loading** | 发送 LSR 请求缺失的 LSA，接收 LSU 更新并回复 LSAck | 中间过渡 |
| **Full** | 两台路由器的 LSDB 完全一致，**成功建立邻接关系（Adjacency）** | **最终完成态** |

---

## 👑 四、 DR / BDR 选举机制与网络类型对比

1. **选举原因**：在广播型网络（Broadcast）中，若有 $n$ 台路由器，全互联将建立 $\frac{n(n-1)}{2}$ 个邻接关系，造成大量的控制报文冗余。选举 DR/BDR 可将邻接关系降为 $n-1$ 个。
2. **比较准则**：
   - 比较接口优先级（`ospf dr-priority`，范围 0~255，默认 1）：**数值越大越优**；**优先级为 0 则放弃选举权（永不为 DR/BDR）**；
   - 优先级相同时，比 Router-ID：**Router-ID 越大越优**；
   - **非抢占性（Non-preemptive）**：网络稳定后新加入更优设备不抢占，防止网络频繁震荡。

### 常见网络类型对照表：
| 网络类型 | 典型链路介质 | 是否选举 DR/BDR？ | Hello / Dead 计时器 | 组播发送地址 |
| :--- | :--- | :---: | :---: | :--- |
| **Broadcast (广播型)** | 以太网 (Ethernet) | **是** | **10 秒 / 40 秒** | 224.0.0.5 & 224.0.0.6 |
| **P2P (点对点)** | 串行 PPP / HDLC 链路 | **否** | **10 秒 / 40 秒** | 224.0.0.5 |
| **NBMA (非广播多路访问)** | 帧中继 (Frame Relay) | **是** | **30 秒 / 120 秒** | 单播手动配置 peer |
| **P2MP (点到多点)** | 点到多点拓扑 | **否** | **30 秒 / 120 秒** | 224.0.0.5 |

---

## 🛠️ 五、 OSPF 邻居卡死排错题眼（排障与单选必考）

- **卡在 `Init` 状态**：对端没有收到本端的 Hello 报文（单向连通性故障、ACL 拦截了 224.0.0.5、对端开启了静默接口 `silent-interface`）。
- **卡在 `2-Way` 状态**：正常现象（两个 DROther 路由器之间只维持 2-Way 邻居关系，不建立 Full 邻接）。
- **卡在 `ExStart` / `Exchange` 状态**：**两端接口 MTU 不一致**（若华为设备开启了 `ospf mtu-enable`，MTU 不匹配将直接卡死在 ExStart）。
- **完全无法发现邻居（Down）**：
  1. Area ID 区域号不一致；
  2. Hello / Dead 计时器不一致；
  3. 子网掩码不一致（广播网要求掩码必须严格相同）；
  4. 认证类型或认证密码不匹配；
  5. 双方配置了相同的 Router-ID（RID 冲突）。

