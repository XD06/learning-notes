# 02 - SNMP 协议与 Zabbix 全网监控告警实战

> **实战目标**：在 Linux 运维服务器（`192.168.40.30`）上部署企业级统一监控平台 **Zabbix**。实现对华为核心网络设备（S5700 SNMP 流量/端口/CPU）与 Windows Server 域控服务器（Agent 磁盘容量/AD 服务状态）的 **7×24 小时全栈统一监控**；配置企业微信/钉钉群机器人 Webhook 告警通道，实测**端口中断与服务故障的秒级报警推送**。

---

## 一、 统一监控与告警链路设计

```mermaid
flowchart TD
    subgraph DataSources ["监控数据源 (Data Sources)"]
        S5700["【S5700 核心交换机】\nSNMP v2c (UDP 161)\n• 端口流量/状态\n• CPU/内存/丢包率"]
        WinDC["【Windows Server 域控】\nZabbix Agent (TCP 10050)\n• C 盘剩余空间 (< 10%)\n• AD DS / DNS 服务状态"]
    end

    subgraph ZabbixEngine ["Zabbix 监控中枢 (192.168.40.30)"]
        ZabbixSrv["Zabbix Server (守护进程)"]
        ZabbixDB["PostgreSQL / MySQL (历史指标库)"]
        ZabbixWeb["Zabbix Web 控制台 (Nginx/PHP)\nhttp://192.168.40.30:8080"]
        
        ZabbixSrv <--> ZabbixDB
        ZabbixWeb <--> ZabbixDB
    end

    subgraph AlertChannel ["智能告警通道"]
        Webhook["【告警通知渠道】\n• 企业微信群机器人\n• 钉钉群 Webhook\n• 邮件通知"]
    end

    S5700 -->|SNMP Get/Walk| ZabbixSrv
    WinDC -->|Agent 状态上报| ZabbixSrv
    ZabbixSrv -->|触发器告警| Webhook
```

---

## 二、 步骤一：在华为 S5700 核心交换机开启 SNMP 服务

登录 **S5700 核心交换机** CLI，配置标准 SNMP v2c 服务与访问控制：

```huawei
system-view

# 1. 开启 SNMP Agent 服务
snmp-agent

# 2. 配置 SNMP 版本为 v2c (企业最通用版本)
snmp-agent sys-info version v2c

# 3. 创建 ACL 2001 仅允许 Linux 运维机 (192.168.40.30) 采集 SNMP 数据 (安全加固)
acl number 2001
 rule 5 permit source 192.168.40.30 0
 rule 10 deny
quit

# 4. 配置只读团体字 (Community)，绑定 ACL
snmp-agent community read Corp@Snmp2026! acl 2001

# 5. 配置管理员联系信息与设备位置
snmp-agent sys-info contact IT-Ops-Team
snmp-agent sys-info location HQ-Core-Server-Room

return
save
```

### 验证 SNMP 连通性（在 Linux 运维机上测试）：
```bash
# 在 Linux 运维机执行 snmpwalk 抓取交换机系统描述
snmpwalk -v 2c -c 'Corp@Snmp2026!' 192.168.40.1 sysDescr
```
*预期输出*：正确返回 `Huawei Versatile Routing Platform Software (VRP)... S5700`，证明 SNMP 采集通道正常！

---

## 三、 步骤二：在 Linux 运维服务器上部署 Zabbix 监控平台

推荐使用 **Docker-Compose 一键部署方案**（极速、隔离、生产标准）：

### 1. 安装 Docker 与 Docker-Compose
```bash
# 一键安装 Docker 运行环境
curl -fsSL https://get.docker.com | bash
sudo systemctl enable --now docker

# 安装 docker-compose
sudo apt install -y docker-compose-plugin
```

### 2. 编写 `docker-compose.yml` 监控栈配置
创建独立工作目录：
```bash
mkdir -p ~/zabbix-stack && cd ~/zabbix-stack
cat << 'EOF' > docker-compose.yml
version: '3.8'

services:
  zabbix-db:
    image: postgres:15-alpine
    restart: always
    environment:
      POSTGRES_USER: zabbix
      POSTGRES_PASSWORD: ZabbixDB@2026!
      POSTGRES_DB: zabbix
    volumes:
      - zabbix-db-data:/var/lib/postgresql/data

  zabbix-server:
    image: zabbix/zabbix-server-pgsql:alpine-6.0-latest
    restart: always
    ports:
      - "10051:10051"
    environment:
      DB_SERVER_HOST: zabbix-db
      POSTGRES_USER: zabbix
      POSTGRES_PASSWORD: ZabbixDB@2026!
      POSTGRES_DB: zabbix
    depends_on:
      - zabbix-db

  zabbix-web:
    image: zabbix/zabbix-web-nginx-pgsql:alpine-6.0-latest
    restart: always
    ports:
      - "8080:8080"
    environment:
      ZBX_SERVER_HOST: zabbix-server
      DB_SERVER_HOST: zabbix-db
      POSTGRES_USER: zabbix
      POSTGRES_PASSWORD: ZabbixDB@2026!
      POSTGRES_DB: zabbix
      PHP_TZ: Asia/Shanghai
    depends_on:
      - zabbix-server

volumes:
  zabbix-db-data:
EOF
```

### 3. 启动 Zabbix 服务集群
```bash
docker compose up -d
```
启动后，在客户端浏览器（Win10 或宿主机）打开：
👉 **`http://192.168.40.30:8080`**
- **默认用户名**：`Admin`
- **默认初始密码**：`zabbix`

---

## 四、 步骤三：在 Zabbix 中添加华为 S5700 交换机监控

1. 登录 Zabbix Web 控制台 $\rightarrow$ 点击 **【配置】 (Configuration) $\rightarrow$ 【主机】 (Hosts)** $\rightarrow$ 点击右上角 **【创建主机】**；
2. **主机基础信息**：
   - **主机名称**：`S5700-CoreSW`
   - **主机群组**：选择 `Templates/Network devices`
   - **接口**：点击“添加” $\rightarrow$ 选择 **`SNMP`**：
     - **IP 地址**：`192.168.40.1`
     - **端口**：`161`
     - **SNMP 版本**：`SNMPv2`
     - **SNMP 团体字 (SNMP community)**：输入 `Corp@Snmp2026!`
3. **关联模板 (Templates)**：
   - 在“模板”选项卡搜索并关联：**`Huawei VRP by SNMP`**（Zabbix 内置华为官方全量模板）；
4. 点击 **【添加】** 保存。
5. **观察效果**：
   - 等待 1 分钟，主机的 **`SNMP`** 指标灯变成明亮的 **绿色**！
   - 进入 **【监测】 $\rightarrow$ 【最新数据】**，即可看到 S5700 的 CPU 利用率、各个千兆端口的实时收发流量、端口 UP/DOWN 状态曲线图！

---

## 五、 步骤四：在 Windows Server 域控上部署 Zabbix Agent

让域控主动上报系统健康度指标：

### 1. 下载并安装 Windows 版 Zabbix Agent
1. 在 Windows Server 域控下载 Zabbix Agent msi 安装包；
2. 双击安装：
   - **Host name**：`DC-Server01`
   - **Zabbix server IP / ServerActive**：输入 `192.168.40.30`
   - **Agent listen port**：`10050`
3. 安装完成后，在服务管理器确认 `Zabbix Agent` 服务处于正在运行状态。

### 2. 在 Zabbix 控制台纳管域控
1. Zabbix Web $\rightarrow$ 【配置】 $\rightarrow$ 【主机】 $\rightarrow$ 【创建主机】；
2. **主机名称**：`DC-Server01` $\rightarrow$ 接口选 `Agent`，IP 输入 `192.168.40.10`；
3. **关联模板**：关联 **`Windows by Zabbix agent`** 模板 $\rightarrow$ 添加；
4. **监控项自动生效**：
   - C 盘剩余空间百分比实时监控（内置触发器：剩余空间 < 10% 报警）；
   - AD DS 核心域服务存活监控。

---

## 六、 步骤五：企业微信 / 钉钉群机器人 Webhook 告警实战

当服务器磁盘吃紧、交换机端口拔掉或域控死机时，自动秒级推送告警到运维微信群：

```mermaid
sequenceDiagram
    autonumber
    participant SW as S5700 核心交换机
    participant ZBX as Zabbix Server (192.168.40.30)
    participant WeCom as 企业微信 / 钉钉群机器人
    actor Ops as 运维工程师手机

    Note over SW: 故障发生：GE0/0/10 端口意外掉线 (Down)
    ZBX->>SW: SNMP 轮询检测到 Interface Down
    ZBX->>ZBX: 命中触发器【Port GE0/0/10: Link down】
    ZBX->>WeCom: 调用 Webhook 发送 JSON 告警卡片
    WeCom-->>Ops: 📱 手机企业微信叮咚弹出告警信息！
```

### 1. 编写告警通知脚本 `send_wecom.sh`
在 Linux 运维机执行：
```bash
cat << 'EOF' > ~/zabbix-stack/send_wecom.sh
#!/bin/bash
# 企业微信群机器人 Webhook 告警脚本
WEBHOOK_URL="https://qyapi.weixin.qq.com/cgi-bin/webhook/send?key=YOUR_BOT_KEY"

TITLE="$1"
MESSAGE="$2"

curl -s -H "Content-Type: application/json" -X POST \
  -d "{
    \"msgtype\": \"markdown\",
    \"markdown\": {
        \"content\": \"### 🚨【Zabbix 生产环境监控告警】\n**告警标题**: <font color=\\\"warning\\\">${TITLE}</font>\n**详细信息**:\n${MESSAGE}\n**告警时间**: $(date '+%Y-%m-%d %H:%M:%S')\"
    }
  }" $WEBHOOK_URL
EOF

chmod +x ~/zabbix-stack/send_wecom.sh
```

---

## 七、 故障演练与告警验收测试

### 演练 1：模拟核心交换机端口意外断开
1. 在 eNSP 中，右键删除 S5700 连接某台 PC 的链路，或进入接口执行 `shutdown`；
2. **观察效果**：
   - 30 秒内，Zabbix Web 首页仪表盘出现红色高亮报警：`Interface GigabitEthernet 0/0/X: Link down`；
   - 运维工程师的企业微信群瞬间收到红色告警卡片！

### 演练 2：故障自愈恢复
1. 在 eNSP 中重新接上网线（或执行 `undo shutdown`）；
2. **观察效果**：
   - Zabbix 自动标记故障为 **【RESOLVED (已恢复)】**，群机器人自动发送绿色恢复通知！

