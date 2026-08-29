# 05 - 组策略 (GPO) 桌面管控与安全策略下发

> **实战目标**：在 Windows Server 域控制器上使用 **组策略管理控制台（GPMC）**，为各部门创建并下发 3 大企业级管控策略：**企业统一桌面壁纸**、**USB 移动存储设备禁用** 与 **自动映射部门网络驱动器（Z 盘/P 盘）**。并在 Win10 客户端验证策略生效。

---

## 一、 组策略（GPO）架构与规划体系

```mermaid
graph TD
    classDef ou fill:#ede7f6,stroke:#512da8,stroke-width:2px;
    classDef gpo fill:#e1f5fe,stroke:#0288d1,stroke-width:2px;

    CorpOU["【顶级 OU: Corp_Company】"]:::ou
    TechOU["【技术部 OU: Tech】"]:::ou
    FinOU["【财务部 OU: Finance】"]:::ou

    GPO1["【GPO 1: 统一企业桌面壁纸】\nGPO_Desktop_Wallpaper"]:::gpo
    GPO2["【GPO 2: 自动映射网络驱动器】\nGPO_Drive_Mapping"]:::gpo
    GPO3["【GPO 3: 禁用 USB 移动存储】\nGPO_Disable_USB_Storage"]:::gpo

    CorpOU --- GPO1
    CorpOU --- GPO2
    TechOU --- GPO3
    FinOU --- GPO3
```

---

## 二、 GPO 1：企业统一桌面壁纸策略

下发统一的企业形象壁纸，并禁止员工私自修改：

### 1. 准备壁纸共享文件
1. 准备一张名为 `wallpaper.jpg` 的图片，存放在 `C:\Corp_Shares\wallpaper.jpg`；
2. 确保可以通过网络 UNC 路径访问：`\\dc-server01.corp.local\Shares\wallpaper.jpg`。

### 2. 创建并配置 GPO
1. 在域控上按 `Win + R`，输入 **`gpmc.msc`** 打开“组策略管理”；
2. 展开 `corp.local` $\rightarrow$ 右击 **`Corp_Company`** OU $\rightarrow$ 选择 **“在这个域中创建 GPO 并在此处链接...”**；
3. 命名为：**`GPO_Desktop_Wallpaper`**；
4. 右击新建的 GPO $\rightarrow$ 选择 **“编辑”**：
   - 导航至：`用户配置` $\rightarrow$ `策略` $\rightarrow$ `管理模板` $\rightarrow$ `桌面` $\rightarrow$ `Active Desktop`；
   - 双击 **“启用 Active Desktop”** $\rightarrow$ 选择 **“已启用”**；
   - 双击 **“桌面墙纸”** $\rightarrow$ 选择 **“已启用”**：
     - **墙纸名称**：输入 UNC 路径 `\\dc-server01.corp.local\Shares\wallpaper.jpg`；
     - **墙纸样式**：选择 **“填充” (Fill)**；
   - 导航至：`桌面` 根目录 $\rightarrow$ 双击 **“禁止更改墙纸”** $\rightarrow$ 选择 **“已启用”**；
5. 关闭组策略编辑器。

---

## 三、 GPO 2：禁用 USB 移动存储设备策略（防数据泄露）

对核心部门（技术部/财务部）禁用 U 盘、移动硬盘，防止企业核心源代码与账目外泄：

1. 在组策略管理中，右击 **`Tech`** OU（及 **`Finance`** OU）$\rightarrow$ 创建并链接 GPO，命名为 **`GPO_Disable_USB_Storage`**；
2. 右击 GPO $\rightarrow$ 选择 **“编辑”**：
   - 导航至：`计算机配置` $\rightarrow$ `策略` $\rightarrow$ `管理模板` $\rightarrow$ `系统` $\rightarrow$ `可移动存储访问`；
   - 找到右侧策略项：**“所有可移动存储类: 拒绝所有权限”**；
   - 双击打开 $\rightarrow$ 选择 **“已启用”**；
3. 关闭编辑器。

---

## 四、 GPO 3：自动映射部门网络驱动器（开机自动挂载）

让员工登录电脑后，“此电脑”中自动出现公共盘（`P:`）与部门专属盘（`Z:`），无需员工手动查找 IP：

1. 在 `Corp_Company` OU 下创建并链接 GPO，命名为 **`GPO_Drive_Mapping`**；
2. 右击编辑 $\rightarrow$ 导航至：`用户配置` $\rightarrow$ `首选项` (Preferences) $\rightarrow$ `Windows 设置` $\rightarrow$ **“驱动器映射”**；
3. **添加公共盘 (P 盘)**：
   - 右击空白处 $\rightarrow$ “新建” $\rightarrow$ “映射驱动器”；
   - **操作**：选择 **“创建” (Create)** 或 **“更新”**；
   - **位置**：输入 `\\dc-server01.corp.local\Shares\01_Public`；
   - **使用**：选择驱动器号 **`P:`**；
   - **标签**：填写 `公司公共交换盘 (P:)`；
4. **添加技术部专属盘 (Z 盘) - 使用“项目级别目标”技术**：
   - 新建映射驱动器 $\rightarrow$ 位置：`\\dc-server01.corp.local\Shares\02_Tech` $\rightarrow$ 驱动器号 **`Z:`**；
   - 切换到 **“常用” (Common)** 选项卡 $\rightarrow$ 勾选 **“项目级别目标选择” (Item-level targeting)** $\rightarrow$ 点击 **“目标选择...”**；
   - 点击“新建项目” $\rightarrow$ 选择 **“安全组”** $\rightarrow$ 选取 **`CORP\G_Tech_Users`**；
   - *(效果：只有技术部员工登录才会挂载 Z 盘，其他部门不显示)*。

---

## 五、 客户端策略强制刷新与效果验证

在客户端虚拟机（`PC-Tech01`）以域用户 `tech01` 登录并执行验证：

### 1. 强制刷新组策略
打开 CMD 命令行，执行：
```cmd
gpupdate /force
```
*输出*：`计算机策略更新成功完成。用户策略更新成功完成。`

### 2. 查看已应用的组策略报告
```cmd
gpresult /r
```
*预期输出*：在“已应用的组策略对象”列表中可以看到：
- `GPO_Desktop_Wallpaper`
- `GPO_Drive_Mapping`
- `GPO_Disable_USB_Storage`

### 3. 现场实际效果验证
1. **壁纸检查**：桌面自动更换为企业统一壁纸，且在“个性化设置”中修改壁纸选项变为灰色禁用状态；
2. **驱动器检查**：打开“此电脑”，网络位置下赫然出现 **`公司公共交换盘 (P:)`** 与 **`技术部专属盘 (Z:)`**；
3. **USB 拦截检查**：向虚拟机挂载 U 盘时，Windows 弹出提示：**`拒绝访问。该设备已被系统管理员策略禁用。`**

