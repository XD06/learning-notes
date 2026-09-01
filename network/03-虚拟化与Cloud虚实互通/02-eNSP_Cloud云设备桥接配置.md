# 02 - eNSP Cloud 云设备桥接与虚实打通配置

> **实战目标**：通过 eNSP 的 **Cloud（云设备）**，将 eNSP 核心交换机（S5700）与 VirtualBox 的 Host-Only（仅主机）虚拟网卡精准绑定并建立双向映射规则。实现真实虚拟机（Windows Server 域控 / Win10 客户端）与 eNSP 虚拟企业网络的**全网全双工虚实互通**。

---

## 一、 Cloud 设备工作原理与拓扑位置

Cloud 是 eNSP 模拟器中连接“虚拟仿真设备”与“宿主机真实网卡/虚拟机网卡”的二层桥接网桥：

```mermaid
flowchart LR
    subgraph eNSP [eNSP 华为企业拓扑]
        CoreSW["S5700 核心交换机\nGE 0/0/10 (Access VLAN 40)"]
        LSW1["LSW1 技术部接入交换机\nEth 0/0/3 (Access VLAN 10)"]
    end

    subgraph Bridge [eNSP Cloud 双网桥通道]
        Cloud1["【Cloud 1】\n端口 1(UDP) <===> 端口 2(Adapter 1)"]
        Cloud2["【Cloud 2】\n端口 1(UDP) <===> 端口 2(Adapter 2)"]
    end

    subgraph Host [VirtualBox 虚拟化平台]
        VBox_NIC1["VirtualBox Host-Only Adapter #1"]
        VBox_NIC2["VirtualBox Host-Only Adapter #2"]
        VM_DC["Windows Server 域控\n(静态: 192.168.40.10)"]
        VM_Client["Win10 技术部客户端 (PC-Tech01)\n(DHCP 动态获取: 192.168.10.x)"]
    end

    CoreSW --- Cloud1
    Cloud1 --- VBox_NIC1
    VBox_NIC1 --- VM_DC

    LSW1 --- Cloud2
    Cloud2 --- VBox_NIC2
    VBox_NIC2 --- VM_Client
```

---

## 二、 Cloud 云设备配置步骤详解

### 步骤 1：在 eNSP 中添加 Cloud 并进入设置
1. 在 eNSP 左侧工具栏点击 **“其它设备”** $\rightarrow$ 拖动 **`Cloud`** 图标至拓扑画布中；
2. 双击打开 `Cloud` 属性设置面板。

### 步骤 2：增加端口 1（对内连接 S5700 交换机）
1. **端口类型**：选择 `GE`（千兆以太网口）或 `Ethernet`；
2. **绑定信息**：下拉选择 **`UDP`**；
3. 点击右侧 **“增加”** 按钮（生成 `端口 1`）。

### 步骤 3：增加端口 2（对外绑定 VirtualBox 虚拟网卡）
1. **端口类型**：选择 `GE` 或 `Ethernet`；
2. **绑定信息**：下拉选择 **`VirtualBox Host-Only Ethernet Adapter`**（对应 VirtualBox 虚拟机所使用的网卡名称）；
3. 点击右侧 **“增加”** 按钮（生成 `端口 2`）。

### 步骤 4：配置端口双向映射规则（Port Mapping）
> **【核心重点】**：必须配置双向映射，否则数据只能单向发送，无法收到回包！

1. 在下方“端口映射设置”区域：
   - **端口类型**：选择 **“双向通道” (Two-way Channel)**；
   - **入端口**：选择 **`1`**；
   - **出端口**：选择 **`2`**；
2. 点击 **“增加”** 按钮；
3. 检查列表中出现 `1 <===> 2` 的映射规则后，关闭 Cloud 设置窗口。

```text
+-------------------------------------------------------------+
| Cloud 最终端口与映射配置清单:                                |
| 1. 端口 1: GE / 绑定 UDP (连接 S5700 GE0/0/10)              |
| 2. 端口 2: GE / 绑定 VirtualBox Host-Only Ethernet Adapter  |
| 3. 映射规则: 端口 1 <===> 端口 2 (双向通道)                  |
+-------------------------------------------------------------+
```

### 步骤 5：完成物理拓扑连线
使用 Copper（以太网铜缆）连接：
- **S5700 核心交换机 `GE 0/0/10`** $\longleftrightarrow$ **Cloud 的 `Port 1`**。

---

## 三、 全网虚实互通端到端验证测试

当 Cloud 连线完成且 Windows Server 虚拟机（`DC-Server01`）启动后，在虚拟机与 eNSP 终端上执行以下分级连通性测试：

### 验证 1：虚拟机直连 S5700 本地网关
在 Windows Server 命令行（`cmd`）中运行：
```cmd
ping 192.168.40.1
```
*预期结果*：
`来自 192.168.40.1 的回复: 字节=32 时间<1ms TTL=255`（证明 Cloud 虚实二层桥接 100% 打通）。

### 验证 2：虚拟机跨 VLAN 访问各部门网关
```cmd
ping 192.168.10.1   # 技术部网关
ping 192.168.20.1   # 市场部网关
ping 192.168.30.1   # 财务部网关
```
*预期结果*：全部成功返回 `TTL=255`（证明 S5700 的 VLAN 间线速路由转发正常）。

### 验证 3：虚拟机跨防火墙与路由器访问互联网
```cmd
ping 8.8.8.8
```
*预期结果*：成功收到 `8.8.8.8` 的回包（证明 Windows Server 发起的流量成功穿透 S5700 $\rightarrow$ USG6000V 防火墙 Trust/Untrust 放行 $\rightarrow$ AR2220 NAT Easy-IP 转换 $\rightarrow$ 互联网）。

### 验证 4：虚拟机跨公网与 IPSec VPN 访问分公司
```cmd
ping 172.16.1.1     # 分公司网关
ping 172.16.1.100   # 分公司 PC
```
*预期结果*：成功收到回复，且 AR2220 上的 `display ipsec sa` 显示加密包递增（证明虚拟机流量成功触发 IPSec VPN 隧道）。

### 验证 5：eNSP 内部员工 PC 访问真实 Windows Server
在 eNSP 的 **PC1（技术部）** 终端上运行：
```cmd
ping 192.168.40.10
```
*预期结果*：稳定返回 `Reply from 192.168.40.10: bytes=32 time=...`（证明员工办公机直连域控无任何阻碍，为后续 AD 加域奠定坚实基础！）。

### 验证 6：Win10 客户端虚拟机（PC-Tech01）通过 DHCP 自动获取技术部 IP
在 Win10 虚拟机（`PC-Tech01`）命令行中运行：
```cmd
ipconfig /renew
ipconfig /all
```
*预期结果*：
- **IPv4 地址**：成功从 S5700 核心交换机 `Pool_Tech` 获取到 **`192.168.10.x`**（如 `192.168.10.252`）；
- **默认网关**：自动获取到 **`192.168.10.1`**；
- **首选 DNS 服务器**：自动指向域控 **`192.168.40.10`**；
- `ping 192.168.10.1`（网关）、`ping 192.168.40.10`（域控）全部秒通！

---

## 四、 虚实互通排错指南（FAQ）

| 故障现象 | 根因分析 | 解决步骤 |
| :--- | :--- | :--- |
| **虚拟机 Ping 不通网关** | 1. Cloud 未选择“双向通道”<br>2. Cloud 绑定的虚拟网卡非 VirtualBox 对应虚拟机所选网卡<br>3. 交换机物理端口未划入正确 VLAN | 1. 检查 Cloud 端口映射确认有 `1 <===> 2`<br>2. 在 VirtualBox 确认虚拟机连接的是哪块网卡并在 Cloud 重新绑定<br>3. 在交换机执行 `display port vlan` 确认 PVID 正确 |
| **Win10 客户端无法获取 `192.168.10.x`** | 1. Win10 与域控共用了同一块网卡接在 VLAN 40 上；<br>2. Cloud2 未连线至 LSW1 的 VLAN 10 端口。 | 1. 为 Win10 分配独立的 Host-Only Adapter #2；<br>2. 将 Cloud2 连线插在 LSW1 的 `Eth0/0/3`（VLAN 10）上。 |
| **虚拟机 Ping 网关通，但 PC Ping 虚拟机不通** | Windows Server / Win10 自带防火墙拦截了跨网段 ICMP 回显请求 | 在虚拟机打开高级防火墙，启用“文件和打印机共享(回显请求 - ICMPv4-In)”规则，或运行 `netsh advfirewall firewall add rule name="Allow-ICMP" protocol=icmpv4:any,any dir=in action=allow` |
| **虚拟机自动获取到了 `192.168.56.x` 的错误 IP** | VirtualBox 主机网络管理器中未关闭自带的 DHCP 服务 | 打开 VirtualBox“主机网络管理器”，切换到 DHCP 服务器选项卡，取消勾选“启用服务器” |

