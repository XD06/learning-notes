# 01 - VirtualBox 虚拟机创建与系统安装

> **实战目标**：在宿主机 VirtualBox 中创建 **Windows Server 2019/2022（域控制器）** 与 **Windows 10/11 专业版（测试客户端）** 虚拟机。配置 Host-Only（仅主机）虚拟网卡，完成系统安装、基础环境优化与网络前置准备。

---

## 一、 VirtualBox 虚拟网络环境准备（关键前置）

为了避免 VirtualBox 自带的 DHCP 服务与 eNSP 核心交换机/AD 域控的 DHCP 冲突，必须先规范 VirtualBox 的全局网络设置：

```mermaid
flowchart LR
    Host["Windows 宿主机"]
    VBox_Adapter["VirtualBox Host-Only 虚拟网卡\n(如: VirtualBox Host-Only Ethernet Adapter)"]
    Cloud["eNSP Cloud 设备\n(绑定上述 Host-Only 网卡)"]
    VM_DC["VM 1: Windows Server (域控)\nIP: 192.168.40.10"]
    VM_PC["VM 2: Win10 客户端\nIP: DHCP 自动获取"]

    Host --- VBox_Adapter
    VBox_Adapter <==> Cloud
    VBox_Adapter <==> VM_DC
    VBox_Adapter <==> VM_PC
```

### 1. 检查/创建 Host-Only 仅主机网卡
1. 打开 **VirtualBox** $\rightarrow$ 点击菜单栏 **“管理” (File)** $\rightarrow$ **“主机网络管理器” (Host Network Manager)**（或快捷键 `Ctrl + H`）；
2. 查看是否存在 `VirtualBox Host-Only Ethernet Adapter`：
   - **IPv4 地址**：可设为 `192.168.40.200`，掩码 `255.255.255.0`（宿主机通信用）；
   - **【极其重要】关闭 DHCP 服务器**：切换到 **“DHCP 服务器”** 选项卡，**务必取消勾选“启用服务器”**（避免 VirtualBox 抢先给虚拟机分发错误的 IP，导致 eNSP 交换机 DHCP 失效）。

---

## 二、 创建 Windows Server 域控虚拟机（DC-Server01）

### 1. 虚拟机硬件规格推荐
- **名称**：`DC-Server01`
- **操作系统类型**：`Microsoft Windows` $\rightarrow$ `Windows 2019 (64-bit)` 或 `Windows 2022 (64-bit)`
- **内存大小**：建议 `2048 MB ~ 4096 MB` (2G~4G)
- **处理器 (CPU)**：建议 `2 核`
- **虚拟硬盘**：建议 `50 GB`（动态分配，不占用过多实际磁盘）

### 2. 虚拟机网络设置
- 选中 `DC-Server01` $\rightarrow$ 点击 **“设置”** $\rightarrow$ **“网络”**：
  - **网卡 1**：勾选“启用网络连接”；
  - **连接方式**：选择 **“仅主机 (Host-Only) 网络”**；
  - **界面名称**：选择前面配置的 `VirtualBox Host-Only Ethernet Adapter`；
  - **控制芯片**：默认 Intel PRO/1000 MT 桌面 (82540EM)；
  - **混杂模式**：选择 **“全部允许” (Allow All)**。

### 3. 系统安装与初始设置
1. 挂载镜像：在“存储”中选中光驱，加载 `D:\virtualbox` 下的 Windows Server ISO 镜像；
2. 启动虚拟机，选择 **“Windows Server Standard (带桌面体验)”** 安装；
3. 设置系统管理员密码（例如：`Admin@2026!`）；
4. 安装 VirtualBox 增强功能（Guest Additions），以便支持剪贴板共享与屏幕自适应。

### 4. 配置固定 IP 地址与计算机名
进入 Windows Server 桌面后执行：
1. **修改计算机名**：打开“系统属性”，将计算机名修改为 **`DC-Server01`**（重启生效）；
2. **配置静态 IPv4 地址**：
   - **IP 地址**：`192.168.40.10`
   - **子网掩码**：`255.255.255.0`
   - **默认网关**：`192.168.40.1`（指向 eNSP S5700 的 Vlanif 40）
   - **首选 DNS 服务器**：`127.0.0.1`（或 `192.168.40.10`，指向自身，用于后续 AD 域 DNS 解析）

---

## 三、 创建 Windows 10/11 客户端虚拟机（PC-Tech01）

### 1. 虚拟机硬件规格推荐
- **名称**：`PC-Tech01`
- **操作系统类型**：`Microsoft Windows` $\rightarrow$ `Windows 10 (64-bit)`
- **内存大小**：建议 `2048 MB` (2G)
- **处理器 (CPU)**：建议 `1~2 核`
- **虚拟硬盘**：建议 `40 GB`

### 2. 虚拟机网络设置
- 选中 `PC-Tech01` $\rightarrow$ **“设置”** $\rightarrow$ **“网络”**：
  - **网卡 1**：连接方式同样选择 **“仅主机 (Host-Only) 网络”**；
  - **界面名称**：选择同一个 `VirtualBox Host-Only Ethernet Adapter`；
  - **混杂模式**：选择 **“全部允许”**。

### 3. 系统安装与网络配置
1. 安装 Windows 10 专业版（必须为专业版或企业版，家庭版不支持加入 AD 域）；
2. 修改计算机名为 **`PC-Tech01`**；
3. 将 IPv4 设置为 **“自动获得 IP 地址”** 与 **“自动获得 DNS 服务器地址”**（用于后续测试从 eNSP S5700 核心交换机获取 DHCP）。
4. 账户名：zhangsan<br/> 
   passwd：123456    <br/>
   安全问题：dog，cat，ox<br/>

---

## 四、 宿主机与虚拟机防火墙放行策略

为防止系统防火墙拦截 ICMP Ping 探测与后续域认证通信：

1. **在 Windows Server / Win10 虚拟机中**：
   - 打开“控制面板” $\rightarrow$ “Windows Defender 防火墙” $\rightarrow$ “高级设置”；
   - 点击“入站规则” $\rightarrow$ 找到 **“文件和打印机共享(回显请求 - ICMPv4-In)”** $\rightarrow$ 右键选择 **“启用规则”**；
   - *(或者在实验测试阶段，可直接将专用网络/域网络防火墙临时关闭)*。

