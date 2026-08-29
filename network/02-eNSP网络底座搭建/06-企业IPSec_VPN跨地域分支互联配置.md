# 06 - 企业 IPSec VPN 跨地域分支互联配置实战

> **实战目标**：在 **总部 AR2220 路由器** 与 **分部 AR1220 路由器** 之间建立 **Site-to-Site IPSec VPN 加密隧道**。掌握 IKE 安全提议、预共享密钥身份认证、IPSec 安全提议、感兴趣流 ACL 与静态触发路由，实现分公司 PC（`172.16.1.100`）跨越公网安全直连总部 AD 域控与文件服务器（`192.168.40.10`）。

---

## 一、 IPSec VPN 协商参数速查表

```mermaid
sequenceDiagram
    autonumber
    participant HQ as 总部 AR2220 (200.1.1.2)
    participant Branch as 分部 AR1220 (200.1.2.2)

    Note over HQ,Branch: 阶段一 (Phase 1): IKE SA 协商 (主模式 6 个报文)
    Branch->>HQ: 提议协商 (AES-256 / SHA256 / DH Group 2)
    HQ->>Branch: 确认提议
    Branch->>HQ: DH 密钥交换公钥
    HQ->>Branch: DH 密钥交换公钥
    Branch->>HQ: 预共享密钥身份认证 (加密)
    HQ->>Branch: 预共享密钥身份认证 (加密)
    Note over HQ,Branch: 【IKE SA 建立成功】

    Note over HQ,Branch: 阶段二 (Phase 2): IPSec SA 协商 (快速模式 3 个报文)
    Branch->>HQ: 协商感兴趣流 (ACL 3000) & ESP 安全参数
    HQ->>Branch: 确认 ESP 提议
    Branch->>HQ: 确认并激活 IPSec SA
    Note over HQ,Branch: 【IPSec SA 建立成功，私网数据 ESP 加密传输】
```

| 参数项目 | 总部配置参数 | 分部配置参数 | 匹配要求 |
| :--- | :--- | :--- | :--- |
| **IKE 版本与模式** | IKEv1 / Main Mode (主模式) | IKEv1 / Main Mode (主模式) | 必须一致 |
| **IKE 加密/认证/DH**| `aes-256` / `sha2-256` / `group2` | `aes-256` / `sha2-256` / `group2` | 必须一致 |
| **预共享密钥 (PSK)**| `Huawei@Vpn2026!` | `Huawei@Vpn2026!` | 必须完全一致 |
| **对端公网 IP** | `200.1.2.2` (分部 WAN IP) | `200.1.1.2` (总部 WAN IP) | 互为对端 |
| **IPSec 封装与算法**| `esp` / `aes-256` / `sha2-256` / `tunnel` | `esp` / `aes-256` / `sha2-256` / `tunnel` | 必须一致 |
| **感兴趣流 ACL** | `192.168.0.0/16` $\rightarrow$ `172.16.1.0/24` | `172.16.1.0/24` $\rightarrow$ `192.168.0.0/16` | 互为镜像对称 |

---

## 二、 总部 AR2220 路由器 IPSec 配置

```huawei
<AR2220-HQ-Gateway> system-view

# 1. 定义感兴趣流 ACL 3000 (匹配进入 VPN 隧道的数据流)
[AR2220-HQ-Gateway] acl number 3000
[AR2220-HQ-Gateway-acl-adv-3000] description HQ-To-Branch-IPSec-Flow
[AR2220-HQ-Gateway-acl-adv-3000] rule 5 permit ip source 192.168.0.0 0.0.255.255 destination 172.16.1.0 0.0.0.255
[AR2220-HQ-Gateway-acl-adv-3000] quit

# 2. 配置 IKE 提议 (Phase 1 参数)
[AR2220-HQ-Gateway] ike proposal 1
[AR2220-HQ-Gateway-ike-proposal-1] encryption-algorithm aes-256
[AR2220-HQ-Gateway-ike-proposal-1] authentication-algorithm sha2-256
[AR2220-HQ-Gateway-ike-proposal-1] dh group2
[AR2220-HQ-Gateway-ike-proposal-1] quit

# 3. 配置 IKE 对等体 (Peer)
[AR2220-HQ-Gateway] ike peer peer-branch v1
[AR2220-HQ-Gateway-ike-peer-peer-branch] ike-proposal 1
[AR2220-HQ-Gateway-ike-peer-peer-branch] remote-address 200.1.2.2
[AR2220-HQ-Gateway-ike-peer-peer-branch] pre-shared-key cipher Huawei@Vpn2026!
[AR2220-HQ-Gateway-ike-peer-peer-branch] quit

# 4. 配置 IPSec 提议 (Phase 2 参数)
[AR2220-HQ-Gateway] ipsec proposal prop-hq
[AR2220-HQ-Gateway-ipsec-proposal-prop-hq] transform esp
[AR2220-HQ-Gateway-ipsec-proposal-prop-hq] encapsulation-mode tunnel
[AR2220-HQ-Gateway-ipsec-proposal-prop-hq] esp encryption-algorithm aes-256
[AR2220-HQ-Gateway-ipsec-proposal-prop-hq] esp authentication-algorithm sha2-256
[AR2220-HQ-Gateway-ipsec-proposal-prop-hq] quit

# 5. 创建并绑定 IPSec 策略 (Policy)
[AR2220-HQ-Gateway] ipsec policy policy-hq 10 isakmp
[AR2220-HQ-Gateway-ipsec-policy-isakmp-policy-hq-10] security acl 3000
[AR2220-HQ-Gateway-ipsec-policy-isakmp-policy-hq-10] ike-peer peer-branch
[AR2220-HQ-Gateway-ipsec-policy-isakmp-policy-hq-10] proposal prop-hq
[AR2220-HQ-Gateway-ipsec-policy-isakmp-policy-hq-10] quit

# 6. 在 WAN 出口应用 IPSec 策略
[AR2220-HQ-Gateway] interface GigabitEthernet 0/0/0
[AR2220-HQ-Gateway-GigabitEthernet0/0/0] ipsec policy policy-hq
[AR2220-HQ-Gateway-GigabitEthernet0/0/0] quit

# 7. 配置去往分公司的静态触发路由
[AR2220-HQ-Gateway] ip route-static 172.16.1.0 255.255.255.0 GigabitEthernet 0/0/0 200.1.1.1
```

---

## 三、 分部 AR1220 路由器 IPSec 配置

```huawei
<AR1220-Branch> system-view

# 1. 定义分部感兴趣流 ACL 3000 (镜像对称)
[AR1220-Branch] acl number 3000
[AR1220-Branch-acl-adv-3000] description Branch-To-HQ-IPSec-Flow
[AR1220-Branch-acl-adv-3000] rule 5 permit ip source 172.16.1.0 0.0.0.255 destination 192.168.0.0 0.0.255.255
[AR1220-Branch-acl-adv-3000] quit

# 2. 配置 IKE 提议
[AR1220-Branch] ike proposal 1
[AR1220-Branch-ike-proposal-1] encryption-algorithm aes-256
[AR1220-Branch-ike-proposal-1] authentication-algorithm sha2-256
[AR1220-Branch-ike-proposal-1] dh group2
[AR1220-Branch-ike-proposal-1] quit

# 3. 配置 IKE 对等体 (指向总部公网 IP)
[AR1220-Branch] ike peer peer-hq v1
[AR1220-Branch-ike-peer-peer-hq] ike-proposal 1
[AR1220-Branch-ike-peer-peer-hq] remote-address 200.1.1.2
[AR1220-Branch-ike-peer-peer-hq] pre-shared-key cipher Huawei@Vpn2026!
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

# 6. 在 WAN 出口应用 IPSec 策略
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
在分部 PC（`172.16.1.100`）上 Ping 总部网关或服务器：
```cmd
ping 192.168.40.10
```
*初次 Ping 前 1~2 个包可能会因 IKE 协商而超时（Timeout），随后稳定返回 `Reply from 192.168.40.10: bytes=32 time=...`*。

### 2. 在路由器上查看 IKE SA（阶段一）状态
```huawei
display ike sa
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
display ipsec sa
```
*预期效果*：
- 看到 `inbound esp sas` 与 `outbound esp sas` 正常生成 SPI 编号；
- 看到 `encapsulated packets` 与 `decapsulated packets` 随着 Ping 数据包递增，证明数据已 100% 经过 ESP 加密传输！

