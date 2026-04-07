# SQL编写指南与最佳实践

## 目录
1. [SQL基础规范](#sql基础规范)
2. [SELECT查询](#select查询)
3. [连接查询](#连接查询)
4. [聚合与分组](#聚合与分组)
5. [子查询](#子查询)
6. [数据操作](#数据操作)
7. [表结构设计](#表结构设计)
8. [索引设计](#索引设计)
9. [查询优化](#查询优化)
10. [复杂查询](#复杂查询)
11. [存储过程与函数](#存储过程与函数)
12. [性能调优](#性能调优)
13. [常见错误与陷阱](#常见错误与陷阱)
14. [实战案例](#实战案例)

---

## SQL基础规范

### 1.1 命名规范

**表名命名**：
```sql
-- ✅ 好的命名
user_order          -- 蛇形命名（小写+下划线）
order_detail
user_login_history

-- ❌ 避免的命名
UserOrder           -- 大写开头
userOrder           -- 驼峰命名
user-order          -- 使用连字符
user@order          -- 特殊字符
```

**字段名命名**：
```sql
-- ✅ 好的命名
id                  -- 主键
user_id             -- 外键
username            -- 用户名
created_at          -- 创建时间
updated_at          -- 更新时间
is_active           -- 布尔值用is_前缀

-- ❌ 避免的命名
name                -- 太通用，用username
time                -- 不明确，用created_at
flag                -- 含义模糊，用is_active
```

**索引命名**：
```sql
-- 普通索引
idx_table_column

-- 唯一索引
uk_table_column

-- 全文索引
ft_table_column

-- 示例
idx_users_email
idx_orders_user_id_created
uk_users_username
ft_articles_content
```

### 1.2 编码风格

**大小写规范**：
```sql
-- SQL关键字大写，表名、字段名小写
SELECT id, username, email
FROM users
WHERE status = 'active';

-- 函数名大写
SELECT COUNT(*), MAX(created_at)
FROM users;

-- 字符串用单引号
SELECT * FROM users WHERE name = 'Tom';
```

**缩进与格式**：
```sql
-- 多列查询对齐
SELECT
    id,
    username,
    email,
    created_at
FROM users
WHERE status = 'active'
ORDER BY created_at DESC;

-- JOIN查询格式化
SELECT
    u.id,
    u.username,
    o.order_number,
    o.total_amount
FROM users u
INNER JOIN orders o ON u.id = o.user_id
WHERE u.status = 'active'
ORDER BY o.created_at DESC;
```

### 1.3 注释规范

```sql
-- 单行注释：说明查询目的
SELECT * FROM users WHERE status = 'active';  -- 查询活跃用户

/*
 多行注释：
 说明复杂的业务逻辑
 或特殊的处理方式
*/
SELECT
    u.username,
    COUNT(o.id) as order_count  -- 订单数量
FROM users u
LEFT JOIN orders o ON u.id = o.user_id
GROUP BY u.id, u.username;
```

---

## SELECT查询

### 2.1 基础查询

**指定列查询**：
```sql
-- ✅ 好：只查询需要的列
SELECT id, username, email FROM users;

-- ❌ 差：使用SELECT *
SELECT * FROM users;  -- 性能差，不明确
```

**去重查询**：
```sql
-- 查询不重复的值
SELECT DISTINCT status FROM users;

-- 查询多个列的组合去重
SELECT DISTINCT user_id, product_id FROM orders;
```

**条件查询**：
```sql
-- 比较运算符
SELECT * FROM users WHERE age > 18;
SELECT * FROM users WHERE age >= 18;
SELECT * FROM users WHERE age != 18;
SELECT * FROM users WHERE age <> 18;  -- 和 != 相同

-- 逻辑运算符
SELECT * FROM users WHERE age > 18 AND age < 60;
SELECT * FROM users WHERE status = 'active' OR status = 'pending';
SELECT * FROM users WHERE NOT (status = 'deleted');

-- 范围查询
SELECT * FROM users WHERE age BETWEEN 18 AND 60;
SELECT * FROM users WHERE age IN (18, 25, 30);

-- 空值判断
SELECT * FROM users WHERE email IS NULL;
SELECT * FROM users WHERE email IS NOT NULL;

-- 模糊查询
SELECT * FROM users WHERE username LIKE 'Tom%';      -- Tom开头
SELECT * FROM users WHERE username LIKE '%Tom%';     -- 包含Tom
SELECT * FROM users WHERE username LIKE '_om';       -- _表示任意单个字符
SELECT * FROM users WHERE username REGEXP '^Tom.*';  -- 正则表达式
```

### 2.2 排序查询

```sql
-- 升序（默认）
SELECT * FROM users ORDER BY created_at;

-- 降序
SELECT * FROM users ORDER BY created_at DESC;

-- 多列排序
SELECT * FROM users
ORDER BY status ASC, created_at DESC;  -- 状态升序，时间降序

-- 按表达式排序
SELECT
    username,
    (SELECT COUNT(*) FROM orders WHERE user_id = users.id) as order_count
FROM users
ORDER BY order_count DESC;

-- 按字段位置排序（不推荐）
SELECT username, email, age FROM users
ORDER BY 3 DESC;  -- 按第3列（age）降序
```

### 2.3 分页查询

```sql
-- LIMIT分页
SELECT * FROM users LIMIT 10;           -- 前10条
SELECT * FROM users LIMIT 10 OFFSET 20;  -- 从第21条开始的10条

-- 分页公式（每页pageSize条，第pageNo页）
SELECT * FROM users
LIMIT pageSize
OFFSET (pageNo - 1) * pageSize;

-- 使用子查询优化深分页
SELECT * FROM users
WHERE id >= (
    SELECT id FROM users
    ORDER BY id
    LIMIT 1 OFFSET 10000
)
ORDER BY id
LIMIT 20;
```

### 2.4 别名的使用

```sql
-- 列别名
SELECT
    username AS user_name,
    email AS user_email,
    COUNT(*) as order_count
FROM users u
JOIN orders o ON u.id = o.user_id
GROUP BY u.id, u.username, u.email;

-- 表别名
SELECT
    u.username,
    o.order_number,
    p.product_name
FROM users u
INNER JOIN orders o ON u.id = o.user_id
INNER JOIN products p ON o.product_id = p.id;
```

---

## 连接查询

### 3.1 INNER JOIN（内连接）

```sql
-- 基本语法
SELECT
    u.username,
    o.order_number
FROM users u
INNER JOIN orders o ON u.id = o.user_id;

-- 只返回两个表中匹配的行
-- 没有订单的用户不会出现在结果中
```

### 3.2 LEFT JOIN（左连接）

```sql
-- 返回左表所有行，右表没有匹配的则为NULL
SELECT
    u.username,
    o.order_number
FROM users u
LEFT JOIN orders o ON u.id = o.user_id;

-- 查询没有订单的用户
SELECT
    u.username
FROM users u
LEFT JOIN orders o ON u.id = o.user_id
WHERE o.id IS NULL;
```

### 3.3 RIGHT JOIN（右连接）

```sql
-- 返回右表所有行，左表没有匹配的则为NULL
SELECT
    u.username,
    o.order_number
FROM users u
RIGHT JOIN orders o ON u.id = o.user_id;
```

### 3.4 FULL OUTER JOIN（全连接）

```sql
-- 返回左右表所有行
-- MySQL不支持FULL OUTER JOIN，用UNION模拟
SELECT
    u.username,
    o.order_number
FROM users u
LEFT JOIN orders o ON u.id = o.user_id

UNION

SELECT
    u.username,
    o.order_number
FROM users u
RIGHT JOIN orders o ON u.id = o.user_id;
```

### 3.5 CROSS JOIN（交叉连接）

```sql
-- 笛卡尔积：返回两个表的所有组合
SELECT
    u.username,
    p.product_name
FROM users u
CROSS JOIN products p;

-- 通常用于生成所有组合的数据
```

### 3.6 SELF JOIN（自连接）

```sql
-- 查询员工的上级
SELECT
    e.name AS employee,
    m.name AS manager
FROM employees e
LEFT JOIN employees m ON e.manager_id = m.id;

-- 查询相同数据类型的记录
SELECT
    a.id,
    a.username,
    b.id AS duplicate_id,
    b.username AS duplicate_username
FROM users a
INNER JOIN users b ON a.email = b.email AND a.id < b.id;
```

### 3.7 多表连接

```sql
-- 三个表连接
SELECT
    u.username,
    o.order_number,
    p.product_name,
    od.quantity
FROM users u
INNER JOIN orders o ON u.id = o.user_id
INNER JOIN order_details od ON o.id = od.order_id
INNER JOIN products p ON od.product_id = p.id
WHERE u.status = 'active'
ORDER BY o.created_at DESC;

-- 多表连接的最佳实践
-- 1. 小表驱动大表
-- 2. 连接条件要有索引
-- 3. 只查询需要的字段
-- 4. 使用表别名简化代码
```

---

## 聚合与分组

### 4.1 聚合函数

```sql
-- COUNT：计数
SELECT COUNT(*) FROM users;              -- 所有行数
SELECT COUNT(email) FROM users;         -- email不为NULL的行数
SELECT COUNT(DISTINCT email) FROM users; -- 去重计数

-- SUM：求和
SELECT SUM(amount) FROM orders;
SELECT SUM(DISTINCT amount) FROM orders;  -- 去重求和

-- AVG：平均值
SELECT AVG(price) FROM products;
SELECT ROUND(AVG(price), 2) FROM products;  -- 保留2位小数

-- MAX/MIN：最大值/最小值
SELECT MAX(created_at) FROM users;
SELECT MIN(price) FROM products;

-- GROUP_CONCAT（MySQL特有）
SELECT
    user_id,
    GROUP_CONCAT(product_name) AS products
FROM order_details
GROUP BY user_id;

-- 字符串拼接
SELECT
    user_id,
    GROUP_CONCAT(product_name ORDER BY product_name SEPARATOR ', ') AS products
FROM order_details
GROUP BY user_id;
```

### 4.2 GROUP BY分组

```sql
-- 单列分组
SELECT status, COUNT(*) as count
FROM users
GROUP BY status;

-- 多列分组
SELECT
    status,
    age,
    COUNT(*) as count
FROM users
GROUP BY status, age
ORDER BY count DESC;

-- 分组后的条件过滤（HAVING）
SELECT
    user_id,
    COUNT(*) as order_count
FROM orders
WHERE created_at >= '2024-01-01'  -- 分组前过滤
GROUP BY user_id
HAVING COUNT(*) > 5                -- 分组后过滤
ORDER BY order_count DESC;

-- GROUP BY使用原则
-- 1. SELECT中的非聚合列必须出现在GROUP BY中
-- 2. WHERE在GROUP BY前过滤，HAVING在GROUP BY后过滤
-- 3. 优先使用WHERE过滤（性能更好）
```

### 4.3 ROLLUP和CUBE

```sql
-- ROLLUP：生成小计和总计
SELECT
    department,
    role,
    COUNT(*) as employee_count,
    SUM(salary) as total_salary
FROM employees
GROUP BY ROLLUP (department, role);

-- 等价于
GROUP BY department, role
UNION ALL
GROUP BY department
UNION ALL
GROUP BY ();

-- CUBE：生成所有组合的小计
SELECT
    department,
    role,
    location,
    COUNT(*) as employee_count
FROM employees
GROUP BY CUBE (department, role, location);
```

---

## 子查询

### 5.1 标量子查询

```sql
-- 返回单行单列的子查询
SELECT
    username,
    (SELECT COUNT(*) FROM orders WHERE user_id = u.id) as order_count
FROM users u;

-- WHERE条件中的标量子查询
SELECT * FROM users
WHERE id = (SELECT user_id FROM orders ORDER BY amount DESC LIMIT 1);
```

### 5.2 列表子查询

```sql
-- 返回单列多行的子查询
SELECT * FROM users
WHERE id IN (SELECT DISTINCT user_id FROM orders);

-- NOT IN
SELECT * FROM users
WHERE id NOT IN (SELECT user_id FROM orders WHERE status = 'cancelled');
```

### 5.3 行子查询

```sql
-- 返回多列的子查询
SELECT * FROM users
WHERE (username, email) = (
    SELECT username, email FROM users WHERE id = 1
);
```

### 5.4 表子查询（FROM子句）

```sql
-- 子查询作为临时表
SELECT
    temp.username,
    temp.order_count
FROM (
    SELECT
        u.username,
        COUNT(o.id) as order_count
    FROM users u
    LEFT JOIN orders o ON u.id = o.user_id
    GROUP BY u.id, u.username
) temp
WHERE temp.order_count > 5;
```

### 5.5 相关子查询

```sql
-- 子查询引用外部查询的列
SELECT
    username,
    email,
    (SELECT COUNT(*) FROM orders WHERE user_id = u.id) as order_count
FROM users u;

-- EXISTS相关子查询
SELECT * FROM users u
WHERE EXISTS (
    SELECT 1 FROM orders o
    WHERE o.user_id = u.id
    AND o.amount > 1000
);

-- NOT EXISTS
SELECT * FROM users u
WHERE NOT EXISTS (
    SELECT 1 FROM orders o
    WHERE o.user_id = u.id
);
```

### 5.6 子查询优化

```sql
-- ❌ 避免使用IN子查询（可能性能差）
SELECT * FROM users
WHERE id IN (SELECT user_id FROM orders WHERE amount > 1000);

-- ✅ 改用JOIN
SELECT DISTINCT u.*
FROM users u
INNER JOIN orders o ON u.id = o.user_id
WHERE o.amount > 1000;

-- ❌ 避免使用NOT IN（NULL值问题）
SELECT * FROM users
WHERE id NOT IN (SELECT user_id FROM orders);

-- ✅ 改用NOT EXISTS
SELECT * FROM users u
WHERE NOT EXISTS (
    SELECT 1 FROM orders o
    WHERE o.user_id = u.id
);

-- ❌ 避免在SELECT中使用相关子查询
SELECT
    u.username,
    (SELECT COUNT(*) FROM orders WHERE user_id = u.id) as order_count
FROM users u;

-- ✅ 改用JOIN
SELECT
    u.username,
    COUNT(o.id) as order_count
FROM users u
LEFT JOIN orders o ON u.id = o.user_id
GROUP BY u.id, u.username;
```

---

## 数据操作

### 6.1 INSERT操作

```sql
-- 插入完整行
INSERT INTO users (id, username, email, age, created_at)
VALUES (1, 'Tom', 'tom@example.com', 25, NOW());

-- 插入部分列（其他列使用默认值）
INSERT INTO users (username, email)
VALUES ('Jerry', 'jerry@example.com');

-- 插入多行
INSERT INTO users (username, email, age)
VALUES
    ('Alice', 'alice@example.com', 30),
    ('Bob', 'bob@example.com', 28),
    ('Charlie', 'charlie@example.com', 35);

-- 从查询结果插入
INSERT INTO users_archive
SELECT * FROM users
WHERE created_at < '2023-01-01';

-- INSERT ... ON DUPLICATE KEY UPDATE（MySQL）
INSERT INTO users (id, username, email)
VALUES (1, 'Tom', 'newemail@example.com')
ON DUPLICATE KEY UPDATE
    email = VALUES(email),
    updated_at = NOW();
```

### 6.2 UPDATE操作

```sql
-- 更新单列
UPDATE users SET email = 'newemail@example.com' WHERE id = 1;

-- 更新多列
UPDATE users
SET
    email = 'newemail@example.com',
    age = 26,
    updated_at = NOW()
WHERE id = 1;

-- 基于另一个表更新
UPDATE users u
SET order_count = (
    SELECT COUNT(*)
    FROM orders o
    WHERE o.user_id = u.id
);

-- UPDATE + JOIN
UPDATE users u
INNER JOIN user_stats s ON u.id = s.user_id
SET u.login_count = s.login_count,
    u.last_login_at = s.last_login_at;
```

### 6.3 DELETE操作

```sql
-- 删除指定行
DELETE FROM users WHERE id = 1;

-- 基于条件删除
DELETE FROM users WHERE status = 'deleted' AND created_at < '2023-01-01';

-- 基于另一个表删除
DELETE FROM orders
WHERE user_id IN (SELECT id FROM users WHERE status = 'deleted');

-- 删除所有数据（保留表结构）
DELETE FROM users;
-- 或
TRUNCATE TABLE users;  -- 更快，但不能回滚

-- 删除重复数据
DELETE u1 FROM users u1
INNER JOIN users u2
WHERE u1.id > u2.id
AND u1.email = u2.email;
```

### 6.4 批量操作优化

```sql
-- ❌ 避免逐行插入
for each user:
    INSERT INTO users (username, email) VALUES (?, ?);

-- ✅ 使用批量插入
INSERT INTO users (username, email)
VALUES
    ('user1', 'email1@example.com'),
    ('user2', 'email2@example.com'),
    ('user3', 'email3@example.com'),
    -- 一次性插入1000条
;

-- 使用事务包裹批量操作
START TRANSACTION;
INSERT INTO users (...) VALUES (...);
INSERT INTO users (...) VALUES (...);
-- ... 批量操作
COMMIT;
```

---

## 表结构设计

### 7.1 数据类型选择

**整数类型**：
```sql
-- 根据数据范围选择合适的类型
TINYINT   -- 1字节，0-255（年龄、状态）
SMALLINT  -- 2字节，0-65535（编号、数量）
INT       -- 4字节，常用（主键、外键）
BIGINT    -- 8字节，大整数（订单号、金额分）

-- 示例
CREATE TABLE users (
    age TINYINT UNSIGNED,              -- 0-255
    status TINYINT DEFAULT 1,          -- 状态码
    id INT AUTO_INCREMENT PRIMARY KEY,
    order_number BIGINT               -- 订单号
);
```

**字符串类型**：
```sql
-- 固定长度：身份证号、手机号、MD5
country CHAR(2),
phone CHAR(11),
id_card CHAR(18),
md5_hash CHAR(32)

-- 可变长度：用户名、邮箱、地址
username VARCHAR(50),
email VARCHAR(100),
address VARCHAR(500)

-- 长文本：文章内容、评论
content TEXT

-- 选择原则
-- 长度固定且短：CHAR
-- 长度不固定：VARCHAR
-- 长度超过255：TEXT
```

**日期时间类型**：
```sql
-- DATE：日期（生日）
birth_date DATE

-- TIME：时间（营业时间）
opening_time TIME

-- DATETIME：日期时间（订单时间）
order_time DATETIME

-- TIMESTAMP：时间戳（创建时间、更新时间）
created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP

-- 选择原则
-- 不需要时区：DATETIME
-- 需要时区：TIMESTAMP
-- 只需日期：DATE
```

### 7.2 主键设计

```sql
-- 自增主键（最常用）
CREATE TABLE users (
    id BIGINT AUTO_INCREMENT PRIMARY KEY,
    username VARCHAR(50)
);

-- UUID主键（分布式系统）
CREATE TABLE users (
    id CHAR(36) PRIMARY KEY,
    username VARCHAR(50)
);

-- 联合主键
CREATE TABLE user_roles (
    user_id BIGINT,
    role_id BIGINT,
    PRIMARY KEY (user_id, role_id)
);

-- 主键选择原则
-- 1. 简单：使用自增ID
-- 2. 分布式：使用UUID
-- 3. 多对多关系：使用联合主键
```

### 7.3 外键设计

```sql
-- 基础外键
CREATE TABLE orders (
    id BIGINT AUTO_INCREMENT PRIMARY KEY,
    user_id BIGINT NOT NULL,
    order_number VARCHAR(50),
    FOREIGN KEY (user_id) REFERENCES users(id)
        ON DELETE RESTRICT    -- 默认：有子记录则禁止删除
        -- ON DELETE CASCADE   -- 级联删除
        -- ON DELETE SET NULL  -- 设为NULL
        -- ON DELETE NO ACTION -- 不采取行动
);

-- 外键命名
ALTER TABLE orders
ADD CONSTRAINT fk_orders_user_id
FOREIGN KEY (user_id) REFERENCES users(id);

-- 外键索引（外键列自动创建索引）
CREATE INDEX idx_orders_user_id ON orders(user_id);
```

### 7.4 索引设计原则

```sql
-- 1. 为WHERE条件创建索引
CREATE INDEX idx_users_email ON users(email);
-- SELECT * FROM users WHERE email = 'xxx';

-- 2. 为ORDER BY创建索引
CREATE INDEX idx_users_created_at ON users(created_at);
-- SELECT * FROM users ORDER BY created_at;

-- 3. 为JOIN条件创建索引
CREATE INDEX idx_orders_user_id ON orders(user_id);
-- SELECT * FROM users u JOIN orders o ON u.id = o.user_id;

-- 4. 多列索引（最左前缀）
CREATE INDEX idx_users_status_created ON users(status, created_at);
-- 能使用索引的查询：
-- WHERE status = 1
-- WHERE status = 1 AND created_at > '2024-01-01'
-- ORDER BY status, created_at

-- 5. 覆盖索引（包含所有查询字段）
CREATE INDEX idx_users_covering ON users(status, username, email);
-- SELECT username, email FROM users WHERE status = 1;

-- 索引设计原则：
-- ✅ 为查询频繁的字段创建索引
-- ✅ 选择性高的字段（唯一值多）适合建索引
-- ✅ 多列索引考虑最左前缀原则
-- ❌ 不要为低选择性字段建索引（如性别）
-- ❌ 不要创建过多索引（影响写性能）
```

---

## 索引设计

### 8.1 索引类型

```sql
-- 普通索引
CREATE INDEX idx_users_email ON users(email);

-- 唯一索引
CREATE UNIQUE INDEX uk_users_username ON users(username);

-- 联合索引
CREATE INDEX idx_users_status_created ON users(status, created_at);

-- 全文索引
CREATE FULLTEXT INDEX idx_articles_content ON articles(content);

-- 前缀索引（只索引字符串前N个字符）
CREATE INDEX idx_users_name ON users(username(10));

-- 函数索引（MySQL 8.0+）
CREATE INDEX idx_users_lower_email ON users((LOWER(email)));
```

### 8.2 索引使用场景

```sql
-- 全值匹配（最有效）
SELECT * FROM users WHERE email = 'tom@example.com';

-- 最左前缀匹配
SELECT * FROM users WHERE status = 1;
SELECT * FROM users WHERE status = 1 AND created_at > '2024-01-01';

-- 范围查询
SELECT * FROM users WHERE id BETWEEN 1 AND 100;

-- 排序
SELECT * FROM users ORDER BY created_at;

-- 覆盖索引（不回表）
SELECT status FROM users WHERE status = 1;
```

### 8.3 索引失效场景

```sql
-- ❌ 使用函数
SELECT * FROM users WHERE LOWER(email) = 'tom@example.com';
-- 解决：使用函数索引

-- ❌ 隐式类型转换
SELECT * FROM users WHERE phone = 13800138000;  -- phone是字符串
-- 解决：SELECT * FROM users WHERE phone = '13800138000';

-- ❌ 前缀模糊查询
SELECT * FROM users WHERE username LIKE '%Tom%';
-- 解决：使用全文索引

-- ❌ OR条件（除非都有索引）
SELECT * FROM users WHERE email = 'a' OR phone = 'b';
-- 解决：确保两个字段都有索引

-- ❌ 不等于（可能不使用索引）
SELECT * FROM users WHERE status != 1;
-- 解决：使用 = 或 IN

-- ❌ IS NULL（可能不使用索引）
SELECT * FROM users WHERE email IS NULL;
-- 解决：使用默认值代替NULL

-- ❌ 联合索引不满足最左前缀
CREATE INDEX idx_users_status_created_age ON users(status, created_at, age);
SELECT * FROM users WHERE created_at > '2024-01-01';  -- 不使用索引
SELECT * FROM users WHERE age > 25;  -- 不使用索引
```

---

## 查询优化

### 9.1 使用EXPLAIN

```sql
-- 分析查询执行计划
EXPLAIN SELECT * FROM users WHERE email = 'tom@example.com';

-- 关键指标：
-- type: 访问类型
--   ALL: 全表扫描（最差）
--   index: 索引扫描
--   range: 范围扫描
--   ref: 非唯一索引查找
--   eq_ref: 唯一索引查找
--   const: 常量查找（最好）
-- key: 实际使用的索引
-- rows: 扫描的行数（越少越好）
-- Extra: 额外信息
--   Using index: 使用了覆盖索引
--   Using filesort: 需要文件排序（不好）
--   Using temporary: 使用临时表（不好）
--   Using where: 使用WHERE过滤

-- 优化示例
EXPLAIN SELECT * FROM users WHERE email = 'tom@example.com';
-- 如果type=ALL，说明没有使用索引，需要优化
```

### 9.2 查询优化技巧

**1. 避免SELECT \***：
```sql
-- ❌ 查询所有列
SELECT * FROM users;

-- ✅ 只查询需要的列
SELECT id, username, email FROM users;
```

**2. 使用LIMIT**：
```sql
-- ❌ 查询所有数据
SELECT * FROM orders ORDER BY created_at DESC;

-- ✅ 限制返回行数
SELECT * FROM orders ORDER BY created_at DESC LIMIT 10;
```

**3. 避免在WHERE中使用函数**：
```sql
-- ❌ 在列上使用函数
SELECT * FROM users WHERE YEAR(created_at) = 2024;

-- ✅ 改写为范围查询
SELECT * FROM users
WHERE created_at >= '2024-01-01' AND created_at < '2025-01-01';
```

**4. 优化JOIN**：
```sql
-- 小表驱动大表
SELECT * FROM small_table s
JOIN large_table l ON s.id = l.small_id;

-- 确保JOIN列有索引
CREATE INDEX idx_large_table_small_id ON large_table(small_id);
```

**5. 使用EXISTS代替IN**：
```sql
-- ❌ 使用IN（可能慢）
SELECT * FROM users
WHERE id IN (SELECT user_id FROM orders WHERE amount > 1000);

-- ✅ 改用EXISTS
SELECT * FROM users u
WHERE EXISTS (
    SELECT 1 FROM orders o
    WHERE o.user_id = u.id AND o.amount > 1000
);
```

**6. 批量操作**：
```sql
-- ❌ 单条插入
for each record:
    INSERT INTO users (...) VALUES (...);

-- ✅ 批量插入
INSERT INTO users (...) VALUES (...), (...), (...), ...;
```

### 9.3 分页优化

```sql
-- ❌ 深分页性能差
SELECT * FROM users ORDER BY id LIMIT 1000000, 20;

-- ✅ 使用WHERE优化
SELECT * FROM users
WHERE id > 1000000
ORDER BY id
LIMIT 20;

-- ✅ 使用延迟关联
SELECT u.* FROM users u
INNER JOIN (
    SELECT id FROM users
    ORDER BY created_at DESC
    LIMIT 1000000, 20
) t ON u.id = t.id;
```

---

## 复杂查询

### 10.1 窗口函数

#### 什么是窗口函数
**说明**：在不减少行数的情况下,对相关行集合执行计算的函数

**核心特点**：
```
窗口函数 vs 聚合函数：
聚合函数：
├── 多行 → 一行
├── 如：SUM、COUNT、AVG
└── 示例：SELECT SUM(salary) FROM employees;

窗口函数：
├── 保持行数不变
├── 每行都能看到计算结果
└── 示例：SELECT salary, SUM(salary) OVER () FROM employees;
```

#### 基本语法
```sql
窗口函数 OVER (
    [PARTITION BY 分组列]  -- 分组
    [ORDER BY 排序列]      -- 排序
    [窗口帧]               -- 窗口范围
)

示例：
SELECT
    department,
    employee,
    salary,
    SUM(salary) OVER (
        PARTITION BY department  -- 按部门分组
        ORDER BY salary          -- 按薪资排序
        ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW  -- 从开始到当前行
    ) as running_total
FROM employees;
```

#### 排名函数

**1. ROW_NUMBER - 连续排名**
```sql
-- 说明：连续排名,相同值也有不同排名
SELECT
    username,
    score,
    ROW_NUMBER() OVER (ORDER BY score DESC) as rank_num
FROM exam_results;

结果：
username    score    rank_num
--------    -----    --------
张三         100       1
李四         100       2    -- 相同分数,排名不同
王五         95        3
赵六         90        4

-- 分组排名：每个部门内按薪资排名
SELECT
    department,
    employee,
    salary,
    ROW_NUMBER() OVER (PARTITION BY department ORDER BY salary DESC) as dept_rank
FROM employees;

结果：
department  employee  salary  dept_rank
---------   -------  ------  --------
技术部       张三      20000     1
技术部       李四      18000     2
技术部       王五      15000     3
销售部       赵六      19000     1
销售部       钱七      17000     2

-- 应用：取每组前N条记录（如每组前3名）
SELECT * FROM (
    SELECT
        department,
        employee,
        salary,
        ROW_NUMBER() OVER (PARTITION BY department ORDER BY salary DESC) as dept_rank
    FROM employees
) t
WHERE dept_rank <= 3;
```

**2. RANK - 跳跃排名**
```sql
-- 说明：相同值排名相同,下个排名跳过
SELECT
    username,
    score,
    RANK() OVER (ORDER BY score DESC) as rank_num
FROM exam_results;

结果：
username    score    rank_num
--------    -----    --------
张三         100       1
李四         100       1    -- 相同分数,排名相同
王五         95        3    -- 跳过了2
赵六         90        4

-- 适用场景：奥运会排名、竞赛排名
-- 优点：相同成绩排名相同,符合直觉
-- 缺点：排名不连续
```

**3. DENSE_RANK - 密集排名**
```sql
-- 说明：相同值排名相同,下个排名连续
SELECT
    username,
    score,
    DENSE_RANK() OVER (ORDER BY score DESC) as rank_num
FROM exam_results;

结果：
username    score    rank_num
--------    -----    --------
张三         100       1
李四         100       1    -- 相同分数,排名相同
王五         95        2    -- 连续,不跳过
赵六         90        3

-- 适用场景：需要连续排名的场景
-- 优点：排名连续
-- 缺点：无法看出有多少人并列
```

**4. NTILE - 分桶排名**
```sql
-- 说明：将结果集均匀分配到N个桶中
SELECT
    employee,
    salary,
    NTILE(4) OVER (ORDER BY salary DESC) as salary_quartile
FROM employees;

结果：
employee    salary    salary_quartile
--------    ------    --------------
张三         20000         1  -- 前25%
李四         19000         1
王五         18000         2  -- 25%-50%
赵六         17000         2
钱七         16000         3  -- 50%-75%
孙八         15000         3
周九         14000         4  -- 后25%
吴十         13000         4

-- 适用场景：分层分析、Percentile统计
-- 应用：找出薪资前25%的员工
SELECT * FROM (
    SELECT
        employee,
        salary,
        NTILE(4) OVER (ORDER BY salary DESC) as quartile
    FROM employees
) t
WHERE quartile = 1;
```

#### 聚合窗口函数

**1. SUM - 累计求和**
```sql
-- 累计求和：从开始到当前行的和
SELECT
    order_date,
    amount,
    SUM(amount) OVER (
        ORDER BY order_date
        ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW
    ) as running_total
FROM orders;

结果：
order_date    amount    running_total
----------    ------    -------------
2024-01-01    1000          1000
2024-01-02    2000          3000
2024-01-03    1500          4500
2024-01-04    3000          7500

-- 分组累计：每个部门的累计销售额
SELECT
    department,
    order_date,
    amount,
    SUM(amount) OVER (
        PARTITION BY department
        ORDER BY order_date
        ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW
    ) as dept_running_total
FROM sales;

-- 总计 vs 分组总计 vs 当前值
SELECT
    department,
    employee,
    salary,
    SUM(salary) OVER () as total_salary,                    -- 全公司总薪资
    SUM(salary) OVER (PARTITION BY department) as dept_salary,  -- 部门总薪资
    SUM(salary) OVER (
        PARTITION BY department
        ORDER BY salary
        ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW
    ) as running_salary  -- 部门内累计薪资
FROM employees;
```

**2. AVG - 移动平均**
```sql
-- 移动平均：计算最近N天的平均值
SELECT
    sale_date,
    amount,
    AVG(amount) OVER (
        ORDER BY sale_date
        ROWS BETWEEN 2 PRECEDING AND CURRENT ROW  -- 最近3天
    ) as moving_avg_3days
FROM sales;

结果：
sale_date    amount    moving_avg_3days
----------    ------    ----------------
2024-01-01    1000          1000.00  -- 只有1天
2024-01-02    2000          1500.00  -- (1000+2000)/2
2024-01-03    3000          2000.00  -- (1000+2000+3000)/3
2024-01-04    2000          2333.33  -- (2000+3000+2000)/3
2024-01-05    2500          2500.00  -- (3000+2000+2500)/3

-- 应用：平滑数据波动,识别趋势
```

**3. COUNT - 累计计数**
```sql
-- 累计计数：计算到当前行为止的记录数
SELECT
    order_date,
    customer_id,
    COUNT(*) OVER (
        ORDER BY order_date
        ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW
    ) as running_count
FROM orders;

-- 应用：检查新用户增长
SELECT
    DATE(created_at) as register_date,
    COUNT(*) as new_users,
    SUM(COUNT(*)) OVER (
        ORDER BY DATE(created_at)
        ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW
    ) as cumulative_users
FROM users
WHERE created_at >= '2024-01-01'
GROUP BY DATE(created_at);
```

**4. MIN/MAX - 窗口极值**
```sql
-- 计算窗口内的最小/最大值
SELECT
    employee,
    salary,
    MIN(salary) OVER () as min_salary,    -- 全公司最低薪资
    MAX(salary) OVER () as max_salary,    -- 全公司最高薪资
    MIN(salary) OVER (
        PARTITION BY department
    ) as dept_min_salary,                 -- 部门最低薪资
    MAX(salary) OVER (
        PARTITION BY department
    ) as dept_max_salary                  -- 部门最高薪资
FROM employees;
```

#### 取值函数

**1. LAG - 取前N行的值**
```sql
-- 说明：获取当前行前面第N行的值
SELECT
    sale_date,
    amount,
    LAG(amount, 1) OVER (ORDER BY sale_date) as prev_amount,
    LAG(amount, 2) OVER (ORDER BY sale_date) as prev_2_amount,
    amount - LAG(amount, 1) OVER (ORDER BY sale_date) as day_over_day
FROM sales;

结果：
sale_date    amount    prev_amount    prev_2_amount    day_over_day
----------    ------    -----------    -------------    ------------
2024-01-01    1000          NULL            NULL           NULL
2024-01-02    2000          1000            NULL           1000
2024-01-03    3000          2000            1000           1000
2024-01-04    2500          3000            2000           -500

-- 应用：计算环比增长率
SELECT
    sale_date,
    amount,
    LAG(amount, 1) OVER (ORDER BY sale_date) as prev_amount,
    ROUND(
        (amount - LAG(amount, 1) OVER (ORDER BY sale_date)) * 100.0 /
        LAG(amount, 1) OVER (ORDER BY sale_date),
        2
    ) as growth_rate_pct
FROM sales;
```

**2. LEAD - 取后N行的值**
```sql
-- 说明：获取当前行后面第N行的值
SELECT
    employee,
    hire_date,
    LEAD(hire_date, 1) OVER (ORDER BY hire_date) as next_hire_date,
    DATEDIFF(
        LEAD(hire_date, 1) OVER (ORDER BY hire_date),
        hire_date
    ) as days_to_next_hire
FROM employees;

-- 应用：预测下一个值
SELECT
    product_id,
    sale_date,
    inventory,
    LEAD(inventory, 1) OVER (
        PARTITION BY product_id
        ORDER BY sale_date
    ) as next_inventory
FROM inventory_history;
```

**3. FIRST_VALUE / LAST_VALUE - 首尾值**
```sql
-- 获取窗口内第一行/最后一行的值
SELECT
    employee,
    department,
    salary,
    FIRST_VALUE(salary) OVER (
        PARTITION BY department
        ORDER BY salary
        ROWS BETWEEN UNBOUNDED PRECEDING AND UNBOUNDED FOLLOWING
    ) as dept_min_salary,
    LAST_VALUE(salary) OVER (
        PARTITION BY department
        ORDER BY salary
        ROWS BETWEEN UNBOUNDED PRECEDING AND UNBOUNDED FOLLOWING
    ) as dept_max_salary
FROM employees;

-- 应用：与第一个/最后一个值的对比
SELECT
    month,
    revenue,
    FIRST_VALUE(revenue) OVER (
        ORDER BY month
        ROWS BETWEEN UNBOUNDED PRECEDING AND UNBOUNDED FOLLOWING
    ) as first_month_revenue,
    revenue - FIRST_VALUE(revenue) OVER (
        ORDER BY month
        ROWS BETWEEN UNBOUNDED PRECEDING AND UNBOUNDED FOLLOWING
    ) as growth_vs_first_month
FROM monthly_revenue;
```

#### 窗口帧（WINDOW FRAME）

**说明**：定义窗口的范围,即计算包含哪些行

**语法**：
```sql
ROWS BETWEEN frame_start AND frame_end

frame_start/frame_end:
├── UNBOUNDED PRECEDING    -- 窗口开始
├── UNBOUNDED FOLLOWING    -- 窗口结束
├── CURRENT ROW            -- 当前行
├── N PRECEDING            -- 前N行
└── N FOLLOWING            -- 后N行
```

**常见窗口帧**：
```sql
-- 1. 从开始到当前行（累计）
ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW

-- 2. 当前行前后各N行（移动平均）
ROWS BETWEEN 2 PRECEDING AND 2 FOLLOWING

-- 3. 前N行到当前行
ROWS BETWEEN 2 PRECEDING AND CURRENT ROW

-- 4. 当前行到后N行
ROWS BETWEEN CURRENT ROW AND 2 FOLLOWING

-- 5. 整个分区
ROWS BETWEEN UNBOUNDED PRECEDING AND UNBOUNDED FOLLOWING

-- 示例：不同窗口帧对比
SELECT
    month,
    revenue,
    -- 累计到当月
    SUM(revenue) OVER (
        ORDER BY month
        ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW
    ) as cumulative_total,

    -- 3个月移动平均
    AVG(revenue) OVER (
        ORDER BY month
        ROWS BETWEEN 2 PRECEDING AND CURRENT ROW
    ) as moving_avg_3m,

    -- 当月+前后1个月
    SUM(revenue) OVER (
        ORDER BY month
        ROWS BETWEEN 1 PRECEDING AND 1 FOLLOWING
    ) as surrounding_3m
FROM monthly_revenue;
```

#### 实际应用场景

**1. 薪资排名分析**
```sql
SELECT
    department,
    employee,
    salary,
    RANK() OVER (PARTITION BY department ORDER BY salary DESC) as rank_in_dept,
    DENSE_RANK() OVER (PARTITION BY department ORDER BY salary DESC) as dense_rank,
    ROUND(
        salary * 100.0 / MAX(salary) OVER (PARTITION BY department),
        2
    ) as pct_of_max_salary,
    salary - AVG(salary) OVER (PARTITION BY department) as diff_from_avg
FROM employees
ORDER BY department, salary DESC;
```

**2. 订单分析**
```sql
-- 每个客户的订单次数、累计金额、首次/最后购买日期
SELECT
    customer_id,
    order_id,
    order_date,
    amount,
    COUNT(*) OVER (
        PARTITION BY customer_id
    ) as order_count,
    SUM(amount) OVER (
        PARTITION BY customer_id
        ORDER BY order_date
        ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW
    ) as running_total,
    FIRST_VALUE(order_date) OVER (
        PARTITION BY customer_id
        ORDER BY order_date
        ROWS BETWEEN UNBOUNDED PRECEDING AND UNBOUNDED FOLLOWING
    ) as first_order_date,
    LAST_VALUE(order_date) OVER (
        PARTITION BY customer_id
        ORDER BY order_date
        ROWS BETWEEN UNBOUNDED PRECEDING AND UNBOUNDED FOLLOWING
    ) as last_order_date
FROM orders;
```

**3. 同比/环比分析**
```sql
WITH monthly_sales AS (
    SELECT
        DATE_FORMAT(order_date, '%Y-%m') as month,
        SUM(amount) as total_amount
    FROM orders
    GROUP BY DATE_FORMAT(order_date, '%Y-%m')
)
SELECT
    month,
    total_amount,
    LAG(total_amount, 1) OVER (ORDER BY month) as prev_month,
    LAG(total_amount, 12) OVER (ORDER BY month) as same_month_last_year,
    ROUND(
        (total_amount - LAG(total_amount, 1) OVER (ORDER BY month)) * 100.0 /
        LAG(total_amount, 1) OVER (ORDER BY month),
        2
    ) as mom_growth_pct,
    ROUND(
        (total_amount - LAG(total_amount, 12) OVER (ORDER BY month)) * 100.0 /
        LAG(total_amount, 12) OVER (ORDER BY month),
        2
    ) as yoy_growth_pct
FROM monthly_sales
ORDER BY month;
```

**4. 留存分析**
```sql
-- 用户留存：注册后第N天还活跃的用户
SELECT
    user_id,
    activity_date,
    DATEDIFF(
        activity_date,
        FIRST_VALUE(activity_date) OVER (
            PARTITION BY user_id
            ORDER BY activity_date
        )
    ) as day_number,
    COUNT(DISTINCT user_id) OVER (
        PARTITION BY DATEDIFF(
            activity_date,
            FIRST_VALUE(activity_date) OVER (
                PARTITION BY user_id
                ORDER BY activity_date
            )
        )
    ) as retained_users
FROM user_activities;
```

**5. 去重取第一条**
```sql
-- 对每个用户,取最新的记录
WITH ranked_records AS (
    SELECT
        user_id,
        record_id,
        data,
        created_at,
        ROW_NUMBER() OVER (
            PARTITION BY user_id
            ORDER BY created_at DESC
        ) as rn
    FROM user_records
)
SELECT
    user_id,
    record_id,
    data,
    created_at
FROM ranked_records
WHERE rn = 1;
```

**6. 缺失值填充**
```sql
-- 使用前一个非NULL值填充NULL
SELECT
    date,
    value,
    COALESCE(
        value,
        LAST_VALUE(value) OVER (
            ORDER BY date
            ROWS BETWEEN UNBOUNDED PRECEDING AND 1 PRECEDING
            IGNORE NULLS
        )
    ) as filled_value
FROM time_series_data;
```

#### 窗口函数 vs GROUP BY

```sql
-- GROUP BY：多行聚为一行
SELECT
    department,
    AVG(salary) as avg_salary
FROM employees
GROUP BY department;
结果：
department  avg_salary
---------   ----------
技术部       17666.67
销售部       18000.00

-- 窗口函数：保持行数
SELECT
    employee,
    department,
    salary,
    AVG(salary) OVER (PARTITION BY department) as dept_avg_salary
FROM employees;
结果：
employee   department  salary  dept_avg_salary
-------    ---------   ------  ---------------
张三        技术部       20000    17666.67
李四        技术部       18000    17666.67
王五        技术部       15000    17666.67
赵六        销售部       19000    18000.00
钱七        销售部       17000    18000.00
```

#### 性能优化

```sql
-- ✅ 好的实践
-- 1. 只在必要时使用窗口函数
-- 2. 为PARTITION BY和ORDER BY的字段创建索引
CREATE INDEX idx_emp_dept_salary ON employees(department, salary);

-- 3. 避免多层嵌套窗口函数
-- ❌ 差
SELECT *, (
    SELECT AVG(salary) FROM employees
) - salary as diff FROM employees;

-- ✅ 好
SELECT *,
    AVG(salary) OVER () - salary as diff
FROM employees;

-- 4. 合理使用窗口帧,避免过大窗口
-- ❌ 差：全窗口扫描
SUM(amount) OVER (
    ORDER BY date
    ROWS BETWEEN UNBOUNDED PRECEDING AND UNBOUNDED FOLLOWING
)

-- ✅ 好：限制范围
SUM(amount) OVER (
    ORDER BY date
    ROWS BETWEEN 7 PRECEDING AND CURRENT ROW
)
```

### 10.2 CTE（公用表表达式）

```sql
-- 基础CTE
WITH active_users AS (
    SELECT * FROM users WHERE status = 'active'
)
SELECT * FROM active_users WHERE age > 25;

-- 多CTE
WITH
active_users AS (
    SELECT * FROM users WHERE status = 'active'
),
adult_users AS (
    SELECT * FROM active_users WHERE age >= 18
)
SELECT * FROM adult_users ORDER BY created_at DESC;

-- 递归CTE（查询组织结构）
WITH RECURSIVE org_tree AS (
    -- 初始查询：顶级部门
    SELECT id, name, parent_id, 1 as level
    FROM departments
    WHERE parent_id IS NULL

    UNION ALL

    -- 递归查询：子部门
    SELECT d.id, d.name, d.parent_id, ot.level + 1
    FROM departments d
    JOIN org_tree ot ON d.parent_id = ot.id
)
SELECT * FROM org_tree ORDER BY level, name;

-- CTE用于数据统计
WITH daily_stats AS (
    SELECT
        DATE(created_at) as date,
        COUNT(*) as order_count,
        SUM(amount) as total_amount
    FROM orders
    WHERE created_at >= DATE_SUB(NOW(), INTERVAL 7 DAY)
    GROUP BY DATE(created_at)
)
SELECT
    date,
    order_count,
    total_amount,
    AVG(order_count) OVER () as avg_orders,
    AVG(total_amount) OVER () as avg_amount
FROM daily_stats;
```

---

## 存储过程与函数

### 11.1 变量与条件

```sql
-- 变量声明
DELIMITER //
CREATE PROCEDURE test_variables()
BEGIN
    -- 局部变量
    DECLARE var1 INT DEFAULT 0;
    DECLARE var2 VARCHAR(50);

    -- 变量赋值
    SET var1 = 100;
    SET var2 = 'Hello';

    -- 查询赋值
    SELECT COUNT(*) INTO var1 FROM users;

    -- 使用变量
    SELECT var1, var2;
END //
DELIMITER ;

-- 条件语句
DELIMITER //
CREATE PROCEDURE test_if(IN age INT)
BEGIN
    DECLARE result VARCHAR(50);

    IF age < 18 THEN
        SET result = '未成年';
    ELSEIF age >= 18 AND age < 60 THEN
        SET result = '成年';
    ELSE
        SET result = '老年';
    END IF;

    SELECT result;
END //
DELIMITER ;

-- CASE语句
DELIMITER //
CREATE PROCEDURE test_case(IN score INT)
BEGIN
    DECLARE grade VARCHAR(10);

    CASE
        WHEN score >= 90 THEN SET grade = 'A';
        WHEN score >= 80 THEN SET grade = 'B';
        WHEN score >= 60 THEN SET grade = 'C';
        ELSE SET grade = 'D';
    END CASE;

    SELECT grade;
END //
DELIMITER ;
```

### 11.2 循环

```sql
-- WHILE循环
DELIMITER //
CREATE PROCEDURE test_while()
BEGIN
    DECLARE i INT DEFAULT 1;
    DECLARE result INT DEFAULT 0;

    WHILE i <= 100 DO
        SET result = result + i;
        SET i = i + 1;
    END WHILE;

    SELECT result;
END //
DELIMITER ;

-- REPEAT循环
DELIMITER //
CREATE PROCEDURE test_repeat()
BEGIN
    DECLARE i INT DEFAULT 1;

    REPEAT
        INSERT INTO test_numbers (number) VALUES (i);
        SET i = i + 1;
    UNTIL i > 10 END REPEAT;
END //
DELIMITER ;

-- LOOP循环
DELIMITER //
CREATE PROCEDURE test_loop()
BEGIN
    DECLARE i INT DEFAULT 1;

    loop_label: LOOP
        IF i > 10 THEN
            LEAVE loop_label;
        END IF;

        INSERT INTO test_numbers (number) VALUES (i);
        SET i = i + 1;
    END LOOP;
END //
DELIMITER ;
```

### 11.3 存储过程

```sql
-- 创建存储过程
DELIMITER //
CREATE PROCEDURE get_user_orders(
    IN p_user_id BIGINT,
    IN p_limit INT
)
BEGIN
    -- 声明变量
    DECLARE v_user_count INT;

    -- 检查用户是否存在
    SELECT COUNT(*) INTO v_user_count
    FROM users
    WHERE id = p_user_id;

    IF v_user_count = 0 THEN
        SIGNAL SQLSTATE '45000'
        SET MESSAGE_TEXT = '用户不存在';
    END IF;

    -- 查询订单
    SELECT
        o.id,
        o.order_number,
        o.total_amount,
        o.created_at
    FROM orders o
    WHERE o.user_id = p_user_id
    ORDER BY o.created_at DESC
    LIMIT p_limit;
END //
DELIMITER ;

-- 调用存储过程
CALL get_user_orders(1, 10);
```

### 11.4 函数

```sql
-- 创建函数
DELIMITER //
CREATE FUNCTION get_order_count(p_user_id BIGINT)
RETURNS INT
DETERMINISTIC
BEGIN
    DECLARE v_count INT;

    SELECT COUNT(*) INTO v_count
    FROM orders
    WHERE user_id = p_user_id;

    RETURN v_count;
END //
DELIMITER ;

-- 使用函数
SELECT
    username,
    get_order_count(id) as order_count
FROM users;

-- 创建字符串处理函数
DELIMITER //
CREATE FUNCTION format_phone(p_phone VARCHAR(20))
RETURNS VARCHAR(20)
DETERMINISTIC
BEGIN
    IF p_phone IS NULL THEN
        RETURN NULL;
    END IF;

    -- 格式化手机号：13800138000 -> 138-0013-8000
    RETURN CONCAT(
        LEFT(p_phone, 3),
        '-',
        SUBSTRING(p_phone, 4, 4),
        '-',
        RIGHT(p_phone, 4)
    );
END //
DELIMITER ;
```

---

## 性能调优

### 12.1 慢查询分析

```sql
-- 开启慢查询日志
SET GLOBAL slow_query_log = 'ON';
SET GLOBAL long_query_time = 2;  -- 超过2秒的查询

-- 查看慢查询
SELECT * FROM mysql.slow_log
ORDER BY query_time DESC
LIMIT 10;

-- 分析慢查询
-- 1. 使用EXPLAIN分析执行计划
-- 2. 检查是否使用索引
-- 3. 检查扫描行数
-- 4. 优化SQL语句
```

### 12.2 配置优化

```sql
-- 查看当前配置
SHOW VARIABLES LIKE '%buffer%';
SHOW VARIABLES LIKE '%cache%';

-- InnoDB缓冲池大小（物理内存的50-70%）
SET GLOBAL innodb_buffer_pool_size = 4294967296;  -- 4GB

-- 查询缓存（MySQL 8.0已移除）
-- SET GLOBAL query_cache_size = 268435456;  -- 256MB

-- 排序缓冲区
SET GLOBAL sort_buffer_size = 2097152;  -- 2MB

-- 连接缓冲区
SET GLOBAL join_buffer_size = 2097152;  -- 2MB

-- 临时表大小
SET GLOBAL tmp_table_size = 268435456;  -- 256MB
```

### 12.3 表优化

```sql
-- 分析表（更新统计信息）
ANALYZE TABLE users;

-- 优化表（整理碎片）
OPTIMIZE TABLE users;

-- 检查表
CHECK TABLE users;

-- 修复表
REPAIR TABLE users;
```

---

## 常见错误与陷阱

### 13.1 NULL值处理

```sql
-- ❌ 错误：NULL与任何值比较结果都是NULL
SELECT * FROM users WHERE email = NULL;  -- 永远返回空

-- ✅ 正确：使用IS NULL
SELECT * FROM users WHERE email IS NULL;

-- ❌ 错误：NULL参与运算结果都是NULL
SELECT 1 + NULL;  -- NULL

-- ✅ 正确：使用IFNULL或COALESCE
SELECT IFNULL(age, 0) FROM users;
SELECT COALESCE(age, 0, 18) FROM users;  -- 多个值，返回第一个非NULL

-- COUNT不包含NULL
SELECT COUNT(email) FROM users;  -- email不为NULL的行数
SELECT COUNT(*) FROM users;     -- 所有行数
```

### 13.2 字符串处理

```sql
-- ❌ 错误：字符串大小写敏感（取决于排序规则）
SELECT * FROM users WHERE username = 'Tom';
SELECT * FROM users WHERE username = 'tom';  -- 可能不同

-- ✅ 正确：统一大小写比较
SELECT * FROM users WHERE LOWER(username) = 'tom';

-- ❌ 错误：字符串拼接（MySQL特有）
SELECT 'Hello' + 'World';  -- 结果是0（转为数字再相加）

-- ✅ 正确：使用CONCAT
SELECT CONCAT('Hello', 'World');  -- HelloWorld
SELECT CONCAT('Hello', ' ', 'World');  -- Hello World
```

### 13.3 日期处理

```sql
-- ❌ 错误：字符串直接比较日期
SELECT * FROM orders WHERE created_at > '2024-01-01';

-- ✅ 正确：使用DATE函数
SELECT * FROM orders
WHERE DATE(created_at) > '2024-01-01';

-- 更好的方式：使用范围
SELECT * FROM orders
WHERE created_at >= '2024-01-01 00:00:00'
  AND created_at < '2024-01-02 00:00:00';

-- 日期加减
SELECT DATE_ADD(NOW(), INTERVAL 1 DAY);
SELECT DATE_SUB(NOW(), INTERVAL 1 WEEK);
SELECT DATE_ADD(NOW(), INTERVAL 1 MONTH);
```

### 13.4 分页陷阱

```sql
-- ❌ 深分页性能差
SELECT * FROM users ORDER BY id LIMIT 1000000, 20;

-- ✅ 使用WHERE优化
SELECT * FROM users
WHERE id > (SELECT id FROM users ORDER BY id LIMIT 1000000, 1)
ORDER BY id
LIMIT 20;

-- 或使用子查询
SELECT u.* FROM users u
INNER JOIN (
    SELECT id FROM users
    ORDER BY id
    LIMIT 1000000, 20
) t ON u.id = t.id;
```

### 13.5 IN的陷阱

```sql
-- ❌ IN子查询可能性能差
SELECT * FROM users
WHERE id IN (SELECT user_id FROM orders WHERE amount > 1000);

-- ✅ 改用JOIN
SELECT DISTINCT u.*
FROM users u
INNER JOIN orders o ON u.id = o.user_id
WHERE o.amount > 1000;

-- ❌ NOT IN遇到NULL会返回空
SELECT * FROM users
WHERE id NOT IN (SELECT user_id FROM orders);

-- ✅ 改用NOT EXISTS
SELECT * FROM users u
WHERE NOT EXISTS (
    SELECT 1 FROM orders o
    WHERE o.user_id = u.id
);
```

---

## 实战案例

### 14.1 用户订单查询

```sql
-- 需求：查询用户及其订单信息
SELECT
    u.id AS user_id,
    u.username,
    u.email,
    COUNT(o.id) AS order_count,
    SUM(o.total_amount) AS total_amount,
    MAX(o.created_at) AS last_order_at
FROM users u
LEFT JOIN orders o ON u.id = o.user_id
WHERE u.status = 'active'
GROUP BY u.id, u.username, u.email
HAVING COUNT(o.id) > 0
ORDER BY total_amount DESC
LIMIT 10;

-- 使用窗口函数优化
WITH user_order_stats AS (
    SELECT
        u.id AS user_id,
        u.username,
        u.email,
        o.id AS order_id,
        o.total_amount,
        o.created_at,
        COUNT(o.id) OVER (PARTITION BY u.id) AS order_count,
        SUM(o.total_amount) OVER (PARTITION BY u.id) AS total_amount
    FROM users u
    LEFT JOIN orders o ON u.id = o.user_id
    WHERE u.status = 'active'
)
SELECT
    user_id,
    username,
    email,
    order_count,
    total_amount,
    MAX(created_at) AS last_order_at
FROM user_order_stats
WHERE order_count > 0
GROUP BY user_id, username, email, order_count, total_amount
ORDER BY total_amount DESC
LIMIT 10;
```

### 14.2 同期对比分析

```sql
-- 需求：查询本月与上月订单对比
WITH
-- 本月订单
current_month AS (
    SELECT
        DATE(created_at) as order_date,
        COUNT(*) as order_count,
        SUM(total_amount) as total_amount
    FROM orders
    WHERE created_at >= DATE_FORMAT(NOW(), '%Y-%m-01')
    GROUP BY DATE(created_at)
),
-- 上月订单
last_month AS (
    SELECT
        DATE(created_at) as order_date,
        COUNT(*) as order_count,
        SUM(total_amount) as total_amount
    FROM orders
    WHERE created_at >= DATE_SUB(DATE_FORMAT(NOW(), '%Y-%m-01'), INTERVAL 1 MONTH)
      AND created_at < DATE_FORMAT(NOW(), '%Y-%m-01')
    GROUP BY DATE(created_at)
)
-- 对比分析
SELECT
    COALESCE(c.order_date, l.order_date) as order_date,
    COALESCE(c.order_count, 0) as current_count,
    COALESCE(l.order_count, 0) as last_count,
    COALESCE(c.order_count, 0) - COALESCE(l.order_count, 0) as count_diff,
    ROUND((COALESCE(c.order_count, 0) - COALESCE(l.order_count, 0)) * 100.0 / NULLIF(l.order_count, 0), 2) as count_growth,
    COALESCE(c.total_amount, 0) as current_amount,
    COALESCE(l.total_amount, 0) as last_amount,
    COALESCE(c.total_amount, 0) - COALESCE(l.total_amount, 0) as amount_diff
FROM current_month c
FULL OUTER JOIN last_month l ON c.order_date = l.order_date
ORDER BY order_date;
```

### 14.3 层级数据查询

```sql
-- 需求：查询部门及所有子部门
WITH RECURSIVE dept_tree AS (
    -- 初始查询：顶级部门
    SELECT
        id,
        name,
        parent_id,
        1 AS level,
        CAST(id AS CHAR(1000)) AS path
    FROM departments
    WHERE parent_id IS NULL

    UNION ALL

    -- 递归查询：子部门
    SELECT
        d.id,
        d.name,
        d.parent_id,
        dt.level + 1,
        CONCAT(dt.path, ',', d.id)
    FROM departments d
    INNER JOIN dept_tree dt ON d.parent_id = dt.id
)
SELECT
    id,
    name,
    parent_id,
    level,
    REPEAT('  ', level - 1) || name AS tree_name,
    path
FROM dept_tree
ORDER BY path;
```

### 14.4 留存率分析

```sql
-- 需求：计算用户留存率
WITH
-- 注册用户
registered_users AS (
    SELECT
        DATE(created_at) AS register_date,
        COUNT(*) AS user_count
    FROM users
    WHERE created_at >= DATE_SUB(NOW(), INTERVAL 30 DAY)
    GROUP BY DATE(created_at)
),
-- 次日留存
day1_retention AS (
    SELECT
        DATE(u.created_at) AS register_date,
        COUNT(DISTINCT CASE
            WHEN DATEDUCH(u.last_login_at, u.created_at) = 1
            THEN u.id
        END) AS retained_count
    FROM users u
    WHERE u.created_at >= DATE_SUB(NOW(), INTERVAL 30 DAY)
    GROUP BY DATE(u.created_at)
),
-- 7日留存
day7_retention AS (
    SELECT
        DATE(u.created_at) AS register_date,
        COUNT(DISTINCT CASE
            WHEN DATEDUCH(u.last_login_at, u.created_at) = 7
            THEN u.id
        END) AS retained_count
    FROM users u
    WHERE u.created_at >= DATE_SUB(NOW(), INTERVAL 30 DAY)
    GROUP BY DATE(u.created_at)
)
-- 综合分析
SELECT
    r.register_date,
    r.user_count AS registered,
    d1.retained_count AS day1_retained,
    ROUND(d1.retained_count * 100.0 / r.user_count, 2) AS day1_retention_rate,
    d7.retained_count AS day7_retained,
    ROUND(d7.retained_count * 100.0 / r.user_count, 2) AS day7_retention_rate
FROM registered_users r
LEFT JOIN day1_retention d1 ON r.register_date = d1.register_date
LEFT JOIN day7_retention d7 ON r.register_date = d7.register_date
ORDER BY r.register_date DESC;
```

---

## 总结

### SQL编写最佳实践

**命名规范**：
✅ 使用小写和下划线
✅ 表名使用复数形式
✅ 索引名要有前缀（idx/uk/ft）
✅ 布尔字段用is_前缀

**查询优化**：
✅ 避免SELECT *
✅ 使用LIMIT限制结果
✅ 为WHERE条件创建索引
✅ 优先使用INNER JOIN
✅ 使用EXISTS代替IN
✅ 避免在WHERE中使用函数
✅ 使用EXPLAIN分析查询

**性能优化**：
✅ 选择合适的数据类型
✅ 合理使用索引
✅ 批量操作使用事务
✅ 分页使用WHERE优化
✅ 定期ANALYZE TABLE

**代码质量**：
✅ SQL关键字大写
✅ 合理使用缩进
✅ 添加必要的注释
✅ 使用有意义的别名
✅ 避免深嵌套子查询

记住：**好的SQL不仅要能运行，还要高效、可读、可维护！**