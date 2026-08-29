# 02 - DHCP 动态地址池与网关路由配置

> **实战目标**：在总部 **S5700 核心交换机** 与 **分公司 AR1220 路由器** 上配置全局 DHCP 地址池，实现全网各部门 PC、无线 AP 及访客终端自动获取 IP、子网掩码、网关与对应的 **AD 域控 DNS 地址（`192.168.40.10`）**。

---

## 一、 S5700 核心交换机 DHCP 全局配置

S5700 作为总部内部集中化的 DHCP Server，为技术部、市场部、财务部、无线 AP 以及访客区分配 IP。

### 1. 开启 DHCP 全局功能
```huawei
<S5700-CoreSW> system-view
[S5700-CoreSW] dhcp enable
```

### 2. 创建各部门全局 IP 地址池（IP Pool）

```huawei
# 1. 技术部地址池 (Pool_Tech)
[S5700-CoreSW] ip pool Pool_Tech
[S5700-CoreSW-ip-pool-Pool_Tech] network 192.168.10.0 mask 255.255.255.0
[S5700-CoreSW-ip-pool-Pool_Tech] gateway-list 192.168.10.1
[S5700-CoreSW-ip-pool-Pool_Tech] dns-list 192.168.40.10 223.5.5.5
[S5700-CoreSW-ip-pool-Pool_Tech] excluded-ip-address 192.168.10.2 192.168.10.10
[S5700-CoreSW-ip-pool-Pool_Tech] lease day 7
[S5700-CoreSW-ip-pool-Pool_Tech] quit

# 2. 市场部地址池 (Pool_Market)
[S5700-CoreSW] ip pool Pool_Market
[S5700-CoreSW-ip-pool-Pool_Market] network 192.168.20.0 mask 255.255.255.0
[S5700-CoreSW-ip-pool-Pool_Market] gateway-list 192.168.20.1
[S5700-CoreSW-ip-pool-Pool_Market] dns-list 192.168.40.10 223.5.5.5
[S5700-CoreSW-ip-pool-Pool_Market] excluded-ip-address 192.168.20.2 192.168.20.10
[S5700-CoreSW-ip-pool-Pool_Market] lease day 7
[S5700-CoreSW-ip-pool-Pool_Market] quit

# 3. 财务部地址池 (Pool_Finance)
[S5700-CoreSW] ip pool Pool_Finance
[S5700-CoreSW-ip-pool-Pool_Finance] network 192.168.30.0 mask 255.255.255.0
[S5700-CoreSW-ip-pool-Pool_Finance] gateway-list 192.168.30.1
[S5700-CoreSW-ip-pool-Pool_Finance] dns-list 192.168.40.10 223.5.5.5
[S5700-CoreSW-ip-pool-Pool_Finance] excluded-ip-address 192.168.30.2 192.168.30.10
[S5700-CoreSW-ip-pool-Pool_Finance] lease day 7
[S5700-CoreSW-ip-pool-Pool_Finance] quit

# 4. 无线 AP 管理地址池 (Pool_AP_Mgmt)
[S5700-CoreSW] ip pool Pool_AP_Mgmt
[S5700-CoreSW-ip-pool-Pool_AP_Mgmt] network 192.168.99.0 mask 255.255.255.0
[S5700-CoreSW-ip-pool-Pool_AP_Mgmt] gateway-list 192.168.99.1
[S5700-CoreSW-ip-pool-Pool_AP_Mgmt] dns-list 223.5.5.5
[S5700-CoreSW-ip-pool-Pool_AP_Mgmt] lease day 30
[S5700-CoreSW-ip-pool-Pool_AP_Mgmt] quit

# 5. 访客区地址池 (Pool_Guest) - 短租期 + 公共DNS
[S5700-CoreSW] ip pool Pool_Guest
[S5700-CoreSW-ip-pool-Pool_Guest] network 192.168.100.0 mask 255.255.255.0
[S5700-CoreSW-ip-pool-Pool_Guest] gateway-list 192.168.100.1
[S5700-CoreSW-ip-pool-Pool_Guest] dns-list 223.5.5.5 114.114.114.114
[S5700-CoreSW-ip-pool-Pool_Guest] excluded-ip-address 192.168.100.2 192.168.100.10
[S5700-CoreSW-ip-pool-Pool_Guest] lease hour 2
[S5700-CoreSW-ip-pool-Pool_Guest] quit
```

### 3. 在各 Vlanif 接口下启用全局 DHCP 模式
```huawei
[S5700-CoreSW] interface Vlanif 10
[S5700-CoreSW-Vlanif10] dhcp select global
[S5700-CoreSW-Vlanif10] quit

[S5700-CoreSW] interface Vlanif 20
[S5700-CoreSW-Vlanif20] dhcp select global
[S5700-CoreSW-Vlanif20] quit

[S5700-CoreSW] interface Vlanif 30
[S5700-CoreSW-Vlanif30] dhcp select global
[S5700-CoreSW-Vlanif30] quit

[S5700-CoreSW] interface Vlanif 99
[S5700-CoreSW-Vlanif99] dhcp select global
[S5700-CoreSW-Vlanif99] quit

[S5700-CoreSW] interface Vlanif 100
[S5700-CoreSW-Vlanif100] dhcp select global
[S5700-CoreSW-Vlanif100] quit
```

*(注意：服务器区 `Vlanif 40` 绝不开设 DHCP，Windows Server 采用静态手工配置 `192.168.40.10`)*。

---

## 二、 分公司 AR1220 路由器 DHCP 配置

分公司由于规模轻量（单路由器下接员工 PC），由 AR1220 担任本地 DHCP Server：

```huawei
<Huawei> system-view
[Huawei] sysname AR1220-Branch
[AR1220-Branch] dhcp enable

# 创建分部地址池
[AR1220-Branch] ip pool Pool_Branch
[AR1220-Branch-ip-pool-Pool_Branch] network 172.16.1.0 mask 255.255.255.0
[AR1220-Branch-ip-pool-Pool_Branch] gateway-list 172.16.1.1
# DNS 下发总部域控 DNS (192.168.40.10)，确保分公司 PC 跨 VPN 能够无感解析 corp.local 并加域
[AR1220-Branch-ip-pool-Pool_Branch] dns-list 192.168.40.10 223.5.5.5
[AR1220-Branch-ip-pool-Pool_Branch] excluded-ip-address 172.16.1.2 172.16.1.10
[AR1220-Branch-ip-pool-Pool_Branch] lease day 7
[AR1220-Branch-ip-pool-Pool_Branch] quit

# 在 LAN 接口启用 DHCP
[AR1220-Branch] interface GigabitEthernet 0/0/1
[AR1220-Branch-GigabitEthernet0/0/1] description LAN-To-Branch-PCs
[AR1220-Branch-GigabitEthernet0/0/1] ip address 172.16.1.1 255.255.255.0
[AR1220-Branch-GigabitEthernet0/0/1] dhcp select global
[AR1220-Branch-GigabitEthernet0/0/1] quit
```

---

## 三、 DHCP 分发与连通性验证

1. **查看 DHCP 地址池分配统计**：
   ```huawei
   display ip pool name Pool_Tech used
   display ip pool name Pool_Branch used
   ```
   *预期效果*：可以看到被 PC 客户端租用的 MAC 地址与分配的 IP。

2. **在 eNSP 终端 PC 上验证**：
   - 双击打开 PC1（技术部），在“基础配置”中选择 **DHCP**，点击“应用”；
   - 切换到“命令行”选项卡，输入：
     ```cmd
     ipconfig
     ```
   - *预期结果*：
     ```text
     IP Address......................: 192.168.10.254 (或 .11 起)
     Subnet Mask.....................: 255.255.255.0
     Gateway.........................: 192.168.10.1
     DNS Server......................: 192.168.40.10
     ```

3. **测试网关连通性**：
   ```cmd
   ping 192.168.10.1
   ```
   *预期效果*：返回 5 个 `Reply from 192.168.10.1: bytes=32 time<1ms TTL=255`。

