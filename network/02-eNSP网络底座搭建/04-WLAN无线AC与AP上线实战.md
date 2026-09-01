# 04 - WLAN 无线 AC 控制器与 AP 集中上线实战

> **实战目标**：在 **AC6005 无线控制器** 上完成 CAPWAP 源接口绑定、安全模板、SSID 模板、VAP 业务模板与 AP 组配置。实现 **AP6050DN** 自动发现上线，并为办公区和访客区分发 **Tech-WiFi**、**Market-WiFi**、**Finance-WiFi** 与 **Guest-WiFi** 多业务 SSID。

---

## 一、 WLAN 组网规划参数速查

- **组网模式**：旁挂组网（AC 旁挂在 S5700 核心交换机 `GE0/0/4`）
- **数据转发模式**：**直接转发（Direct Forwarding）**（业务数据直接由交换机线速转发，不走 CAPWAP 隧道）
- **管理 VLAN**：`VLAN 99`（AP 获取 `192.168.99.x`，AC 地址为 `192.168.99.2`）
- **业务 VLAN**：`VLAN 10`（技术）、`VLAN 20`（市场）、`VLAN 30`（财务）、`VLAN 100`（访客）

---

## 二、 AC6005 无线控制器基础配置与逐行注释

### 1. 基础 VLAN 与接口配置
```huawei
<Huawei> system-view                                        # 进入系统视图
[Huawei] sysname AC6005-WLAN                                # 设备重命名为 AC6005 控制器

# 1. 批量创建业务与管理 VLAN
[AC6005-WLAN] vlan batch 10 20 30 99 100                    # 在 AC 本地创建对应的业务与管理 VLAN

# 2. 配置上行 Trunk 接口 (GE0/0/1 连 S5700 核心交换机 GE0/0/4)
[AC6005-WLAN] interface GigabitEthernet 0/0/1
[AC6005-WLAN-GigabitEthernet0/0/1] description Trunk-To-CoreSW # 描述：连接核心交换机
[AC6005-WLAN-GigabitEthernet0/0/1] port link-type trunk     # 设为 Trunk 模式
[AC6005-WLAN-GigabitEthernet0/0/1] port trunk allow-pass vlan 10 20 30 99 100 # 允许所有无线 VLAN 通过
[AC6005-WLAN-GigabitEthernet0/0/1] quit

# 3. 配置 AC 管理 Vlanif 虚接口 IP
[AC6005-WLAN] interface Vlanif 99
[AC6005-WLAN-Vlanif99] description AC-Management-IP         # 接口描述：AC 管理 IP
[AC6005-WLAN-Vlanif99] ip address 192.168.99.2 255.255.255.0 # 配置 AC 的自身管理 IP (AP 将与此 IP 建立 CAPWAP 通信)
[AC6005-WLAN-Vlanif99] quit

# 4. 指定 CAPWAP 隧道源接口 (AC 用哪个 IP 监听并管理 AP)
[AC6005-WLAN] capwap source interface Vlanif 99             # 【核心命令】绑定 Vlanif 99 作为 CAPWAP 隧道的源接口
```

---

## 三、 配置 WLAN 安全模板与 SSID 模板

进入 WLAN 视图配置无线射频与认证参数：

```huawei
[AC6005-WLAN] wlan                                          # 进入 WLAN 专用配置视图

# ==========================================
# 1. 配置安全模板 (Security Profile) - 定义 WiFi 密码
# ==========================================
# 技术部安全模板
[AC6005-WLAN-wlan-view] security-profile name sec-tech       # 创建名为 sec-tech 的安全模板
[AC6005-WLAN-wlan-sec-prof-sec-tech] security wpa2 psk pass-phrase Tech@2026! aes # 采用 WPA2-PSK 加密，密码为 Tech@2026!
[AC6005-WLAN-wlan-sec-prof-sec-tech] quit

# 市场部安全模板
[AC6005-WLAN-wlan-view] security-profile name sec-market
[AC6005-WLAN-wlan-sec-prof-sec-market] security wpa2 psk pass-phrase Market@2026! aes
[AC6005-WLAN-wlan-sec-prof-sec-market] quit

# 财务部安全模板
[AC6005-WLAN-wlan-view] security-profile name sec-finance
[AC6005-WLAN-wlan-sec-prof-sec-finance] security wpa2 psk pass-phrase Finance@2026! aes
[AC6005-WLAN-wlan-sec-prof-sec-finance] quit

# 访客区安全模板 (较简单密码或开放)
[AC6005-WLAN-wlan-view] security-profile name sec-guest
[AC6005-WLAN-wlan-sec-prof-sec-guest] security wpa2 psk pass-phrase Guest@2026 aes
[AC6005-WLAN-wlan-sec-prof-sec-guest] quit

# ==========================================
# 2. 配置 SSID 模板 (SSID Profile) - 定义 WiFi 广播名称
# ==========================================
[AC6005-WLAN-wlan-view] ssid-profile name ssid-tech          # 创建名为 ssid-tech 的 SSID 模板
[AC6005-WLAN-wlan-ssid-prof-ssid-tech] ssid Tech-WiFi        # 手机搜到的 WiFi 名称为 Tech-WiFi
[AC6005-WLAN-wlan-ssid-prof-ssid-tech] quit

[AC6005-WLAN-wlan-view] ssid-profile name ssid-market
[AC6005-WLAN-wlan-ssid-prof-ssid-market] ssid Market-WiFi    # WiFi 名称：Market-WiFi
[AC6005-WLAN-wlan-ssid-prof-ssid-market] quit

[AC6005-WLAN-wlan-view] ssid-profile name ssid-finance
[AC6005-WLAN-wlan-ssid-prof-ssid-finance] ssid Finance-WiFi  # WiFi 名称：Finance-WiFi
[AC6005-WLAN-wlan-ssid-prof-ssid-finance] quit

[AC6005-WLAN-wlan-view] ssid-profile name ssid-guest
[AC6005-WLAN-wlan-ssid-prof-ssid-guest] ssid Guest-WiFi      # WiFi 名称：Guest-WiFi
[AC6005-WLAN-wlan-ssid-prof-ssid-guest] quit
```

---

## 四、 配置 VAP 业务模板与绑定
> 💡 **原理解析**：`VAP（虚拟接入点）` 就是将 **业务 VLAN、数据转发模式、WiFi 名称（SSID）与 WiFi 密码（Security）** 强力粘合在一起的“业务打包盒”。

```huawei
# ==========================================
# 1. 技术部 VAP 业务打包
# ==========================================
[AC6005-WLAN-wlan-view] vap-profile name vap-tech            # 创建技术部 VAP 模板
[AC6005-WLAN-wlan-vap-prof-vap-tech] forward-mode direct-forward # 【核心】设置直接转发模式（上网数据不走 AC，交换机线速转发）
[AC6005-WLAN-wlan-vap-prof-vap-tech] service-vlan vlan-id 10    # 关联业务 VLAN 10（连上这个 WiFi 自动划分进 VLAN 10 获取对应 IP）
[AC6005-WLAN-wlan-vap-prof-vap-tech] ssid-profile ssid-tech     # 绑定广播名：Tech-WiFi
[AC6005-WLAN-wlan-vap-prof-vap-tech] security-profile sec-tech  # 绑定密码：Tech@2026!
[AC6005-WLAN-wlan-vap-prof-vap-tech] quit

# ==========================================
# 2. 市场部 VAP 业务打包
# ==========================================
[AC6005-WLAN-wlan-view] vap-profile name vap-market
[AC6005-WLAN-wlan-vap-prof-vap-market] forward-mode direct-forward
[AC6005-WLAN-wlan-vap-prof-vap-market] service-vlan vlan-id 20  # 关联业务 VLAN 20
[AC6005-WLAN-wlan-vap-prof-vap-market] ssid-profile ssid-market
[AC6005-WLAN-wlan-vap-prof-vap-market] security-profile sec-market
[AC6005-WLAN-wlan-vap-prof-vap-market] quit

# ==========================================
# 3. 财务部 VAP 业务打包
# ==========================================
[AC6005-WLAN-wlan-view] vap-profile name vap-finance
[AC6005-WLAN-wlan-vap-prof-vap-finance] forward-mode direct-forward
[AC6005-WLAN-wlan-vap-prof-vap-finance] service-vlan vlan-id 30 # 关联业务 VLAN 30
[AC6005-WLAN-wlan-vap-prof-vap-finance] ssid-profile ssid-finance
[AC6005-WLAN-wlan-vap-prof-vap-finance] security-profile sec-finance
[AC6005-WLAN-wlan-vap-prof-vap-finance] quit

# ==========================================
# 4. 访客区 VAP 业务打包
# ==========================================
[AC6005-WLAN-wlan-view] vap-profile name vap-guest
[AC6005-WLAN-wlan-vap-prof-vap-guest] forward-mode direct-forward
[AC6005-WLAN-wlan-vap-prof-vap-guest] service-vlan vlan-id 100  # 关联访客隔离 VLAN 100
[AC6005-WLAN-wlan-vap-prof-vap-guest] ssid-profile ssid-guest
[AC6005-WLAN-wlan-vap-prof-vap-guest] security-profile sec-guest
[AC6005-WLAN-wlan-vap-prof-vap-guest] quit
```

---

## 五、 配置 AP 组与业务下发

创建 AP 组并为 2.4G/5G 射频天线（`radio all`）绑定刚才打包好的业务 VAP：

```huawei
# 1. 创建办公区 AP 组 (office-group)
[AC6005-WLAN-wlan-view] ap-group name office-group          # 创建办公区 AP 分组
[AC6005-WLAN-ap-group-office-group] vap-profile vap-tech wlan 1 radio all    # 开启 Tech-WiFi 信号 (全频段)
[AC6005-WLAN-ap-group-office-group] vap-profile vap-market wlan 2 radio all  # 开启 Market-WiFi 信号 (全频段)
[AC6005-WLAN-ap-group-office-group] vap-profile vap-finance wlan 3 radio all # 开启 Finance-WiFi 信号 (全频段)
[AC6005-WLAN-ap-group-office-group] quit

# 2. 创建访客区 AP 组 (guest-group)
[AC6005-WLAN-wlan-view] ap-group name guest-group           # 创建访客区 AP 分组
[AC6005-WLAN-ap-group-guest-group] vap-profile vap-guest wlan 1 radio all   # 只发射 Guest-WiFi 访客信号
[AC6005-WLAN-ap-group-guest-group] quit

# 3. 配置 AP 免认证自动上线模式 (实验环境推荐，免去录入 AP MAC 地址的繁琐操作)
[AC6005-WLAN-wlan-view] ap auth-mode no-auth                # 【关键】开启免认证上线
[AC6005-WLAN-wlan-view] quit
```

---

## 六、 WLAN 上线与信号接入验证

1. **查看所有 AP 上线状态**：
   ```huawei
   display ap all
   ```
   *预期效果*：AP1 与 AP2（推荐使用 **`AP2050DN`**，在 eNSP 下长时间运行极度稳定，无虚拟驱动死锁）的 `State` 显示为 **`nor`（Normal 正常上线）**。

2. **在 eNSP 中将 AP 分配到对应组**（若 AP 自动上线在 default 默认组）：
   ```huawei
   [AC6005-WLAN] wlan
   # 将 ID 为 0 的 AP1 划分进办公区组
   [AC6005-WLAN-wlan-view] ap-id 0
   [AC6005-WLAN-ap-0] ap-name AP-Office-1                  # 重命名方便管理
   [AC6005-WLAN-ap-0] ap-group office-group                # 划入办公组，自动发射员工 3 个 WiFi
   [AC6005-WLAN-ap-0] quit

   # 将 ID 为 1 的 AP2 划分进访客区组
   [AC6005-WLAN-wlan-view] ap-id 1
   [AC6005-WLAN-ap-1] ap-name AP-Guest-2                   # 重命名
   [AC6005-WLAN-ap-1] ap-group guest-group                 # 划入访客组，只发射访客 WiFi
   [AC6005-WLAN-ap-1] quit
   ```

3. **无线终端连接测试**：
   - 在 eNSP 中拉取一台 **STA（无线笔记本）** 或 **Cellphone（智能手机）**，双击打开；
   - 切换到“无线网络设置”，搜索 SSID，可以看到 `Tech-WiFi`、`Market-WiFi`、`Finance-WiFi` 和 `Guest-WiFi`；
   - 选择 `Tech-WiFi`，输入密码 `Tech@2026!`，点击连接；
   - 连上后通过 DHCP 成功获取 `192.168.10.x` 的 IP，并能 Ping 通网关 `192.168.10.1` 以及企业综合服务器 `192.168.40.20`！

---

> [!TIP]
> **eNSP 模拟器 AP 选型踩坑与最佳实践**：
> eNSP 早期内置的 `AP6050DN` 虚拟驱动在多 VAP 广播时偶尔会出现内核调度阻塞（导致 CLI 卡死需要重启）。在模拟器中强烈推荐选型 **`AP2050DN`**，功能特性 100% 对齐，且 CPU 占用低、稳定性极佳！
