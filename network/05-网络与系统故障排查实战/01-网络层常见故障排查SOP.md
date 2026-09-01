# 01 - 网络层常见故障排查 SOP (标准作业程序)

> **实战目标**：系统化归纳企业真实生产环境中最常见的 **5 大网络层故障**。按照 **“故障现象 $\rightarrow$ 根因分析 $\rightarrow$ 排查命令与步骤 $\rightarrow$ 解决方案 $\rightarrow$ 预防机制”** 的标准化 SOP 流程输出，提升综合排障能力与面试技术深度。

---

## 案例一：IP 地址冲突故障排查

### 1. 故障现象
- 某员工电脑频繁断网，右下角网络图标出现黄色感叹号，Windows 弹出提示：*“检测到 IP 地址冲突”*；
- 抓包或网关 ARP 表中出现同一个 IP 对应两个不同 MAC 地址。

### 2. 根因分析
- 有员工私自将电脑/路由器配置为静态 IP，占用了 DHCP 地址池已分配给其他终端的 IP；
- 或者虚拟机/打印机配置了重复的静态 IP。

### 3. 排查命令与解决步骤
1. **在 S5700 核心交换机上查看冲突 IP 的 ARP 表项与 MAC 漂移**：
   ```huawei
   display arp | include 192.168.10.25
   display mac-address
   ```
2. **通过 MAC 地址追踪对应物理端口**：
   ```huawei
   display mac-address 5489-98xx-xxxx
   ```
   *查看该 MAC 是从哪台接入交换机的哪个端口学习到的，精准定位违规物理设备*。
3. **在冲突电脑上释放并重新请求 IP**：
   ```cmd
   ipconfig /release
   ipconfig /renew
   ```

### 4. 企业预防与防护机制
在核心与接入交换机上启用 **DHCP Snooping** 与 **IP Source Guard（IPSG）**：
```huawei
# 全局开启 DHCP 监听
[S5700-CoreSW] dhcp enable
[S5700-CoreSW] dhcp snooping enable

# 在接入接口开启防私设静态 IP
[S5700-CoreSW-GigabitEthernet0/0/2] dhcp snooping enable
[S5700-CoreSW-GigabitEthernet0/0/2] ip source check user-bind enable
```

---

## 案例二：企业 DNS 解析失效与内网混乱排查

### 1. 故障现象
- 员工可以正常 Ping 通内网 IP（如 `192.168.40.10`），但无法打开网页（如 `www.baidu.com`），且客户端加域时提示 *“找不到域控制器”*。

### 2. 根因分析
- DHCP 分发的 DNS 地址错误（例如给内网员工下发了公网 `8.8.8.8`，导致无法解析 `corp.local` 内部域）；
- 或者域控 DNS 上的“转发器 (Forwarders)”未配置，导致内部 DNS 无法代为解析互联网域名。

### 3. 排查步骤与解决
1. **在客户端使用 `nslookup` 诊断 DNS 服务器归属**：
   ```cmd
   nslookup corp.local
   nslookup www.baidu.com
   ```
   *若 Server 显示为非 `192.168.40.10`，说明 DHCP 下发了错误 DNS*。
2. **在 S5700 核心交换机纠正 DHCP pool 的 DNS 配置**：
   ```huawei
   [S5700-CoreSW-ip-pool-Pool_Tech] dns-list 192.168.40.10 223.5.5.5
   ```
3. **在 Windows Server 域控上检查 DNS 转发器**：
   - 打开 DNS 管理器 $\rightarrow$ 属性 $\rightarrow$ 转发器 $\rightarrow$ 确认已添加 `223.5.5.5`。
4. **刷新客户端 DNS 缓存**：
   ```cmd
   ipconfig /flushdns
   ```

---

## 案例三：二层交换环路与广播风暴排查

### 1. 故障现象
- 交换机所有端口指示灯狂闪，网络极度卡顿，Ping 丢包率高达 80% 以上，交换机 CPU 利用率飙升至 90%~100%。

### 2. 根因分析
- 接入层交换机之间被员工私接双网线或自环，且未开启生成树（STP/RSTP）协议防环，导致广播帧在环路中无限复制形成广播风暴。

### 3. 排查命令与解决
1. **在核心交换机查看 CPU 占用与日志**：
   ```huawei
   display cpu-usage
   display trapbuffer
   ```
   *日志中出现大量 `MAC MOVE`（MAC 地址漂移）告警*。
2. **查看生成树状态定位阻塞与环路端口**：
   ```huawei
   display stp brief
   ```
3. **配置全局生成树 RSTP 与边缘端口保护**：
   ```huawei
   # 启用快速生成树协议
   [S5700-CoreSW] stp mode rstp
   [S5700-CoreSW] stp enable

   # 将接入交换机连接 PC 的端口配置为边缘端口与 BPDU 保护
   [S3700-AccessSW1-port-group] stp edged-port enable
   [S3700-AccessSW1] stp bpdu-protection
   ```

---

## 案例四：IPSec VPN 隧道中断排查

### 1. 故障现象
- 分公司电脑（`172.16.1.100`）无法访问总部域控 `192.168.40.10`，两端私网 Ping 不通。

### 2. 根因分析与排障流程图

```mermaid
flowchart TD
    PingFail["分部 Ping 总部私网不通"] --> CheckWAN{"1. 两端公网 IP 是否能互通？\nping 200.1.1.2"}
    CheckWAN -->|不通| FixWAN["修复公网路由 / 运营商连通性"]
    CheckWAN -->|通| CheckIKE{"2. IKE SA 阶段一是否成功？\ndisplay ike sa"}
    CheckIKE -->|未建立/失败| FixIKE["检查预共享密钥 PSK、IKE Proposal\n加密/认证算法与对端 IP"]
    CheckIKE -->|建立成功| CheckIPSec{"3. IPSec SA 阶段二是否建立？\ndisplay ipsec sa"}
    CheckIPSec -->|未建立| FixACL["检查 ACL 3000 感兴趣流是否镜像对称！\n检查 NAT 豁免 ACL 3001 是否配置！"]
    CheckIPSec -->|建立成功| CheckFW["4. 检查总部防火墙安全策略是否放行！"]
```

### 3. 核心排查命令
1. **查看 IKE SA 协商状态**：
   ```huawei
   display ike sa
   ```
2. **查看 IPSec SA 加密隧道与报文计数**：
   ```huawei
   display ipsec sa
   ```
3. **重点排查 NAT 豁免**：
   - 确认 AR2220/AR1220 的 `acl 3001` 中是否有 `rule deny ip source 私网 destination 对端私网`。若缺少该规则，VPN 数据包会被 Easy-IP 强行转换成公网 IP，导致无法匹配 IPSec 策略！

---

## 案例五：USG6000V 防火墙策略误拦截排查

### 1. 故障现象
- 局域网路由正常、网关可达，但部分业务服务（如访问域控 LDAP/SMB 共享或特定网页）被阻断。

### 2. 排查步骤
1. **查看安全策略命中计数（Hit Count）**：
   ```huawei
   display security-policy rule all
   ```
   *查看哪条规则的匹配计数在增加，是否被 `default deny` 规则误杀*。
2. **实时查看状态检测会话表**：
   ```huawei
   display firewall session table verbose source-ip 192.168.10.100
   ```
3. **解决办法**：
   - 在安全策略中精准补充服务端口（如放行 `DNS (53)`、`Kerberos (88)`、`SMB (445)` 等）。

---

## 案例六：跨网段能 Ping 通网关但 Ping 不通 Windows Server（主机状态防火墙 ICMP 拦截排查）

### 1. 故障现象
- 客户端（如技术部 `192.168.10.254`）Ping 核心交换机网关 `192.168.40.1` 正常（0% 丢包）；
- Windows Server 虚拟机主动 Ping 技术部客户端能收到回包；
- **但技术部客户端主动 Ping Windows Server（`192.168.40.10`）全部超时（Request timeout）**！

### 2. 根因分析
- **Windows Defender 防火墙状态检测特性**：
  - Windows 出站（Outbound）默认全部允许并动态维护会话表，因此虚拟机主动发起的请求可以正常收回包；
  - 但 Windows 入站规则默认对来自**非本地子网（跨 VLAN `192.168.10.x`）**的主动 ICMP Echo Request 探测执行**静默丢弃（Drop）**。

### 3. 标准排查与解决 SOP
1. **排查网关与二三层链路**：确认客户端能 Ping 通 `192.168.40.1`（排除交换机 VLAN 与路由故障）；
2. **在 Windows Server 域控上放行 ICMP 入站**：
   ```cmd
   netsh advfirewall firewall add rule name="Allow-ICMPv4-Ping" protocol=icmpv4:any,any dir=in action=allow
   ```
3. **验证效果**：在客户端重新执行 `ping 192.168.40.10`，稳定返回 `TTL=128`。

