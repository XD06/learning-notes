# 01 - 结构化网络故障排除方法论与常用诊断命令 SOP

> **考点权重**：网络运维与故障排除（10%） ｜ **题型定位**：V2.0 核心大考点、场景判断题与命令匹配题  
> **核心目标**：掌握分层排错五大方法论、熟练解读常用 `display` 诊断关键行、彻底吃透 4 大典型企业故障（无法获IP/无法上网/VLAN不通/AP不上线）推演逻辑。

---

## 🧭 一、 结构化网络故障排除五大方法论

| 排错方法 | 核心思路 | 适用场景 |
| :--- | :--- | :--- |
| **自底向上法 (Bottom-Up)** | 从物理层（网线/光模块）开始排查，依次经过链路层、网络层，最后到应用层 | 刚开局部署的新链路、接口物理闪断、收发光衰耗异常 |
| **自顶向下法 (Top-Down)** | 从应用层（如浏览器打不开网页）开始，逐步向下排查到 DNS、路由、网关 | 只有特定应用程序故障，其他底层业务完全正常 |
| **分而治之 / 二分法 (Divide & Conquer)** | **最推荐的最高效方法**。直接从中间网络层（测试 Ping 默认网关）切入：<br>• 通 $\to$ 说明一二三层正常，问题出在路由或出口；<br>• 不通 $\to$ 向上回缩排查本地交换与物理端口 | 绝大部分企业综合网络突发故障 |
| **配置对比法 (Compare Configuration)** | 将故障设备配置与同类型正常运行的“黄金模板”配置逐行对比差异 | 批量开局、变更后部分设备异常 |
| **替换法 (Component Replacement)** | 替换疑似故障的网线、光模块、网卡或单板 | 硬件物理损坏或偶发硬件隐形故障排查 |

---

## 🔍 二、 华为核心排障诊断命令与关键行解读（单选/拖拽题重点）

```mermaid
flowchart LR
    CMD1["1. 检查物理与链路层\ndisplay interface brief\n关注: Physical UP / Protocol UP\nCRC错包 (线缆老化/双工不匹配)"]
    CMD2["2. 检查二层交换与MAC\ndisplay mac-address\n关注: MAC动态漂移 (提示环路)\ndisplay port vlan\n关注: 端口模式与放行列表"]
    CMD3["3. 检查三层路由与连通性\ndisplay ip routing-table\n关注: 是否存在去往目的网段的最优路由\nping -a <源IP> <目的IP>\n关注: 指定源地址排查单向路由"]
    CMD4["4. 检查协议邻居状态\ndisplay ospf peer brief\n关注: State 是否为 Full\ndisplay stp brief\n关注: 端口是 FORWARDING 还是 DISCARDING"]

    CMD1 --> CMD2 --> CMD3 --> CMD4
```

---

## 🚨 三、 4 大典型网络故障解题推理模板（必考场景推演）

### 故障 1：终端 PC 无法通过 DHCP 获取 IP 地址
- **第一步看链路**：终端接入交换机端口的 VLAN 划分是否正确（`display port vlan`）；
- **第二步看 DHCP Pool**：DHCP 服务器地址池是否耗尽（`display ip pool`）；
- **第三步看 DHCP 中继**：若客户端与 DHCP 服务器不在同一 VLAN，三层交换机对应 Vlanif 是否配置了 `dhcp select relay` 并指定正确的 `ip relay address`；
- **第四步看安全防攻击**：网络中若开启了 **DHCP Snooping**，连接真实 DHCP 服务器的上行接口**是否被错误设为了非信任口（Untrusted）**（必须显式配置 `dhcp snooping trusted`）。

### 故障 2：终端能 Ping 通网关，但无法访问公网 Internet（如百度）
- **第一步看出境路由**：出口路由器上是否存在指向运营商 ISP 的**默认路由**（`ip route-static 0.0.0.0 0.0.0.0 <运营商下一跳IP>`）；
- **第二步看 NAT 配置**：WAN 出接口是否绑定了正确的 `nat outbound 2000`，ACL 2000 是否漏掉了该终端网段；
- **第三步看 DNS 解析**：终端是否配置了正确的公共 DNS（如 `114.114.114.114` 或 `8.8.8.8`）；
- **第四步看回程路由**：内网经过多跳三层交换时，出口路由器是否有去往内网终端各网段的回程静态/动态路由。

### 故障 3：同一交换机下不同 VLAN 无法通信
- **三层虚接口缺失**：核心三层交换机未创建对应 `interface Vlanif X` 并配置有效 IP；
- **Trunk 放行遗漏**：接入与核心之间的 Trunk 链路未执行 `port trunk allow-pass vlan` 放行对应 VLAN 标签；
- **客户端网关填错**：PC 终端将默认网关配错或掩码不匹配。

### 故障 4：Fit AP 无法在 AC 控制器上线
- **IP 获取失败**：AP 未通过 DHCP 分配到自身管理 IP；
- **未通告 AC 地址**：DHCP 地址池中**漏配了 `option 43 sub-option 3 ascii <AC-IP>`**，导致 AP 在不同网段时无法发现 AC；
- **白名单阻断**：AC 上配置了 AP 认证模式为 MAC/SN 认证，但未将该 AP 的 MAC/SN 添加进合法白名单；
- **中间防火墙拦截**：AC 与 AP 之间的中继设备拦截了 **`UDP 5246 (CAPWAP Control)`** 端口报文。

