# 🐬 SQL 学习记录与进阶看板

> 本模块基于《SQL必知必会（第5版）》及生产实战场景，系统化拆解 SQL 声明式查询思维、执行生命周期、聚合分组、子查询与多表联结优化。

---

## 📊 学习进度看板

**当前总体进度**：`11 / 22 课 (50%)` ｜ **当前阶段**：阶段四（即将开启）

```
[████████████████████░░░░░░░░░░░░░░░░░░░░] 50%
```

| 阶段 | 涵盖课程 | 核心考点 / 交付物 | 状态 |
| :--- | :--- | :--- | :---: |
| **阶段一：单表检索与精准过滤** | 第 1 ~ 6 课 | SELECT / WHERE / ORDER BY / LIMIT / 通配符 / NULL 逻辑 | ✅ 已通关 |
| **阶段二：计算、函数与数据汇总** | 第 7 ~ 9 课 | 字段拼接 / 文本日期数值函数 / 聚合函数 (SUM/COUNT/AVG 等) | ✅ 已通关 |
| **阶段三：分组聚合与子查询** | 第 10 ~ 11 课 | GROUP BY / HAVING 过滤 / 嵌套 IN / 相关标量子查询 | ✅ 已通关 |
| **阶段四：多表联结与组合查询** | 第 12 ~ 14 课 | 关系表 / INNER JOIN / LEFT/RIGHT 外联结 / UNION 组合 | ⏳ 即将开启 |
| **阶段五：数据变更与表结构管理** | 第 15 ~ 17 课 | INSERT / UPDATE / DELETE 安全原则 / DDL 操纵 | 📋 待开启 |
| **阶段六：高级数据库特性** | 第 18 ~ 22 课 | 视图 (View) / 存储过程 / 事务 (ACID) / 索引与安全 | 📋 待开启 |

---

## 📑 核心笔记与沉淀文档

- 📌 **[SQL必知必会_学习规划与进度跟踪.md](./SQL必知必会_学习规划与进度跟踪.md)**
  - 全书 22 课详细大纲与进阶全景图
  - 阶段一 ~ 三通关验收标准、课后挑战题（10~11课）与 4 大靶向实战演练记录
  - SQL 6 大核心子句物理执行生命周期解析
- 💡 **[SQL学习答疑与避坑手册.md](./SQL学习答疑与避坑手册.md)**
  - 知识点 01：主键（Primary Key）核心法则、四大铁律与设计哲学
  - 知识点 02：数据库大小写敏感性全景对比、主流 DBMS 跨平台陷阱与工业级规范

---

## 🧠 核心心智模型与口诀

### 1. SQL 核心子句书写顺序 vs 执行顺序
* **编写顺序**：
  $$\text{SELECT} \longrightarrow \text{FROM} \longrightarrow \text{WHERE} \longrightarrow \text{GROUP BY} \longrightarrow \text{HAVING} \longrightarrow \text{ORDER BY} \longrightarrow \text{LIMIT}$$
* **底层物理执行顺序**：
  $$\text{FROM（定表）} \longrightarrow \text{WHERE（筛行）} \longrightarrow \text{GROUP BY（分组）} \longrightarrow \text{HAVING（筛组）} \longrightarrow \text{SELECT（投影/去重）} \longrightarrow \text{ORDER BY（排序）} \longrightarrow \text{LIMIT（截取）}$$

### 2. 关键避坑铁律
- **NULL 三值逻辑**：`WHERE col = NULL` 永远返回未知（Unknown），判断必须使用 `IS NULL` / `IS NOT NULL`。
- **GROUP BY 规约**：`SELECT` 后的自由列必须出现在 `GROUP BY` 中或包裹在聚合函数内。
- **WHERE vs HAVING**：`WHERE` 在分组前过滤原始行，`HAVING` 在分组后过滤聚合组。
