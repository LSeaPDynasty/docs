# MySQL数据库详解

## 目录
1. [MySQL简介](#mysql简介)
2. [安装与配置](#安装与配置)
3. [基础操作](#基础操作)
4. [数据类型](#数据类型)
5. [表与约束](#表与约束)
6. [索引优化](#索引优化)
7. [查询高级特性](#查询高级特性)
8. [事务处理](#事务处理)
9. [存储引擎](#存储引擎)
10. [锁机制](#锁机制)
11. [视图与存储过程](#视图与存储过程)
12. [触发器](#触发器)
13. [用户权限管理](#用户权限管理)
14. [备份与恢复](#备份与恢复)
15. [性能优化](#性能优化)
16. [主从复制](#主从复制)
17. [集群方案](#集群方案)
18. [监控与维护](#监控与维护)

---

## MySQL简介

### 1.1 什么是MySQL

**比喻**：MySQL就像一个高效的文件柜管理系统，不仅能存储大量数据，还能快速找到你需要的信息。

**核心特点**：
- 🆓 开源免费，性能优异
- 📊 使用最广泛的关系型数据库
- 🔧 支持多种存储引擎
- 📈 适合Web应用、中小型企业应用
- 🛡️ ACID完整支持，数据可靠

### 1.2 MySQL的应用场景

**适合MySQL的场景**：

```
Web应用：
├── 电商网站
├── 内容管理系统（CMS）
├── 博客论坛
└── 社交网络

企业应用：
├── CRM系统
├── ERP系统
├── OA系统
└── 数据中台

读密集型应用：
├── 新闻网站
├── 数据展示平台
└── 报表系统
```

### 1.3 MySQL版本选择

**版本路线**：

```
MySQL 5.7：
├── 稳定可靠
├── 长期支持版本
└── 生产环境常用

MySQL 8.0+：
├── 最新特性
├── 性能提升
├── 窗口函数
├── JSON增强
└── 推荐新项目使用
```

---

## 安装与配置

### 2.1 Windows安装

**下载安装**：
1. 访问 https://dev.mysql.com/downloads/mysql/
2. 下载MySQL Installer
3. 运行安装程序
4. 选择安装类型
   - Developer Default：开发者默认
   - Server only：仅服务器
   - Client only：仅客户端
   - Full：完全安装
   - Custom：自定义
5. 设置root密码
6. 配置Windows服务
7. 完成安装

**环境变量配置**：
```
PATH添加：
C:\Program Files\MySQL\MySQL Server 8.0\bin
```

### 2.2 Linux安装

**Ubuntu/Debian**：
```bash
# 更新包索引
sudo apt update

# 安装MySQL服务器
sudo apt install mysql-server

# 启动MySQL服务
sudo systemctl start mysql
sudo systemctl enable mysql

# 安全配置
sudo mysql_secure_installation
```

**CentOS/RHEL**：
```bash
# 安装MySQL
sudo yum install mysql-server

# 启动服务
sudo systemctl start mysqld
sudo systemctl enable mysqld

# 获取临时密码
sudo grep 'temporary password' /var/log/mysqld.log

# 登录并修改密码
mysql -u root -p
```

### 2.3 macOS安装

**使用Homebrew**：
```bash
# 安装MySQL
brew install mysql

# 启动MySQL服务
brew services start mysql

# 或直接启动
mysql.server start
```

### 2.4 Docker安装

```bash
# 拉取MySQL镜像
docker pull mysql:8.0

# 运行MySQL容器
docker run --name mysql8 \
  -e MYSQL_ROOT_PASSWORD=mysecretpassword \
  -p 3306:3306 \
  -v /data/mysql:/var/lib/mysql \
  -d mysql:8.0

# 连接到MySQL
docker exec -it mysql8 mysql -u root -p
```

### 2.5 基础配置

**my.cnf配置文件位置**：
- Windows: `C:\ProgramData\MySQL\MySQL Server 8.0\my.ini`
- Linux: `/etc/mysql/my.cnf`

**常用配置**：
```ini
[mysqld]
# 连接设置
port = 3306
max_connections = 200
max_connect_errors = 1000

# 字符集
character-set-server = utf8mb4
collation-server = utf8mb4_unicode_ci

# 存储引擎
default-storage-engine = INNODB

# 缓冲区设置
innodb_buffer_pool_size = 1G
key_buffer_size = 256M
sort_buffer_size = 2M
read_buffer_size = 2M

# 日志设置
log_error = /var/log/mysql/error.log
slow_query_log = 1
slow_query_log_file = /var/log/mysql/slow.log
long_query_time = 2

# 二进制日志
log_bin = /var/log/mysql/mysql-bin.log
binlog_format = ROW
expire_logs_days = 7
```

---

## 基础操作

### 3.1 连接MySQL

**命令行连接**：
```bash
# 本地连接
mysql -u root -p

# 连接到指定主机和端口
mysql -h localhost -P 3306 -u root -p

# 连接到指定数据库
mysql -u root -p mydb

# 执行SQL文件
mysql -u root -p mydb < script.sql

# 执行SQL命令
mysql -u root -p -e "SELECT VERSION();"
```

**常用命令**：
```sql
-- 查看版本
SELECT VERSION();

-- 查看当前数据库
SELECT DATABASE();

-- 查看所有数据库
SHOW DATABASES;

-- 切换数据库
USE mydb;

-- 查看所有表
SHOW TABLES;

-- 查看表结构
DESCRIBE users;
SHOW COLUMNS FROM users;

-- 查看表索引
SHOW INDEX FROM users;

-- 查看表状态
SHOW TABLE STATUS LIKE 'users';

-- 查看创建表的SQL
SHOW CREATE TABLE users;

-- 退出
EXIT;
QUIT;
```

### 3.2 数据库操作

**创建数据库**：
```sql
-- 创建数据库
CREATE DATABASE mydb;

-- 指定字符集
CREATE DATABASE mydb CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;

-- 如果不存在则创建
CREATE DATABASE IF NOT EXISTS mydb;

-- 删除数据库
DROP DATABASE mydb;

-- 删除数据库（如果存在）
DROP DATABASE IF EXISTS mydb;
```

### 3.3 用户和权限管理

**创建用户**：
```sql
-- 创建用户
CREATE USER 'tom'@'localhost' IDENTIFIED BY 'password123';

-- 创建用户（可以从任何主机连接）
CREATE USER 'jerry'@'%' IDENTIFIED BY 'password123';

-- 修改用户密码
ALTER USER 'tom'@'localhost' IDENTIFIED BY 'newpassword';

-- 删除用户
DROP USER 'tom'@'localhost';
```

**权限管理**：
```sql
-- 授予所有权限
GRANT ALL PRIVILEGES ON mydb.* TO 'tom'@'localhost';

-- 授予特定权限
GRANT SELECT, INSERT, UPDATE, DELETE ON mydb.* TO 'jerry'@'%';

-- 授予所有数据库的权限
GRANT SELECT, INSERT, UPDATE, DELETE ON *.* TO 'admin'@'%';

-- 刷新权限
FLUSH PRIVILEGES;

-- 查看用户权限
SHOW GRANTS FOR 'tom'@'localhost';

-- 回收权限
REVOKE DELETE ON mydb.* FROM 'jerry'@'%';
```

---

## 数据类型

### 4.1 数值类型

**整数类型**：
```sql
-- TINYINT：1字节，-128到127
CREATE TABLE test (
    age TINYINT UNSIGNED  -- 0到255
);

-- SMALLINT：2字节，-32768到32767
CREATE TABLE test (
    quantity SMALLINT
);

-- INT：4字节，-2147483648到2147483647
CREATE TABLE users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    age INT
);

-- BIGINT：8字节，大整数
CREATE TABLE orders (
    id BIGINT AUTO_INCREMENT PRIMARY KEY,
    order_number BIGINT
);
```

**浮点类型**：
```sql
-- FLOAT：单精度浮点数
CREATE TABLE products (
    id INT,
    price FLOAT(10, 2)  -- 总共10位，小数点后2位
);

-- DOUBLE：双精度浮点数
CREATE TABLE scientific_data (
    id INT,
    value DOUBLE(15, 6)
);

-- DECIMAL：精确数值，适合金额
CREATE TABLE accounts (
    id INT,
    balance DECIMAL(15, 2)  -- 15位数字，2位小数
);
```

**位类型**：
```sql
-- BIT：位字段
CREATE TABLE flags (
    id INT,
    is_active BIT(1),      -- 1位
    permissions BIT(8)     -- 8位
);

-- 插入数据
INSERT INTO flags VALUES (1, b'1', b'10101010');
```

### 4.2 字符串类型

**CHAR和VARCHAR**：
```sql
-- CHAR：固定长度字符串
CREATE TABLE test (
    country CHAR(2)  -- 固定2个字符
);

-- VARCHAR：可变长度字符串
CREATE TABLE users (
    username VARCHAR(50),
    email VARCHAR(100),
    bio VARCHAR(500)
);

-- 选择建议
-- 固定长度：身份证号、手机号、MD5
-- 可变长度：用户名、邮箱、地址
```

**TEXT类型**：
```sql
-- TEXT：长文本
CREATE TABLE articles (
    id INT,
    content TEXT
);

-- TINYTEXT：最大255字节
-- TEXT：最大64KB
-- MEDIUMTEXT：最大16MB
-- LONGTEXT：最大4GB
```

**字符串函数**：
```sql
-- 字符串长度
SELECT LENGTH('hello');           -- 5
SELECT CHAR_LENGTH('hello');      -- 5

-- 大小写转换
SELECT UPPER('hello');           -- HELLO
SELECT LOWER('HELLO');           -- hello

-- 去除空格
SELECT TRIM('  hello  ');        -- hello
SELECT LTRIM('  hello');         -- hello
SELECT RTRIM('hello  ');         -- hello

-- 字符串截取
SELECT SUBSTRING('hello', 1, 3); -- hel
SELECT SUBSTRING('hello', -3);   -- llo

-- 字符串拼接
SELECT CONCAT('hello', 'world'); -- helloworld
SELECT 'hello' + 'world';        -- helloworld（MySQL特有）

-- 字符串替换
SELECT REPLACE('hello world', 'world', 'MySQL');
-- hello MySQL
```

### 4.3 日期时间类型

**日期时间类型**：
```sql
-- DATE：日期 YYYY-MM-DD
CREATE TABLE users (
    birth_date DATE
);

-- TIME：时间 HH:MM:SS
CREATE TABLE events (
    start_time TIME
);

-- DATETIME：日期时间 YYYY-MM-DD HH:MM:SS
CREATE TABLE orders (
    created_at DATETIME
);

-- TIMESTAMP：时间戳（1970-2038年）
CREATE TABLE logs (
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- YEAR：年份
CREATE TABLE users (
    birth_year YEAR
);
```

**日期时间函数**：
```sql
-- 当前日期时间
SELECT NOW();                -- 2024-03-15 10:30:00
SELECT CURDATE();            -- 2024-03-15
SELECT CURTIME();            -- 10:30:00

-- 日期计算
SELECT DATE_ADD(NOW(), INTERVAL 1 DAY);
SELECT DATE_SUB(NOW(), INTERVAL 1 WEEK);
SELECT DATE_ADD(NOW(), INTERVAL 1 MONTH);

-- 日期格式化
SELECT DATE_FORMAT(NOW(), '%Y-%m-%d %H:%i:%s');
-- 2024-03-15 10:30:00

-- 日期差
SELECT DATEDIFF('2024-03-15', '2024-01-01');  -- 74天

-- 提取部分
SELECT YEAR(NOW());           -- 2024
SELECT MONTH(NOW());          -- 3
SELECT DAY(NOW());            -- 15
SELECT HOUR(NOW());           -- 10
```

### 4.4 JSON类型

**JSON类型（MySQL 5.7+）**：
```sql
-- 创建JSON字段
CREATE TABLE products (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100),
    attributes JSON
);

-- 插入JSON数据
INSERT INTO products (name, attributes)
VALUES ('iPhone', '{"color": "black", "storage": "256GB", "price": 799}');

-- 查询JSON字段
SELECT attributes->'$.color' FROM products;
SELECT JSON_EXTRACT(attributes, '$.color') FROM products;

-- JSON路径查询
SELECT * FROM products
WHERE attributes->'$.price' > 500;

-- JSON数组操作
INSERT INTO products (name, attributes)
VALUES ('Laptop', '{"specs": ["i7", "16GB", "512GB"]}');

SELECT JSON_EXTRACT(attributes, '$.specs[0]') FROM products;

-- JSON修改（MySQL 8.0+）
UPDATE products
SET attributes = JSON_SET(attributes, '$.price', 899)
WHERE id = 1;

-- JSON函数
SELECT JSON_KEYS(attributes) FROM products;
SELECT JSON_VALUES(attributes) FROM products;
```

---

## 表与约束

### 5.1 创建表

**基本语法**：
```sql
CREATE TABLE users (
    id BIGINT AUTO_INCREMENT PRIMARY KEY,
    username VARCHAR(50) NOT NULL,
    email VARCHAR(100) NOT NULL,
    age INT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

**表选项**：
```sql
CREATE TABLE users (
    id BIGINT AUTO_INCREMENT PRIMARY KEY,
    username VARCHAR(50) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
```

### 5.2 约束类型

**主键约束**：
```sql
-- 单列主键
CREATE TABLE users (
    id BIGINT AUTO_INCREMENT PRIMARY KEY
);

-- 多列主键
CREATE TABLE user_roles (
    user_id BIGINT,
    role_id BIGINT,
    PRIMARY KEY (user_id, role_id)
);

-- 添加主键
ALTER TABLE users ADD PRIMARY KEY (id);
```

**外键约束**：
```sql
-- 创建表时定义外键
CREATE TABLE orders (
    id BIGINT AUTO_INCREMENT PRIMARY KEY,
    user_id BIGINT NOT NULL,
    order_date DATE NOT NULL,
    FOREIGN KEY (user_id) REFERENCES users(id)
        ON DELETE CASCADE
        ON UPDATE CASCADE
);

-- 外键选项
ON DELETE CASCADE      -- 级联删除
ON DELETE SET NULL     -- 设为NULL
ON DELETE RESTRICT     -- 禁止删除（默认）
ON DELETE NO ACTION    -- 不采取行动

-- 添加外键
ALTER TABLE orders
ADD CONSTRAINT fk_user_id
FOREIGN KEY (user_id) REFERENCES users(id);
```

**唯一约束**：
```sql
-- 创建表时定义
CREATE TABLE users (
    id BIGINT AUTO_INCREMENT PRIMARY KEY,
    email VARCHAR(100) UNIQUE NOT NULL
);

-- 多列唯一
CREATE TABLE user_preferences (
    user_id BIGINT,
    preference_key VARCHAR(50),
    preference_value VARCHAR(200),
    UNIQUE (user_id, preference_key)
);
```

**检查约束（MySQL 8.0+）**：
```sql
CREATE TABLE products (
    id BIGINT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100),
    price DECIMAL(10, 2),
    quantity INT,
    CHECK (price > 0),
    CHECK (quantity >= 0)
);
```

### 5.3 修改表结构

**添加列**：
```sql
ALTER TABLE users ADD COLUMN phone VARCHAR(20);
ALTER TABLE users ADD COLUMN age INT DEFAULT 18;
ALTER TABLE users ADD COLUMN email VARCHAR(100) AFTER username;
```

**修改列**：
```sql
-- 修改列类型
ALTER TABLE users MODIFY COLUMN username VARCHAR(100);

-- 修改列名
ALTER TABLE users CHANGE COLUMN name username VARCHAR(50);

-- 修改列属性
ALTER TABLE users ALTER COLUMN age SET DEFAULT 18;
```

**删除列**：
```sql
ALTER TABLE users DROP COLUMN phone;
```

**重命名表**：
```sql
ALTER TABLE users RENAME TO customers;
```

---

## 索引优化

### 6.1 索引类型

**B-Tree索引（默认）**：
```sql
-- 普通索引
CREATE INDEX idx_users_email ON users(email);

-- 唯一索引
CREATE UNIQUE INDEX idx_users_username ON users(username);

-- 多列索引
CREATE INDEX idx_users_name_age ON users(name, age);

-- 全文索引
CREATE FULLTEXT INDEX idx_articles_content ON articles(content);
```

**Hash索引**：
```sql
-- Hash索引（Memory引擎支持）
CREATE INDEX idx_users_hash_email ON users(email) USING HASH;
```

### 6.2 索引管理

**查看索引**：
```sql
-- 查看表的所有索引
SHOW INDEX FROM users;

-- 查看索引信息
SELECT * FROM information_schema.statistics
WHERE table_name = 'users';
```

**删除索引**：
```sql
DROP INDEX idx_users_email ON users;
```

### 6.3 索引优化技巧

**1. 选择合适的索引列**：
```sql
-- 高选择性列适合建索引
CREATE INDEX idx_users_email ON users(email);  -- 好
CREATE INDEX idx_users_gender ON users(gender); -- 差（选择少）
```

**2. 最左前缀原则**：
```sql
-- 多列索引 (name, age, email)
CREATE INDEX idx_users_composite ON users(name, age, email);

-- 能使用索引的查询
WHERE name = 'Tom'
WHERE name = 'Tom' AND age = 18
WHERE name = 'Tom' AND age = 18 AND email = 'tom@example.com'

-- 不能使用索引的查询
WHERE age = 18
WHERE email = 'tom@example.com'
WHERE age = 18 AND email = 'tom@example.com'
```

**3. 避免过度索引**：
```sql
-- 每个索引都会增加写操作开销
-- 只为常用查询创建索引
```

---

## 查询高级特性

### 7.1 窗口函数（MySQL 8.0+）

**基本语法**：
```sql
-- ROW_NUMBER：连续排名
SELECT
    name,
    department,
    salary,
    ROW_NUMBER() OVER (PARTITION BY department ORDER BY salary DESC) as rank
FROM employees;

-- RANK：跳跃排名
SELECT
    name,
    salary,
    RANK() OVER (ORDER BY salary DESC) as rank
FROM employees;

-- DENSE_RANK：密集排名
SELECT
    name,
    salary,
    DENSE_RANK() OVER (ORDER BY salary DESC) as rank
FROM employees;
```

### 7.2 CTE（公用表表达式）

**基本CTE**：
```sql
WITH active_users AS (
    SELECT * FROM users WHERE is_active = 1
)
SELECT * FROM active_users WHERE age > 25;
```

**递归CTE**：
```sql
WITH RECURSIVE category_tree AS (
    -- 初始查询
    SELECT id, name, parent_id, 1 as level
    FROM categories
    WHERE parent_id IS NULL

    UNION ALL

    -- 递归查询
    SELECT c.id, c.name, c.parent_id, ct.level + 1
    FROM categories c
    JOIN category_tree ct ON c.parent_id = ct.id
)
SELECT * FROM category_tree ORDER BY level, name;
```

### 7.3 联合查询

**UNION**：
```sql
-- 合并查询（去重）
SELECT name FROM users
UNION
SELECT name FROM admins;

-- 合并查询（不去重）
SELECT name FROM users
UNION ALL
SELECT name FROM admins;
```

---

## 事务处理

### 8.1 事务基础

**事务控制语句**：
```sql
START TRANSACTION;

-- 或
BEGIN;

-- 执行SQL
UPDATE accounts SET balance = balance - 100 WHERE id = 1;
UPDATE accounts SET balance = balance + 100 WHERE id = 2;

COMMIT;

-- 或回滚
ROLLBACK;
```

### 8.2 事务隔离级别

**设置隔离级别**：
```sql
-- 查看当前隔离级别
SELECT @@transaction_isolation;

-- 设置隔离级别
SET TRANSACTION ISOLATION LEVEL READ UNCOMMITTED;
SET TRANSACTION ISOLATION LEVEL READ COMMITTED;
SET TRANSACTION ISOLATION LEVEL REPEATABLE READ;
SET TRANSACTION ISOLATION LEVEL SERIALIZABLE;
```

---

## 存储引擎

### 9.1 常用存储引擎

**InnoDB（默认推荐）**：
```sql
-- 支持事务
-- 支持外键
-- 支持行级锁
-- 崩溃恢复
-- 适合大部分应用

CREATE TABLE users (
    id INT AUTO_INCREMENT PRIMARY KEY
) ENGINE=InnoDB;
```

**MyISAM**：
```sql
-- 不支持事务
-- 表级锁
-- 查询性能好
-- 不支持崩溃恢复
-- 适合只读应用

CREATE TABLE logs (
    id INT AUTO_INCREMENT PRIMARY KEY
) ENGINE=MyISAM;
```

**Memory**：
```sql
-- 数据存储在内存
-- 查询速度极快
-- 数据易丢失
-- 适合临时数据

CREATE TABLE cache (
    id INT AUTO_INCREMENT PRIMARY KEY
) ENGINE=MEMORY;
```

### 9.2 存储引擎特点对比

| 特性 | InnoDB | MyISAM | Memory |
|-----|--------|--------|--------|
| 事务支持 | ✅ | ❌ | ❌ |
| 外键支持 | ✅ | ❌ | ❌ |
| 锁级别 | 行级 | 表级 | 表级 |
| 崩溃恢复 | ✅ | ❌ | ❌ |
| 查询性能 | 良好 | 优秀 | 极快 |
| 数据存储 | 磁盘 | 磁盘 | 内存 |

---

## 锁机制

### 10.1 锁类型

**表级锁**：
```sql
-- 读锁（共享锁）
LOCK TABLE users READ;

-- 写锁（排他锁）
LOCK TABLE users WRITE;

-- 解锁
UNLOCK TABLES;
```

**行级锁**：
```sql
-- SELECT ... FOR UPDATE（排他锁）
SELECT * FROM users WHERE id = 1 FOR UPDATE;

-- SELECT ... LOCK IN SHARE MODE（共享锁）
SELECT * FROM users WHERE id = 1 LOCK IN SHARE MODE;
```

### 10.2 死锁处理

**查看死锁**：
```sql
-- 查看当前锁等待
SHOW ENGINE INNODB STATUS;

-- 查看锁信息
SELECT * FROM information_schema.innodb_trx;
SELECT * FROM information_schema.innodb_locks;
SELECT * FROM information_schema.innodb_lock_waits;
```

---

## 视图与存储过程

### 11.1 视图

**创建视图**：
```sql
CREATE VIEW user_orders AS
SELECT
    u.id as user_id,
    u.name as user_name,
    u.email,
    COUNT(o.id) as order_count,
    SUM(o.amount) as total_amount
FROM users u
LEFT JOIN orders o ON u.id = o.user_id
GROUP BY u.id, u.name, u.email;

-- 使用视图
SELECT * FROM user_orders WHERE order_count > 0;

-- 删除视图
DROP VIEW user_orders;
```

### 11.2 存储过程

**创建存储过程**：
```sql
DELIMITER //

CREATE PROCEDURE transfer_funds(
    IN from_account INT,
    IN to_account INT,
    IN amount DECIMAL(10, 2)
)
BEGIN
    DECLARE EXIT HANDLER FOR SQLEXCEPTION
    BEGIN
        ROLLBACK;
        SELECT 'Transfer failed' as result;
    END;

    START TRANSACTION;

    -- 检查余额
    IF (SELECT balance FROM accounts WHERE id = from_account) < amount THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Insufficient funds';
    END IF;

    -- 转账
    UPDATE accounts SET balance = balance - amount WHERE id = from_account;
    UPDATE accounts SET balance = balance + amount WHERE id = to_account;

    COMMIT;

    SELECT 'Transfer successful' as result;
END //

DELIMITER ;

-- 调用存储过程
CALL transfer_funds(1, 2, 100.00);
```

---

## 触发器

### 12.1 触发器类型

**BEFORE/AFTER INSERT/UPDATE/DELETE**

**创建触发器**：
```sql
DELIMITER //

CREATE TRIGGER before_user_insert
BEFORE INSERT ON users
FOR EACH ROW
BEGIN
    -- 在插入前设置创建时间
    SET NEW.created_at = NOW();
    SET NEW.updated_at = NOW();
END //

DELIMITER ;

-- 更新触发器
DELIMITER //

CREATE TRIGGER before_user_update
BEFORE UPDATE ON users
FOR EACH ROW
BEGIN
    -- 在更新前设置更新时间
    SET NEW.updated_at = NOW();
END //

DELIMITER ;

-- 删除触发器
DROP TRIGGER before_user_insert;
```

---

## 用户权限管理

### 13.1 权限级别

**全局权限**：
```sql
-- 授予所有权限
GRANT ALL ON *.* TO 'admin'@'%' WITH GRANT OPTION;

-- 授予特定权限
GRANT SELECT, INSERT, UPDATE, DELETE ON *.* TO 'user'@'%';
```

**数据库权限**：
```sql
-- 授予数据库所有权限
GRANT ALL ON mydb.* TO 'dbuser'@'localhost';

-- 授予特定权限
GRANT SELECT, INSERT, UPDATE ON mydb.* TO 'appuser'@'%';
```

**表权限**：
```sql
GRANT SELECT, INSERT ON mydb.users TO 'appuser'@'%';
```

### 13.2 角色管理（MySQL 8.0+）

```sql
-- 创建角色
CREATE ROLE 'app_developer', 'app_readonly';

-- 授予权限给角色
GRANT ALL ON mydb.* TO 'app_developer';
GRANT SELECT ON mydb.* TO 'app_readonly';

-- 授予角色给用户
GRANT 'app_developer' TO 'developer'@'%';
GRANT 'app_readonly' TO 'readonly'@'%';

-- 设置默认角色
SET DEFAULT ROLE ALL TO 'developer'@'%';
```

---

## 备份与恢复

### 14.1 逻辑备份

**使用mysqldump**：
```bash
# 备份单个数据库
mysqldump -u root -p mydb > mydb_backup.sql

# 备份所有数据库
mysqldump -u root -p --all-databases > all_databases_backup.sql

# 只备份表结构
mysqldump -u root -p --no-data mydb > schema.sql

# 只备份表数据
mysqldump -u root -p --no-create-info mydb > data.sql

# 备份特定表
mysqldump -u root -p mydb users orders > specific_tables.sql

# 压缩备份
mysqldump -u root -p mydb | gzip > mydb_backup.sql.gz
```

**恢复数据**：
```bash
# 恢复数据库
mysql -u root -p mydb < mydb_backup.sql

# 恢复压缩备份
gunzip -c mydb_backup.sql.gz | mysql -u root -p mydb
```

### 14.2 物理备份

**使用MySQL Enterprise Backup**或**Percona XtraBackup**

---

## 性能优化

### 15.1 查询优化

**使用EXPLAIN**：
```sql
-- 查看执行计划
EXPLAIN SELECT * FROM users WHERE email = 'test@example.com';

-- 查看详细执行计划
EXPLAIN SELECT * FROM users WHERE email = 'test@example.com';

-- 执行并查看实际执行计划
EXPLAIN ANALYZE SELECT * FROM users WHERE email = 'test@example.com';
```

**执行计划分析**：
- **type**：访问类型（ALL < index < range < ref < eq_ref < const）
- **key**：使用的索引
- **rows**：扫描的行数
- **Extra**：额外信息

### 15.2 SQL优化技巧

**1. 避免SELECT \***：
```sql
-- 慢
SELECT * FROM users;

-- 快
SELECT id, name, email FROM users;
```

**2. 使用LIMIT**：
```sql
-- 限制返回行数
SELECT * FROM users LIMIT 10;

-- 分页
SELECT * FROM users LIMIT 10 OFFSET 20;
```

**3. 优化JOIN**：
```sql
-- 小表驱动大表
SELECT * FROM small_table s
JOIN large_table l ON s.id = l.small_id;
```

### 15.3 配置优化

**内存配置**：
```ini
# InnoDB缓冲池大小（物理内存的50-70%）
innodb_buffer_pool_size = 4G

# 查询缓存（MySQL 8.0已移除）
# query_cache_size = 256M

# 排序缓冲区
sort_buffer_size = 2M

# 连接缓冲区
join_buffer_size = 2M

# 表缓冲区
table_open_cache = 4000
```

---

## 主从复制

### 16.1 主从复制原理

```
主库：
├── 记录数据变更到binlog
├── 主库线程dump binlog
└── 发送给从库

从库：
├── IO线程接收binlog
├── 写入relay log
└── SQL线程执行relay log
```

### 16.2 配置主从复制

**主库配置**：
```ini
[mysqld]
server-id = 1
log_bin = mysql-bin.log
binlog_format = ROW
expire_logs_days = 7
```

**从库配置**：
```ini
[mysqld]
server-id = 2
relay_log = mysql-relay-bin.log
read_only = 1
```

**创建复制用户**：
```sql
-- 在主库上执行
CREATE USER 'repl'@'%' IDENTIFIED BY 'password';
GRANT REPLICATION SLAVE ON *.* TO 'repl'@'%';
FLUSH PRIVILEGES;
```

**启动复制**：
```sql
-- 在从库上执行
CHANGE MASTER TO
    MASTER_HOST='master_host',
    MASTER_USER='repl',
    MASTER_PASSWORD='password',
    MASTER_LOG_FILE='mysql-bin.000001',
    MASTER_LOG_POS=0;

START SLAVE;

-- 查看复制状态
SHOW SLAVE STATUS\G
```

---

## 集群方案

### 17.1 PXC集群

**Percona XtraDB Cluster**：
- 多主复制
- 同步复制
- 自动故障转移
- 数据一致性

### 17.2 MGR集群

**MySQL Group Replication**：
- 单主或多主模式
- 基于Paxos协议
- 自动检测故障
- 数据强一致性

### 17.3 分库分表

**水平分表**：
```sql
-- 按ID取模分表
INSERT INTO users_0 VALUES (...);  -- id % 4 = 0
INSERT INTO users_1 VALUES (...);  -- id % 4 = 1
INSERT INTO users_2 VALUES (...);  -- id % 4 = 2
INSERT INTO users_3 VALUES (...);  -- id % 4 = 3
```

---

## 监控与维护

### 18.1 系统监控

**查看连接数**：
```sql
-- 查看当前连接
SHOW PROCESSLIST;

-- 查看连接统计
SHOW STATUS LIKE 'Threads_connected';
SHOW STATUS LIKE 'Max_used_connections';
```

**查看慢查询**：
```sql
-- 查看慢查询数量
SHOW STATUS LIKE 'Slow_queries';

-- 查看慢查询日志
SELECT * FROM mysql.slow_log ORDER BY query_time DESC LIMIT 10;
```

### 18.2 表维护

**分析表**：
```sql
-- 分析表，更新统计信息
ANALYZE TABLE users;

-- 优化表
OPTIMIZE TABLE users;

-- 检查表
CHECK TABLE users;

-- 修复表
REPAIR TABLE users;
```

---

## 总结

### MySQL核心优势

✅ **性能优异**：查询性能出色，适合读密集型应用
✅ **简单易用**：安装配置简单，学习曲线平缓
✅ **生态成熟**：工具丰富，社区活跃
✅ **成本可控**：开源免费，TCO低
✅ **扩展性强**：主从复制、分库分表

### 适用场景

```
推荐使用：
├── Web应用（电商、CMS、论坛）
├── 中小型企业应用
├── 读密集型应用
├── 需要快速开发的项目
└── 预算有限的场景

不推荐使用：
├── 复杂查询多的分析型应用
├── 需要严格ACID的金融系统
├── 需要高级数据类型的场景
└── 需要完整SQL标准兼容的场景
```

### 学习建议

1. **实践为主**：多动手操作SQL
2. **理解索引**：索引是性能优化的关键
3. **掌握事务**：理解ACID和隔离级别
4. **学习优化**：EXPLAIN分析和SQL优化
5. **了解复制**：主从复制和高可用

MySQL是最受欢迎的开源数据库，掌握它能让你在开发中如虎添翼！