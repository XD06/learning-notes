# 《SQL必知必会（第5版）》学习规划与进度跟踪

> 📌 **学习说明**：本文档用于记录 SQL 学习目标、通关验收标准、核心考点串讲、实战打卡与后续进度跟踪。可随学习进程随时更新与批注。

---

## 📅 今日学习目标：阶段一·单表检索与精准过滤（第 1 ~ 6 课）

### 🎯 学习期望与心智模型
- **建立关系型数据库心智模型**：透彻理解数据库、表、列、数据类型、行、主键的作用。
- **掌握声明式查询思维**：理解 SQL 语言“声明要什么，而非一步步算”的本质。
- **建立严密的条件过滤逻辑**：熟练运用比较运算符、多条件逻辑组合（AND/OR/IN/NOT）、模式匹配（LIKE 通配符）与 NULL 三值逻辑。

---

## 🏆 阶段一通关验收标准（打到什么程度算过关？）

完成以下自测项，并在达标后打勾 `[x]`：

### 1. 概念认知过关（能脱口而出底层逻辑）
- [x] 能解释什么是**主键（Primary Key）**，以及为什么主键列绝不能为 `NULL`、不能重复、且尽量不可修改。
- [x] 知道 SQL 是**声明式语言**（你告诉数据库“要什么”，而不是“怎么计算”）。
- [x] 能够解释为什么 `WHERE col = NULL` 永远查不出数据，必须用 `IS NULL`（SQL 的**三值逻辑**：True, False, Unknown）。
- [x] 明白 `DISTINCT` 是作用于**所有选择的列组合**，而不是仅仅对紧随其后的某一列去重。

### 2. 语法与顺序过关（手写 SQL 零语法错误）
- [x] 牢记并熟练手写这 6 课涉及的子句**书写顺序**：
  $$\text{SELECT} \longrightarrow \text{FROM} \longrightarrow \text{WHERE} \longrightarrow \text{ORDER BY} \longrightarrow \text{LIMIT}$$
- [x] 清晰理解数据库处理这几课子句的**底层执行逻辑顺序**：
  $$\text{FROM（定表）} \longrightarrow \text{WHERE（筛行）} \longrightarrow \text{SELECT（选列/去重）} \longrightarrow \text{ORDER BY（排序）} \longrightarrow \text{LIMIT（截取）}$$
- [x] 明确 `DESC`（降序）关键字具有**局部性**：若按多个列排序，每一列想要倒序都必须显式声明 `DESC`（例如 `ORDER BY price DESC, name DESC`）。

### 3. 逻辑与陷阱防御过关（抗坑免疫）
- [x] **括号强迫症**：当 `WHERE` 条件中同时出现 `AND` 和 `OR` 时，能够本能地使用圆括号 `( )` 明确优先级，绝不依赖默认的“AND 优先于 OR”。
- [x] **边界意识**：清楚 `BETWEEN a AND b` 是**闭区间**（包含 $a$ 和 $b$）。
- [x] **性能敏锐度**：知道 `%keyword%` 或 `%keyword`（前导通配符）会导致数据库无法利用索引，在生产环境中需谨慎使用。

### 4. 实战考核过关
- [x] 能够不看答案，独立在数据库中调试通过下方的 5 道实战挑战题。

---

## 💡 第 1 ~ 6 课核心精髓与避坑串讲

### 1. 一条查询语句的生命周期（从数据源到最终结果）
```sql
SELECT DISTINCT prod_name, prod_price
FROM Products
WHERE (vend_id = 'DLL01' OR vend_id = 'BRS01')
  AND prod_price >= 5.00
  AND prod_desc LIKE '%toy%'
ORDER BY prod_price DESC, prod_name ASC
LIMIT 5;
```
* **执行流转**：
  1. `FROM Products`：锁定数据源表。
  2. `WHERE ...`：逐行布尔评估。括号优先计算，数值比对与通配符过滤，仅保留判定为 `TRUE` 的行。
  3. `SELECT DISTINCT`：投影指定列，并对全列组合进行去重。
  4. `ORDER BY`：在内存/临时区对结果集进行多列排序（第一排序键相同时按第二排序键排）。
  5. `LIMIT`：截取前 5 条作为最终交付结果。

### 2. 四大“致命易错点”
1. **三值逻辑与 NULL 陷阱**：
   * `NULL` 代表未知/缺失。`NULL = NULL` 的结果是 `UNKNOWN`（非 TRUE）。
   * `WHERE col <> 10` 会把 `col` 为 `NULL` 的行也过滤掉！
   * 必须使用 `IS NULL` / `IS NOT NULL`。
2. **AND / OR 优先级陷阱**：
   * SQL 中 `AND` 优先级高于 `OR`。
   * 只要混用 `AND` 和 `OR`，一律无条件加圆括号 `( )`，或改用 `IN (...)`。
3. **DISTINCT 作用域陷阱**：
   * `SELECT DISTINCT vend_id, prod_price` 不是仅对 `vend_id` 去重，而是对 `(vend_id, prod_price)` 二元组整体去重。
4. **ORDER BY 降序陷阱**：
   * `ORDER BY col1, col2 DESC` 仅对 `col2` 降序，`col1` 依然是默认升序（ASC）。

---

## ✍️ 今日实战考核挑战题（实操记录区）

请在本地数据库执行以下题目，并将你的 SQL 语句及结果记录在此处：

### 题 1：基础检索与去重（第 2 课）
- **需求**：从 `OrderItems` 表中检索所有已订购的产品 ID（`prod_id`），要求结果不包含重复项。
- [x] **完成状态**（已过关 · 结果返回 7 行）
- **我的 SQL**：
  ```sql
  SELECT DISTINCT prod_id FROM orderitems;
  ```

### 题 2：多列复合排序（第 3 课）
- **需求**：从 `OrderItems` 表中检索订单号（`order_num`）、数量（`quantity`）和价格（`item_price`），先按数量从多到少（降序）排序，数量相同时再按价格从高到低（降序）排序。
- [x] **完成状态**（已掌握多列 DESC 局部性）
- **我的 SQL**：
  ```sql
  SELECT order_num, quantity, item_price 
  FROM orderitems 
  ORDER BY quantity DESC, item_price DESC;
  ```

### 题 3：空值过滤（第 4 课）
- **需求**：从 `Customers` 表中检索所有没有填写电子邮箱（`cust_email` 为空）的顾客名称（`cust_name`）和顾客 ID（`cust_id`）。
- [ ] **完成状态**
- **我的 SQL**：
  ```sql
  -- 在此填入你的 SQL
  ```

### 题 4：高级条件与括号控制（第 5 课）
- **需求**：从 `OrderItems` 表中检索产品 ID 为 `BR01`、`BR02` 或 `BR03`，且订购数量（`quantity`）至少为 100 个的订单号（`order_num`）、产品 ID 和数量。
- [ ] **完成状态**
- **我的 SQL**：
  ```sql
  -- 在此填入你的 SQL
  ```

### 题 5：通配符组合搜索（第 6 课）
- **需求**：从 `Products` 表中检索产品名称（`prod_name`）和产品描述（`prod_desc`），要求产品描述中**先后顺序同时出现**单词 `toy` 和 `carrots`（提示：使用带有 3 个 `%` 的 `LIKE` 语句）。
- [ ] **完成状态**
- **我的 SQL**：
  ```sql
  -- 在此填入你的 SQL
  ```

### 🏋️‍♂️ 阶段一·复合实战大练兵（4 大真实业务场景）

#### 场景 1：【运营部】海外邮件精准营销名单筛选
* **业务背景**：市场运营部要向特定区域的客户发送邮件促销，需要筛选有效客户。
* **业务需求**：
  1. 客户必须**登记了电子邮箱**（`cust_email` 不能为 `NULL`）；
  2. 客户所属国家（`cust_country`）必须是 **`USA` 或 英国 `England`**；
  3. 过滤掉客户名称（`cust_name`）以字母 **`F` 开头** 的客户（比如排除内部测试账号）；
  4. 检索出：客户 ID（`cust_id`）、客户名称（`cust_name`）、国家（`cust_country`）和邮箱（`cust_email`）；
  5. 结果**先按国家字母升序（ASC）排列，国家相同时按客户名称倒序（DESC）排列**。

---

#### 场景 2：【风控部】高价值与大宗订购异常排查（多逻辑复合）
* **业务背景**：风控系统需要抓取符合特定风险特征的订单明细行。
* **业务需求**：
  * 查找满足以下 **【条件 A】或【条件 B】** 的订单明细（`OrderItems` 表）：
    * **【条件 A】**：产品 ID（`prod_id`）属于 `BR01`、`BR02`、`BR03` 之一，**且** 单笔购买数量（`quantity`）在 **50 到 200 之间（含 50 和 200）**；
    * **【条件 B】**：单价（`item_price`）**大于等于 10.00 美元**。
  * 检索出：订单号（`order_num`）、产品 ID（`prod_id`）、购买数量（`quantity`）和单价（`item_price`）；
  * 结果**先按单价从高到低（降序）排序，单价相同时按数量从多到少（降序）排序**。
  * *(⚠️ 考点：严密的括号优先级控制、IN 与 BETWEEN 的组合)*。

---

#### 场景 3：【仓库部】非核心供应商的毛绒/玩偶库存盘点
* **业务背景**：库管需要盘点部分特定品类的玩具商品。
* **业务需求**：
  1. 供应商（`vend_id`）**不是** `DLL01`；
  2. 价格（`prod_price`）在 **3.00 到 10.00 美元之间**；
  3. 产品描述（`prod_desc`）中必须包含单词 **`bear` 或者 `doll`**（模糊匹配）；
  4. 检索出：产品 ID（`prod_id`）、产品名称（`prod_name`）、价格（`prod_price`）和供应商 ID（`vend_id`）；
  5. 结果按**价格从高到低（降序）** 排序，且**只取最贵的前 3 种产品**（分页截取）。

---

#### 场景 4：【探究题】三值逻辑的“业务暗坑”现场验证
* **业务背景**：这是 90% 的初级开发者在生产中都会踩的大坑。
* **实验任务**：
  1. 请先编写一条 SQL，查出 `Customers` 表中**所有邮箱为空（`cust_email` 是 NULL）** 的顾客名字和邮箱；
  2. 假设有个开发写了这样一句 SQL 试图排除某个具体邮箱：
     ```sql
     SELECT cust_name, cust_email 
     FROM customers 
     WHERE cust_email != 'sales@villagetoys.com';
     ```
  3. **请你在 MySQL 中执行上面这句 SQL，观察输出结果，并回答**：
     * 那些 `cust_email` 为 `NULL` 的客户被查出来了吗？为什么？
     * 如果业务要求“只要邮箱不是 sales@villagetoys.com 的都要查出来（包括那些还没填邮箱的人）”，正确的 SQL 应该怎么写？

---

## 📅 当前学习目标：阶段二·计算、函数与数据汇总（第 7 ~ 9 课）

### 🎯 学习期望与心智模型跃迁
- **心智模型跃迁**：从「拉取存储在磁盘上的原始裸数据」跃迁为「在数据库层进行**数据清洗、动态数学运算、时间维度提取与多维指标度量汇总**」。
- **数据库计算 vs 客户端计算**：理解为什么通常把数据加工与聚合下推到数据库服务器（利用数据库引擎的高并发计算与内部内存加速，减少网络带宽消耗）。
- **函数的可移植性与索引意识**：深刻理解不同 DBMS 之间函数差异最大的领域（文本与日期），并掌握“在索引列上加函数导致索引失效”的性能避坑原则。
- **聚集函数的 NULL 逻辑**：彻底搞懂 `COUNT(*)` 与 `COUNT(column)` 的区别，以及 `AVG()`、`SUM()` 遇到 NULL 时的均值失真问题。

---

## 🏆 阶段二通关验收标准（打到什么程度算过关？）

完成以下自测项，并在达标后打勾 `[x]`：

### 1. 概念认知过关（能脱口而出底层机理）
- [x] 清楚知道**计算字段不是物理存储在表中的**，而是在运行 `SELECT` 时由数据库实时计算生成的。
- [ ] 能解释为什么在 `WHERE` 条件中**绝对不能使用 `SELECT` 中定义的别名（Alias）**，而在 `ORDER BY` 中却可以使用（底层生命周期：WHERE 在 SELECT 之前执行，ORDER BY 在 SELECT 之后执行）。
- [ ] 深刻理解 **`COUNT(*)` 与 `COUNT(列名)` 的根本区别**：`COUNT(*)` 统计总行数（包含 NULL），`COUNT(列名)` 忽略该列为 NULL 的行。
- [ ] 知道 `AVG()` 函数计算平均值时会**自动忽略 NULL 行**，并清楚这会导致怎样的业务“均值失真”及如何用 `IFNULL` 防御。

### 2. 语法与函数技能过关（手写函数零语法错误）
- [ ] 掌握字符串拼接：MySQL 使用 `CONCAT()`，掌握去除空格函数 `TRIM()` / `RTRIM()` / `LTRIM()`。
- [x] 掌握常用文本函数：大小写转换（`UPPER()` / `LOWER()`）、长度计算（`LENGTH()`）、字符串截取（`LEFT()` / `SUBSTRING()`）。
- [x] 掌握日期函数提取：熟练使用 `YEAR()`、`MONTH()`、`DATE()` 提取时间维度。
- [x] 掌握 5 大聚集函数：`COUNT()`、`SUM()`、`AVG()`、`MAX()`、`MIN()`，并掌握在聚集函数内配合 `DISTINCT`（如 `COUNT(DISTINCT prod_id)`）的用法。

### 3. 工业级性能与避坑过关
- [x] **SARGable 索引防坑意识**：在写 `WHERE` 过滤时，绝不在索引列外面套用函数（如 `WHERE YEAR(order_date) = 2020` 会让索引失效，应写成范围查询 `WHERE order_date >= '2020-01-01' AND order_date <= '2020-01-31 23:59:59'`）。

---

## 💡 第 7 ~ 9 课核心精髓与避坑串讲

### 1. 计算字段生命周期与别名机制
```sql
SELECT 
    prod_id,
    prod_price,
    prod_price * 0.9 AS sale_price
FROM Products
WHERE prod_price >= 5.00
ORDER BY sale_price DESC;
```
* **生命周期流转**：
  1. `FROM Products`：锁定数据源表。
  2. `WHERE prod_price >= 5.00`：先过滤行（此时 `sale_price` 还未生成，因此 **WHERE 中不能写 `WHERE sale_price >= 4.5`**）。
  3. `SELECT ... prod_price * 0.9 AS sale_price`：逐行计算出打折价并贴上别名标签。
  4. `ORDER BY sale_price DESC`：直接引用别名 `sale_price` 对最终结果排序。
  
  ---
  
  ### 🏋️‍♂️ 阶段二·复合实战大练兵（3 大真实业务场景）
  
  延续我们阶段一的优良传统，课后题只是“单点靶向”，下面通过 **3 道融合了计算字段、函数处理与多维聚集的业务大练兵**，检验你是否真正吃透了阶段二的精髓：
  
  ---
  
  #### 场景 1：【财务部】订单实际成交明细流水核算（算术 + 格式化 + 别名）
  * **业务需求**：
    * 从 `OrderItems` 表中查询每一项明细；
    * 输出字段：
      1. 订单号（`order_num`）；
      2. 产品 ID（`prod_id`）；
      3. 购买数量（`quantity`）；
      4. 单价（`item_price`）；
      5. **单项实付总金额（`expanded_price`）**：由 `quantity * item_price` 计算得出。
    * 过滤条件：只看产品 ID 为 `BNBG01` 或 `BNBG02` 或 `BNBG03` 的明细；
    * 排序：按**实付总金额（`expanded_price`）从大到小（降序）** 排序。
  
  ---
  
  #### 场景 2：【客服部】顾客联系手册与标准化清洗（多列文本拼接 + 空格防御）
  * **业务需求**：
    * 客服系统需要导出标准格式的客户邮寄地址标签；
    * 从 `Customers` 表中查询，要求输出两列：
      1. 客户 ID（`cust_id`）；
      2. **标准邮寄地址（`customer_address`）**：格式要求为：
         `客户名 (联系人) - 城市, 州 邮编`
         *(例如：`Village Toys (John Smith) - Detroit, MI 44444`)*；
         *(提示：使用 `CONCAT()` 拼接，并用 `TRIM()` 确保字段前后没有多余空格)*；
    * 过滤条件：必须是在美国的客户（`cust_country = 'USA'`）；
    * 排序：按客户 ID 升序排序。
  
  ---
  
  #### 场景 3：【管理层大屏】商品库综合全景指标看板（多聚集函数并行 + COUNT 陷阱）
  * **业务需求**：
    * 总经理需要看一眼目前商城所有产品的核心大盘数据（只需要一条汇总结果）；
    * 从 `Products` 表中一次性统计出以下 **5 个指标**：
      1. **商品品类总数（`total_products`）**：统计表中共有多少款产品；
      2. **有描述信息的商品数（`products_with_desc`）**：统计填写了 `prod_desc` 的商品数；
      3. **供货商总数（`unique_vendors`）**：统计一共有多少家**不同**的供应商为我们供货（提示：聚合内去重 `DISTINCT`）；
      4. **商品最高单价（`max_price`）** 与 **最低单价（`min_price`）**；
      5. **全站商品平均单价（`avg_price`）**。
  
  ---
  
  请打开 MySQL 终端，挑战这 3 道复合实战大题！写好后把你的 SQL 和执行结果发过来！

---

## ✍️ 阶段二实战考核挑战题（实操记录区）

### 1. 课后挑战题记录（7 ~ 9 课）
- [x] **【第7课 挑战题】**\n  * 题1：列别名与排序：SELECT vend_id, vend_name AS vname, vend_address AS vaddress, vend_city AS vcity FROM vendors ORDER BY vname;\n  * 题2：打折算术计算：SELECT prod_id, prod_price, prod_price * 0.9 AS sale_price FROM products;
- [x] **【第8课 挑战题】**\n  * 题1：文本函数拼接：SELECT cust_id, cust_name, UPPER(CONCAT(LEFT(cust_contact, 2), LEFT(cust_city, 3))) AS user_login FROM customers;\n  * 题2：日期函数过滤：SELECT order_num, order_date FROM orders WHERE YEAR(order_date) = 2020 AND MONTH(order_date) = 1 ORDER BY order_date;
- [x] **【第9课 挑战题】**\n  * 题1：总销量求和：SELECT SUM(quantity) AS sum_quantity FROM orderitems;\n  * 题2：带条件聚集求和：SELECT SUM(quantity) AS sum_quantity FROM orderitems WHERE prod_id = 'BR01';\n  * 题3：带条件最大值聚合：SELECT MAX(prod_price) AS max_price FROM products WHERE prod_price <= 10;

---

---

## 📅 当前学习目标：阶段三·分组聚合与子查询（第 10 ~ 11 课）

### 🎯 学习期望与心智模型跃迁
- **心智模型跃迁一（从全局单点度量到多维切片）**：
  - 阶段二的聚合（如 `AVG(price)`）是针对全表或单一过滤后的结果集产出“一个总体数值”；
  - **`GROUP BY` 的本质是将数据按照某个维度切分成多个“子数据集（桶）”**，并在每个桶内部独立运行聚合计算，产出结构化的维度分析报表。
- **心智模型跃迁二（从单步查询到流水线管道嵌套）**：
  - 子查询（Subquery）是将一个 `SELECT` 的结果作为输入，直接喂给另一个 `SELECT`；
  - 掌握三种子查询模式：**标量子查询（返回单值）、集合子查询（返回一列配合 IN）、相关子查询（每行动态关联外层）**。

---

## 🏆 阶段三通关验收标准（打到什么程度算过关？）

完成以下自测项，并在达标后打勾 `[x]`：

### 1. 概念认知过关（能脱口而出底层机理）
- [x] **WHERE vs HAVING 的本质差异**：
  - `WHERE`：在**数据分组之前**过滤行（针对原始行，不能用聚合函数）；
  - `HAVING`：在**数据分组之后**过滤组（针对分组汇总后的度量值，必须配合聚合函数或分组列）。
- [x] **GROUP BY 列规约铁律**：`SELECT` 列表中的每一列，要么**出现在 `GROUP BY` 子句中**，要么**包裹在聚合函数（SUM/COUNT/AVG等）中**，绝不允许出现未分组的自由裸列（符合 ANSI SQL 标准与 MySQL `ONLY_FULL_GROUP_BY` 规则）。
- [x] **GROUP BY 遇到 NULL**：如果分组列中包含 `NULL`，所有 `NULL` 值将被分进**同一个组**中进行汇总。
- [x] **SQL 完整 6 大核心子句物理执行生命周期**：
  $$\text{FROM} \longrightarrow \text{WHERE} \longrightarrow \text{GROUP BY} \longrightarrow \text{HAVING} \longrightarrow \text{SELECT} \longrightarrow \text{ORDER BY} \longrightarrow \text{LIMIT}$$

### 2. 子查询与嵌套技能过关
- [x] **集合过滤子查询**：熟练编写 `WHERE column IN (SELECT column FROM ...)` 跨表传递筛选条件。
- [x] **计算字段子查询（相关子查询 Correlated Subquery）**：掌握在 `SELECT` 列表中嵌入子查询，并使用完全限定列名 `Orders.cust_id = Customers.cust_id` 将内外层关联。
- [x] **子查询列数对齐铁律**：用于 `WHERE col IN (SELECT ...)` 的子查询必须且**只能返回单一列**，返回多列会直接报语法错误。

---

## ✍️ 阶段三实战考核挑战题（实操记录区）

### 1. 课后挑战题记录（10 ~ 11 课）
- [x] **【第10课 挑战题】** 分组数据（全部通过 ✅）
  * 题1：每个订单明细行数：`SELECT order_num, COUNT(*) AS order_lines FROM orderitems GROUP BY order_num ORDER BY order_lines;`
  * 题2：每个供应商最低价：`SELECT MIN(prod_price) AS cheapest_item FROM products GROUP BY vend_id ORDER BY cheapest_item;`
  * 题3：购买数量>=100的订单：`SELECT order_num FROM orderitems GROUP BY order_num HAVING SUM(quantity) >= 100;`
  * 题4：总金额>=1000的订单：`SELECT order_num FROM orderitems GROUP BY order_num HAVING SUM(quantity*item_price) >= 1000 ORDER BY order_num;`
  * 题5：找茬纠错：原SQL中 `GROUP BY items` 错误，GROUP BY 位于 SELECT 之前无法引用聚合别名，且业务上应按物理维度 `order_num` 分组。
- [x] **【第11课 挑战题】**\n  * 题1（单层IN过滤）：`SELECT cust_id FROM orders WHERE order_num IN (SELECT order_num FROM orderitems WHERE item_price >= 10);`\n  * 题2（条件IN过滤与排序）：`SELECT cust_id, order_date FROM orders WHERE order_num IN (SELECT order_num FROM orderitems WHERE prod_id = 'BR01') ORDER BY order_date;`\n  * 题3（三层管道跨表提取）：`SELECT cust_email FROM customers WHERE cust_id IN (SELECT cust_id FROM orders WHERE order_num IN (SELECT order_num FROM orderitems WHERE prod_id = 'BR01'));`\n  * 题4（相关子查询/跨表金额核算）：掌握 `(SELECT SUM(quantity * item_price) ...)` 作为计算字段的机制\n  * 题5（相关标量子查询统计销量）：`SELECT prod_name, (SELECT SUM(quantity) FROM orderitems WHERE orderitems.prod_id = products.prod_id) AS quant_sold FROM products;`

🏋️‍♂️ 阶段三·精准强化大练兵（4 大靶向实战） 
🎯 靶向 1：【多条件分组与 HAVING 综合度量】（检验 GROUP BY + HAVING） 
• 业务背景：采购部要评估优质供应商，需要筛选出“品类丰富且定位中高端”的供应商。 
• 业务需求： 
◦ 从 Products（商品表）中按供应商（vend_id）分组； 
◦ 筛选出同时满足以下 两个条件 的供应商： 1. 该供应商供应的产品款数至少有 2 款（$\ge 2$）； 2. 该供应商的所有产品平均单价大于 5.00 美元（$> 5.00$）。   ◦ 检索出：供应商 ID（vend_id）、产品总款数（命名为 prod_count）、平均单价（命名为 avg_price）； ◦ 结果按平均单价从高到低（降序）排序。      

🎯 靶向 2：【集合子查询：多层跨表穿透查找】（检验 IN 子查询数据管道） 
• 业务背景：运营部要给所有“单笔购买过 100 件以上大单”的客户发送大客户专属优惠券。 
• 业务需求： 
◦ 从 Customers 表中查出符合条件的客户名称（cust_name）和客户邮箱（cust_email）； ◦ 过滤逻辑（利用子查询逐层穿透）： ■ 只要该客户名下的任何一张订单在 OrderItems 表中存在单项购买数量 quantity >= 100 的记录，就将其选出；   
◦ (提示：Customers $\rightarrow$ Orders $\rightarrow$ OrderItems，用两层 WHERE ... IN (SELECT ...) 完成)。      

🎯 靶向 3：【相关标量子查询：逐行动态算指标】（检验 SELECT 嵌入子查询与完全限定名） • 业务背景：品类经理需要一张供应商全景报表，查看每个供应商到底上架了多少款商品。 
• 业务需求： 
◦ 从 Vendors（供应商表）中检索出供应商 ID（vend_id）和供应商名称（vend_name）； 
◦ 在 SELECT 列表中嵌入一个相关子查询（标量子查询），动态从 Products 表中数出该供应商供应的产品总款数（命名为 total_products）； 
◦ 结果按 total_products 从多到少（降序）排序。 ◦ (⚠️ 考点：体会外层每扫描一家供应商，内层就带着 Vendors.vend_id 去 Products 表里数一次的过程)。      

🎯 靶向 4：【终极组合：GROUP BY + IN 子查询联动】（检验维度与过滤混合实战） 
• 业务背景：财务部需要核算美国本土客户的订单特征。 
• 业务需求： 
◦ 从 OrderItems 表中计算出每个订单号（order_num）及其该笔订单中的最高商品单价（max_item_price）； 
◦ 关键限制条件：只统计那些收件国家为美国（cust_country = 'USA'） 的客户所下的订单！ ◦ 结果按 order_num 升序排序。 
◦ (提示：WHERE order_num IN (SELECT order_num FROM orders WHERE cust_id IN (SELECT cust_id FROM customers WHERE ...)) + GROUP BY order_num)。

## 🗺️ 《SQL必知必会》全书 22 课进阶学习全景图

- [x] **阶段一：单表检索与精准过滤（第 1 ~ 6 课）**  🎉 (已全部通关)  *(今日重点)*
  - 第 1 课：了解 SQL 与数据库架构
  - 第 2 课：检索数据（SELECT / DISTINCT / LIMIT）
  - 第 3 课：排序检索数据（ORDER BY / 多列 / DESC）
  - 第 4 课：过滤数据（WHERE / 比较操作符 / BETWEEN / IS NULL）
  - 第 5 课：高级数据过滤（AND / OR / IN / NOT）
  - 第 6 课：用通配符进行过滤（LIKE / % / _ / []）
- [x] **阶段二：计算、函数与数据汇总（第 7 ~ 9 课）**  🎉 (已全部通关)
  - 第 7 课：创建计算字段（拼接 / 算术计算 / 别名 AS）
  - 第 8 课：使用函数处理数据（文本 / 日期时间 / 数值函数）
  - 第 9 课：汇总数据（聚集函数 AVG / COUNT / MAX / MIN / SUM）
- [x] **阶段三：分组聚合与子查询（第 10 ~ 11 课）**  🎉 (已全部通关)
  - 第 10 课：分组数据（GROUP BY / HAVING 过滤与 WHERE 区别）
  - 第 11 课：使用子查询（嵌套过滤 / 作为计算字段）
- [x] **阶段四：多表联结与组合查询（第 12 ~ 14 课）**  🎉 (已全部通关)
  - 第 12 课：联结表（关系表 / INNER JOIN / 多表联结）
  - 第 13 课：创建高级联结（自联结 / 自然联结 / 外联结 LEFT/RIGHT JOIN）
  - 第 14 课：组合查询（UNION / UNION ALL / 规则）
- [x] **阶段五：数据变更与表结构管理（第 15 ~ 17 课）**  🎉 (已全部通关)
  - 第 15 课：插入数据（INSERT / INSERT SELECT）
  - 第 16 课：更新和删除数据（UPDATE / DELETE / 安全原则）
  - 第 17 课：创建和操纵表（CREATE TABLE / ALTER / DROP）
- [x] **阶段六：高级数据库特性（第 18 ~ 22 课）**  🎉 (已全部通关)
  - 第 18 课：使用视图（View）
  - 第 19 课：使用存储过程（Stored Procedure）
  - 第 20 课：管理事务处理（COMMIT / ROLLBACK / SAVEPOINT）
  - 第 21 课：使用游标（Cursor）
  - 第 22 课：高级 SQL 特性（约束 / 索引 / 触发器 / 安全）

