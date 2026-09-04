# 03 - Ansible 网络设备与服务器自动化编排实战

> **实战目标**：在 Linux 运维服务器（`192.168.40.30`）上部署企业级无 Agent 自动化编排引擎 **Ansible**。编写生产级 Playbook 剧本，实现 **“华为网络设备配置每日全自动备份与版本归档”**、**“全网多节点一键健康度智能巡检与报告生成”** 及 **“批量网络策略安全下发”**，达成基础设施即代码（Infrastructure as Code - IaC）的标准运维范式。

---

## 一、 Ansible 架构与编排拓扑设计

```mermaid
flowchart TD
    subgraph ControlNode ["Ansible 控制中枢 (192.168.40.30)"]
        Inventory["【主机清单 inventory.ini】\n• [huawei_switches]\n• [windows_servers]"]
        Playbooks["【Ansible 自动化剧本 (YAML)】\n1. backup_huawei.yml\n2. health_check.yml\n3. batch_vlan.yml"]
        Engine["Ansible Core Engine (Python)"]

        Inventory --> Engine
        Playbooks --> Engine
    end

    subgraph ManagedNodes ["全网被纳管节点 (Managed Nodes)"]
        SW1["S5700 核心交换机 (192.168.40.1)"]
        AR1["AR2220 出口路由 (10.0.0.1)"]
        DC1["Windows Server 域控 (192.168.40.10)"]
    end

    Engine -->|SSH （Paramiko/CLI）| SW1
    Engine -->|SSH （Paramiko/CLI）| AR1
    Engine -->|WinRM / PowerShell| DC1
```

---

## 二、 步骤一：在 Linux 上安装 Ansible 与网络设备依赖

在 Linux 运维服务器（`Ops-Linux01`）上运行：

```bash
# 1. 安装 Ansible 核心组件与 Python 网络库
sudo apt update
sudo apt install -y ansible python3-paramiko python3-ncclient

# 2. 安装 Ansible 官方华为/网络专用集合 (Collection)
ansible-galaxy collection install ansible.netcommon
ansible-galaxy collection install community.network

# 3. 验证安装版本
ansible --version
```

---

## 三、 步骤二：规划标准化项目目录与主机清单 `inventory.ini`

创建专用的 Ansible 自动化工作空间：

```bash
mkdir -p ~/ansible-ops/{playbooks,roles,backups,reports}
cd ~/ansible-ops
```

### 1. 编写主配置文件 `ansible.cfg`
```ini
cat << 'EOF' > ansible.cfg
[defaults]
inventory = ./inventory.ini
host_key_checking = False
timeout = 30
deprecation_warnings = False
log_path = ./ansible.log

[persistent_connection]
command_timeout = 30
connect_timeout = 30
EOF
```

### 2. 编写主机清单文件 `inventory.ini`
```ini
cat << 'EOF' > inventory.ini
# ========================================================
# 企业 IT 基础架构全纳管主机清单 (Inventory)
# ========================================================

[huawei_core]
S5700-CoreSW  ansible_host=192.168.40.1

[huawei_edge]
AR2220-HQ     ansible_host=10.0.0.1

[huawei_switches:children]
huawei_core
huawei_edge

[huawei_switches:vars]
ansible_user=itadmin
ansible_password=Admin@2026!
ansible_connection=ansible.netcommon.network_cli
ansible_network_os=community.network.ce
ansible_ssh_common_args='-o KexAlgorithms=+diffie-hellman-group1-sha1 -o HostKeyAlgorithms=+ssh-rsa -c aes128-cbc'

[windows_servers]
DC-Server01   ansible_host=192.168.40.10
EOF
```

### 3. 连通性快速探测（Ad-Hoc 模式）
```bash
# 使用 raw 模块测试与华为交换机的 SSH 连通性
ansible huawei_core -m raw -a "display version"
```
*若成功返回 S5700 的系统版本信息，证明 Ansible 已成功接管网络设备！*

---

## 四、 步骤三：剧本实战 1 —— 华为交换机配置每日自动备份与归档

在实际生产中，网络配置经常被修改，配置定期备份是防患于未然的关键：

### 编写 `playbooks/backup_huawei.yml`
```yaml
---
- name: 华为全网设备配置每日自动备份
  hosts: huawei_switches
  gather_facts: false
  
  tasks:
    - name: 1. 获取当前系统时间作为时间戳
      ansible.builtin.set_fact:
        current_time: "{{ lookup('pipe', 'date +%Y%m%d_%H%M%S') }}"
      run_once: true

    - name: 2. 执行 display current-configuration 抓取设备全量运行配置
      ansible.netcommon.cli_command:
        command: display current-configuration
      register: current_config

    - name: 3. 保存配置至备份归档目录
      ansible.builtin.copy:
        content: "{{ current_config.stdout }}"
        dest: "../backups/{{ inventory_hostname }}_{{ current_time }}.cfg"
        mode: '0644'

    - name: 4. 打印备份成功提示
      ansible.builtin.debug:
        msg: "【备份成功】{{ inventory_hostname }} 配置已保存在: backups/{{ inventory_hostname }}_{{ current_time }}.cfg"
```

### 运行剧本并验证结果：
```bash
ansible-playbook playbooks/backup_huawei.yml
```
*查看生成的备份文件*：
```bash
ls -lh ../backups/
# 输出示例: S5700-CoreSW_20260902_220000.cfg
```

---

## 五、 步骤四：剧本实战 2 —— 全网多节点一键健康度智能巡检

一键探测全网交换机 CPU 负载、端口丢包、域控服务与 Web 状态，生成巡检日志：

### 编写 `playbooks/health_check.yml`
```yaml
---
- name: 企业网络与系统全网健康度联合巡检
  hosts: huawei_switches
  gather_facts: false

  tasks:
    - name: 1. 巡检交换机 CPU 与内存利用率
      ansible.netcommon.cli_command:
        command: display cpu-usage
      register: cpu_info

    - name: 2. 巡检交换机物理端口运行状态 (Brief)
      ansible.netcommon.cli_command:
        command: display interface brief
      register: port_info

    - name: 3. 巡检核心路由表状态
      ansible.netcommon.cli_command:
        command: display ip routing-table
      register: route_info

    - name: 4. 汇总并输出巡检报告
      ansible.builtin.copy:
        content: |
          ===================================================================
                         {{ inventory_hostname }} 设备健康巡检简报
          巡检时间: {{ lookup('pipe', 'date "+%Y-%m-%d %H:%M:%S"') }}
          ===================================================================
          [1. CPU 利用率检查]:
          {{ cpu_info.stdout }}
          
          [2. 物理端口状态]:
          {{ port_info.stdout }}
        dest: "../reports/Health_Report_{{ inventory_hostname }}.txt"

    - name: 5. 控制台输出关键健康摘要
      ansible.builtin.debug:
        msg: "✅ {{ inventory_hostname }} 巡检完成，报告已生成！"
```

### 运行巡检剧本：
```bash
ansible-playbook playbooks/health_check.yml
cat ../reports/Health_Report_S5700-CoreSW.txt
```

---

## 六、 步骤五：Linux 定时任务（Cron）实现无人值守自动编排

让 Ansible 每天凌晨 02:00 自动无感执行全网备份与巡检：

```bash
# 编辑 Linux crontab
crontab -e

# 添加以下每日凌晨定时任务：
0 2 * * * cd /home/opsadmin/ansible-ops && ansible-playbook playbooks/backup_huawei.yml >> /var/log/ansible_backup.log 2>&1
0 7 * * * cd /home/opsadmin/ansible-ops && ansible-playbook playbooks/health_check.yml >> /var/log/ansible_health.log 2>&1
```

---

## 七、 交付物与产出清单

完成本阶段实战后，您将交付以下生产级资产：
1. **统一主机清单**：`inventory.ini`（纳入全网交换机与服务器）；
2. **生产级 Playbook 剧本库**：
   - `backup_huawei.yml`（网络配置自动抓取与时间戳归档）；
   - `health_check.yml`（全网健康巡检与简报输出）；
3. **自动化定时任务**：Linux Crontab 自动调度管道。

