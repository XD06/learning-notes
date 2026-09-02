# 07 - Windows NPS 与华为网络设备 RADIUS 统一身份认证实战

> **实战目标**：在 Windows Server 域控制器上部署 **NPS (Network Policy Server / 网络策略服务器)**，实现企业网络设备（S5700 核心交换机 / USG6000V 防火墙 / AR2220 路由器）与 Active Directory 域账号体系的 **RADIUS 集中统一身份认证**。达成 **“全网一本账、一人一密、权限分级、员工离职一键吊销全网网络与系统特权”** 的企业大厂级安全合规标准。

---

## 一、 为什么企业必须做 RADIUS 集中认证？（解决三大传统运维痛点）

```mermaid
flowchart LR
    subgraph Traditional ["传统散落管理 (高风险)"]
        Dev1["S5700 交换机\n手工建 local-user admin"]
        Dev2["USG 防火墙\n手工建 admin"]
        Dev3["AR 路由器\n手工建 admin"]
        Pain["❌ 痛点：\n1. 密码共享/多人共用一个 admin\n2. 离职员工无法彻底清理账号\n3. 无法追溯具体是谁敲了操作命令"]
        Dev1 -.-> Pain
        Dev2 -.-> Pain
        Dev3 -.-> Pain
    end

    subgraph Modern ["NPS RADIUS 集中认证 (大厂规范)"]
        AD["【AD 域控制器 (192.168.40.10)】\n统一用户中心\n• itadmin (张工 - 运维组)\n• tech01 (研发员工)"]
        NPS["【Windows NPS 服务】\nUDP 1812 / 1813"]
        
        S5700["S5700 核心交换机"]
        USG["USG6000V 防火墙"]
        AR["AR2220 出口路由器"]

        AD === NPS
        S5700 <-->|AAA RADIUS 协议| NPS
        USG <-->|AAA RADIUS 协议| NPS
        AR <-->|AAA RADIUS 协议| NPS
    end
```

1. **一人一密与行为审计**：每位网络工程师使用自己的 AD 域账号（如 `itadmin`）登录网络设备，交换机 Syslog 日志中清晰记录具体责任人姓名，满足网络安全法合规审计；
2. **离职一秒熔断**：员工离职时，HR/IT 仅需在域控上**一键禁用该员工 AD 账号**，全网所有交换机、防火墙、VPN 及文件服务器权限瞬间同时失效，彻底杜绝遗漏后门！
3. **本地兜底机制（Local Fallback）**：当域控停机维护时，交换机自动降级使用本地应急账号登录，保障网络运维生命线绝不断绝。

---

## 二、 步骤一：在 Windows Server 域控上部署并配置 NPS

### 1. 安装 NPS 角色服务
在 Windows Server 域控打开管理员 PowerShell：
```powershell
# 一键安装网络策略服务器 (NPS)
Install-WindowsFeature -Name NPAS -IncludeManagementTools
```

### 2. 在 Active Directory 中注册 NPS 服务器
1. 按快捷键 `Win + R`，输入 **`nps.msc`** 打开“网络策略服务器”管理控制台；
2. 鼠标右键点击根节点 **“NPS(本地)”** $\rightarrow$ 点击 **“在 Active Directory 中注册服务器” (Register server in Active Directory)**；
3. 点击“确定”，允许 NPS 读取域用户的拨入权限与组策略属性。

---

### 3. 添加华为网络设备为 RADIUS 客户端（RADIUS Clients）
在 NPS 控制台中展开 **“RADIUS 客户端和服务器” $\rightarrow$ “RADIUS 客户端”**：
1. 右键点击“RADIUS 客户端” $\rightarrow$ 选择 **“新建”**；
2. **添加 S5700 核心交换机**：
   - **易记名称**：`S5700-CoreSW`
   - **IP 地址**：`192.168.40.1`（交换机与域控通信的 Vlanif 40 网关 IP）
   - **共享机密 (Shared Secret)**：输入强密钥 `Huawei@Radius!`
3. 同理添加 **USG6000V 防火墙**（IP: `10.0.1.1`）和 **AR2220 路由器**（IP: `10.0.0.1`），均配置相同的共享密钥 `Huawei@Radius!`。

```text
+-------------------------------------------------------------------------+
| NPS RADIUS 客户端清单:                                                  |
| 1. S5700 核心交换机: 192.168.40.1  密钥: Huawei@Radius!                   |
| 2. USG6000V 防火墙:  10.0.1.1       密钥: Huawei@Radius!                   |
+-------------------------------------------------------------------------+
```

---

### 4. 创建网络策略（Network Policies）
在 NPS 控制台中展开 **“策略” $\rightarrow$ “网络策略”**：
1. 右键“网络策略” $\rightarrow$ 选择 **“新建”** $\rightarrow$ 策略名称命名为 **`Allow_IT_Admin_Device_Login`** $\rightarrow$ 网络访问服务器类型选 **“未指定”** $\rightarrow$ 下一步；
2. **指定条件 (Conditions)**：
   - 点击“添加” $\rightarrow$ 选择 **“用户组” (User Groups)**；
   - 添加安全组 **`CORP\G_IT_Admins`**（或 `CORP\Domain Admins`）；
3. **指定访问权限**：选择 **“已授予访问权限” (Access granted)**；
4. **配置身份验证方法**：
   - 勾选 **“未加密的身份验证 (PAP、SPAP)”** *(华为 CLI 登录默认采用 PAP/CHAP)*；
   - 勾选 **“质询握手身份验证协议 (CHAP)”** 与 **“Microsoft 质询握手 (MS-CHAP v2)”**；
5. **配置标准与厂商特定属性 (VSA)**：
   - 在“配置设置” $\rightarrow$ 点击 **“厂商特定” (Vendor Specific)** $\rightarrow$ 点击“添加”；
   - 厂商下拉选择 **“Custom (自定义)”** $\rightarrow$ 选择 **`Vendor-Specific`** $\rightarrow$ 点击“添加”；
   - 点击“输入厂商代码”：输入华为厂商号 **`2011`**；
   - 属性号输入 **`29`**（Huawei-Exec-Privilege），格式选 **“十进制”**，属性值输入 **`15`** *(授予登录用户华为最高 Level 15 管理员特权)*；
6. 点击“完成”保存策略，并确保该策略在网络策略列表中**排在第一位**！

---

## 三、 步骤二：在华为 S5700 核心交换机上配置 RADIUS AAA 联动

登录 **S5700 核心交换机** CLI，下发以下标准生产配置：

```huawei
system-view

# 1. 创建 RADIUS 服务器模板并指定域控 IP 与通信密钥
radius-server template rd_template_corp
 radius-server authentication 192.168.40.10 1812                        # 域控认证端口 1812
 radius-server accounting 192.168.40.10 1813                            # 域控计费端口 1813
 radius-server shared-key simple Huawei@Radius!                           # 与 NPS 一致的共享密钥 (最大16位)
 radius-server retransmit 2                                             # 超时重试 2 次
quit

# 2. 配置 AAA 认证与授权方案 (优先 RADIUS，失败时自动降级到 Local 本地)
aaa
 authentication-scheme auth_radius_first
  authentication-mode radius local                                       # 【关键】RADIUS 优先，本地兜底！
 quit
 
 authorization-scheme authz_radius_first
  authorization-mode radius local                                        # 授权方案同样优先 RADIUS
 quit

 # 3. 在默认管理域 (default_admin) 中绑定该方案
 domain default_admin
  authentication-scheme auth_radius_first
  authorization-scheme authz_radius_first
  radius-server rd_template_corp
 quit
quit

# 4. 在 VTY 虚拟远程终端上开启 AAA 认证模式
user-interface vty 0 4
 authentication-mode aaa
 user privilege level 15
 protocol inbound all
quit
return
save
```

---
🛠️ 在 S5700 核心交换机上开启 SSH (STelnet)：
在 S5700 的 system-view 下输入：
```huawei
# 1. 生成 2048 位 RSA 加密密钥对
rsa local-key-pair create
# 提示输入密钥长度时输入: 2048

# 2. 启用 SSH 服务器
stelnet server enable

# 3. 允许 VTY 远程终端接收 SSH 流量
user-interface vty 0 4
 authentication-mode aaa
 protocol inbound all
quit
return
save
```
## 四、 步骤三：端到端验证测试与离职熔断演练

### 验证 1：网络工程师使用个人 AD 账号登录交换机

#### 🌟 方式 A：使用 SSH (STelnet) 登录（企业首选推荐）
由于现代 Win10/11 的 OpenSSH 客户端默认禁用了旧版 SHA-1 与 CBC 对称加密算法，连接 eNSP 交换机时需指定完整的兼容参数（密钥交换 + 主机密钥 + 加密套件）：
```cmd
ssh -oKexAlgorithms=+diffie-hellman-group1-sha1 -oHostKeyAlgorithms=+ssh-rsa -c aes128-cbc itadmin@192.168.40.1
```
按提示输入密码 `Admin@2026!`，即可直接以加密方式登录华为 S5700 核心交换机！

#### ⚡ 方式 B：使用 Telnet 客户端登录
1. **安装 Telnet 客户端（如果未安装）**：
   - 在 Win10 管理员 CMD 运行：`dism /online /Enable-Feature /FeatureName:TelnetClient`；
   - 或按 `Win + R` $\rightarrow$ `optionalfeatures.exe` $\rightarrow$ 勾选 **【Telnet 客户端】**。
2. **发起连接**：
   ```cmd
   telnet 192.168.40.1
   ```
3. 输入身份凭据：
   - **Username**：`itadmin`
   - **Password**：`Admin@2026!`
4. **预期效果**：
   - 认证瞬间通过，终端直接进入 `<S5700-CoreSW>` 提示符；
   - 运行 `display users` 查看当前登录会话：显示当前登录用户为 `itadmin`，认证方式为 `RADIUS`，权限级别为 `Level 15`！

---

### 验证 2：非 IT 权限员工登录（权限越权拦截测试）
1. 尝试使用技术部普通员工账号 `tech01` 登录交换机：
   ```cmd
   ssh tech01@192.168.40.1  # 或 telnet 192.168.40.1 (输入 tech01 / User@2026!)
   ```
2. **预期效果**：
   - 交换机提示：`Error: Authentication failed.` 立即拒绝登录！
   - Windows Server 的安全事件查看器中记录一条审核失败日志（`tech01` 不属于 `G_IT_Admins` 安全组，被 NPS 策略精准拦截）。

---

### 验证 3：离职一秒熔断演练（全网权限瞬间吊销）
1. 模拟网络工程师 `itadmin` 离职交接：
2. IT 主管在域控 `dsa.msc` 中找到 `itadmin` 账号 $\rightarrow$ 鼠标右键点击 **【禁用账户】 (Disable Account)**；
3. 再次在终端尝试用 `itadmin` 登录交换机：
   - 交换机立即返回认证拒绝！
   - 验证了 **“域控一键禁用，全网网络设备特权瞬间全部熔断”** 的企业级高安全闭环！

---

## 五、 RADIUS 常见排错指南（FAQ）

| 故障现象 | 根因排查 | 解决方案 |
| :--- | :--- | :--- |
| **输入账号密码后提示超时 (Timeout)** | 1. Windows Server 防火墙拦截了 UDP 1812 端口<br>2. S5700 到域控 `192.168.40.10` 网络不通 | 1. 在 Windows Server 运行 `netsh advfirewall firewall add rule name="Allow-RADIUS" protocol=UDP localport=1812,1813 dir=in action=allow`<br>2. 在交换机 `ping 192.168.40.10` 测试连通性 |
| **提示身份验证失败 (Authentication Failed)** | 1. NPS 共享密钥与交换机 `shared-key` 不一致<br>2. 用户未加入 `G_IT_Admins` 安全组<br>3. NPS 身份验证方法未勾选 PAP | 1. 重新在 NPS 和 S5700 输入 `Huawei@Radius2026!`<br>2. 检查 ADUC 确认用户已加入组<br>3. 在 NPS 网络策略中确保勾选 PAP |
| **登录成功但权限只有 Level 0 (无法输入 system-view)** | NPS 未配置华为私有属性 2011/29 | 在 NPS 策略的“厂商特定属性”中添加 Vendor 2011, Attribute 29, Value 15 |

