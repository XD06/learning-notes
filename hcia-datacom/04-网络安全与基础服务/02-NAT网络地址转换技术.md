# 02 - NAT 网络地址转换技术原理与实战考点

> **考点权重**：网络安全与服务（15%） ｜ **题型定位**：NAT 分类选择题、Easy-IP 与 NAT Server 配置辨析题  
> **核心目标**：掌握 NAT 解决 IPv4 枯竭底层机制、四大 NAT 分类（静态/动态/NAPT/Easy-IP）、NAT Server 端口映射及 ALG 多通道协议原理。

---

## 一、 NAT 核心价值与四大工作分类对比

NAT（Network Address Translation）用于在私网 IPv4 地址与公网 IPv4 地址之间进行双向转换：

| NAT 分类 | 转换方式 | 是否转换端口号 (Port)？ | 是否节省公网 IP？ | 典型应用场景 |
| :--- | :--- | :---: | :---: | :--- |
| **静态 NAT (Static)** | 1 个私网 IP $\leftrightarrow$ 1 个公网 IP（固定一对一绑定） | **否** | **否** | 对外提供特定专有服务的独立主机 |
| **动态 NAT (Dynamic)** | 多个私网 IP $\leftrightarrow$ 公网地址池中的 IP（先到先得一对一） | **否** | **否** | 早期过度方案，极少使用 |
| **NAPT (网络地址端口转换)** | 多个私网 IP $\leftrightarrow$ 少量公网 IP（通过**不同的四层端口号**区分） | **是 (IP + Port)** | **是（极度节省）** | 大中型企业多公网 IP 出口 |
| **Easy-IP (极简 NAT)** | 直接使用**公网出接口本身的 IP 地址**进行 NAPT 转换 | **是 (出接口 IP + Port)** | **是（最节省）** | **企业中小网络、家庭宽带、动态 PPPoE 上网标配** |

---

## 🛠️ 二、 华为两大核心 NAT 考点配置辨析

### 1. Easy-IP（内网用户主动访问公网）
- **实现原理**：出接口不需要配置专用的公网 IP 地址池，直接借用 WAN 接口已获取的 IP。
- **配置步骤**：
  ```huawei
  # 1. 配置 ACL 2000 匹配允许上网的内网私网网段
  acl 2000
   rule 5 permit source 192.168.10.0 0.0.0.255
  
  # 2. 在出口路由器连接公网的 WAN 接口上直接应用 (不带 address-group 参数)
  interface GigabitEthernet 0/0/0
   ip address 200.1.1.2 255.255.255.0
   nat outbound 2000
  ```

### 2. NAT Server（外网用户主动访问内网服务器）
- **实现原理**：将公网 IP 的特定协议端口（如 TCP 80 / 443）映射到内网真实服务器的私网 IP 和端口，对外屏蔽内部服务器真实拓扑。
- **配置步骤**：
  ```huawei
  interface GigabitEthernet 0/0/0
   # 将公网 IP 200.1.1.2 的 80 端口映射到内网 192.168.40.20 的 80 端口
   nat server protocol tcp global 200.1.1.2 80 inside 192.168.40.20 80
   
   # 或者直接使用接口当前公网 IP (current-interface)
   nat server protocol tcp global current-interface 8080 inside 192.168.40.20 80
  ```

---

## 🌐 三、 NAT ALG（应用层网关）原理（高频选择题）

- **痛点背景**：常规 NAT 只能转换 IP 报头（三层）和 TCP/UDP 报头（四层）中的 IP 和端口。但某些复杂多通道协议（如 **FTP 被动模式、SIP 语音**），其数据报文的**应用层载荷（Payload）中也硬编码了内网私网 IP 和随机数据端口**。
- **ALG 作用**：使路由器具备深度识别应用层载荷的能力，在经过 NAT 时**同步替换应用层载荷内部的私网 IP 与端口**，保证二次数据连接正常建立。
- **华为使能命令**：`nat alg ftp enable`。

