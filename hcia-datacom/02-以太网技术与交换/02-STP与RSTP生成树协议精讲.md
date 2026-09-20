# 02 - STP 与 RSTP 生成树协议原理与考点精讲

> **考点权重**：以太网技术基础（20%） ｜ **题型定位**：选举计算题、状态机拖拽题、参数必背题  
> **核心目标**：掌握二层环路危害、STP 四部选举法（根桥/RP/DP/AP）、STP 5 种状态迁移、RSTP 快速收敛核心机制（边缘端口/PA协商）。

---

## 🌪️ 一、 二层环路危害与 STP 产生背景

交换网络中为了保证链路冗余而搭建物理环路，若无防环机制将引发三大灾难：
1. **广播风暴（Broadcast Storm）**：广播帧在环路中无限复制转发，CPU 冲到 100%，网络瘫痪。
2. **MAC 地址表震荡（MAC Flapping）**：交换机从不同端口交替学到同一个源 MAC 地址，导致转发表频繁刷新。
3. **多帧重复接收（Multiple Frame Copies）**：单播帧被多次重复投递给目标终端。

---

## 🏆 二、 STP 选举四步法（计算题拿满分法则）

STP 选举遵循一个铁律：**数值越小越优（Smallest Wins）**！

```mermaid
flowchart TD
    Step1["第一步：全网选举唯一个【根桥 (Root Bridge)】\n比较桥 ID (Bridge ID, BID)\nBID = 桥优先级 (2B) + MAC地址 (6B)\n先比优先级 (默认32768, 需4096倍数)，小者胜；若同，比MAC小者胜"]
    Step2["第二步：在每个【非根桥】上选举唯一个【根端口 (Root Port, RP)】\n1. 到根桥开销 (RPC) 最小的端口胜出\n2. 若同，对端发送方 BID 最小者胜出\n3. 若同，对端发送方端口 ID (PID) 最小者胜出\n4. 若同，本地本端口 ID (PID) 最小者胜出 (PID = 优先级(默认128)+端口号)"]
    Step3["第三步：在每条【物理链路上/网段】选举唯一个【指定端口 (Designated Port, DP)】\n1. 根桥上的所有活跃端口固定为 DP\n2. 链路两端交换机比到根开销 (RPC)，小者胜\n3. 若同，所在交换机的 BID 最小者胜\n4. 若同，本端端口 PID 最小者胜"]
    Step4["第四步：【阻塞端口 (Alternate / Blocked Port, AP)】\n既不是 RP，也不是 DP 的端口，全部被置为阻塞状态，逻辑切断环路"]

    Step1 --> Step2 --> Step3 --> Step4
```

---

## ⏱️ 三、 STP 5 种状态机迁移与三大计时器（必背参数）

### 1. 状态迁移时序与行为特征
$$\text{Disabled} \xrightarrow{\text{端口启用}} \text{Blocking} \xrightarrow{\text{选出RP/DP}} \text{Listening} \xrightarrow{\text{15秒 (Forward Delay)}} \text{Learning} \xrightarrow{\text{15秒 (Forward Delay)}} \text{Forwarding}$$

| 状态名称 | 转发用户数据？ | 学习 MAC 地址？ | 收发配置 BPDU？ | 关键功能说明 |
| :---: | :---: | :---: | :---: | :--- |
| **Disabled** | 否 | 否 | 不收不发 | 物理端口未连线或被 `shutdown` |
| **Blocking** | 否 | 否 | **只接收，不发送** | 逻辑阻塞端口，防止环路 |
| **Listening** | 否 | 否 | **接收并发送** | 确定根桥和端口角色（处于临时收敛期） |
| **Learning** | 否 | **是 (学习MAC)** | **接收并发送** | 构建 MAC 地址表，为转发作准备，防泛洪 |
| **Forwarding** | **是 (正常转发)** | **是** | **接收并发送** | 正常传输业务流量 |

### 2. STP 三大计时器（默认值）
- **Hello Time（2 秒）**：根桥周期性向全网发送配置 BPDU 的间隔时间。
- **Forward Delay（15 秒）**：从 Listening 到 Learning，以及从 Learning 到 Forwarding 的停留时间（**从 Blocking 到 Forwarding 至少需要 $15 \times 2 = 30$ 秒**）。
- **Max Age（20 秒）**：非根桥缓存 BPDU 的老化时间（若 20 秒未收到根桥 BPDU，认为根桥故障，触发重新选举）。
- **直接链路故障切换**：需等待约 **30 秒**（Listening 15s + Learning 15s）。
- **间接链路故障切换**：需等待约 **50 秒**（Max Age 20s + Listening 15s + Learning 15s）。

---

## 🚀 四、 RSTP（802.1w）对 STP 的核心改进（高频对比考点）

1. **状态精简（5 种简化为 3 种）**：
   - 将 Disabled、Blocking、Listening 合并为 **Discarding（不转发数据、不学MAC）**；
   - 保留 **Learning** 和 **Forwarding**。
2. **端口角色细化（新增 2 个备份角色）**：
   - **Alternate 端口（AP）**：作为**根端口（RP）的备份**，接收对端发出的更优 BPDU。RP 挂掉后立即转为 RP。
   - **Backup 端口（BP）**：作为**指定端口（DP）的备份**，接收本交换机自己发出的更优 BPDU（通常出现在同一台交换机连入同一个 Hub 产生自环）。
3. **P/A 快速协商机制（Proposal / Agreement）**：
   - 仅在**点对点（Point-to-Point）链路**与**全双工模式**下生效；
   - 采用显式握手（提议-同步阻塞其它非边缘端口-确认同意），实现毫秒级快速切换，无需等待 30 秒定时器。
4. **边缘端口（Edge Port）**：
   - 配置在**连接终端主机/服务器**的端口：`stp edged-port enable`；
   - 边缘端口在链路 UP 后**不参与生成树计算，瞬间直接进入 Forwarding 状态**；
   - 边缘端口若收到 BPDU，会自动丧失边缘端口属性，变为普通 STP 端口。

