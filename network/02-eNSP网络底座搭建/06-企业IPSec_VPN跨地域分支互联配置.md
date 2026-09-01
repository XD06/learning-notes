# 06 - 企业 IPSec VPN 跨地域分支互联配置实战

> **实战目标**：在 **总部 AR2220 路由器** 与 **分部 AR1220 路由器** 之间建立 **Site-to-Site IPSec VPN 加密隧道**。掌握 IKE 安全提议、预共享密钥身份认证、IPSec 安全提议、感兴趣流 ACL、NAT 豁免协同与静态触发路由，实现分公司 PC（`172.16.1.100`）跨越公网安全直连总部 AD 域控与文件服务器（`192.168.40.10`）。

---

## 一、 IPSec VPN 协商参数速查表（已针对 VRP 语法精准校准）

```mermaid
sequenceDiagram
    autonumber
    participant HQ as 总部 AR2220 (200.1.1.2)
    participant Branch as 分部 AR1220 (200.1.2.2)

    Note over HQ,Branch: 阶段一 (Phase 1): IKE SA 协商 (主模式 6 个报文)
    Branch->>HQ: 提议协商 (AES-CBC-256 / SHA1 / DH Group 14)
    HQ->>Branch: 确认提议
    Branch->>HQ: DH 密钥交换公钥 (2048位)
    HQ->>Branch: DH 密钥交换公钥 (2048位)
    Branch->>HQ: 预共享密钥身份认证 (加密)
    HQ->>Branch: 预共享密钥身份认证 (加密)
    Note over HQ,Branch: 【IKE SA 建立成功】

    Note over HQ,Branch: 阶段二 (Phase 2): IPSec SA 协商 (快速模式 3 个报文)
    Branch->>HQ: 协商感兴趣流 (ACL 3000) & ESP 安全参数 (AES-256 / SHA2-256)
    HQ->>Branch: 确认 ESP 提议
    Branch->>HQ: 确认并激活 IPSec SA
    Note over HQ,Branch: 【IPSec SA 建立成功，私网数据 ESP 加密传输】
```

| 参数项目 | 总部配置参数 | 分部配置参数 | 匹配要求 | 避坑与语法细节说明 |
| :--- | :--- | :--- | :--- | :--- |
| **IKE 版本与模式** | IKEv1 / Main Mode (主模式) | IKEv1 / Main Mode (主模式) | 必须一致 | VRP 默认即为主模式 |
| **IKE 阶段一加密算法**| **`aes-cbc-256`** | **`aes-cbc-256`** | 必须一致 | 💡 **VRP 关键字为 `aes-cbc-256`**（写成 `aes-256` 或 `aes-256-cbc` 会报 `^` 语法错误） |
| **IKE 阶段一认证算法**| **`sha1`** | **`sha1`** | 必须一致 | IKEv1 阶段一采用 SHA1 完整性校验 |
| **Diffie-Hellman 组**| **`dh group14`** | **`dh group14`** | 必须一致 | 推荐采用 `group14`（2048 位高强度密钥交换） |
| **预共享密钥 (PSK)**| `Huawei@Vpn2026!` | `Huawei@Vpn2026!` | 必须完全一致 | 两端暗号一致，`cipher` 模式自动密文存储 |
| **对端公网 IP** | `200.1.2.2` (分部 WAN IP) | `200.1.1.2` (总部 WAN IP) | 互为对端 | 指定对端公网接口地址 |
| **IPSec 阶段二封装**| `esp` / `tunnel` | `esp` / `tunnel` | 必须一致 | ESP 封装协议 + 隧道模式 |
| **IPSec 阶段二加密/认证**| **`esp aes-256`** / **`esp sha2-256`**| **`esp aes-256`** / **`esp sha2-256`**| 必须一致 | 阶段二数据报文采用高强度 AES-256 加密与 SHA2-256 校验 |
| **感兴趣流 ACL** | `192.168.0.0/16` $\rightarrow$ `172.16.1.0/24` | `172.16.1.0/24` $\rightarrow$ `192.168.0.0/16` | 互为镜像对称 | ACL 3000 定义哪些私网流量进入 VPN 隧道 |
| **NAT 豁免 (NAT Exemption)**| ACL 3001 规则 5 `deny` | ACL 3001 规则 5 `deny` | 必须配置 | 💡 **关键配合**：去往对端私网严禁做 NAT 转换，否则破坏原始 IP 导致 VPN 失效 |

---

## 二、 总部 AR2220 路由器 IPSec 配置与逐行注释

```huawei
<AR2220-HQ-Gateway> system-view                             # 进入系统视图

# ==========================================
# 1. 定义感兴趣流 ACL 3000 (告诉路由器哪些数据必须钻进加密隧道)
# ==========================================
[AR2220-HQ-Gateway] acl number 3000                         # 创建高级 ACL 3000
[AR2220-HQ-Gateway-acl-adv-3000] description HQ-To-Branch-IPSec-Flow
# 匹配从总部私网 (192.168.0.0/16) 发往北京分公司私网 (172.16.1.0/24) 的流量
[AR2220-HQ-Gateway-acl-adv-3000] rule 5 permit ip source 192.168.0.0 0.0.255.255 destination 172.16.1.0 0.0.0.255
[AR2220-HQ-Gateway-acl-adv-3000] quit

# ==========================================
# 2. 配置 IKE 安全提议 (阶段一控制通道参数)
# ==========================================
[AR2220-HQ-Gateway] ike proposal 1                          # 创建编号为 1 的 IKE 提议
[AR2220-HQ-Gateway-ike-proposal-1] encryption-algorithm aes-cbc-256 # 【已校准】采用 AES-CBC-256 对称加密
[AR2220-HQ-Gateway-ike-proposal-1] authentication-algorithm sha1    # 采用 SHA1 哈希认证
[AR2220-HQ-Gateway-ike-proposal-1] dh group14               # 【已校准】采用 Diffie-Hellman Group 14 算法 (2048-bit 高强度)
[AR2220-HQ-Gateway-ike-proposal-1] quit

# ==========================================
# 3. 配置 IKE 对等体 (定义谁是对端)
# ==========================================
[AR2220-HQ-Gateway] ike peer peer-branch v1                 # 创建名为 peer-branch 的对等体，使用 IKEv1 协议
[AR2220-HQ-Gateway-ike-peer-peer-branch] ike-proposal 1     # 引用刚才创建的 IKE 提议 1
[AR2220-HQ-Gateway-ike-peer-peer-branch] remote-address 200.1.2.2 # 【对端公网 IP】填入北京分公司的 WAN 口 IP
[AR2220-HQ-Gateway-ike-peer-peer-branch] pre-shared-key cipher Huawei@Vpn2026! # 配置两端约定的通信暗号（预共享密码）
[AR2220-HQ-Gateway-ike-peer-peer-branch] quit

# ==========================================
# 4. 配置 IPSec 提议 (阶段二数据传输加密参数)
# ==========================================
[AR2220-HQ-Gateway] ipsec proposal prop-hq                  # 创建名为 prop-hq 的 IPSec 提议
[AR2220-HQ-Gateway-ipsec-proposal-prop-hq] transform esp    # 采用 ESP 安全载荷封装协议 (同时支持加密与防篡改)
[AR2220-HQ-Gateway-ipsec-proposal-prop-hq] encapsulation-mode tunnel # 隧道模式 (对整个原始 IP 报文进行全封装)
[AR2220-HQ-Gateway-ipsec-proposal-prop-hq] esp encryption-algorithm aes-256 # 数据载荷使用 AES-256 算法加密
[AR2220-HQ-Gateway-ipsec-proposal-prop-hq] esp authentication-algorithm sha2-256 # 数据完整性使用 SHA2-256 强校验
[AR2220-HQ-Gateway-ipsec-proposal-prop-hq] quit

# ==========================================
# 5. 创建并绑定 IPSec 策略 (将上面所有零件组装起来)
# ==========================================
[AR2220-HQ-Gateway] ipsec policy policy-hq 10 isakmp        # 创建名为 policy-hq 的策略，序列号 10，协商方式为 isakmp 自动协商
[AR2220-HQ-Gateway-ipsec-policy-isakmp-policy-hq-10] security acl 3000 # 绑定感兴趣流 ACL 3000
[AR2220-HQ-Gateway-ipsec-policy-isakmp-policy-hq-10] ike-peer peer-branch # 绑定对端 peer-branch
[AR2220-HQ-Gateway-ipsec-policy-isakmp-policy-hq-10] proposal prop-hq # 绑定 IPSec 提议 prop-hq
[AR2220-HQ-Gateway-ipsec-policy-isakmp-policy-hq-10] quit

# ==========================================
# 6. 在 WAN 出口物理接口应用 IPSec 策略
# ==========================================
[AR2220-HQ-Gateway] interface GigabitEthernet 0/0/0
[AR2220-HQ-Gateway-GigabitEthernet0/0/0] ipsec policy policy-hq # 在出外网的物理接口挂载 IPSec 策略
[AR2220-HQ-Gateway-GigabitEthernet0/0/0] quit

# ==========================================
# 7. 配置去往分公司的静态触发路由
# ==========================================
# 告诉路由器：去往 172.16.1.0/24 从 GE0/0/0 出口扔给公网网关 200.1.1.1，从而命中接口策略触发 VPN 建立
[AR2220-HQ-Gateway] ip route-static 172.16.1.0 255.255.255.0 GigabitEthernet 0/0/0 200.1.1.1

# ==========================================
# 8. NAT 豁免确认 (已在 03 文档中配置生效)
# ==========================================
# 确认 ACL 3001 规则 5 deny ip ... 保证去往分公司的私网流量不被 NAT 篡改
```

---

## 三、 分部 AR1220 路由器 IPSec 配置与逐行注释

```huawei
<AR1220-Branch> system-view                                 # 进入系统视图

# 1. 定义分部感兴趣流 ACL 3000 (镜像对称)
[AR1220-Branch] acl number 3000
[AR1220-Branch-acl-adv-3000] description Branch-To-HQ-IPSec-Flow
# 源为分部私网 (172.16.1.0/24)，目的为总部私网 (192.168.0.0/16)
[AR1220-Branch-acl-adv-3000] rule 5 permit ip source 172.16.1.0 0.0.0.255 destination 192.168.0.0 0.0.255.255
[AR1220-Branch-acl-adv-3000] quit

# 2. 配置 IKE 提议 (必须与总部完全一致)
[AR1220-Branch] ike proposal 1
[AR1220-Branch-ike-proposal-1] encryption-algorithm aes-cbc-256 # 采用 AES-CBC-256
[AR1220-Branch-ike-proposal-1] authentication-algorithm sha1    # 采用 SHA1
[AR1220-Branch-ike-proposal-1] dh group14               # 采用 DH Group 14
[AR1220-Branch-ike-proposal-1] quit

# 3. 配置 IKE 对等体 (指向总部公网 IP)
[AR1220-Branch] ike peer peer-hq v1
[AR1220-Branch-ike-peer-peer-hq] ike-proposal 1
[AR1220-Branch-ike-peer-peer-hq] remote-address 200.1.1.2     # 【对端公网 IP】填入总部 WAN 口公网 IP (200.1.1.2)
[AR1220-Branch-ike-peer-peer-hq] pre-shared-key cipher Huawei@Vpn2026! # 必须与总部完全相同的密码
[AR1220-Branch-ike-peer-peer-hq] quit

# 4. 配置 IPSec 提议
[AR1220-Branch] ipsec proposal prop-branch
[AR1220-Branch-ipsec-proposal-prop-branch] transform esp
[AR1220-Branch-ipsec-proposal-prop-branch] encapsulation-mode tunnel
[AR1220-Branch-ipsec-proposal-prop-branch] esp encryption-algorithm aes-256
[AR1220-Branch-ipsec-proposal-prop-branch] esp authentication-algorithm sha2-256
[AR1220-Branch-ipsec-proposal-prop-branch] quit

# 5. 创建并绑定 IPSec 策略
[AR1220-Branch] ipsec policy policy-branch 10 isakmp
[AR1220-Branch-ipsec-policy-isakmp-policy-branch-10] security acl 3000
[AR1220-Branch-ipsec-policy-isakmp-policy-branch-10] ike-peer peer-hq
[AR1220-Branch-ipsec-policy-isakmp-policy-branch-10] proposal prop-branch
[AR1220-Branch-ipsec-policy-isakmp-policy-branch-10] quit

# 6. 在分部 WAN 出口物理接口应用 IPSec 策略
[AR1220-Branch] interface GigabitEthernet 0/0/0
[AR1220-Branch-GigabitEthernet0/0/0] ipsec policy policy-branch
[AR1220-Branch-GigabitEthernet0/0/0] quit

# 7. 配置去往总部的静态触发路由
[AR1220-Branch] ip route-static 192.168.0.0 255.255.0.0 GigabitEthernet 0/0/0 200.1.2.1
```

---

## 四、 隧道触发与状态验证

> **注意**：IPSec 隧道默认不会主动建立，只有当有**符合 ACL 3000 感兴趣流的私网数据包**经过 WAN 接口时，才会触发 IKE 协商建立。

### 1. 触发隧道建立
在分部 PC（`172.16.1.100`）上 Ping 总部服务器或技术部客户端：
```cmd
# 1. Ping 总部综合业务服务器 (Server1: 192.168.40.20)
ping 192.168.40.20

# 2. Ping 总部技术部电脑 (192.168.10.254 / 192.168.10.253)
ping 192.168.10.254

# 3. 待 Windows Server 域控虚拟机开机后 Ping 域控
ping 192.168.40.10
```
*初次 Ping 前 1~2 个包可能会因 IKE 协商而超时（Timeout），随后稳定返回 `Reply from 192.168.x.x: bytes=32 time=...`*。

### 2. 在路由器上查看 IKE SA（阶段一）状态
```huawei
display ike sa                                              # 查看 IKE 阶段一控制通道状态
```
*预期效果*：
```text
IKE SA information :
  Conn-ID    Peer            VPN   Flag(s)   Phase
  --------------------------------------------------
  101        200.1.2.2:500   0     RD|ST     v1:2
  100        200.1.2.2:500   0     RD|ST     v1:1

  Flags:
  RD--READY   ST--STAYALIVE
```
`Phase: v1:1` 和 `v1:2` 均建立成功，状态为 **`RD` (Ready)**。

### 3. 查看 IPSec SA（阶段二）加密隧道状态
```huawei
display ipsec sa                                            # 查看阶段二数据加密隧道与收发包统计
```
*预期效果*：
- 看到 `inbound esp sas` 与 `outbound esp sas` 正常生成 SPI 编号；
- 看到 `encapsulated packets`（加密发包）与 `decapsulated packets`（解密收包）随着 Ping 数据包递增，证明数据已 100% 经过 ESP 加密传输！

---

## 五、 核心架构答疑：防火墙与路由器深度对比与边界剖析

### 1. 防火墙和路由器分别主要承担什么责任？

```mermaid
flowchart LR
    subgraph 路由器责任 [总出口路由器 AR: 联络官]
        direction TB
        R1["1. 复杂的广域网接入 (WAN)\nPPPoE / 专线 / 多宽带智能选路"]
        R2["2. 超大容量 NAT 地址转换\n(NAPT 转换数万员工私网 IP)"]
        R3["3. 硬件芯片级跨地域 IPSec VPN / SD-WAN\n(Site-to-Site 加密隧道)"]
        R4["4. 动态路由计算与收敛\n(OSPF / BGP / 策略路由 PBR)"]
    end

    subgraph 防火墙责任 [下一代防火墙 USG: 安全保安]
        direction TB
        FW1["1. 状态检测安全策略 (Stateful Inspection)\n(基于会话、五元组与安全区域)"]
        FW2["2. 部门精细化安全隔离与防越权\n(如: 访客隔离、财务保护、DMZ隔离)"]
        FW3["3. 应用层识别与威胁防御 (L7 DPI)\n(禁止抖音、防挖矿、防勒索病毒、IPS/AV)"]
        FW4["4. 用户身份与上网行为审计\n(谁在什么时候访问了什么违规网站)"]
    end
```

---

### 2. 防火墙与路由器之间的核心差别是什么？

| 维度 | 企业级路由器（Router） | 下一代防火墙（NGFW） |
| :--- | :--- | :--- |
| **设计核心目标** | **“通”** —— 追求极致的连通性、选路能力与广域网适配 | **“控”** —— 追求极致的安全性、状态检测与威胁防御 |
| **默认转发哲学** | **默认全通（Default Permit）**<br>只要路由表有下一跳，数据包默认无条件转发 | **默认全阻断（Default Deny）**<br>任何跨安全区域的数据包，未经显式策略放行一律丢弃 |
| **数据包检查深度** | **L3 / L4 层（网络层与传输层）**<br>只看源 IP、目的 IP、端口号，不检查载荷内容 | **L3 ~ L7 层（深度数据包检测 DPI）**<br>拆开检查应用层协议、文件特征、恶意代码与行为 |
| **连接机制** | **无状态包转发（Stateless）**<br>每个数据包独立查路由表转发 | **状态化会话检测（Stateful Session Table）**<br>维护连接状态，首包建立会话，后续报文匹配会话表高速转发 |

---

### 3. 现实场景中功能有没有重合的地方？可不可以直接用路由器代替防火墙？

#### 存在功能重合的地方：
- 现代企业级路由器也支持简单的静态 ACL 访问控制、基本的 NAT 转换；
- 现代防火墙也支持基本的静态路由、OSPF 动态路由和 DHCP。

#### ❌ 为什么绝对不能直接用路由器代替防火墙？
1. **ACL 无法防范高级应用层攻击**：
   - 路由器上的 ACL 只能根据端口（如 80 / 443）做简单的“非黑即白”放行；
   - 黑客如果把木马病毒、SQL 注入、勒索软件伪装在 80/443 端口的正常 HTTP 流量里，**路由器会毫无感知地直接放行**！而下一代防火墙能深度拆解 HTTP 载荷，把恶意攻击就地拦截。
2. **缺乏状态检测（回包处理极其笨拙）**：
   - 路由器 ACL 必须手动配置“去向规则”和“回向规则”；
   - 防火墙具备**双向状态检测（Stateful Inspection）**：内部员工主动发起请求出去后，防火墙动态生成一条会话表，只允许合法的回包进来，外部任何未授权的连接坚决被挡在门外。
3. **架构专业分工（避免单点性能崩溃）**：
   - 广域网路由与加密（NAT / VPN）由出口路由器专门负责；
   - 安全防护与策略隔离由专用安全引擎（防火墙）承担；
   - 分层架构确保企业在遭受外部网络攻击时，核心路由出口依然坚挺不瘫痪！