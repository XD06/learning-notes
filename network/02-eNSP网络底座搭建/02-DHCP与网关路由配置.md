# 02 - DHCP 动态地址池与网关路由配置

> **实战目标**：在总部 **S5700 核心交换机** 与 **分公司 AR1220 路由器** 上配置全局 DHCP 地址池，实现全网各部门 PC、无线 AP 及访客终端自动获取 IP、子网掩码、网关与对应的 **AD 域控 DNS 地址（`192.168.40.10`）**。

---

## 一、 S5700 核心交换机 DHCP 全局配置与逐行注释

S5700 作为总部内部集中化的 DHCP Server，为技术部、市场部、财务部、无线 AP 以及访客区分配 IP。

### 1. 开启 DHCP 全局功能
```huawei
<S5700-CoreSW> system-view                 # 进入系统视图
[S5700-CoreSW] dhcp enable                 # 【核心开关】全局开启 DHCP 服务功能（必须先开此开关）
```

---

### 2. 创建各部门全局 IP 地址池（IP Pool）

```huawei
# ==========================================
# 1. 技术部地址池 (Pool_Tech)
# ==========================================
[S5700-CoreSW] ip pool Pool_Tech                                # 创建名为 Pool_Tech 的全局地址池
[S5700-CoreSW-ip-pool-Pool_Tech] network 192.168.10.0 mask 255.255.255.0 # 指定可分配的网段与子网掩码
[S5700-CoreSW-ip-pool-Pool_Tech] gateway-list 192.168.10.1      # 下发默认网关 IP (指向 Vlanif 10)
[S5700-CoreSW-ip-pool-Pool_Tech] dns-list 192.168.40.10 223.5.5.5 # 首选下发域控 DNS (192.168.40.10)，备选公共 DNS (223.5.5.5)
[S5700-CoreSW-ip-pool-Pool_Tech] excluded-ip-address 192.168.10.2 192.168.10.10 # 排除 .2 ~ .10，保留给网络打印机或部门服务器使用，不动态分发
[S5700-CoreSW-ip-pool-Pool_Tech] lease day 7                    # 租期设为 7 天（适合固定工位员工，避免频繁换 IP）
[S5700-CoreSW-ip-pool-Pool_Tech] quit

# ==========================================
# 2. 市场部地址池 (Pool_Market)
# ==========================================
[S5700-CoreSW] ip pool Pool_Market                              # 创建市场部地址池
[S5700-CoreSW-ip-pool-Pool_Market] network 192.168.20.0 mask 255.255.255.0
[S5700-CoreSW-ip-pool-Pool_Market] gateway-list 192.168.20.1    # 网关指向 Vlanif 20
[S5700-CoreSW-ip-pool-Pool_Market] dns-list 192.168.40.10 223.5.5.5
[S5700-CoreSW-ip-pool-Pool_Market] excluded-ip-address 192.168.20.2 192.168.20.10
[S5700-CoreSW-ip-pool-Pool_Market] lease day 7
[S5700-CoreSW-ip-pool-Pool_Market] quit

# ==========================================
# 3. 财务部地址池 (Pool_Finance)
# ==========================================
[S5700-CoreSW] ip pool Pool_Finance                             # 创建财务部地址池
[S5700-CoreSW-ip-pool-Pool_Finance] network 192.168.30.0 mask 255.255.255.0
[S5700-CoreSW-ip-pool-Pool_Finance] gateway-list 192.168.30.1   # 网关指向 Vlanif 30
[S5700-CoreSW-ip-pool-Pool_Finance] dns-list 192.168.40.10 223.5.5.5
[S5700-CoreSW-ip-pool-Pool_Finance] excluded-ip-address 192.168.30.2 192.168.30.10
[S5700-CoreSW-ip-pool-Pool_Finance] lease day 7
[S5700-CoreSW-ip-pool-Pool_Finance] quit

# ==========================================
# 4. 无线 AP 管理地址池 (Pool_AP_Mgmt)
# ==========================================
[S5700-CoreSW] ip pool Pool_AP_Mgmt                             # 专供无线 AP 自身获取管理 IP 的地址池
[S5700-CoreSW-ip-pool-Pool_AP_Mgmt] network 192.168.99.0 mask 255.255.255.0
[S5700-CoreSW-ip-pool-Pool_AP_Mgmt] gateway-list 192.168.99.1   # 网关指向 Vlanif 99
[S5700-CoreSW-ip-pool-Pool_AP_Mgmt] dns-list 223.5.5.5          # AP 自身只需公共 DNS
[S5700-CoreSW-ip-pool-Pool_AP_Mgmt] lease day 30                # AP 属于网络硬件设施，租期设为 30 天超长租期
[S5700-CoreSW-ip-pool-Pool_AP_Mgmt] quit

# ==========================================
# 5. 访客区地址池 (Pool_Guest) - 短租期 + 公共DNS
# ==========================================
[S5700-CoreSW] ip pool Pool_Guest                               # 专供外来访客 WiFi 的地址池
[S5700-CoreSW-ip-pool-Pool_Guest] network 192.168.100.0 mask 255.255.255.0
[S5700-CoreSW-ip-pool-Pool_Guest] gateway-list 192.168.100.1    # 网关指向 Vlanif 100
[S5700-CoreSW-ip-pool-Pool_Guest] dns-list 223.5.5.5 114.114.114.114 # 【安全考虑】访客绝不下发域控 DNS，只给公网 DNS
[S5700-CoreSW-ip-pool-Pool_Guest] excluded-ip-address 192.168.100.2 192.168.100.10
[S5700-CoreSW-ip-pool-Pool_Guest] lease hour 2                  # 【关键】租期设为 2 小时！流动人员多，短租期快速释放 IP 防止地址池被耗尽
[S5700-CoreSW-ip-pool-Pool_Guest] quit
```

---

### 3. 在各 Vlanif 接口下启用全局 DHCP 模式
> 💡 **原理解析**：`dhcp select global` 的意思是告诉该接口：*“当收到此 VLAN 内终端发来的 DHCP Discover 请求广播时，直接从交换机全局配置的、与该接口网段相同的全局地址池里挑一个 IP 分给它！”*

```huawei
[S5700-CoreSW] interface Vlanif 10
[S5700-CoreSW-Vlanif10] dhcp select global                      # 技术部启用全局 DHCP 模式 (下发 192.168.10.x)
[S5700-CoreSW-Vlanif10] quit

[S5700-CoreSW] interface Vlanif 20
[S5700-CoreSW-Vlanif20] dhcp select global                      # 市场部启用全局 DHCP 模式 (下发 192.168.20.x)
[S5700-CoreSW-Vlanif20] quit

[S5700-CoreSW] interface Vlanif 30
[S5700-CoreSW-Vlanif30] dhcp select global                      # 财务部启用全局 DHCP 模式 (下发 192.168.30.x)
[S5700-CoreSW-Vlanif30] quit

[S5700-CoreSW] interface Vlanif 99
[S5700-CoreSW-Vlanif99] dhcp select global                      # 无线 AP 管理段启用全局 DHCP 模式 (下发 192.168.99.x)
[S5700-CoreSW-Vlanif99] quit

[S5700-CoreSW] interface Vlanif 100
[S5700-CoreSW-Vlanif100] dhcp select global                     # 访客 WiFi 启用全局 DHCP 模式 (下发 192.168.100.x)
[S5700-CoreSW-Vlanif100] quit
```

*(注意：服务器区 `Vlanif 40` 严格禁用 DHCP，采用静态手动配置 `192.168.40.10` 域控与 `192.168.40.20` 业务服务器；技术部 Win10 测试虚拟机通过独立的 `Cloud2` 桥接接入 LSW1 接入交换机，由 `Pool_Tech` 自动分配 `192.168.10.x`)*。

---

## 二、 分公司 AR1220 路由器 DHCP 配置

分公司由于规模轻量（单路由器下接员工 PC），由 AR1220 担任本地 DHCP Server：

```huawei
<Huawei> system-view                                            # 进入系统视图
[Huawei] sysname AR1220-Branch                                  # 重命名为分部路由器
[AR1220-Branch] dhcp enable                                     # 开启 DHCP 功能

# 1. 创建分部地址池
[AR1220-Branch] ip pool Pool_Branch                             # 创建分部地址池
[AR1220-Branch-ip-pool-Pool_Branch] network 172.16.1.0 mask 255.255.255.0 # 分配 172.16.1.0/24 网段
[AR1220-Branch-ip-pool-Pool_Branch] gateway-list 172.16.1.1     # 网关设为本地 LAN 口 IP
# 【核心关键】DNS 必须下发总部域控 DNS (192.168.40.10)，确保分公司 PC 跨 VPN 能够无感解析 corp.local 域控并顺利加域
[AR1220-Branch-ip-pool-Pool_Branch] dns-list 192.168.40.10 223.5.5.5 
[AR1220-Branch-ip-pool-Pool_Branch] excluded-ip-address 172.16.1.2 172.16.1.10 # 排除网关周边地址
[AR1220-Branch-ip-pool-Pool_Branch] lease day 7
[AR1220-Branch-ip-pool-Pool_Branch] quit

# 2. 在 LAN 物理接口配置 IP 并启用 DHCP
[AR1220-Branch] interface GigabitEthernet 0/0/1
[AR1220-Branch-GigabitEthernet0/0/1] description LAN-To-Branch-PCs # 接口描述：下行连分部 PC
[AR1220-Branch-GigabitEthernet0/0/1] ip address 172.16.1.1 255.255.255.0 # 配置 LAN 口 IP 网关
[AR1220-Branch-GigabitEthernet0/0/1] dhcp select global         # 接口启用全局 DHCP 分发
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

2. **在 eNSP 终端 PC 上验证（第一次里程碑检验！）**：
   - 双击打开 `技术部PC`，在“基础配置”中选择 **DHCP**，点击“应用”；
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
