# 01 - Windows Server 提升域控 (DC) 与 DNS 配置

> **实战目标**：在虚拟机 `DC-Server01`（Windows Server 2019/2022）上安装 **Active Directory 域服务（AD DS）** 与 **DNS 服务器角色**，将服务器提升为企业根域控制器（Domain Controller），构建根域名为 **`corp.local`** 的企业集中身份认证中心，并配置 DNS 正反向查找区域与公网转发器。

---

## 一、 安装 AD DS 与 DNS 服务角色

### 方法一：图形界面安装（推荐初学者）
1. 打开 **“服务器管理器” (Server Manager)** $\rightarrow$ 点击右上角 **“管理”** $\rightarrow$ **“添加角色和功能”**；
2. 在“安装类型”页选择：**“基于角色或基于功能的安装”**；
3. 在“服务器选择”页确认当前服务器为 **`DC-Server01` (`192.168.40.10`)**；
4. 在“服务器角色”页勾选 **“Active Directory 域服务”**，在弹出的窗口中点击“添加功能”；同时确认勾选 **“DNS 服务器”**；
5. 一路保持默认点击“下一步”，最后点击 **“安装”**，等待安装完成。

### 方法二：PowerShell 一键极速安装（企业运维标配）
以管理员身份打开 PowerShell，执行以下命令：
```powershell
Install-WindowsFeature -Name AD-Domain-Services, DNS, RSAT-AD-Tools -IncludeManagementTools -Restart
```

---

## 二、 将服务器提升为域控制器（DC 部署向导）

角色安装完成后，服务器管理器右上角会出现一个带有黄色感叹号的旗帜标志：

```mermaid
flowchart TD
    Start["安装 AD DS 角色完成"] --> ClickBanner["点击旗帜: 将此服务器提升为域控制器"]
    ClickBanner --> SelectForest["部署配置: 选择【添加新林 (Add a new forest)】\n根域名: corp.local"]
    SelectForest --> SetDSRM["设置 DSRM 目录还原模式密码\n(如: Admin@2026!)"]
    SetDSRM --> CheckDNS["DNS 选项: 忽略委托警告 (正常现象)"]
    CheckDNS --> CheckNetBIOS["NetBIOS 名称: 默认 CORP"]
    CheckNetBIOS --> CheckPrereq["先决条件检查: 全部通过"]
    CheckPrereq --> InstallDC["点击【安装】 -> 自动重启"]
    InstallDC --> Done["提升为域控制器成功！\n登录账号: CORP\\Administrator"]
```

### 详细步骤与参数：
1. 点击旗帜下拉菜单中的 **“将此服务器提升为域控制器”**；
2. **部署配置**：
   - 选择 **“添加新林” (Add a new forest)**；
   - **根域名 (Root domain name)**：输入 **`corp.local`**；
3. **域控制器选项**：
   - 林功能级别与域功能级别：保持 **Windows Server 2016**（兼容性最好）；
   - 勾选“域名系统(DNS)服务器”与“全局编录(GC)”；
   - 设置 **DSRM（目录服务还原模式）密码**：输入 `Admin@2026!`（灾难恢复用）；
4. **NetBIOS 域名**：系统自动识别生成 **`CORP`**；
5. **路径与检查**：数据库（NTDS）、日志与 SYSVOL 保持默认路径 `C:\Windows\...`；
6. 点击 **“安装”**，服务器会自动配置并在完成后**自动重启**。

重启后，登录界面将变为 **`CORP\Administrator`**，输入密码 `Admin@2026!` 登录。

---

## 三、 企业 DNS 服务器配置与管理

AD 域严重依赖 DNS 进行定位服务（如定位 Kerberos、LDAP 等 SRV 记录）。

### 1. 检查正向查找区域
1. 打开“开始菜单” $\rightarrow$ “管理工具” $\rightarrow$ **“DNS”** 管理器；
2. 展开 `DC-Server01` $\rightarrow$ **“正向查找区域”**：
   - 确认存在 **`corp.local`** 和 **`_msdcs.corp.local`**；
   - 确认包含域控制器的 `A` 记录（`dc-server01.corp.local` $\rightarrow$ `192.168.40.10`）。

### 2. 创建企业内部常用 A 记录
在 `corp.local` 区域上右击 $\rightarrow$ 选择 **“新建主机 (A 或 AAAA)...”**：
- **名称**：`file` $\rightarrow$ IP 地址：`192.168.40.10`（为文件服务器创建别名解析 `file.corp.local`）；
- **名称**：`branch-gw` $\rightarrow$ IP 地址：`172.16.1.1`（分公司网关便捷解析）。

### 3. 配置 DNS 转发器（实现内部 PC 访问外网域名）
当内部 PC 向域控 DNS 查询公网域名（如 `baidu.com`、`qq.com`）时，域控需将请求转发给上级公网 DNS：
1. 在 DNS 管理器中右击服务器名 **`DC-Server01`** $\rightarrow$ 选择 **“属性”**；
2. 切换到 **“转发器” (Forwarders)** 选项卡 $\rightarrow$ 点击 **“编辑”**；
3. 添加公共 DNS IP：
   - **`223.5.5.5`**（阿里云公共 DNS）
   - **`114.114.114.114`**（国内通用 DNS）
4. 点击“确定”保存。

---

## 四、 域控与 DNS 运行健康状态验证

在 Windows Server 上打开 CMD 命令行进行验证：

1. **测试内部域名解析**：
   ```cmd
   nslookup dc-server01.corp.local
   nslookup file.corp.local
   ```
   *预期结果*：正确返回地址 `192.168.40.10`。

2. **测试公网转发解析**：
   ```cmd
   nslookup www.baidu.com
   ```
   *预期结果*：通过转发器成功返回百度公网 IP。

3. **运行微软官方域控诊断工具（DCDiag）**：
   ```cmd
   dcdiag /test:dns
   ```
   *预期结果*：所有核心测试项均显示为 **`Passed` (通过)**。

