# SQL进阶

## 目录
1. [窗口函数](#窗口函数)
2. [TopN问题](#topn问题)
3. [行转列列转行](#行转列列转行)
4. [连续问题](#连续问题)
5. [分组TopN](#分组topn)

---

## 窗口函数

### 先看个真实场景：电商排行榜

**业务痛点**：

```
真实案例：运营需要查看"商品销售排行榜"

需求1：查看销售额Top10的商品（全局Top10）
需求2：查看每个品类销售额Top3的商品（分组Top3）
需求3：处理并列情况（多个商品销售额相同）

如果没有窗口函数：
❌ 需要自连接，性能差
❌ 需要子查询，代码复杂
❌ 难以处理并列情况

有了窗口函数：
✅ 代码简洁，易读易维护
✅ 性能好，数据库自动优化
✅ 支持多种排名方式（连续、跳跃、密集）

我在上家公司做数仓时，几乎每个报表都会用到窗口函数，
这是大数据面试的硬门槛，必须熟练掌握！
```

### 基本语法

```sql
窗口函数 OVER (
    [PARTITION BY 分组列]  -- 分组（可选）
    [ORDER BY 排序列]      -- 排序（可选）
    [窗口帧]               -- 窗口范围（可选）
)

-- 通俗解释：
-- PARTITION BY：类似GROUP BY，把数据分成多组
-- ORDER BY：每组内按某列排序
-- 窗口帧：控制计算范围（当前行、前N行、后N行等）
```

### 排名函数（面试必考）⭐⭐⭐⭐⭐

**真实案例：员工薪资排名**

```sql
-- 场景：公司员工表，需要按薪资排名
-- 面试必问：ROW_NUMBER、RANK、DENSE_RANK的区别？

-- 表结构
CREATE TABLE employees (
    employee_id     BIGINT,
    employee_name   VARCHAR(50),
    department      VARCHAR(50),
    salary          DECIMAL(10,2),
    hire_date       DATE
);

-- 测试数据
INSERT INTO employees VALUES
(1, '张三', '技术部', 20000, '2020-01-01'),
(2, '李四', '技术部', 20000, '2020-02-01'),
(3, '王五', '技术部', 18000, '2020-03-01'),
(4, '赵六', '技术部', 18000, '2020-04-01'),
(5, '钱七', '销售部', 19000, '2020-05-01'),
(6, '孙八', '销售部', 17000, '2020-06-01'),
(7, '周九', '销售部', 17000, '2020-07-01'),
(8, '吴十', '销售部', 15000, '2020-08-01');
```

**1. ROW_NUMBER - 连续排名（最常用）**

```sql
-- 场景：取薪资前3名员工（不考虑并列）
-- 特点：相同薪资排名也不同（连续：1,2,3,4...）

SELECT
    employee_name,
    department,
    salary,
    ROW_NUMBER() OVER (ORDER BY salary DESC) as rank_num
FROM employees;

-- 结果：
employee_name | department | salary | rank_num
-------------|-----------|--------|----------
张三         | 技术部    | 20000  |    1
李四         | 技术部    | 20000  |    2
王五         | 技术部    | 18000  |    3
赵六         | 技术部    | 18000  |    4

-- 业务场景：取Top3员工（只取前3名，第4名不要）
SELECT * FROM (
    SELECT
        employee_name,
        salary,
        ROW_NUMBER() OVER (ORDER BY salary DESC) as rank_num
    FROM employees
) t
WHERE rank_num <= 3;

-- 结果：
employee_name | salary | rank_num
-------------|--------|----------
张三         | 20000  |    1
李四         | 20000  |    2
王五         | 18000  |    3

-- 注意：赵六（18000）和钱七（19000）薪资相同，
-- 但钱七的排名是3，赵六的排名是4（ROW_NUMBER不考虑并列）
```

**2. RANK - 跳跃排名**

```sql
-- 场景：奥运奖牌榜排名（相同金牌数，排名相同，下个排名跳跃）
-- 特点：相同值排名相同，下个排名跳跃（1,1,3,4...）

SELECT
    employee_name,
    salary,
    RANK() OVER (ORDER BY salary DESC) as rank_num
FROM employees;

-- 结果：
employee_name | salary | rank_num
-------------|--------|----------
张三         | 20000  |    1
李四         | 20000  |    1  ← 相同薪资，排名相同
王五         | 19000  |    3  ← 跳过了2
赵六         | 18000  |    4
钱七         | 18000  |    4
孙八         | 17000  |    6  ← 跳过了5

-- 业务场景：薪资排名（并列情况）
-- 问题：如果只取前3名，会返回5个人（因为第3名有2个人）
SELECT * FROM (
    SELECT
        employee_name,
        salary,
        RANK() OVER (ORDER BY salary DESC) as rank_num
    FROM employees
) t
WHERE rank_num <= 3;

-- 结果：
employee_name | salary | rank_num
-------------|--------|----------
张三         | 20000  |    1
李四         | 20000  |    1
王五         | 19000  |    3
赵六         | 18000  |    3  ← 注意：这里返回了4个人
钱七         | 18000  |    3

-- 说明：因为第3名有2个人（王五、赵六、钱七都是第3名）
-- 所以用RANK()取Top3，可能会返回超过3个人
```

**3. DENSE_RANK - 密集排名（推荐用于TopN）**

```sql
-- 场景：取TopN商品，并列情况（多个商品销售额相同）
-- 特点：相同值排名相同，下个排名连续（1,1,2,3...）

SELECT
    employee_name,
    salary,
    DENSE_RANK() OVER (ORDER BY salary DESC) as rank_num
FROM employees;

-- 结果：
employee_name | salary | rank_num
-------------|--------|----------
张三         | 20000  |    1
李四         | 20000  |    1  ← 相同薪资，排名相同
王五         | 19000  |    2  ← 连续（不跳过2）
赵六         | 18000  |    3  ← 连续
钱七         | 18000  |    3
孙八         | 17000  |    4

-- 业务场景：取Top3薪资（推荐用DENSE_RANK）
SELECT * FROM (
    SELECT
        employee_name,
        salary,
        DENSE_RANK() OVER (ORDER BY salary DESC) as rank_num
    FROM employees
) t
WHERE rank_num <= 3;

-- 结果：
employee_name | salary | rank_num
-------------|--------|----------
张三         | 20000  |    1
李四         | 20000  |    1
王五         | 19000  |    2
赵六         | 18000  |    3
钱七         | 18000  |    3

-- 说明：DENSE_RANK更符合业务逻辑
-- 第1名：张三、李四（20000）
-- 第2名：王五（19000）
-- 第3名：赵六、钱七（18000）
-- 这样取Top3，包含所有并列第3名的员工
```

**4. NTILE - 分桶排名**

```sql
-- 场景：将员工按薪资平均分成4组（用于薪资分层、ABCD评级）
-- 特点：将结果均匀分配到N个桶

SELECT
    employee_name,
    salary,
    NTILE(4) OVER (ORDER BY salary DESC) as salary_level
FROM employees;

-- 结果：
employee_name | salary | salary_level
-------------|--------|-------------
张三         | 20000  |      1  ← 前25%（高薪）
李四         | 20000  |      1
王五         | 19000  |      2
赵六         | 18000  |      2
钱七         | 18000  |      3
孙八         | 17000  |      3
周九         | 17000  |      4
吴十         | 15000  |      4  ← 后25%（低薪）

-- 业务场景：员工薪资分层
-- 第1档（Level 1）：薪资前25% → 发放年终奖200%
-- 第2档（Level 2）：薪资25%-50% → 发放年终奖150%
-- 第3档（Level 3）：薪资50%-75% → 发放年终奖100%
-- 第4档（Level 4）：薪资后25% → 发放年终奖50%

SELECT
    employee_name,
    salary,
    NTILE(4) OVER (ORDER BY salary DESC) as salary_level,
    CASE NTILE(4) OVER (ORDER BY salary DESC)
        WHEN 1 THEN '200%'
        WHEN 2 THEN '150%'
        WHEN 3 THEN '100%'
        WHEN 4 THEN '50%'
    END AS bonus_rate
FROM employees;
```

**三种排名函数对比（面试必答）**：

| 函数 | 相同值排名 | 下一个排名 | 适用场景 |
|------|----------|----------|---------|
| **ROW_NUMBER** | 不同（连续） | 连续（1,2,3,4） | 取TopN（不考虑并列） |
| **RANK** | 相同 | 跳跃（1,1,3,4） | 奥运奖牌榜 |
| **DENSE_RANK** | 相同 | 连续（1,1,2,3） | 取TopN（考虑并列）⭐推荐 |
| **NTILE** | - | - | 分层分析（ABCD评级） |

**面试高频问题：什么时候用哪个排名函数？**

```
✅ 正确回答：

"ROW_NUMBER：用于取TopN，不考虑并列
场景：取薪资前3名员工，第3名只有1个人
代码：WHERE row_num <= 3

RANK：用于奥运奖牌榜排名
场景：金牌相同，排名相同，下个排名跳跃
特点：可能出现1,1,3,4（没有第2名）

DENSE_RANK：用于取TopN，考虑并列（推荐）
场景：取销售额Top10商品，并列第10名都要
代码：WHERE dense_rank <= 10
优点：不会遗漏数据

NTILE：用于分层分析
场景：用户分层（高价值、中价值、低价值）
代码：NTILE(3) → 3个等级

实战经验：
我在上家公司做商品排行榜时，用的是DENSE_RANK，
因为商品销售额可能相同，并列第10名的商品都要显示出来。
如果用ROW_NUMBER，可能会遗漏一些销售额相同的商品。"
```

**NTILE - 分桶排名**

```sql
-- 将结果均匀分配到N个桶
SELECT
    employee_name,
    salary,
    NTILE(4) OVER (ORDER BY salary DESC) as quartile
FROM employees;

结果：
employee_name | salary | quartile
-------------|--------|----------
张三         | 20000  |    1
李四         | 19000  |    1
王五         | 18000  |    2
赵六         | 17000  |    2
钱七         | 16000  |    3
孙八         | 15000  |    3
周九         | 14000  |    4
吴十         | 13000  |    4
```

### 分组排名

```sql
-- 每个部门内按薪资排名
SELECT
    department,
    employee_name,
    salary,
    ROW_NUMBER() OVER (
        PARTITION BY department
        ORDER BY salary DESC
    ) as dept_rank
FROM employees;

结果：
department | employee_name | salary | dept_rank
----------|-------------|--------|----------
技术部     | 张三         | 20000  |    1
技术部     | 李四         | 18000  |    2
技术部     | 王五         | 15000  |    3
销售部     | 赵六         | 19000  |    1
销售部     | 钱七         | 17000  |    2
```

### 聚合窗口函数

```sql
-- 累计求和
SELECT
    order_date,
    amount,
    SUM(amount) OVER (
        ORDER BY order_date
        ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW
    ) as running_total
FROM orders;

结果：
order_date | amount | running_total
----------|--------|--------------
2024-01-01| 1000   |     1000
2024-01-02| 2000   |     3000
2024-01-03| 1500   |     4500
2024-01-04| 3000   |     7500

-- 移动平均（3天）
SELECT
    order_date,
    amount,
    AVG(amount) OVER (
        ORDER BY order_date
        ROWS BETWEEN 2 PRECEDING AND CURRENT ROW
    ) as moving_avg_3d
FROM orders;
```

### 窗口帧

```sql
-- ROWS BETWEEN
-- 从第一行到当前行
ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW

-- 前N行到当前行
ROWS BETWEEN 2 PRECEDING AND CURRENT ROW

-- 当前行到后N行
ROWS BETWEEN CURRENT ROW AND 2 FOLLOWING

-- 前N行到后N行
ROWS BETWEEN 2 PRECEDING AND 2 FOLLOWING

-- 整个分区
ROWS BETWEEN UNBOUNDED PRECEDING AND UNBOUNDED FOLLOWING
```

---

## TopN问题

### 全局TopN

```sql
-- 取前10名
SELECT
    employee_name,
    salary
FROM (
    SELECT
        employee_name,
        salary,
        ROW_NUMBER() OVER (ORDER BY salary DESC) as rn
    FROM employees
) t
WHERE rn <= 10;

-- 或者使用LIMIT（MySQL）
SELECT employee_name, salary
FROM employees
ORDER BY salary DESC
LIMIT 10;
```

### 分组TopN

```sql
-- 每个部门薪资前3名
SELECT
    department,
    employee_name,
    salary
FROM (
    SELECT
        department,
        employee_name,
        salary,
        ROW_NUMBER() OVER (
            PARTITION BY department
            ORDER BY salary DESC
        ) as rn
    FROM employees
) t
WHERE rn <= 3;

结果：
department | employee_name | salary
----------|-------------|--------
技术部     | 张三         | 20000
技术部     | 李四         | 18000
技术部     | 王五         | 15000
销售部     | 赵六         | 19000
销售部     | 钱七         | 17000
销售部     | 孙八         | 16000
```

### TopN with ties

```sql
-- 处理并列情况（使用DENSE_RANK）
SELECT
    department,
    employee_name,
    salary
FROM (
    SELECT
        department,
        employee_name,
        salary,
        DENSE_RANK() OVER (
            PARTITION BY department
            ORDER BY salary DESC
        ) as rn
    FROM employees
) t
WHERE rn <= 3;
```

### 动态TopN

```sql
-- 每月销售额Top3商品
WITH monthly_sales AS (
    SELECT
        DATE_FORMAT(order_time, '%Y-%m') AS month,
        product_id,
        SUM(amount) AS sales_amount
    FROM orders
    GROUP BY DATE_FORMAT(order_time, '%Y-%m'), product_id
),
ranked_sales AS (
    SELECT
        month,
        product_id,
        sales_amount,
        ROW_NUMBER() OVER (
            PARTITION BY DATE_FORMAT(order_time, '%Y-%m')
            ORDER BY SUM(amount) DESC
        ) as rn
    FROM orders
    GROUP BY DATE_FORMAT(order_time, '%Y-%m'), product_id
)
SELECT
    month,
    product_id,
    sales_amount
FROM ranked_sales
WHERE rn <= 3;
```

---

## 行转列列转行

### 行转列

**场景**：多个行记录转为一个列

```sql
-- 原始数据
student | subject | score
--------|---------|-------
张三    | 数学    | 90
张三    | 语文    | 85
张三    | 英语    | 88

-- 目标
student | 数学 | 语文 | 英语
--------|------|------|------
张三    | 90   | 85   | 88

-- 方法1：CASE WHEN
SELECT
    student,
    MAX(CASE WHEN subject = '数学' THEN score END) AS 数学,
    MAX(CASE WHEN subject = '语文' THEN score END) AS 语文,
    MAX(CASE WHEN subject = '英语' THEN score END) AS 英语
FROM scores
GROUP BY student;

-- 方法2：自连接
SELECT
    s1.student,
    s1.score AS 数学,
    s2.score AS 语文,
    s3.score AS 英语
FROM scores s1
LEFT JOIN scores s2 ON s1.student = s2.student AND s2.subject = '语文'
LEFT JOIN scores s3 ON s1.student = s3.student AND s3.subject = '英语'
WHERE s1.subject = '数学';
```

### 列转行

**场景**：一个列的多个值转为多行

```sql
-- 原始数据
student | 数学 | 语文 | 英语
--------|------|------|------
张三    | 90   | 85   | 88

-- 目标
student | subject | score
--------|---------|-------
张三    | 数学    | 90
张三    | 语文    | 85
张三    | 英语    | 88

-- 方法1：UNION ALL
SELECT student, '数学' AS subject, 数学 AS score FROM scores
UNION ALL
SELECT student, '语文' AS subject, 语文 AS score FROM scores
UNION ALL
SELECT student, '英语' AS subject, 英语 AS score FROM scores;

-- 方法2：CROSS APPLY/LATERAL VIEW
SELECT
    student,
    subject,
    score
FROM scores,
UNION ALL (
    SELECT '数学', 数学 FROM scores
    WHERE 数学 IS NOT NULL
) AS sub(subject, score);
```

### 多列转行

```sql
-- 原始数据
year | q1 | q2 | q3 | q4
-----|----|----|----|----
2024 | 100| 150| 200| 250

-- 目标
year | quarter | amount
-----|--------|-------
2024 | q1      | 100
2024 | q2      | 150
2024 | q3      | 200
2024 | q4      | 250

-- 实现
SELECT
    year,
    quarter,
    amount
FROM sales
UNPIVOT (
    amount FOR quarter IN (q1, q2, q3, q4)
);
```

### 动态行列转换

```sql
-- 动态行转列（使用存储过程）
SET @sql = NULL;

SELECT
    GROUP_CONCAT(
        DISTINCT
        CONCAT(
            'MAX(CASE WHEN subject = ''',
            subject,
            ''' THEN score END) AS ',
            subject
        )
    ) INTO @sql
FROM scores;

SET @sql = CONCAT(
    'SELECT student, ',
    @sql,
    ' FROM scores GROUP BY student'
);

PREPARE stmt FROM @sql;
EXECUTE stmt;
DEALLOCATE PREPARE stmt;
```

---

## 连续问题

### 连续N天登录

```sql
-- 连续3天登录的用户
WITH ranked_logins AS (
    SELECT
        user_id,
        login_date,
        DATE_SUB(login_date, ROW_NUMBER() OVER (
            PARTITION BY user_id
            ORDER BY login_date
        )) AS expected_date
    FROM user_logins
),
consecutive_users AS (
    SELECT
        user_id,
        COUNT(*) AS consecutive_days
    FROM ranked_logins
    WHERE login_date = expected_date
    GROUP BY user_id
    HAVING COUNT(*) >= 3
)
SELECT * FROM consecutive_users;
```

### 连续增长

```sql
-- 连续3天增长的用户
WITH daily_growth AS (
    SELECT
        user_id,
        date,
        amount,
        LAG(amount) OVER (
            PARTITION BY user_id
            ORDER BY date
        ) AS prev_amount
    FROM daily_sales
),
growth_flag AS (
    SELECT
        user_id,
        date,
        CASE
            WHEN amount > prev_amount THEN 1
            ELSE 0
        END AS is_growth
    FROM daily_growth
),
consecutive_growth AS (
    SELECT
        user_id,
        SUM(is_growth) OVER (
            PARTITION BY user_id
            ORDER BY date
            ROWS BETWEEN 2 PRECEDING AND CURRENT ROW
        ) AS consecutive_growth_days
    FROM growth_flag
)
SELECT DISTINCT
    user_id
FROM consecutive_growth
WHERE consecutive_growth_days >= 3;
```

### 连续出现N次

```sql
-- 连续出现3次失败
WITH failure_rank AS (
    SELECT
        user_id,
        event_time,
        ROW_NUMBER() OVER (
            PARTITION BY user_id
            ORDER BY event_time
        ) AS rn,
        event_type
    FROM events
    WHERE event_type = 'failure'
),
consecutive_failures AS (
    SELECT
        user_id,
        event_time,
        ROW_NUMBER() OVER (
            PARTITION BY user_id
            ORDER BY event_time
        ) - rn AS grp
    FROM failure_rank
)
SELECT
    user_id,
    COUNT(*) AS consecutive_failures
FROM consecutive_failures
GROUP BY user_id, grp
HAVING COUNT(*) >= 3;
```

---

## 分组TopN

### 每组TopN（推荐使用窗口函数）

```sql
-- 每个部门Top3员工
WITH ranked_employees AS (
    SELECT
        department,
        employee_name,
        salary,
        ROW_NUMBER() OVER (
            PARTITION BY department
            ORDER BY salary DESC
        ) as rn
    FROM employees
)
SELECT
    department,
    employee_name,
    salary
FROM ranked_employees
WHERE rn <= 3;
```

### 多级TopN

```sql
-- 先按部门分组，再按岗位分组
WITH ranked_employees AS (
    SELECT
        department,
        position,
        employee_name,
        salary,
        ROW_NUMBER() OVER (
            PARTITION BY department, position
            ORDER BY salary DESC
        ) as rn
    FROM employees
)
SELECT
    department,
    position,
    employee_name,
    salary
FROM ranked_employees
WHERE rn <= 3;
```

### TopN with Tie

```sql
-- 处理并列，可能返回超过N条记录
WITH ranked_employees AS (
    SELECT
        department,
        employee_name,
        salary,
        DENSE_RANK() OVER (
            PARTITION BY department
            ORDER BY salary DESC
        ) as rn
    FROM employees
)
SELECT
    department,
    employee_name,
    salary
FROM ranked_employees
WHERE rn <= 3;
```

### TopN with Category

```sql
-- 每个品类销售额Top3的商品
WITH ranked_products AS (
    SELECT
        category,
        product_name,
        sales_amount,
        ROW_NUMBER() OVER (
            PARTITION BY category
            ORDER BY sales_amount DESC
        ) as rn
    FROM product_sales
)
SELECT
    category,
    product_name,
    sales_amount
FROM ranked_products
WHERE rn <= 3;
```

---

## 实战场景

### 累计求和到当前月

```sql
-- 每月的累计销售额
SELECT
    year,
    month,
    sales_amount,
    SUM(sales_amount) OVER (
        ORDER BY year, month
        ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW
    ) as cumulative_amount
FROM monthly_sales
ORDER BY year, month;
```

### 环比增长率

```sql
-- 计算环比增长率
WITH monthly_sales AS (
    SELECT
        year,
        month,
        SUM(amount) AS sales_amount
    FROM orders
    GROUP BY year, month
),
lag_sales AS (
    SELECT
        year,
        month,
        sales_amount,
        LAG(sales_amount) OVER (
            ORDER BY year, month
        ) AS prev_amount
    FROM monthly_sales
)
SELECT
    year,
    month,
    sales_amount,
    prev_amount,
    (sales_amount - prev_amount) * 100.0 / prev_amount AS growth_rate
FROM lag_sales;
```

### 同比去年同期

```sql
-- 同比去年同期
SELECT
    year,
    month,
    sales_amount,
    LAG(sales_amount, 12) OVER (
        ORDER BY year, month
    ) AS same_period_last_year,
    sales_amount - LAG(sales_amount, 12) OVER (
        ORDER BY year, month
    ) AS yoy_growth
FROM monthly_sales;
```

### 行转列实战

```sql
-- 学生成绩表
-- 行转列：每个学生一行，多科目多列
SELECT
    student_id,
    student_name,
    MAX(CASE WHEN subject = '数学' THEN score END) AS 数学,
    MAX(CASE WHEN subject = '语文' THEN score END) AS 语文,
    MAX(CASE WHEN subject = '英语' THEN score END) AS 英语,
    MAX(CASE WHEN subject = '物理' THEN score END) AS 物理,
    MAX(CASE WHEN subject = '化学' THEN score END) AS 化学,
    AVG(score) AS 平均分,
    MAX(score) AS 最高分,
    MIN(score) AS 最低分
FROM student_scores
GROUP BY student_id, student_name;
```

---

## 总结

### 窗口函数要点

```
排名函数：
├── ROW_NUMBER：连续
├── RANK：跳跃
├── DENSE_RANK：密集
└── NTILE：分桶

聚合窗口：
├── SUM、AVG、MAX、MIN
├── COUNT
└── 窗口帧控制
```

### TopN要点

```
全局TopN：
└── ROW_NUMBER() + WHERE rn <= N

分组TopN：
└── PARTITION BY + ROW_NUMBER()

处理并列：
└── DENSE_RANK代替ROW_NUMBER
```

### 行列转换要点

```
行转列：
├── CASE WHEN聚合
├── 自连接
└── 条件聚合

列转行：
├── UNION ALL
├── UNPIVOT
└── LATERAL VIEW
```

### 连续问题要点

```
连续N天：
├── ROW_NUMBER() - 日期差
├── 日期连续性判断
└── GROUP BY grp
```

SQL是大数据面试的**硬门槛**，必须熟练掌握！
