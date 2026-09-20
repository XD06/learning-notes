# 📝 更新日志 (CHANGELOG.md)

> 本知识库遵循 [Keep a Changelog](https://keepachangelog.com/zh-CN/1.1.0/) 规范记录重大演进、学习阶段通关与版本里程碑。

---

## [Unreleased]

### 计划进行
- [ ] 按照 14 天两周冲刺计划推进 HCIA-Datacom V2.0 备考，攻克 Day 01~14 考点与全真模拟考试
- [ ] 通关 HCIA 认证后回接企业网络阶段五（Zabbix 与 Ansible 自动化）

---

## [1.3.0] - 2026-09-19

### 新增 (Added)
- **华为 HCIA-Datacom V2.0 (H12-811) 备考体系全面落地 (`hcia-datacom/`)**：
  - 对齐华为官方 V2.0 最新认证大纲，确立 8 大知识域权威权重矩阵（IP 25%、以太网 20%、安全与服务 15%、WLAN 10%、运维排错 10% 等）；
  - 引入官方 5 大核心参考资源至 `Reference resources/`（含 1097 页《培训教材.pdf》与 7 页《考试大纲.pdf》）；
  - 建立 **官方 1097 页教材 23 课与知识库考点笔记 1:1 覆盖审计表**（100% 覆盖率），固化至 [`hcia-datacom/README.md`](./hcia-datacom/README.md)；
  - **全量编写并落地 8 大知识域核心应试通关笔记**：
    - `01-数据通信网络基础/01-OSI与TCPIP模型及VRP基础.md`
    - `02-以太网技术与交换/01-VLAN与端口模式深度解析.md`
    - `02-以太网技术与交换/02-STP与RSTP生成树协议精讲.md`
    - `02-以太网技术与交换/03-链路聚合Eth-Trunk实战.md`
    - `03-IP技术与路由/01-IPv4与子网划分快速换算.md`
    - `03-IP技术与路由/02-静态路由与最长匹配原则.md`
    - `03-IP技术与路由/03-OSPF单区域工作原理与状态机.md`
    - `03-IP技术与路由/04-IPv6基础与NDP协议.md`
    - `04-网络安全与基础服务/01-ACL访问控制列表与规则匹配.md`
    - `04-网络安全与基础服务/02-NAT网络地址转换技术.md`
    - `05-WLAN无线技术/01-WLAN工作原理与CAPWAP隧道建立.md`
    - `06-数据中心与园区网络方案/01-数据中心网络架构与VXLAN概念.md`
    - `07-网络运维与故障排除/01-结构化网络排错与诊断命令SOP.md`
  - 编写并沉淀提分核武器：[`08-拖拽题与全真模考冲刺/01-V2.0新增拖拽题必考模型合集.md`](./hcia-datacom/08-拖拽题与全真模考冲刺/01-V2.0新增拖拽题必考模型合集.md) 与 [`08-拖拽题与全真模考冲刺/02-考前速记核心参数与默认值表.md`](./hcia-datacom/08-拖拽题与全真模考冲刺/02-考前速记核心参数与默认值表.md)；
  - 编写并沉淀 [`HCIA学习答疑与考点避坑手册.md`](./hcia-datacom/HCIA学习答疑与考点避坑手册.md)；
  - 挂载官方实训知平台 5 次全真机考模拟入口。
- **全局治理联动**：
  - 更新根目录 [`README.md`](./README.md) 挂载第 03 专题大类；
  - 更新 [`ARCHITECTURE.md`](./ARCHITECTURE.md) 登记 HCIA-Datacom 知识域架构蓝图；
  - 更新 [`PLAN.md`](./PLAN.md) 将 HCIA 14 天两周冲刺设为当前活跃推进阶段，锁定 Day 01 断点。

---

## [1.2.0] - 2026-09-18

### 新增 (Added)
- **Linux 运维中枢模块 (阶段五)**：
  - 规划并在服务器区（VLAN 40）定义 `Ops-Linux01`（`192.168.40.30`）轻量级运维主机；
  - 编写并沉淀 [`01-Linux运维服务器部署与环境初始化.md`](./network/05-Linux运维中枢与自动化监控实战/01-Linux运维服务器部署与环境初始化.md)；
  - 编写并沉淀 [`02-SNMP与Zabbix全网监控告警实战.md`](./network/05-Linux运维中枢与自动化监控实战/02-SNMP与Zabbix全网监控告警实战.md)；
  - 编写并沉淀 [`03-Ansible网络设备与服务器自动化编排.md`](./network/05-Linux运维中枢与自动化监控实战/03-Ansible网络设备与服务器自动化编排.md)；
- **AI 协作与文档治理底座 (Vibe Coding)**：
  - 新增 [`AGENTS.md`](./AGENTS.md)：建立 AI 行为宪章、全局导航地图与常见高频操作 SOP（新学习内容录入、日常打卡、答疑沉淀）；
  - 新增 [`PLAN.md`](./PLAN.md)：建立动态进度追踪与会话断点救援机制，实现开箱 0 秒唤醒；
  - 新增 [`ARCHITECTURE.md`](./ARCHITECTURE.md)：统一收敛华为 eNSP、Windows AD 域、Linux 中枢与 SQL 物理模型的单一真理源；
  - 新增 [`CHANGELOG.md`](./CHANGELOG.md)：固化知识库版本演进历史。

### 调整 (Changed)
- 重新对齐 `network` 目录阶段规划，将故障排查与交付物顺延为阶段六与阶段七，为 Linux 运维中枢腾出标准化阶段位置。

---

## [1.1.0] - 2026-09-01

### 新增 (Added)
- **中小企业网络与 Windows AD 域运维一体化实战 (阶段一 ~ 阶段四)**：
  - **网络底座**：AR2220 出口网关、USG6000V 防火墙双边界策略、S5700 核心交换机 SVI 与 DHCP Server、S3700 接入交换、AC6005 旁挂无线与多 SSID；
  - **跨地域分支互联**：总部与分公司基于 IKE/IPSec VPN 的跨公网加密互联与 NAT 豁免实战；
  - **虚实互通枢纽**：eNSP Cloud 绑定 VirtualBox Host-Only 虚拟网卡，实现模拟器数据帧向真实虚拟机的无缝穿透；
  - **AD 域与系统服务**：Windows Server 2019/2022 域控部署、全局 DNS、OU 架构、Win10 跨网段与跨公网加域验证、NTFS 权限共享、GPO 安全策略下发；
  - **高可用与安全认证**：VSS 卷影副本、WSB 系统状态与 DSRM 灾难恢复、NPS RADIUS 统一身份认证；
  - **排错沉淀**：编写 55KB+ [`network/答疑知识点.md`](./network/答疑知识点.md) 与 [`network/eNSP_debug.md`](./network/eNSP_debug.md)。

---

## [1.0.0] - 2026-08-20

### 新增 (Added)
- **SQL 关系型数据库专题通关**：
  - 精读《SQL必知必会（第5版）》全书 22 课，覆盖单表过滤、聚合分组、子查询、多表联结、DDL/DML、视图、存储过程与事务控制；
  - 完成全书课后挑战题并完成 4 大靶向实战考核；
  - 梳理 SQL 六大子句底层物理执行模型与三值逻辑（Three-Valued Logic）核心机制；
  - 沉淀 75KB+ [`sql/SQL学习答疑与避坑手册.md`](./sql/SQL学习答疑与避坑手册.md)，涵盖主键设计哲学、跨平台 SQL 方言与执行优化。

