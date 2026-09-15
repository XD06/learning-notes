# 01 - Linux 运维服务器部署与网络环境初始化

> **实战目标**：在 VirtualBox 中部署一台轻量级 Linux 运维服务器（`Ops-Linux01`，推荐 Ubuntu Server 22.04/24.04 LTS 或 Debian 12），将其接入 **VLAN 40 服务器区（固定 IP: `192.168.40.30`）**。完成静态网络配置、核心运维工具链安装、SSH 密钥管理与网络连通性验证，构建承载 **Zabbix 监控平台** 与 **Ansible 自动化引擎** 的企业级运维底座。

---

## 一、 Linux 运维服务器架构与角色定位

```mermaid
flowchart TD
    subgraph CoreZone ["VLAN 40 服务器区 (DMZ / Server Zone)"]
        CoreSW["【S5700 核心交换机】\nVlanif 40: 192.168.40.1"]
        Cloud1["【Cloud 1 云网桥】\n(VirtualBox Host-Only #1)"]

        DC["【Windows Server 域控】\n192.168.40.10\nAD / DNS / NPS / 文件共享"]
        WebSrv["【eNSP Server1】\n192.168.40.20\nWeb 门户 / FTP 下载"]
        LinuxOps["【Linux 运维中枢 Ops-Linux01】\n192.168.40.30\nZabbix 监控 + Ansible 自动化 + 日志中心"]

        CoreSW === Cloud1
        Cloud1 --- DC
        Cloud1 --- WebSrv
        Cloud1 --- LinuxOps
    end
```

### 服务器配置规格规划：
| 配置项 | 推荐规划值 | 说明 |
| :--- | :--- | :--- |
| **主机名 (Hostname)** | **`Ops-Linux01`** | 企业标准化运维主机命名 |
| **操作系统** | **Ubuntu Server 22.04 / 24.04 LTS** (或 Debian 12 / Rocky Linux 9) | 长期支持版，生态完善，资源消耗低 |
| **CPU / 内存** | **1 vCPU / 1 GB ~ 2 GB 内存** | 极度轻量，无桌面图形界面，运行流畅 |
| **虚拟硬盘** | **20 GB (动态分配 / Thin Provision)** | 实际仅占用宿主机约 3~4 GB 空间 |
| **网络适配器** | **仅主机 (Host-Only) 网络** | 绑定 **`VirtualBox Host-Only Ethernet Adapter`** (第 1 张网卡) |
| **混杂模式** | **全部允许 (Allow All)** | 保证能够接收 eNSP 交换机桥接的所有数据帧 |
| **IPv4 地址** | **`192.168.40.30 / 24`** | 静态固定 IP，归属服务器区 VLAN 40 |
| **默认网关** | **`192.168.40.1`** | S5700 核心交换机 Vlanif 40 接口 |
| **首选 DNS** | **`192.168.40.10`** | 指向内网 Windows Server 域控 DNS |

---

## 二、 VirtualBox 虚拟机创建与安装向导

### 1. 新建虚拟机
1. 打开 VirtualBox $\rightarrow$ 点击 **【新建】**；
2. **名称**：输入 `Ops-Linux01`；
3. **类型**：选择 `Linux`；**版本**：选择 `Ubuntu (64-bit)`；
4. **内存**：分配 `1024 MB`（若电脑内存充裕可分配 `2048 MB`）；**CPU**：分配 `1` 核；
5. **虚拟硬盘**：选择“现在创建虚拟硬盘” $\rightarrow$ VDI 格式 $\rightarrow$ 动态分配 $\rightarrow$ 大小设为 `20 GB` $\rightarrow$ 点击“完成”。

#### 初始化密码

1. Your name：Ops-Linux01
2. server name：ops-linux01
3. username：admins
4. password：Admin@2026!





---

### 2. 【关键】配置网络适配器与混杂模式
1. 选中新建的 `Ops-Linux01` 虚拟机 $\rightarrow$ 点击 **【设置】 $\rightarrow$ 【网络】**；
2. **网卡 1**：
   - 勾选 **“启用网络连接”**；
   - **连接方式**：选择 **`仅主机(Host-Only)网络`**；
   - **界面名称**：务必选择 **`VirtualBox Host-Only Ethernet Adapter`**（**第 1 张网卡，专供 VLAN 40 服务器区**）；
   - 点击【高级】下拉：
     - **混杂模式**：下拉选择 **【全部允许 (Allow All)】** ⚠️；
     - 勾选 **【接入网线】**；
3. 挂载 Ubuntu Server ISO 镜像，启动虚拟机完成基础系统安装（创建管理员用户，如 `opsadmin`，密码 `Admin@2026!`）。

---

## 三、 Linux 静态 IP 与 DNS 网络配置 (Netplan 标准)

系统安装完成并登录后，使用 Netplan 将网络配置为标准静态 IP：

### 1. 查看网卡名称
```bash
ip link
# 确认当前活动网卡名称（通常为 enp0s3 或 eth0）
```

### 2. 编辑 Netplan 配置文件
```bash
sudo nano /etc/netplan/00-installer-config.yaml
```
将内容替换为以下标准配置（注意 YAML 缩进严格为 2 个空格，严禁使用 Tab 键）：

```yaml
network:
  version: 2
  renderer: networkd
  ethernets:
    enp0s3:                     # 替换为您实际的网卡名称
      dhcp4: false
      addresses:
        - 192.168.40.30/24      # Linux 运维服务器静态 IP
      routes:
        - to: default
          via: 192.168.40.1     # S5700 核心交换机网关
      nameservers:
        addresses:
          - 192.168.40.10       # 域控 DNS 服务器
          - 223.5.5.5           # 公共 DNS 兜底
```

### 3. 应用网络配置并验证
```bash
# 1. 应用 Netplan 配置
sudo netplan apply

# 2. 检查 IP 是否生效
ip addr show enp0s3

# 3. 连通性测试 (三级验证)
ping -c 3 192.168.40.1          # 验证核心交换机网关连通性
ping -c 3 192.168.40.10         # 验证 Windows Server 域控连通性
ping -c 3 192.168.10.254        # 验证跨 VLAN 访问技术部 PC
```

---

## 四、 核心运维工具链一键初始化

在 Linux 运维服务器上安装日常网络诊断、SNMP 探测、Python 环境与自动化依赖：

```bash
# 1. 更新软件源
sudo apt update && sudo apt upgrade -y

# 2. 批量安装网络排障与运维必备工具包
sudo apt install -y \
  curl wget git vim \
  net-tools iputils-ping traceroute tcpdump dnsutils \
  snmp snmp-mibs-downloader \
  python3 python3-pip python3-venv \
  sshpass tree jq

# 3. 允许 SNMP 工具自动加载 MIB 库 (消除 MIB 警告)
sudo sed -i 's/mibs :/#mibs :/g' /etc/snmp/snmp.conf
```

---

## 五、 SSH 密钥管理与全网免密运维配置

为了让 Linux 运维机能够顺畅执行 Ansible 剧本和批量管理，生成专用的运维密钥并配置客户端兼容性：

### 1. 生成高强度 ED25519 / RSA 运维密钥对
```bash
ssh-keygen -t ed25519 -C "opsadmin@corp.local" -f ~/.ssh/id_ed25519 -N ""
ssh-keygen -t rsa -b 2048 -C "opsadmin-legacy@corp.local" -f ~/.ssh/id_rsa -N ""
```

### 2. 配置 SSH 客户端连接参数（兼容 eNSP 华为旧版加密算法）
编辑 `~/.ssh/config` 文件：
```bash
cat << 'EOF' > ~/.ssh/config
Host 192.168.* 10.0.*
    StrictHostKeyChecking no
    UserKnownHostsFile /dev/null
    KexAlgorithms +diffie-hellman-group1-sha1,diffie-hellman-group-exchange-sha1
    HostKeyAlgorithms +ssh-rsa
    PubkeyAcceptedKeyTypes +ssh-rsa
    Ciphers +aes128-cbc,3des-cbc
EOF

chmod 600 ~/.ssh/config
```

### 3. 测试从 Linux 通过 SSH 直接登录华为 S5700 核心交换机
```bash
# 使用域账号 itadmin 登录华为核心交换机
ssh itadmin@192.168.40.1
```
输入密码 `Admin@2026!`，成功进入 `<S5700-CoreSW>` 提示符，证明 **Linux 运维机与华为网络底座无缝打通！**

