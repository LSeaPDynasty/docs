# PostgreSQL数据库详解

## 目录
1. [PostgreSQL简介](#postgresql简介)
2. [安装与配置](#安装与配置)
3. [基础操作](#基础操作)
4. [数据类型](#数据类型)
5. [表与约束](#表与约束)
6. [索引优化](#索引优化)
7. [查询高级特性](#查询高级特性)
8. [事务与并发控制](#事务与并发控制)
9. [函数与存储过程](#函数与存储过程)
10. [视图与物化视图](#视图与物化视图)
11. [触发器与规则](#触发器与规则)
12. [JSON支持](#json支持)
13. [全文搜索](#全文搜索)
14. [窗口函数](#窗口函数)
15. [分区表](#分区表)
16. [备份与恢复](#备份与恢复)
17. [性能优化](#性能优化)
18. [监控与维护](#监控与维护)
19. [高可用与复制](#高可用与复制)
20. [安全管理](#安全管理)

---

## PostgreSQL简介

### 1.1 什么是PostgreSQL

**比喻**：如果说数据库是汽车，MySQL是经济实用的家用轿车，那PostgreSQL就是功能齐全的豪华SUV。

**核心特点**：
- 🆓 完全开源，基于BSD许可证
- 📊 世界上最先进的开源关系型数据库
- 🔧 可扩展性极强，支持自定义类型、函数、操作符
- 📈 严格遵循SQL标准，兼容性极好
- 🛡️ 数据完整性和可靠性极高

### 1.2 PostgreSQL的优势

**强大的功能**：

```
数据类型丰富：
├── 基础类型：整数、浮点、字符串、日期
├── 高级类型：数组、JSON、JSONB、UUID
├── 几何类型：点、线、面、路径
├── 网络类型：IP地址、MAC地址、CIDR
└── 自定义类型：你可以定义自己的数据类型

查询能力强大：
├── 窗口函数：ROW_NUMBER()、RANK()、DENSE_RANK()等
├── 递归查询：WITH RECURSIVE
├── 分析函数：统计、聚合、分组
└── 全文搜索：内置强大的全文搜索引擎

并发控制优秀：
├── MVCC多版本并发控制
├── 读不阻塞写，写不阻塞读
├── 支持多种隔离级别
└── 无锁设计性能优异

扩展性强：
├── PostGIS：地理信息系统扩展
├── pgcrypto：加密函数
├── hstore：键值对存储
└── 你可以编写自己的扩展
```

### 1.3 应用场景

**适合PostgreSQL的场景**：

```
企业级应用：
├── 银行系统（数据一致性要求高）
├── 电商系统（复杂查询多）
├── ERP系统（数据结构复杂）
└── CRM系统（数据分析需求）

地理信息系统：
├── 地图服务
├── 位置查询
├── 距离计算
└── 区域分析

数据分析：
├── 数据仓库
├── 报表系统
├── 统计分析
└── 数据挖掘

混合检索：
├── 全文搜索
├── JSON数据查询
├── 关系型数据查询
└── 复杂组合查询
```

---

## 安装与配置

### 2.1 Windows安装

**下载安装**：
1. 访问 https://www.postgresql.org/download/windows/
2. 下载最新版本安装包
3. 运行安装程序
4. 设置端口（默认5432）
5. 设置超级用户密码（postgres）
6. 选择组件（pgAdmin是图形化管理工具）

**环境变量配置**：
```
PATH添加：
C:\Program Files\PostgreSQL\15\bin
```

### 2.2 Linux安装

**Ubuntu/Debian**：
```bash
# 安装PostgreSQL
sudo apt update
sudo apt install postgresql postgresql-contrib

# 启动服务
sudo systemctl start postgresql
sudo systemctl enable postgresql

# 切换到postgres用户
sudo -i -u postgres

# 进入psql
psql
```

**CentOS/RHEL**：
```bash
# 安装PostgreSQL
sudo yum install postgresql-server postgresql-contrib

# 初始化数据库
sudo postgresql-setup initdb

# 启动服务
sudo systemctl start postgresql
sudo systemctl enable postgresql
```

### 2.3 macOS安装

**使用Homebrew**：
```bash
# 安装PostgreSQL
brew install postgresql

# 启动服务
brew services start postgresql

# 或直接启动
pg_ctl -D /usr/local/var/postgres start
```

### 2.4 Docker安装

**快速启动**：
```bash
# 拉取镜像
docker pull postgres:15

# 运行容器
docker run --name postgres15 \
  -e POSTGRES_PASSWORD=mysecretpassword \
  -p 5432:5432 \
  -v /data/postgres:/var/lib/postgresql/data \
  -d postgres:15

# 连接到PostgreSQL
docker exec -it postgres15 psql -U postgres
```

### 2.5 基础配置文件

**postgresql.conf位置**：
- Windows: `C:\Program Files\PostgreSQL\15\data\postgresql.conf`
- Linux: `/etc/postgresql/15/main/postgresql.conf`

**常用配置**：
```ini
# 连接设置
listen_addresses = '*'          # 监听所有地址
port = 5432                     # 端口
max_connections = 100           # 最大连接数

# 内存设置
shared_buffers = 256MB          # 共享缓冲区
effective_cache_size = 1GB      # 有效缓存大小
work_mem = 4MB                  # 工作内存
maintenance_work_mem = 64MB     # 维护工作内存

# WAL设置
wal_buffers = 16MB              # WAL缓冲区
checkpoint_completion_target = 0.9

# 日志设置
logging_collector = on          # 启用日志收集
log_directory = 'log'           # 日志目录
log_filename = 'postgresql-%Y-%m-%d_%H%M%S.log'
log_min_duration_statement = 1000  # 记录慢查询（1秒）
```

---

## 基础操作

### 3.1 连接数据库

**命令行连接**：
```bash
# 连接到本地数据库
psql -U postgres

# 连接到指定主机和端口
psql -h localhost -p 5432 -U postgres -d mydb

# 连接时执行SQL
psql -U postgres -d mydb -c "SELECT version();"

# 执行SQL文件
psql -U postgres -d mydb -f script.sql
```

**psql常用命令**：
```bash
\h              # 查看SQL命令帮助
\?              # 查看psql命令帮助
\l              # 列出所有数据库
\c dbname       # 切换数据库
\d              # 列出当前数据库的所有表
\d table_name   # 查看表结构
\du             # 列出所有用户
\dn             # 列出所有schema
\dt             # 列出所有表
\di             # 列出所有索引
\ds             # 列出所有序列
\dv             # 列出所有视图
\q              # 退出psql

# 格式化输出
\x              # 切换扩展显示模式
\t              # 切换表头显示
\pset border 2  # 设置边框
```

### 3.2 数据库操作

**创建数据库**：
```sql
-- 创建数据库
CREATE DATABASE mydb;

-- 指定 owner 和编码
CREATE DATABASE mydb
    OWNER = postgres
    ENCODING = 'UTF8'
    LC_COLLATE = 'zh_CN.UTF-8'
    LC_CTYPE = 'zh_CN.UTF-8'
    TEMPLATE = template0;

-- 删除数据库
DROP DATABASE mydb;

-- 修改数据库
ALTER DATABASE mydb RENAME TO newdb;
ALTER DATABASE mydb OWNER TO newuser;
```

### 3.3 用户和权限管理

**创建用户**：
```sql
-- 创建用户
CREATE USER tom WITH PASSWORD 'password123';

-- 创建超级用户
CREATE SUPERUSER admin WITH PASSWORD 'admin123';

-- 修改用户密码
ALTER USER tom WITH PASSWORD 'newpassword';

-- 删除用户
DROP USER tom;
```

**权限管理**：
```sql
-- 授予数据库连接权限
GRANT CONNECT ON DATABASE mydb TO tom;

-- 授予schema权限
GRANT USAGE ON SCHEMA public TO tom;
GRANT CREATE ON SCHEMA public TO tom;

-- 授予表权限
GRANT SELECT, INSERT, UPDATE, DELETE ON TABLE users TO tom;
GRANT ALL PRIVILEGES ON TABLE users TO tom;

-- 授予序列权限
GRANT USAGE, SELECT ON SEQUENCE users_id_seq TO tom;

-- 授予所有表权限
GRANT ALL PRIVILEGES ON ALL TABLES IN SCHEMA public TO tom;

-- 回收权限
REVOKE DELETE ON TABLE users FROM tom;
```

### 3.4 Schema管理

**什么是Schema**：

```
数据库 = 大楼
Schema = 楼层
Table = 房间

一个数据库可以有多个Schema
一个Schema可以有多个表
```

**Schema操作**：
```sql
-- 创建Schema
CREATE SCHEMA myschema;

-- 在指定Schema中创建表
CREATE TABLE myschema.users (
    id SERIAL PRIMARY KEY,
    name VARCHAR(50)
);

-- 查看所有Schema
SELECT * FROM information_schema.schemata;

-- 设置搜索路径
SET search_path TO myschema, public;

-- 删除Schema（及其包含的对象）
DROP SCHEMA myschema CASCADE;

-- 删除空Schema
DROP SCHEMA myschema;
```

---

## 数据类型

### 4.1 数值类型

**整数类型**：
```sql
-- 小整数：-32768 到 +32767
CREATE TABLE test (
    small_int SMALLINT,
    integer INT,           -- 常用整数
    big_int BIGINT         -- 大整数
);

-- 自增序列
CREATE TABLE users (
    id SERIAL PRIMARY KEY,        -- 相当于BIGINT + 序列
    name VARCHAR(50)
);

-- 或者显式使用序列
CREATE SEQUENCE user_id_seq;
CREATE TABLE users (
    id BIGINT DEFAULT nextval('user_id_seq') PRIMARY KEY,
    name VARCHAR(50)
);
```

**浮点类型**：
```sql
CREATE TABLE products (
    id SERIAL PRIMARY KEY,
    price NUMERIC(10, 2),   -- 精确数值，总共10位，小数点后2位
    weight REAL,             -- 浮点数，6位精度
    rating DOUBLE PRECISION  -- 双精度浮点数，15位精度
);

-- NUMERIC适合金额等需要精确计算的场景
-- REAL/DOUBLE适合科学计算等可以接受小误差的场景
```

**serial类型**：
```sql
-- SERIAL = INT + 序列
SMALLSERIAL    -- SMALLINT + 序列
SERIAL         -- INT + 序列
BIGSERIAL      -- BIGINT + 序列

CREATE TABLE test (
    id SERIAL PRIMARY KEY,           -- 自动创建序列
    name TEXT
);

-- 等价于
CREATE SEQUENCE test_id_seq;
CREATE TABLE test (
    id INT NOT NULL DEFAULT nextval('test_id_seq') PRIMARY KEY,
    name TEXT
);
```

### 4.2 字符类型

**字符类型对比**：
```sql
CHAR(5)         -- 定长，不足5个字符会补空格
VARCHAR(5)      -- 变长，最多5个字符
TEXT            -- 变长，无长度限制

-- 性能差异很小，推荐使用VARCHAR或TEXT
CREATE TABLE users (
    username VARCHAR(50),
    email VARCHAR(100),
    bio TEXT              -- 长文本使用TEXT
);
```

**字符串函数**：
```sql
-- 字符串长度
SELECT LENGTH('hello');          -- 5
SELECT CHAR_LENGTH('hello');     -- 5

-- 大小写转换
SELECT UPPER('hello');           -- HELLO
SELECT LOWER('HELLO');           -- hello

-- 去除空格
SELECT TRIM('  hello  ');        -- hello
SELECT LTRIM('  hello');         -- hello
SELECT RTRIM('hello  ');         -- hello

-- 子串
SELECT SUBSTRING('hello', 1, 3); -- hel

-- 字符串替换
SELECT REPLACE('hello world', 'world', 'postgres');
-- hello postgres

-- 字符串连接
SELECT 'hello' || ' ' || 'world'; -- hello world
SELECT CONCAT('hello', 'world');   -- helloworld
```

### 4.3 日期时间类型

**日期时间类型**：
```sql
CREATE TABLE events (
    id SERIAL PRIMARY KEY,
    event_date DATE,                    -- 日期
    event_time TIME,                    -- 时间
    event_timestamp TIMESTAMP,          -- 日期时间（时区）
    event_timestamptz TIMESTAMPTZ,      -- 日期时间（带时区）
    event_interval INTERVAL             -- 时间间隔
);

-- 插入数据
INSERT INTO events (event_date, event_timestamp)
VALUES ('2024-03-15', '2024-03-15 14:30:00');

-- 当前时间
SELECT CURRENT_DATE;      -- 2024-03-15
SELECT CURRENT_TIME;      -- 14:30:00
SELECT CURRENT_TIMESTAMP; -- 2024-03-15 14:30:00

-- 日期计算
SELECT event_date + INTERVAL '1 day' FROM events;
SELECT event_date + INTERVAL '1 month' FROM events;
SELECT event_date - INTERVAL '1 week' FROM events;

-- 日期差
SELECT date '2024-03-15' - date '2024-01-01';  -- 74 days
```

**时间函数**：
```sql
-- 提取部分
SELECT EXTRACT(YEAR FROM CURRENT_DATE);      -- 2024
SELECT EXTRACT(MONTH FROM CURRENT_DATE);     -- 3
SELECT EXTRACT(DAY FROM CURRENT_DATE);       -- 15

-- 时间戳转换
SELECT to_timestamp(1710500000);  -- 转换为时间戳

-- 时间格式化
SELECT to_char(CURRENT_TIMESTAMP, 'YYYY-MM-DD HH24:MI:SS');
-- 2024-03-15 14:30:00
```

### 4.4 布尔类型

```sql
CREATE TABLE users (
    id SERIAL PRIMARY KEY,
    username VARCHAR(50),
    is_active BOOLEAN,    -- true/false
    is_deleted BOOLEAN DEFAULT FALSE
);

-- 插入数据
INSERT INTO users (username, is_active)
VALUES ('tom', true);

-- 或使用字面值
INSERT INTO users (username, is_active)
VALUES ('jerry', 't'), ('alice', 'f');

-- 查询
SELECT * FROM users WHERE is_active = true;
SELECT * FROM users WHERE is_active;  -- is_active为true
```

### 4.5 数组类型

**一维数组**：
```sql
CREATE TABLE products (
    id SERIAL PRIMARY KEY,
    name VARCHAR(100),
    tags TEXT[]           -- 文本数组
);

-- 插入数组
INSERT INTO products (name, tags)
VALUES ('iPhone', ARRAY['电子产品', '手机', 'Apple']);

-- 或使用花括号语法
INSERT INTO products (name, tags)
VALUES ('MacBook', '{电子产品,电脑,Apple}');

-- 访问数组元素
SELECT name, tags[1] FROM products;  -- 第一个元素（从1开始）
SELECT name, tags[1:3] FROM products; -- 第1到第3个元素

-- 数组函数
SELECT array_length(tags, 1) FROM products;  -- 数组长度
SELECT unnest(tags) FROM products;           -- 展开数组
SELECT cardinality(tags) FROM products;      -- 数组大小

-- 数组查询
SELECT * FROM products WHERE '电子产品' = ANY(tags);
SELECT * FROM products WHERE tags @> ARRAY['电子产品'];  -- 包含
```

**多维数组**：
```sql
CREATE TABLE matrix (
    id SERIAL PRIMARY KEY,
    data INT[][]         -- 二维整数数组
);

INSERT INTO matrix (data)
VALUES ('{{1,2,3},{4,5,6},{7,8,9}}');

-- 访问多维数组
SELECT data[1][2] FROM matrix;  -- 第1行第2列的元素
```

### 4.6 JSON类型

**JSON vs JSONB**：

```sql
CREATE TABLE documents (
    id SERIAL PRIMARY KEY,
    data JSON,           -- 文本存储，保留格式和空格
    metadata JSONB       -- 二进制存储，解析后的格式
);

-- 插入JSON数据
INSERT INTO documents (data, metadata)
VALUES (
    '{"name": "Tom", "age": 30, "hobbies": ["reading", "coding"]}',
    '{"name": "Tom", "age": 30, "hobbies": ["reading", "coding"]}'
);

-- 查询JSON字段
SELECT data->>'name' FROM documents;           -- Tom
SELECT metadata->>'name' FROM documents;        -- Tom

-- JSONB查询（更快）
SELECT * FROM documents WHERE metadata @> '{"name": "Tom"}';
SELECT * FROM documents WHERE metadata ? 'hobbies';  -- 包含key

-- JSONB函数
SELECT jsonb_array_elements_text(metadata->'hobbies')
FROM documents;
```

### 4.7 其他特殊类型

**UUID类型**：
```sql
-- 需要启用uuid-ossp扩展
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

CREATE TABLE users (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    username VARCHAR(50)
);

-- 生成UUID
SELECT uuid_generate_v1();  -- 基于MAC地址和时间
SELECT uuid_generate_v4();  -- 随机生成
```

**网络类型**：
```sql
CREATE TABLE network (
    id SERIAL PRIMARY KEY,
    ip INET,              -- IP地址
    mac MACADDR,          -- MAC地址
    cidr CIDR             -- 网络段
);

INSERT INTO network (ip, mac, cidr)
VALUES ('192.168.1.1', '08:00:2b:01:02:03', '192.168.1.0/24');

-- IP地址操作
SELECT ip << '192.168.1.0/24' FROM network;  -- 是否在网段内
SELECT ip >>= '192.168.1.1' FROM network;   -- 包含IP
```

**几何类型**：
```sql
CREATE TABLE geometry (
    id SERIAL PRIMARY KEY,
    point POINT,           -- 点
    line LINE,             -- 线
    lseg LSEG,             -- 线段
    box BOX,               -- 矩形
    path PATH,             -- 路径
    polygon POLYGON        -- 多边形
);

-- 插入几何数据
INSERT INTO geometry (point, box)
VALUES (POINT(10, 20), BOX(POINT(0, 0), POINT(100, 100)));

-- 几何计算
SELECT point FROM geometry WHERE box << BOX(POINT(50, 50), POINT(150, 150));
-- 计算距离
SELECT POINT(10, 20) <-> POINT(30, 40);  -- 28.2842712474619
```

---

## 表与约束

### 5.1 创建表

**基本语法**：
```sql
CREATE TABLE users (
    id BIGSERIAL PRIMARY KEY,
    username VARCHAR(50) NOT NULL,
    email VARCHAR(100) NOT NULL,
    age INTEGER,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

**表约束选项**：
```sql
CREATE TABLE users (
    id BIGSERIAL PRIMARY KEY,
    username VARCHAR(50)
        NOT NULL
        UNIQUE,
    email VARCHAR(100)
        NOT NULL
        CHECK (email ~* '^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}$'),
    age INTEGER
        CHECK (age >= 18 AND age <= 120),
    status VARCHAR(20)
        DEFAULT 'active'
        CHECK (status IN ('active', 'inactive', 'suspended')),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

### 5.2 约束类型

**主键约束**：
```sql
-- 单列主键
CREATE TABLE users (
    id BIGSERIAL PRIMARY KEY
);

-- 多列主键
CREATE TABLE user_roles (
    user_id BIGINT,
    role_id BIGINT,
    PRIMARY KEY (user_id, role_id)
);

-- 添加主键
ALTER TABLE users ADD PRIMARY KEY (id);

-- 删除主键
ALTER TABLE users DROP CONSTRAINT users_pkey;
```

**外键约束**：
```sql
CREATE TABLE orders (
    id BIGSERIAL PRIMARY KEY,
    user_id BIGINT NOT NULL,
    order_date DATE NOT NULL,
    FOREIGN KEY (user_id) REFERENCES users(id)
        ON DELETE CASCADE      -- 删除用户时级联删除订单
        ON UPDATE CASCADE      -- 更新用户ID时级联更新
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
-- 单列唯一
CREATE TABLE users (
    id BIGSERIAL PRIMARY KEY,
    email VARCHAR(100) UNIQUE NOT NULL
);

-- 多列唯一
CREATE TABLE user_preferences (
    user_id BIGINT,
    preference_key VARCHAR(50),
    preference_value TEXT,
    UNIQUE (user_id, preference_key)
);

-- 添加唯一约束
ALTER TABLE users ADD CONSTRAINT uq_email UNIQUE (email);
```

**检查约束**：
```sql
CREATE TABLE products (
    id BIGSERIAL PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    price NUMERIC(10, 2) NOT NULL,
    quantity INTEGER NOT NULL,
    CHECK (price > 0),
    CHECK (quantity >= 0)
);

-- 添加检查约束
ALTER TABLE products
ADD CONSTRAINT chk_price_positive
CHECK (price > 0);
```

**非空约束**：
```sql
-- 创建表时指定
CREATE TABLE users (
    id BIGSERIAL PRIMARY KEY,
    username VARCHAR(50) NOT NULL
);

-- 添加非空约束
ALTER TABLE users ALTER COLUMN username SET NOT NULL;

-- 删除非空约束
ALTER TABLE users ALTER COLUMN username DROP NOT NULL;
```

### 5.3 修改表结构

**添加列**：
```sql
ALTER TABLE users ADD COLUMN phone VARCHAR(20);
ALTER TABLE users ADD COLUMN age INTEGER DEFAULT 18;
```

**修改列**：
```sql
ALTER TABLE users RENAME COLUMN username TO name;
ALTER TABLE users ALTER COLUMN name TYPE VARCHAR(100);
ALTER TABLE users ALTER COLUMN age SET DEFAULT 18;
ALTER TABLE users ALTER COLUMN age DROP DEFAULT;
```

**删除列**：
```sql
ALTER TABLE users DROP COLUMN phone;
```

**重命名表**：
```sql
ALTER TABLE users RENAME TO customers;
```

**删除表**：
```sql
-- 删除表
DROP TABLE users;

-- 删除表（如果存在）
DROP TABLE IF EXISTS users;

-- 删除表及其依赖对象
DROP TABLE users CASCADE;
```

---

## 索引优化

### 6.1 索引类型

**B-tree索引（默认）**：
```sql
-- 创建B-tree索引
CREATE INDEX idx_users_email ON users(email);

-- 多列索引
CREATE INDEX idx_users_name_email ON users(name, email);

-- 唯一索引
CREATE UNIQUE INDEX idx_users_email ON users(email);

-- 条件索引（部分索引）
CREATE INDEX idx_active_users ON users(username) WHERE is_active = true;
```

**Hash索引**：
```sql
-- 只用于等值比较
CREATE INDEX idx_users_hash_email ON users USING HASH (email);

-- 适用场景：=、IN 操作
SELECT * FROM users WHERE email = 'test@example.com';
```

**GiST索引（通用搜索树）**：
```sql
-- 用于几何数据、全文搜索
CREATE INDEX idx_documents_content ON documents USING GIST(to_tsvector('english', content));

-- 几何数据
CREATE INDEX idx_geometry_point ON geometry USING GIST(point);
```

**GIN索引（倒排索引）**：
```sql
-- 用于数组、JSONB、全文搜索
CREATE INDEX idx_products_tags ON products USING GIN(tags);
CREATE INDEX idx_documents_metadata ON documents USING GIN(metadata);

-- 常用于包含查询
SELECT * FROM products WHERE tags @> ARRAY['电子产品'];
```

**BRIN索引（块范围索引）**：
```sql
-- 适用于大表，数据按顺序存储
CREATE INDEX idx_orders_date ON orders USING BRIN (order_date);

-- 适合时间序列数据
```

### 6.2 索引管理

**查看索引**：
```sql
-- 查看表的所有索引
SELECT * FROM pg_indexes WHERE tablename = 'users';

-- 查看索引详细信息
SELECT
    indexname,
    indexdef
FROM pg_indexes
WHERE tablename = 'users';

-- 查看索引大小
SELECT
    pg_size_pretty(pg_relation_size('idx_users_email'))
AS index_size;
```

**删除索引**：
```sql
DROP INDEX idx_users_email;
DROP INDEX IF EXISTS idx_users_email;
```

**重建索引**：
```sql
-- 重建索引
REINDEX INDEX idx_users_email;

-- 重建表的所有索引
REINDEX TABLE users;

-- 并发重建（不锁表）
REINDEX INDEX CONCURRENTLY idx_users_email;
```

### 6.3 索引优化技巧

**1. 选择合适的索引列**：
```sql
-- 高选择性列适合建索引
-- 性别（2个值）选择性低
-- 邮箱（几乎唯一）选择性高
CREATE INDEX idx_users_email ON users(email);  -- 好
CREATE INDEX idx_users_gender ON users(gender); -- 差
```

**2. 多列索引的列顺序**：
```sql
-- 最常用的列放前面
CREATE INDEX idx_users_status_created ON users(status, created_at);

-- 能够使用的查询
WHERE status = 'active'
WHERE status = 'active' AND created_at > '2024-01-01'
WHERE created_at > '2024-01-01'  -- 不能使用索引（跳过了第一列）
```

**3. 使用表达式索引**：
```sql
-- 对函数结果建索引
CREATE INDEX idx_users_lower_email ON users(LOWER(email));

-- 现在可以使用索引
SELECT * FROM users WHERE LOWER(email) = 'test@example.com';
```

**4. 覆盖索引**：
```sql
-- 包含所有查询字段的索引
CREATE INDEX idx_users_covering ON users(name, email, created_at);

-- 只扫描索引，不查表
SELECT name, email, created_at FROM users WHERE name = 'Tom';
```

---

## 查询高级特性

### 7.1 窗口函数

**基本语法**：
```sql
<窗口函数> OVER (
    [PARTITION BY <分组列>]
    [ORDER BY <排序列>]
    [FRAME CLAUSE]
)
```

**常用窗口函数**：

```sql
-- ROW_NUMBER：连续排名
SELECT
    name,
    department,
    salary,
    ROW_NUMBER() OVER (PARTITION BY department ORDER BY salary DESC) as rank
FROM employees;

-- RANK：跳跃排名（相同值排名相同，下一个排名跳过）
SELECT
    name,
    salary,
    RANK() OVER (ORDER BY salary DESC) as rank
FROM employees;
-- 10000: rank 1
-- 10000: rank 1
-- 9000:  rank 3 (跳过了2)

-- DENSE_RANK：密集排名（相同值排名相同，下一个排名不跳过）
SELECT
    name,
    salary,
    DENSE_RANK() OVER (ORDER BY salary DESC) as rank
FROM employees;
-- 10000: rank 1
-- 10000: rank 1
-- 9000:  rank 2 (连续)

-- NTILE：分桶
SELECT
    name,
    salary,
    NTILE(4) OVER (ORDER BY salary DESC) as quartile
FROM employees;
-- 将数据分成4组
```

**聚合函数作为窗口函数**：
```sql
SELECT
    department,
    name,
    salary,
    SUM(salary) OVER (PARTITION BY department) as dept_total,
    AVG(salary) OVER (PARTITION BY department) as dept_avg,
    COUNT(*) OVER (PARTITION BY department) as dept_count
FROM employees;
```

**偏移函数**：
```sql
-- LAG：获取前N行的值
SELECT
    date,
    revenue,
    LAG(revenue, 1) OVER (ORDER BY date) as prev_revenue,
    revenue - LAG(revenue, 1) OVER (ORDER BY date) as growth
FROM sales;

-- LEAD：获取后N行的值
SELECT
    date,
    revenue,
    LEAD(revenue, 1) OVER (ORDER BY date) as next_revenue
FROM sales;

-- FIRST_VALUE：第一个值
SELECT
    department,
    name,
    salary,
    FIRST_VALUE(salary) OVER (
        PARTITION BY department
        ORDER BY salary DESC
        ROWS BETWEEN UNBOUNDED PRECEDING AND UNBOUNDED FOLLOWING
    ) as max_salary
FROM employees;
```

### 7.2 CTE（公用表表达式）

**基本CTE**：
```sql
WITH active_users AS (
    SELECT * FROM users WHERE is_active = true
)
SELECT * FROM active_users WHERE age > 25;
```

**多CTE**：
```sql
WITH
active_users AS (
    SELECT * FROM users WHERE is_active = true
),
adult_users AS (
    SELECT * FROM active_users WHERE age >= 18
)
SELECT * FROM adult_users ORDER BY created_at DESC;
```

**递归CTE**：
```sql
-- 查询组织结构
WITH RECURSIVE org_tree AS (
    -- 初始查询：顶级节点
    SELECT id, name, parent_id, 1 as level
    FROM departments
    WHERE parent_id IS NULL

    UNION ALL

    -- 递归查询：子节点
    SELECT d.id, d.name, d.parent_id, o.level + 1
    FROM departments d
    JOIN org_tree o ON d.parent_id = o.id
)
SELECT * FROM org_tree ORDER BY level, name;

-- 生成数字序列
WITH RECURSIVE numbers AS (
    SELECT 1 as n
    UNION ALL
    SELECT n + 1 FROM numbers WHERE n < 100
)
SELECT n FROM numbers;
```

### 7.3 高级JOIN

**CROSS JOIN（交叉连接）**：
```sql
-- 生成所有组合
SELECT u.name, p.name
FROM users u
CROSS JOIN products p;
```

**NATURAL JOIN（自然连接）**：
```sql
-- 自动匹配相同名称的列
SELECT * FROM users NATURAL JOIN orders;
```

**LATERAL JOIN**：
```sql
-- 子查询可以引用前面的表
SELECT
    u.name,
    o.total_amount
FROM users u,
LATERAL (
    SELECT SUM(amount) as total_amount
    FROM orders
    WHERE user_id = u.id
) o;
```

### 7.4 高级聚合

**GROUPING SETS**：
```sql
-- 生成多个分组的结果
SELECT
    department,
    role,
    COUNT(*) as count,
    SUM(salary) as total
FROM employees
GROUP BY GROUPING SETS (
    (department, role),  -- 按部门和角色分组
    (department),         -- 只按部门分组
    ()                    -- 总计
);
```

**ROLLUP**：
```sql
-- 生成小计和总计
SELECT
    department,
    role,
    COUNT(*) as count,
    SUM(salary) as total
FROM employees
GROUP BY ROLLUP (department, role);
-- 等价于 GROUPING SETS (
--     (department, role),
--     (department),
--     ()
-- )
```

**CUBE**：
```sql
-- 生成所有可能的组合
SELECT
    department,
    role,
    location,
    COUNT(*) as count
FROM employees
GROUP BY CUBE (department, role, location);
```

### 7.5 条件表达式

**CASE表达式**：
```sql
SELECT
    name,
    score,
    CASE
        WHEN score >= 90 THEN '优秀'
        WHEN score >= 80 THEN '良好'
        WHEN score >= 60 THEN '及格'
        ELSE '不及格'
    END as grade
FROM students;
```

**COALESCE**：
```sql
-- 返回第一个非NULL值
SELECT COALESCE(NULL, NULL, 'default', NULL);
-- 结果：default

-- 实际应用
SELECT
    name,
    COALESCE(phone, email, '无联系方式') as contact
FROM users;
```

**NULLIF**：
```sql
-- 如果两个参数相等则返回NULL
SELECT NULLIF(1, 1);   -- NULL
SELECT NULLIF(1, 2);   -- 1

-- 避免除零错误
SELECT amount / NULLIF(quantity, 0) as unit_price
FROM orders;
```

**GREATEST/LEAST**：
```sql
SELECT GREATEST(10, 20, 5, 30);  -- 30
SELECT LEAST(10, 20, 5, 30);     -- 5
```

---

## 事务与并发控制

### 8.1 事务基础

**事务控制语句**：
```sql
BEGIN;

-- 执行SQL
UPDATE accounts SET balance = balance - 100 WHERE id = 1;
UPDATE accounts SET balance = balance + 100 WHERE id = 2;

COMMIT;  -- 或 ROLLBACK;
```

**事务隔离级别**：
```sql
-- 查看当前隔离级别
SHOW transaction_isolation;

-- 设置隔离级别
SET TRANSACTION ISOLATION LEVEL READ UNCOMMITTED;
SET TRANSACTION ISOLATION LEVEL READ COMMITTED;
SET TRANSACTION ISOLATION LEVEL REPEATABLE READ;
SET TRANSACTION ISOLATION LEVEL SERIALIZABLE;
```

### 8.2 并发控制

**锁模式**：
```sql
-- 行级锁
SELECT * FROM users WHERE id = 1 FOR UPDATE;           -- 排他锁
SELECT * FROM users WHERE id = 1 FOR SHARE;            -- 共享锁
SELECT * FROM users WHERE id = 1 FOR NO KEY UPDATE;    -- 无键更新锁

-- 表级锁
LOCK TABLE users IN ACCESS EXCLUSIVE MODE;
```

**锁信息查询**：
```sql
-- 查看当前锁
SELECT * FROM pg_locks;

-- 查看锁等待
SELECT
    l.pid,
    usename,
    pg_blocking_pids(l.pid) as blocked_by,
    query as blocked_query
FROM pg_locks l
JOIN pg_stat_activity ON l.pid = pid
WHERE NOT granted;
```

---

## 函数与存储过程

### 9.1 自定义函数

**SQL函数**：
```sql
CREATE OR REPLACE FUNCTION get_user_balance(user_id BIGINT)
RETURNS NUMERIC(10, 2) AS $$
    SELECT balance FROM accounts WHERE id = user_id;
$$ LANGUAGE SQL;

-- 调用
SELECT get_user_balance(1);
```

**PL/pgSQL函数**：
```sql
CREATE OR REPLACE FUNCTION calculate_tax(amount NUMERIC)
RETURNS NUMERIC(10, 2) AS $$
DECLARE
    tax_rate NUMERIC(5, 4);
    tax NUMERIC(10, 2);
BEGIN
    -- 根据金额确定税率
    IF amount < 1000 THEN
        tax_rate := 0.05;
    ELSIF amount < 5000 THEN
        tax_rate := 0.10;
    ELSE
        tax_rate := 0.15;
    END IF;

    tax := amount * tax_rate;
    RETURN tax;
END;
$$ LANGUAGE plpgsql;

-- 调用
SELECT calculate_tax(3000);
```

**返回表**：
```sql
CREATE OR REPLACE FUNCTION get_users_by_min_age(min_age INTEGER)
RETURNS TABLE (
    id BIGINT,
    name VARCHAR,
    age INTEGER
) AS $$
BEGIN
    RETURN QUERY
    SELECT id, name, age
    FROM users
    WHERE age >= min_age;
END;
$$ LANGUAGE plpgsql;

-- 调用
SELECT * FROM get_users_by_min_age(18);
```

### 9.2 存储过程

**创建存储过程**：
```sql
CREATE OR REPLACE PROCEDURE transfer_funds(
    from_account BIGINT,
    to_account BIGINT,
    amount NUMERIC(10, 2)
) AS $$
BEGIN
    -- 检查余额
    IF NOT EXISTS(SELECT 1 FROM accounts WHERE id = from_account) THEN
        RAISE EXCEPTION '源账户不存在';
    END IF;

    -- 转账
    UPDATE accounts SET balance = balance - amount WHERE id = from_account;
    UPDATE accounts SET balance = balance + amount WHERE id = to_account;

    -- 记录日志
    INSERT INTO transaction_log (from_account, to_account, amount, created_at)
    VALUES (from_account, to_account, amount, CURRENT_TIMESTAMP);

    COMMIT;
EXCEPTION
    WHEN OTHERS THEN
        ROLLBACK;
        RAISE;
END;
$$ LANGUAGE plpgsql;

-- 调用存储过程
CALL transfer_funds(1, 2, 100.00);
```

---

## 视图与物化视图

### 10.1 视图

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
```

**物化视图**：
```sql
CREATE MATERIALIZED VIEW order_summary AS
SELECT
    DATE(order_date) as date,
    COUNT(*) as order_count,
    SUM(amount) as total_amount
FROM orders
GROUP BY DATE(order_date);

-- 刷新物化视图
REFRESH MATERIALIZED VIEW order_summary;

-- 增量刷新（PostgreSQL 9.4+）
REFRESH MATERIALIZED VIEW CONCURRENTLY order_summary;

-- 删除物化视图
DROP MATERIALIZED VIEW order_summary;
```

---

## 备份与恢复

### 11.1 逻辑备份

**使用pg_dump**：
```bash
# 备份单个数据库
pg_dump -U postgres mydb > mydb_backup.sql

# 备份所有数据库
pg_dumpall -U postgres > all_databases_backup.sql

# 只备份表结构
pg_dump -U postgres --schema-only mydb > schema.sql

# 只备份表数据
pg_dump -U postgres --data-only mydb > data.sql

# 备份特定表
pg_dump -U postgres -t users -t orders mydb > specific_tables.sql

# 压缩备份
pg_dump -U postgres mydb | gzip > mydb_backup.sql.gz
```

**恢复数据**：
```bash
# 恢复数据库
psql -U postgres mydb < mydb_backup.sql

# 恢复压缩备份
gunzip -c mydb_backup.sql.gz | psql -U postgres mydb

# 恢复所有数据库
psql -U postgres < all_databases_backup.sql
```

### 11.2 物理备份

**使用pg_basebackup**：
```bash
# 全量备份
pg_basebackup -U postgres -D /backup/pg_backup -Ft -z

# 增量备份（需要先配置归档）
# 在postgresql.conf中设置：
wal_level = replica
archive_mode = on
archive_command = 'cp %p /backup/wal/%f'
```

---

## 性能优化

### 12.1 查询分析

**使用EXPLAIN**：
```sql
-- 查看执行计划
EXPLAIN SELECT * FROM users WHERE email = 'test@example.com';

-- 查看详细执行计划（实际执行）
EXPLAIN ANALYZE SELECT * FROM users WHERE email = 'test@example.com';

-- 查看更详细的信息
EXPLAIN (ANALYZE, BUFFERS, VERBOSE)
SELECT * FROM users WHERE email = 'test@example.com';
```

**执行计划解读**：
```
Seq Scan：全表扫描（慢）
Index Scan：索引扫描（快）
Bitmap Heap Scan：位图扫描
Nested Loop：嵌套循环（通常慢）
Hash Join：哈希连接（通常快）
Merge Join：合并连接（排序后连接）
```

### 12.2 配置优化

**内存配置**：
```ini
# shared_buffers：共享缓冲区，通常为系统内存的25%
shared_buffers = 4GB

# effective_cache_size：有效缓存大小，通常为系统内存的50-75%
effective_cache_size = 12GB

# work_mem：单个排序/哈希操作的内存
work_mem = 16MB

# maintenance_work_mem：维护操作的内存
maintenance_work_mem = 512MB
```

### 12.3 查询优化技巧

**1. 使用EXISTS代替IN**：
```sql
-- 慢
SELECT * FROM users WHERE id IN (SELECT user_id FROM orders);

-- 快
SELECT * FROM users WHERE EXISTS (SELECT 1 FROM orders WHERE user_id = users.id);
```

**2. 避免SELECT \***：
```sql
-- 慢
SELECT * FROM users;

-- 快
SELECT id, name FROM users;
```

**3. 使用LIMIT**：
```sql
-- 限制返回行数
SELECT * FROM users LIMIT 10;

-- 分页
SELECT * FROM users LIMIT 10 OFFSET 20;
```

---

## 监控与维护

### 13.1 系统监控

**查看活动会话**：
```sql
SELECT * FROM pg_stat_activity;
```

**查看表大小**：
```sql
SELECT
    schemaname,
    tablename,
    pg_size_pretty(pg_total_relation_size(schemaname||'.'||tablename)) as size
FROM pg_tables
ORDER BY pg_total_relation_size(schemaname||'.'||tablename) DESC;
```

**查看慢查询**：
```sql
SELECT
    query,
    calls,
    total_time,
    mean_time,
    max_time
FROM pg_stat_statements
ORDER BY mean_time DESC
LIMIT 10;
```

### 13.2 数据库维护

**VACUUM**：
```sql
-- 清理死元组
VACUUM users;

-- 分析表，更新统计信息
VACUUM ANALYZE users;

-- 完全清理（会锁表）
VACUUM FULL users;
```

**REINDEX**：
```sql
-- 重建索引
REINDEX TABLE users;

-- 并发重建索引
REINDEX INDEX CONCURRENTLY idx_users_email;
```

---

## 总结

**PostgreSQL核心优势**：

✅ **功能强大**：支持丰富的数据类型和高级特性
✅ **性能优异**：MVCC并发控制，查询优化器先进
✅ **可靠稳定**：数据完整性保证，ACID完全支持
✅ **扩展性强**：支持自定义类型、函数、索引
✅ **开源免费**：完全开源，无商业限制

**学习路径**：

```
基础操作 → 数据类型 → 表和约束 → 索引优化 →
查询高级 → 事务并发 → 函数存储 → 性能调优 →
高可用方案
```

**实践建议**：

1. 多实践：动手操作比看书更重要
2. 理解原理：了解MVCC、WAL等核心机制
3. 监控优化：定期检查性能，及时优化
4. 备份恢复：定期备份，测试恢复流程

PostgreSQL是一个功能强大、性能优异的数据库系统，掌握它能让你在数据处理方面更加得心应手！