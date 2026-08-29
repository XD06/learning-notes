# 04 - WLAN 无线 AC 控制器与 AP 集中上线实战

> **实战目标**：在 **AC6005 无线控制器** 上完成 CAPWAP 源接口绑定、安全模板、SSID 模板、VAP 业务模板与 AP 组配置。实现 **AP6050DN** 自动发现上线，并为办公区和访客区分发 **Tech-WiFi**、**Market-WiFi**、**Finance-WiFi** 与 **Guest-WiFi** 多业务 SSID。

---

## 一、 WLAN 组网规划参数速查

- **组网模式**：旁挂组网（AC 旁挂在 S5700 核心交换机 `GE0/0/4`）
- **数据转发模式**：**直接转发（Direct Forwarding）**（业务数据直接由交换机线速转发，不走 CAPWAP 隧道）
- **管理 VLAN**：`VLAN 99`（AP 获取 `192.168.99.x`，AC 地址为 `192.168.99.2`）
- **业务 VLAN**：`VLAN 10`（技术）、`VLAN 20`（市场）、`VLAN 30`（财务）、`VLAN 100`（访客）

---

## 二、 AC6005 无线控制器基础配置

### 1. 基础 VLAN 与接口配置
```huawei
<Huawei> system-view
[Huawei] sysname AC6005-WLAN

# 批量创建业务与管理 VLAN
[AC6005-WLAN] vlan batch 10 20 30 99 100

# 配置上行 Trunk 接口 (GE0/0/1 连 S5700 GE0/0/4)
[AC6005-WLAN] interface GigabitEthernet 0/0/1
[AC6005-WLAN-GigabitEthernet0/0/1] description Trunk-To-CoreSW
[AC6005-WLAN-GigabitEthernet0/0/1] port link-type trunk
[AC6005-WLAN-GigabitEthernet0/0/1] port trunk allow-pass vlan 10 20 30 99 100
[AC6005-WLAN-GigabitEthernet0/0/1] quit

# 配置 AC 管理 Vlanif 虚接口 IP
[AC6005-WLAN] interface Vlanif 99
[AC6005-WLAN-Vlanif99] description AC-Management-IP
[AC6005-WLAN-Vlanif99] ip address 192.168.99.2 255.255.255.0
[AC6005-WLAN-Vlanif99] quit

# 指定 CAPWAP 隧道源接口 (AP 与 AC 通信接口)
[AC6005-WLAN] capwap source interface Vlanif 99
```

---

## 三、 配置 WLAN 安全模板与 SSID 模板

进入 WLAN 视图配置无线射频与认证参数：

```huawei
[AC6005-WLAN] wlan

# 1. 配置安全模板 (Security Profile)
# 技术部安全模板
[AC6005-WLAN-wlan-view] security-profile name sec-tech
[AC6005-WLAN-wlan-sec-prof-sec-tech] security wpa2 psk pass-phrase Tech@2026! aes
[AC6005-WLAN-wlan-sec-prof-sec-tech] quit

# 市场部安全模板
[AC6005-WLAN-wlan-view] security-profile name sec-market
[AC6005-WLAN-wlan-sec-prof-sec-market] security wpa2 psk pass-phrase Market@2026! aes
[AC6005-WLAN-wlan-sec-prof-sec-market] quit

# 财务部安全模板
[AC6005-WLAN-wlan-view] security-profile name sec-finance
[AC6005-WLAN-wlan-sec-prof-sec-finance] security wpa2 psk pass-phrase Finance@2026! aes
[AC6005-WLAN-wlan-sec-prof-sec-finance] quit

# 访客区安全模板
[AC6005-WLAN-wlan-view] security-profile name sec-guest
[AC6005-WLAN-wlan-sec-prof-sec-guest] security wpa2 psk pass-phrase Guest@2026 aes
[AC6005-WLAN-wlan-sec-prof-sec-guest] quit

# 2. 配置 SSID 模板 (SSID Profile)
[AC6005-WLAN-wlan-view] ssid-profile name ssid-tech
[AC6005-WLAN-wlan-ssid-prof-ssid-tech] ssid Tech-WiFi
[AC6005-WLAN-wlan-ssid-prof-ssid-tech] quit

[AC6005-WLAN-wlan-view] ssid-profile name ssid-market
[AC6005-WLAN-wlan-ssid-prof-ssid-market] ssid Market-WiFi
[AC6005-WLAN-wlan-ssid-prof-ssid-market] quit

[AC6005-WLAN-wlan-view] ssid-profile name ssid-finance
[AC6005-WLAN-wlan-ssid-prof-ssid-finance] ssid Finance-WiFi
[AC6005-WLAN-wlan-ssid-prof-ssid-finance] quit

[AC6005-WLAN-wlan-view] ssid-profile name ssid-guest
[AC6005-WLAN-wlan-ssid-prof-ssid-guest] ssid Guest-WiFi
[AC6005-WLAN-wlan-ssid-prof-ssid-guest] quit
```

---

## 四、 配置 VAP 业务模板与绑定

VAP 模板用于将 **业务 VLAN、数据转发模式、SSID 模板与安全模板** 进行关联整合：

```huawei
# 1. 技术部 VAP
[AC6005-WLAN-wlan-view] vap-profile name vap-tech
[AC6005-WLAN-wlan-vap-prof-vap-tech] forward-mode direct-forward
[AC6005-WLAN-wlan-vap-prof-vap-tech] service-vlan vlan-id 10
[AC6005-WLAN-wlan-vap-prof-vap-tech] ssid-profile ssid-tech
[AC6005-WLAN-wlan-vap-prof-vap-tech] security-profile sec-tech
[AC6005-WLAN-wlan-vap-prof-vap-tech] quit

# 2. 市场部 VAP
[AC6005-WLAN-wlan-view] vap-profile name vap-market
[AC6005-WLAN-wlan-vap-prof-vap-market] forward-mode direct-forward
[AC6005-WLAN-wlan-vap-prof-vap-market] service-vlan vlan-id 20
[AC6005-WLAN-wlan-vap-prof-vap-market] ssid-profile ssid-market
[AC6005-WLAN-wlan-vap-prof-vap-market] security-profile sec-market
[AC6005-WLAN-wlan-vap-prof-vap-market] quit

# 3. 财务部 VAP
[AC6005-WLAN-wlan-view] vap-profile name vap-finance
[AC6005-WLAN-wlan-vap-prof-vap-finance] forward-mode direct-forward
[AC6005-WLAN-wlan-vap-prof-vap-finance] service-vlan vlan-id 30
[AC6005-WLAN-wlan-vap-prof-vap-finance] ssid-profile ssid-finance
[AC6005-WLAN-wlan-vap-prof-vap-finance] security-profile sec-finance
[AC6005-WLAN-wlan-vap-prof-vap-finance] quit

# 4. 访客区 VAP
[AC6005-WLAN-wlan-view] vap-profile name vap-guest
[AC6005-WLAN-wlan-vap-prof-vap-guest] forward-mode direct-forward
[AC6005-WLAN-wlan-vap-prof-vap-guest] service-vlan vlan-id 100
[AC6005-WLAN-wlan-vap-prof-vap-guest] ssid-profile ssid-guest
[AC6005-WLAN-wlan-vap-prof-vap-guest] security-profile sec-guest
[AC6005-WLAN-wlan-vap-prof-vap-guest] quit
```

---

## 五、 配置 AP 组与业务下发

创建 AP 组并为射频 radio 0 (2.4G) 和 radio 1 (5G) 绑定业务 VAP：

```huawei
# 创建办公区 AP 组 (office-group)
[AC6005-WLAN-wlan-view] ap-group name office-group
[AC6005-WLAN-ap-group-office-group] vap-profile vap-tech wlan 1 radio all
[AC6005-WLAN-ap-group-office-group] vap-profile vap-market wlan 2 radio all
[AC6005-WLAN-ap-group-office-group] vap-profile vap-finance wlan 3 radio all
[AC6005-WLAN-ap-group-office-group] quit

# 创建访客区 AP 组 (guest-group)
[AC6005-WLAN-wlan-view] ap-group name guest-group
[AC6005-WLAN-ap-group-guest-group] vap-profile vap-guest wlan 1 radio all
[AC6005-WLAN-ap-group-guest-group] quit

# 配置 AP 免认证自动上线模式 (便于实验模拟快速上线)
[AC6005-WLAN-wlan-view] ap auth-mode no-auth
[AC6005-WLAN-wlan-view] quit
```

---

## 六、 WLAN 上线与信号接入验证

1. **查看所有 AP 上线状态**：
   ```huawei
   display ap all
   ```
   *预期效果*：AP1 与 AP2 的 `State` 显示为 **`nor`（Normal 正常）**。

2. **在 eNSP 中将 AP 分配到对应组**（若 AP 上线在 default 组）：
   ```huawei
   [AC6005-WLAN] wlan
   # 查看 AP 的 ID (如 0 和 1)
   [AC6005-WLAN-wlan-view] ap-id 0
   [AC6005-WLAN-ap-0] ap-name AP-Office-1
   [AC6005-WLAN-ap-0] ap-group office-group
   [AC6005-WLAN-ap-0] quit

   [AC6005-WLAN-wlan-view] ap-id 1
   [AC6005-WLAN-ap-1] ap-name AP-Guest-2
   [AC6005-WLAN-ap-1] ap-group guest-group
   [AC6005-WLAN-ap-1] quit
   ```

3. **无线终端连接测试**：
   - 在 eNSP 中拉取一台 **STA（笔记本）**，双击打开；
   - 切换到“无线网络设置”，搜索 SSID，可以看到 `Tech-WiFi`、`Market-WiFi`、`Finance-WiFi` 和 `Guest-WiFi`；
   - 选择 `Tech-WiFi`，输入密码 `Tech@2026!`，点击连接；
   - 连上后通过 DHCP 成功获取 `192.168.10.x` 的 IP，并能 Ping 通网关 `192.168.10.1`！

