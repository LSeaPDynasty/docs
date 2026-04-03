# Redis知识全攻略

## 目录
1. [Redis基础概念](#1-redis基础概念)
2. [5种基础数据类型](#2-5种基础数据类型)
3. [持久化机制](#3-持久化机制)
4. [主从复制与哨兵](#4-主从复制与哨兵)
5. [集群模式](#5-集群模式)
6. [缓存问题与解决方案](#6-缓存问题与解决方案)
7. [性能优化](#7-性能优化)
8. [实战应用场景](#8-实战应用场景)

---

## 1. Redis基础概念

### 1.1 什么是Redis？

#### 用"超级记事本"比喻

```
传统数据库（MySQL）：
┌─────────────────────────────────┐
│  大型档案柜                     │
│  - 存储规范、持久                │
│  - 查找需要翻阅（相对慢）        │
│  - 适合重要数据                 │
└─────────────────────────────────┘

Redis：
┌─────────────────────────────────┐
│  超级记事本（内存数据库）        │
│  - 写在内存里（超快）            │
│  - 随手可查（毫秒级）            │
│  - 可以持久化到磁盘             │
│  - 适合缓存、热点数据            │
└─────────────────────────────────┘

速度对比：
MySQL查询：~100ms
Redis查询：~1ms
快100倍！
```

#### Redis特点

```
✅ 性能极高：
   - 读速度：110000次/秒
   - 写速度：81000次/秒

✅ 丰富的数据类型：
   - String、Hash、List、Set、ZSet

✅ 原子性操作：
   - 所有操作都是原子性的

✅ 支持持久化：
   - RDB（快照）
   - AOF（日志）

✅ 支持集群：
   - 主从复制
   - 哨兵模式
   - 集群模式
```

### 1.2 Redis vs MySQL

#### 用"钱包"比喻

```
MySQL = 银行账户
├─ 数据安全，永久保存
├─ 适合：重要数据（用户信息、订单）
└─ 查询相对慢

Redis = 钱包现金
├─ 快速使用，随时可花
├─ 适合：热点数据（session、缓存）
└─ 查询极快，但可能丢失

最佳实践：
- 用户余额 → 存MySQL（安全）
- 用户token → 存Redis（快速）
- 商品详情 → 存Redis（快速查询）
- 订单记录 → 存MySQL（持久化）
```

#### 对比表

| 特性 | Redis | MySQL |
|------|-------|-------|
| **存储位置** | 内存 | 磁盘 |
| **速度** | 极快（ms级） | 较慢（100ms级） |
| **数据结构** | 丰富（5种基础类型） | 表（二维） |
| **持久化** | 可选 | 天然支持 |
| **事务** | 简单事务 | 完整ACID |
| **适用场景** | 缓存、计数器、排行榜 | 持久化数据、复杂查询 |
| **容量** | 受内存限制（GB级） | 受磁盘限制（TB级） |

---

## 2. 5种基础数据类型

### 2.1 String（字符串）

#### 用"便利贴"比喻

```
String = 便利贴
├─ 可以写任何东西
├─ 最简单、最常用
└─ 存储键值对数据
```

#### 基本操作

```bash
# 设置值
SET key value
SET name "张三"
SET age 25

# 获取值
GET name
# 输出: "张三"

GET age
# 输出: "25"

# 设置过期时间（秒）
SET name "张三" EX 60  # 60秒后过期

# 设置不存在时才设置（分布式锁）
SET lock "order_123" NX EX 10
# NX: 只有key不存在时才设置
# EX: 过期时间10秒

# 批量设置
MSET key1 value1 key2 value2 key3 value3

# 批量获取
MGET key1 key2 key3

# 计数操作（原子性）
INCR counter        # counter += 1
INCRBY counter 5    # counter += 5
DECR counter        # counter -= 1
```

#### 实际应用场景

```bash
# 场景1：用户Session
SET session:userId:123 "token_data" EX 3600
# 1小时后自动过期

# 场景2：分布式锁
SET lock:order:123 "locked" NX EX 10
# 获取锁，10秒后自动释放

# 场景3：计数器
INCR article:readcount:456
# 文章阅读数+1

# 场景4：限流
INCR user:request:123
EXPIRE user:request:123 60
# 每分钟限制请求次数

# 场景5：分布式ID
INCR id:generator
# 返回：12345
```

### 2.2 Hash（哈希）

#### 用"档案袋"比喻

```
Hash = 档案袋
├─ 一个袋子装多个文件
├─ 适合存储对象
└─ 例如：用户信息（name、age、email）
```

#### 基本操作

```bash
# 设置字段
HSET user:123 name "张三"
HSET user:123 age 25
HSET user:123 email "zhangsan@example.com"

# 获取字段
HGET user:123 name
# 输出: "张三"

# 获取多个字段
HMGET user:123 name age email
# 输出: 1) "张三"
#       2) "25"
#       3) "zhangsan@example.com"

# 获取所有字段
HGETALL user:123
# 输出: 1) "name"
#       2) "张三"
#       3) "age"
#       4) "25"
#       5) "email"
#       6) "zhangsan@example.com"

# 删除字段
HDEL user:123 email

# 判断字段是否存在
HEXISTS user:123 name
# 输出: 1 (true)

# 获取所有字段名
HKEYS user:123
# 输出: 1) "name"
#       2) "age"

# 获取所有值
HVALS user:123
# 输出: 1) "张三"
#       2) "25"
```

#### 实际应用场景

```bash
# 场景1：用户信息缓存
HSET user:123 name "张三" age 25 email "zhangsan@example.com"
# 代替String存储JSON，更节省内存

# 场景2：购物车
HSET cart:user:123 product:456 2    # 商品456，数量2
HSET cart:user:123 product:789 1    # 商品789，数量1

HINCRBY cart:user:123 product:456 1  # 商品456数量+1

# 场景3：商品详情（多级缓存）
HSET product:456 name "iPhone 15" price 5999 stock 100
HINCRBY product:456 stock -10  # 库存-10

# 场景4：在线用户状态
HSET online:user:123 last_login "2024-03-27 10:15:30"
HSET online:user:123 status "online"
EXPIRE online:user:123 300  # 5分钟过期
```

### 2.3 List（列表）

#### 用"排队"比喻

```
List = 排队
├─ 有顺序，先进先出（FIFO）
├─ 或者先进后出（栈）
└─ 适合：消息队列、最新列表
```

#### 基本操作

```bash
# 从左侧插入（队头）
LPUSH list:msg "msg3"
LPUSH list:msg "msg2"
LPUSH list:msg "msg1"
# 列表: ["msg1", "msg2", "msg3"]

# 从右侧插入（队尾）
RPUSH list:msg "msg4"
# 列表: ["msg1", "msg2", "msg3", "msg4"]

# 从左侧弹出（队头）
LPOP list:msg
# 输出: "msg1"
# 列表: ["msg2", "msg3", "msg4"]

# 从右侧弹出（队尾）
RPOP list:msg
# 输出: "msg4"
# 列表: ["msg2", "msg3"]

# 获取范围内元素（不删除）
LRANGE list:msg 0 -1  # 获取所有
LRANGE list:msg 0 1   # 获取前2个

# 获取列表长度
LLEN list:msg

# 阻塞弹出（消息队列）
BLPOP queue:wait 0  # 永久阻塞，直到有数据
BRPOP queue:wait 10 # 阻塞10秒
```

#### 实际应用场景

```bash
# 场景1：消息队列
# 生产者
LPUSH queue:email "{'to':'user@example.com','subject':'hello'}"

# 消费者
RPOP queue:email
# 或者阻塞消费
BRPOP queue:email 0

# 场景2：最新文章列表
LPUSH latest:articles "article:123"
LPUSH latest:articles "article:456"
LTRIM latest:articles 0 9  # 只保留最新10篇

# 场景3：用户关注时间线
LPUSH timeline:user:123 "tweet:456"
LPUSH timeline:user:123 "tweet:789"
LRANGE timeline:user:123 0 19  # 获取最新20条

# 场景4：抽奖活动
LPUSH lottery:users "user:123"
LPUSH lottery:users "user:456"
# 抽奖：随机弹出
LRANGE lottery:users 0 -1
# 获取所有用户，随机抽取
```

### 2.4 Set（集合）

#### 用"微信群"比喻

```
Set = 微信群
├─ 成员不重复
├─ 无序
├─ 支持交集、并集、差集
└─ 适合：标签、共同好友、推荐
```

#### 基本操作

```bash
# 添加元素
SADD set:tags "Java"
SADD set:tags "Redis"
SADD set:tags "MySQL"

# 获取所有元素
SMEMBERS set:tags
# 输出: 1) "Java"
#       2) "Redis"
#       3) "MySQL"

# 判断元素是否存在
SISMEMBER set:tags "Java"
# 输出: 1 (true)

# 获取集合大小
SCARD set:tags
# 输出: 3

# 删除元素
SREM set:tags "MySQL"

# 集合运算
SADD set:a 1 2 3 4 5
SADD set:b 4 5 6 7 8

# 交集（共同元素）
SINTER set:a set:b
# 输出: 1) "4"
#       2) "5"

# 并集（所有元素）
SUNION set:a set:b
# 输出: 1) "1"
#       2) "2"
#       3) "3"
#       4) "4"
#       5) "5"
#       6) "6"
#       7) "7"
#       8) "8"

# 差集（a有但b没有的）
SDIFF set:a set:b
# 输出: 1) "1"
#       2) "2"
#       3) "3"

# 随机获取元素
SRANDMEMBER set:tags
SPOP set:tags  # 获取并删除
```

#### 实际应用场景

```bash
# 场景1：用户标签
SADD user:123:tags "程序员" "游戏迷" "旅游爱好者"
SADD user:456:tags "程序员" "音乐迷"

# 共同标签（推荐好友）
SINTER user:123:tags user:456:tags
# 输出: "程序员"

# 场景2：点赞/收藏
SADD article:123:likes "user:456"
SADD article:123:likes "user:789"

# 取消点赞
SREM article:123:likes "user:456"

# 判断是否点赞
SISMEMBER article:123:likes "user:456"

# 获取点赞数
SCARD article:123:likes

# 场景3：共同好友（推荐）
SADD user:123:friends "user:456" "user:789" "user:101"
SADD user:456:friends "user:789" "user:202" "user:303"

# 共同好友
SINTER user:123:friends user:456:friends
# 输出: "user:789"

# 场景4：抽奖（去重）
SADD lottery:pool "user:123" "user:456" "user:789"

# 抽取3个中奖者
SRANDMEMBER lottery:pool 3

# 或抽取并删除
SPOP lottery:pool 3

# 场景5：社交推荐
# 用户123关注的人
SADD user:123:following "user:456" "user:789"

# 用户456关注的人
SADD user:456:following "user:789" "user:101"

# 推荐用户123可能认识的人（二度人脉）
SDIFF user:456:following user:123:following
# 输出: "user:101"（456关注但123没关注的）
```

### 2.5 ZSet（有序集合）

#### 用"排行榜"比喻

```
ZSet = 排行榜
├─ 元素不重复
├─ 每个元素有分数（score）
├─ 按分数排序
└─ 适合：排行榜、积分榜、优先级队列
```

#### 基本操作

```bash
# 添加元素（带分数）
ZADD zset:ranking 100 "user:123"
ZADD zset:ranking 200 "user:456"
ZADD zset:ranking 150 "user:789"

# 获取范围内元素（按分数排序）
ZRANGE zset:ranking 0 -1
# 输出: 1) "user:123"  (100分)
#       2) "user:789"  (150分)
#       3) "user:456"  (200分)

# 降序（高分到低分）
ZREVRANGE zset:ranking 0 -1
# 输出: 1) "user:456"  (200分)
#       2) "user:789"  (150分)
#       3) "user:123"  (100分)

# 获取元素分数
ZSCORE zset:ranking "user:123"
# 输出: "100"

# 获取排名（从0开始）
ZRANK zset:ranking "user:123"
# 输出: 0 (第一名)

# 降序排名
ZREVRANK zset:ranking "user:123"
# 输出: 2 (倒数第一)

# 增加分数
ZINCRBY zset:ranking 50 "user:123"
# user:123的分数变成150

# 获取指定分数范围的元素
ZRANGEBYSCORE zset:ranking 100 150
# 输出: 1) "user:123"
#       2) "user:789"

# 获取排名（带分数）
ZRANGE zset:ranking 0 2 WITHSCORES
# 输出: 1) "user:123"
#       2) "100"
#       3) "user:789"
#       4) "150"

# 获取集合大小
ZCARD zset:ranking
# 输出: 3
```

#### 实际应用场景

```bash
# 场景1：排行榜
# 用户得分
ZADD ranking:daily 1500 "user:123"
ZADD ranking:daily 2000 "user:456"
ZADD ranking:daily 1800 "user:789"

# 获取Top 10
ZREVRANGE ranking:daily 0 9 WITHSCORES

# 获取用户排名
ZREVRANK ranking:daily "user:123"
# 输出: 2 (第3名)

# 场景2：积分排行榜
# 用户完成任务，加积分
ZINCRBY user:points 10 "user:123"
ZINCRBY user:points 20 "user:456"

# 获取积分榜Top 100
ZREVRANGE user:points 0 99 WITHSCORES

# 场景3：延迟队列（按时间执行）
ZADD delay:queue 1711527330 "task:123"  # 时间戳作为分数
ZADD delay:queue 1711527390 "task:456"

# 获取到期的任务
ZRANGEBYSCORE delay:queue 0 1711527330 LIMIT 0 1

# 执行后删除
ZREM delay:queue "task:123"

# 场景4：热搜榜
# 搜索词热度+1
ZINCRBY hot:search 1 "iPhone 15"

# 获取热搜Top 10
ZREVRANGE hot:search 0 9 WITHSCORES

# 场景5：范围查询（附近的人）
# 添加地理位置（用GeoHash，底层是ZSet）
GEOADD location:users 116.404 39.915 "user:123"  # 北京
GEOADD location:users 121.474 31.230 "user:456"  # 上海

# 查找附近的人（5公里内）
GEORADIUS location:users 116.404 39.915 5 km
```

---

## 3. 持久化机制

### 3.1 为什么需要持久化？

#### 用"记笔记"比喻

```
Redis = 写在白板上
├─ 快速，但断电就没了
├─ 需要拍照保存（持久化）
└─ 两种拍照方式：

RDB（快照）：
├─ 定期拍照
├─ 保存整个白板
├─ 恢复快，但可能丢失数据
└─ 💡 比喻：每小时拍一张照片

AOF（日志）：
├─ 记录每次操作
├─ 恢复时重放所有操作
├─ 数据完整，但恢复慢
└─ 💡 比喻：记录每个字的书写过程
```

### 3.2 RDB（Redis Database）

#### 工作原理

```
RDB持久化流程：

1. Redis主进程fork子进程
2. 子进程将内存数据写入临时文件
3. 用临时文件替换旧的RDB文件
4. 子进程退出

优势：
✅ 压缩文件，体积小
✅ 恢复速度快
✅ 对主进程影响小

劣势：
❌ 可能丢失数据（最后一次快照后的数据）
❌ fork耗时（数据量大时）
```

#### 配置

```bash
# redis.conf

# RDB触发条件（满足任一即可）
save 900 1      # 900秒内至少1个key变化
save 300 10     # 300秒内至少10个key变化
save 60 10000   # 60秒内至少10000个key变化

# 禁用RDB
save ""

# RDB文件名
dbfilename dump.rdb

# RDB文件目录
dir /var/lib/redis

# 压缩RDB文件
rdbcompression yes

# RDB文件校验
rdbchecksum yes
```

#### 实际应用

```bash
# 手动触发RDB快照
BGSAVE  # 后台保存（不阻塞）
SAVE    # 前台保存（阻塞，不推荐）

# 查看最近一次RDB时间
LASTSAVE

# 恢复数据
# 将dump.rdb文件放到Redis工作目录
# 重启Redis即可自动加载
```

### 3.3 AOF（Append Only File）

#### 工作原理

```
AOF持久化流程：

1. 每次写命令追加到aof_buf缓冲区
2. 根据策略写入磁盘
3. 定期重写AOF文件（压缩）

优势：
✅ 数据完整性好
✅ 可读性强（就是文本命令）
✅ 容易修复

劣势：
❌ 文件体积大
❌ 恢复速度慢
❌ 性能影响（fsync）
```

#### 配置

```bash
# redis.conf

# 开启AOF
appendonly yes

# AOF文件名
appendfilename "appendonly.aof"

# AOF同步策略
appendfsync always    # 每次写都同步（最安全，最慢）
appendfsync everysec # 每秒同步（推荐）
appendfsync no       # 由OS决定（最快，不安全）

# AOF重写配置
auto-aof-rewrite-percentage 100  # AOF文件大小是上次重写后的100%
auto-aof-rewrite-min-size 64mb   # AOF文件至少64MB才重写

# AOF加载时，是否忽略最后可能不完整的命令
aof-load-truncated yes
```

#### 实际应用

```bash
# 手动触发AOF重写
BGREWRITEAOF

# 查看AOF状态
INFO Persistence

# 输出：
# aof_enabled:1
# aof_rewrite_in_progress:0
# aof_last_rewrite_time_sec:2
# aof_current_size:12345678
```

### 3.4 RDB vs AOF

#### 对比表

| 特性 | RDB | AOF |
|------|-----|-----|
| **持久化方式** | 定时快照 | 记录每个写命令 |
| **文件大小** | 小 | 大 |
| **恢复速度** | 快 | 慢 |
| **数据完整性** | 差（会丢失） | 好（最多丢1秒） |
| **性能影响** | 小（fork子进程） | 大（根据策略） |
| **文件可读性** | 二进制，不可读 | 文本，可读 |

#### 混合持久化（推荐）

```bash
# Redis 4.0+支持混合持久化
# RDB做基础，AOF做增量

# redis.conf
aof-use-rdb-preamble yes

# 工作原理：
# 1. 重写时，先RDB快照
# 2. RDB后的增量用AOF记录
# 3. 恢复时先加载RDB，再重放AOF

# 优势：
# ✅ 文件小（RDB压缩）
# ✅ 恢复快（RDB快）
# ✅ 数据完整（AOF增量）
```

---

## 4. 主从复制与哨兵

### 4.1 主从复制

#### 用"老板和助手"比喻

```
主从复制 = 老板和助手

主库（Master）：
├─ 负责写操作
├─ 老板做决策
└─ 数据同步给助手

从库（Slave）：
├─ 负责读操作
├─ 助手执行查询
└─ 数据来自老板

优势：
✅ 读写分离（主写从读）
✅ 负载均衡
✅ 数据备份
✅ 故障恢复
```

#### 工作原理

```
主从复制流程：

1. 从库连接主库
2. 从库发送SYNC命令
3. 主库BGSAVE生成RDB
4. 主库发送RDB给从库
5. 从载入RDB
6. 主库持续发送增量命令
7. 从库执行增量命令

复制方式：
- 全量复制：第一次同步
- 增量复制：后续同步
```

#### 配置

```bash
# 主库配置（redis.conf）
bind 0.0.0.0
port 6379
daemonize yes
requirepass "master_password"
masterauth "master_password"

# 从库配置（redis.conf）
bind 0.0.0.0
port 6380
daemonize yes
slaveof 192.168.1.100 6379  # 主库IP和端口
masterauth "master_password"  # 主库密码

# 只读（从库默认）
replica-read-only yes
```

#### 实际操作

```bash
# 启动主库
redis-server /path/to/master.conf

# 启动从库
redis-server /path/to/slave.conf

# 查看复制状态
INFO replication

# 输出：
# role:master
# connected_slaves:2
# slave0:ip=192.168.1.101,port=6380,state=online,offset=123,lag=0
# slave1:ip=192.168.1.102,port=6381,state=online,offset=123,lag=1

# 或者在运行时配置从库
redis-cli -p 6380
> SLAVEOF 192.168.1.100 6379
> AUTH master_password

# 取消复制（变成独立主库）
> SLAVEOF NO ONE
```

### 4.2 哨兵模式（Sentinel）

#### 用"保安"比喻

```
哨兵 = 保安

职责：
├─ 监控主库和从库状态
├─ 主库故障时自动选举新主库
├─ 通知应用新的主库地址
└─ 自动故障转移

工作方式：
- 多个哨兵（集群）
- 定期ping主库和从库
- 主观下线（单个哨兵认为）
- 客观下线（多数哨兵认为）
- 自动故障转移
```

#### 配置

```bash
# sentinel.conf

# 哨兵端口
port 26379

# 监控主库
# <master-name> <ip> <port> <quorum>
# quorum: 几个哨兵认为主库下线才客观下线
sentinel monitor mymaster 192.168.1.100 6379 2

# 主库密码
sentinel auth-pass mymaster master_password

# 故障转移超时时间
sentinel down-after-milliseconds mymaster 5000
sentinel parallel-syncs mymaster 1
sentinel failover-timeout mymaster 30000

# 哨兵工作目录
dir /var/lib/redis

# 哨兵监控日志
logfile "/var/log/redis/sentinel.log"
```

#### 实际操作

```bash
# 启动3个哨兵（推荐奇数个）
redis-server /path/to/sentinel1.conf --sentinel
redis-server /path/to/sentinel2.conf --sentinel
redis-server /path/to/sentinel3.conf --sentinel

# 查看哨兵状态
redis-cli -p 26379
> SENTINEL masters
> SENTINEL slaves mymaster
> SENTINEL get-master-addr-by-name mymaster

# 手动故障转移（测试用）
> SENTINEL failover mymaster

# 强制下线主库
> SENTINEL ckquorum mymaster
```

#### Java连接哨兵

```java
// Spring Boot配置
spring:
  redis:
    sentinel:
      master: mymaster
      nodes:
        - 192.168.1.100:26379
        - 192.168.1.101:26379
        - 192.168.1.102:26379
      password: master_password

// 或者使用Jedis
Set<String> sentinels = new HashSet<>();
sentinels.add("192.168.1.100:26379");
sentinels.add("192.168.1.101:26379");
sentinels.add("192.168.1.102:26379");

JedisSentinelPool pool = new JedisSentinelPool(
    "mymaster",
    sentinels
);

Jedis jedis = pool.getResource();
jedis.set("key", "value");
```

---

## 5. 集群模式

### 5.1 为什么需要集群？

#### 用"图书馆"比喻

```
单机Redis：
┌─────────────────────────────────┐
│  一个图书馆                     │
│  - 容量有限（受内存限制）        │
│  - 单点故障                     │
│  - 性能瓶颈                     │
└─────────────────────────────────┘

Redis集群：
┌──────────┬──────────┬──────────┐
│ 图书馆1  │ 图书馆2  │ 图书馆3  │
│          │          │          │
│ 分片1    │ 分片2    │ 分片3    │
└──────────┴──────────┴──────────┘
      │          │          │
      └──────────┴──────────┘
           数据分散存储

优势：
✅ 容量大（横向扩展）
✅ 高可用（主从复制）
✅ 负载均衡
```

### 5.2 集群原理

#### 槽位（Slot）

```
Redis集群有16384个槽位（0-16383）

每个节点负责一部分槽位：
节点A：0-5000
节点B：5001-10000
节点C：10001-16383

数据分配：
- 根据key计算槽位：HASH_SLOT = CRC16(key) % 16384
- 数据存储在对应槽位的节点

例子：
key = "user:123"
HASH_SLOT = CRC16("user:123") % 16384 = 4567
存储在节点B（5001-10000）
```

#### 集群架构

```
┌─────────────────────────────────────────────┐
│              Redis集群                      │
│                                              │
│  ┌─────────┐  ┌─────────┐  ┌─────────┐     │
│  │ 节点A   │  │ 节点B   │  │ 节点C   │     │
│  │ 主     │  │ 主     │  │ 主     │     │
│  │ 槽位:  │  │ 槽位:  │  │ 槽位:  │     │
│  │ 0-5000 │  │ 5001-  │  │ 10001-  │     │
│  │        │  │ 10000  │  │ 16383  │     │
│  └────┬────┘  └────┬────┘  └────┬────┘     │
│       │            │            │           │
│  ┌────▼────┐  ┌───▼────┐  ┌───▼────┐     │
│  │ 节点A'  │  │ 节点B'  │  │ 节点C'  │     │
│  │ 从     │  │ 从     │  │ 从     │     │
│  └─────────┘  └─────────┘  └─────────┘     │
│                                              │
│  特点：                                      │
│  - 每个主节点有从节点                        │
│  - 主节点故障，从节点升级                    │
│  - 自动故障转移                              │
└─────────────────────────────────────────────┘
```

### 5.3 集群配置

#### 创建集群

```bash
# 准备6个节点（3主3从）
# 节点配置（redis.conf）
port 7000
cluster-enabled yes
cluster-config-file nodes-7000.conf
cluster-node-timeout 5000
appendonly yes

# 启动6个节点
redis-server redis-7000.conf
redis-server redis-7001.conf
redis-server redis-7002.conf
redis-server redis-7003.conf
redis-server redis-7004.conf
redis-server redis-7005.conf

# 创建集群（--cluster-replicas 1 表示每个主节点1个从节点）
redis-cli --cluster create \
  127.0.0.1:7000 \
  127.0.0.1:7001 \
  127.0.0.1:7002 \
  127.0.0.1:7003 \
  127.0.0.1:7004 \
  127.0.0.1:7005 \
  --cluster-replicas 1

# 输出：
# [OK] All 16384 slots covered
```

#### 集群操作

```bash
# 连接集群
redis-cli -c -p 7000

# 查看集群状态
> CLUSTER INFO

# 输出：
# cluster_state:ok
# cluster_slots_assigned:16384
# cluster_known_nodes:6
# cluster_size:3

# 查看节点
> CLUSTER NODES

# 输出：
# 1a2b3c4d... 127.0.0.1:7000@17000 myself,master - 0 0 1 connected 0-5460
# 2b3c4d5e... 127.0.0.1:7001@17001 master - 0 0 2 connected 5461-10922
# 3c4d5e6f... 127.0.0.1:7002@17002 master - 0 0 3 connected 10923-16383
# 4d5e6f7a... 127.0.0.1:7003@17003 slave 1a2b3c4d... 0 0 1 connected
# ...

# 查看key在哪个节点
> CLUSTER KEYSLOT user:123

# 输出：
# (integer) 4567

# 添加节点
redis-cli --cluster add-node 127.0.0.1:7006 127.0.0.1:7000

# 删除节点
redis-cli --cluster del-node 127.0.0.1:7000 <node-id>

# 重新分片
redis-cli --cluster reshard 127.0.0.1:7000
```

#### Java连接集群

```java
// Spring Boot配置
spring:
  redis:
    cluster:
      nodes:
        - 127.0.0.1:7000
        - 127.0.0.1:7001
        - 127.0.0.1:7002
      max-redirects: 3

// 使用
@Autowired
private StringRedisTemplate redisTemplate;

public void set(String key, String value) {
    redisTemplate.opsForValue().set(key, value);
}
```

---

## 6. 缓存问题与解决方案

### 6.1 缓存穿透

#### 问题

```
场景：查询不存在的数据

流程：
1. 应用查询Redis：key不存在
2. 应用查询MySQL：数据不存在
3. 返回空

问题：
├─ 恶意攻击：大量查询不存在的key
├─ 每次都打到数据库
└─ 数据库压力过大，可能宕机

例子：
查询id=-1的用户
查询id=999999999的用户
```

#### 解决方案

```bash
# 方案1：缓存空值
# 当MySQL查询为空时，Redis缓存空值，设置短过期时间
SET user:-1 "" EX 60

# 代码：
String user = redis.get("user:-1");
if (user == null) {
    user = mysql.query("SELECT * FROM user WHERE id = -1");
    if (user == null) {
        redis.set("user:-1", "", 60);  # 缓存空值60秒
    }
}

# 方案2：布隆过滤器
# 初始化布隆过滤器，将所有有效ID放入
BF.ADD user:filter 123
BF.ADD user:filter 456
BF.ADD user:filter 789

# 查询前先检查
BF.EXISTS user:filter 999
# 输出: 0 (不存在)
# 直接返回，不查数据库

# Redis 4.0+ 原生支持布隆过滤器
# 需要加载模块：RedisBloom

# 方案3：接口限流
# 对同一IP的请求限流
# 超过阈值直接返回
```

### 6.2 缓存击穿

#### 问题

```
场景：热点key过期

流程：
1. 热点key（如秒杀商品）过期
2. 大量请求同时查询
3. 都发现Redis没有
4. 同时查询MySQL
5. MySQL瞬间压力巨大

例子：
双11秒杀，商品缓存过期
百万用户同时抢购
```

#### 解决方案

```bash
# 方案1：热点数据永不过期
# 设置逻辑过期，不设置Redis过期时间
SET product:seckill:123 "{'id':123,'stock':100}"
# 不设置EX

# 代码：
String product = redis.get("product:seckill:123");
if (product == null) {
    # 加分布式锁
    if (redis.setnx("lock:product:123", "1", 10)) {
        product = mysql.query("SELECT * FROM product WHERE id = 123");
        redis.set("product:seckill:123", product);
        redis.del("lock:product:123");
    }
}

# 方案2：互斥锁（分布式锁）
# 只有一个线程能查数据库，其他等待
SET lock:product:123 "locked" NX EX 10

# 代码：
String product = redis.get("product:seckill:123");
if (product == null) {
    # 尝试获取锁
    if (redis.setnx("lock:product:123", "1", 10)) {
        try {
            product = mysql.query("SELECT * FROM product WHERE id = 123");
            redis.set("product:seckill:123", product, 3600);
        } finally {
            redis.del("lock:product:123");
        }
    } else {
        # 获取锁失败，等待后重试
        Thread.sleep(100);
        return getProduct(123);
    }
}

# 方案3：缓存预热
# 系统启动时，提前加载热点数据
redis.set("product:seckill:123", product, 3600);

# 定时刷新（过期前）
while (true) {
    redis.set("product:seckill:123", product, 3600);
    Thread.sleep(3000);  # 提前刷新
}
```

### 6.3 缓存雪崩

#### 问题

```
场景：大量key同时过期

流程：
1. 大量key设置相同过期时间
2. 同时过期
3. 大量请求打到数据库
4. 数据库崩溃

例子：
凌晨批量更新缓存，都设置1小时过期
1小时后全部过期
```

#### 解决方案

```bash
# 方案1：过期时间加随机值
# 避免同时过期
redis.set("key1", "value1", 3600 + random(0, 300));
redis.set("key2", "value2", 3600 + random(0, 300));
redis.set("key3", "value3", 3600 + random(0, 300));

# 代码：
public void set(String key, String value) {
    int expire = 3600 + new Random().nextInt(300);
    redis.set(key, value, expire);
}

# 方案2：多级缓存
# Redis + 本地缓存
# Redis过期，本地缓存还在

// Redis缓存
redis.set("user:123", user, 3600);

// 本地缓存（Guava Cache）
LoadingCache<String, User> localCache = CacheBuilder.newBuilder()
    .expireAfterWrite(1, TimeUnit.HOURS)
    .build(new CacheLoader<String, User>() {
        @Override
        public User load(String key) {
            return redis.get(key);
        }
    });

// 查询流程：
// 1. 查本地缓存
// 2. 本地缓存没有，查Redis
// 3. Redis没有，查数据库

# 方案3：缓存高可用
# 主从 + 哨兵
# 主库挂了，从库顶上

# 方案4：限流降级
# 数据库压力大时，限流或降级
if (redis.get("key") == null) {
    # 检查数据库负载
    if (getDbLoad() > 80) {
        # 降级：返回默认值或错误
        return "Service Unavailable";
    }
    # 正常查询
}
```

---

## 7. 性能优化

### 7.1 内存优化

#### 选择合适的数据结构

```bash
# ❌ 不好：用String存储对象
SET user:123 '{"name":"张三","age":25,"email":"zhangsan@example.com"}'

# ✅ 好：用Hash存储对象
HSET user:123 name "张三" age 25 email "zhangsan@example.com"
# 更节省内存

# ❌ 不好：用Set存储排序数据
SADD ranking "user:123" "user:456" "user:789"

# ✅ 好：用ZSet存储排序数据
ZADD ranking 100 "user:123" 200 "user:456" 150 "user:789"
# 支持按分数排序
```

#### 设置过期时间

```bash
# ❌ 不好：不设置过期时间
SET session:user:123 "token_data"

# ✅ 好：设置过期时间
SET session:user:123 "token_data" EX 3600

# 查询所有key（危险）
KEYS *  # 生产环境禁止使用，会阻塞

# ✅ 使用SCAN
SCAN 0 MATCH session:* COUNT 100
# 游标式遍历，不阻塞
```

#### 内存淘汰策略

```bash
# redis.conf

# 最大内存
maxmemory 2gb

# 淘汰策略
# volatile-lru: 从已设置过期时间的key中，淘汰最少使用的
# allkeys-lru: 从所有key中，淘汰最少使用的（推荐）
# volatile-lfu: 从已设置过期时间的key中，淘汰使用频率最低的
# allkeys-lfu: 从所有key中，淘汰使用频率最低的
# volatile-random: 随机淘汰已设置过期时间的key
# allkeys-random: 随机淘汰所有key
# volatile-ttl: 淘汰即将过期的key
# noeviction: 不淘汰，内存满时返回错误

maxmemory-policy allkeys-lru  # 推荐

# LRU（Least Recently Used）最少最近使用
# LFU（Least Frequently Used）最少频率使用
```

### 7.2 慢查询优化

#### 慢查询配置

```bash
# redis.conf

# 慢查询阈值（微秒）
slowlog-log-slower-than 10000  # 超过10ms记录

# 慢查询日志长度
slowlog-max-len 128

# 查看慢查询
SLOWLOG GET 10

# 输出：
# 1) 1) (integer) 123
#    2) (integer) 1612345678
#    3) (integer) 25000
#    4) "GET" "user:123"
# 解释：
# - 日志ID
# - 时间戳
# - 执行时长（微秒）
# - 命令
```

#### 慢查询优化

```bash
# ❌ 慢操作：KEYS
KEYS user:*
# 改用SCAN
SCAN 0 MATCH user:* COUNT 100

# ❌ 慢操作：HGETALL（大Hash）
HGETALL user:*
# 如果Hash很大，会很慢
# 改用HSCAN
HSCAN user:* 0 COUNT 100

# ❌ 慢操作：SMEMBERS（大Set）
SMEMBERS set:tags
# 改用SSCAN
SSCAN set:tags 0 COUNT 100

# ❌ 慢操作：ZRANGE（大ZSet）
ZRANGE ranking 0 -1
# 改用ZSCAN
ZSCAN ranking 0 COUNT 100

# ✅ 使用pipeline批量操作
# 不使用pipeline（慢）
for (int i = 0; i < 10000; i++) {
    redis.set("key:" + i, "value");
}
# 时间：10000次网络往返

# 使用pipeline（快）
Pipeline pipeline = redis.pipelined();
for (int i = 0; i < 10000; i++) {
    pipeline.set("key:" + i, "value");
}
pipeline.sync();
# 时间：1次网络往返
```

### 7.3 大Key优化

#### 什么是大Key？

```
大Key：
- String：value > 10KB
- Hash：字段数 > 5000
- List：元素数 > 10000
- Set：元素数 > 10000
- ZSet：元素数 > 10000

问题：
├─ 内存占用大
├─ 删除阻塞（DEL命令是同步的）
├─ 网络传输慢
└─ 主从同步慢
```

#### 大Key解决方案

```bash
# 方案1：拆分
# ❌ 不好：大String
SET big:data "very large string..."

# ✅ 好：拆分成多个key
SET big:data:1 "part1"
SET big:data:2 "part2"
SET big:data:3 "part3"

# 方案2：压缩
# 压缩后再存储
String compressed = compress(largeString);
redis.set("key", compressed);

# 方案3：异步删除
# 同步删除（阻塞）
DEL big:key

# 异步删除（不阻塞）
UNLINK big:key

# 方案4：分批处理
# ❌ 不好：一次加载全部
HGETALL big:hash

# ✅ 好：分批加载
HSCAN big:hash 0 COUNT 100
```

---

## 8. 实战应用场景

### 8.1 分布式锁

#### 场景

```
问题：多个服务同时执行任务

例子：
- 定时任务部署在多个服务器
- 每天凌晨执行
- 只允许一个服务器执行
```

#### 实现

```bash
# 加锁
SET lock:daily:task "locked" NX EX 300
# NX: 不存在才设置
# EX: 300秒后自动过期（防止死锁）

# 执行业务
# ...

# 释放锁
# ⚠️ 注意：需要验证锁是自己持有的
String lockValue = redis.get("lock:daily:task");
if ("locked".equals(lockValue)) {
    redis.del("lock:daily:task");
}

# 更安全的实现（Lua脚本）
# 保证原子性
if redis.call("get", KEYS[1]) == ARGV[1] then
    return redis.call("del", KEYS[1])
else
    return 0
end
```

#### Java实现（Redisson）

```java
// 引入Redisson
<dependency>
    <groupId>org.redisson</groupId>
    <artifactId>redisson</artifactId>
    <version>3.20.0</version>
</dependency>

// 使用
@Autowired
private RedissonClient redisson;

public void dailyTask() {
    RLock lock = redisson.getLock("lock:daily:task");

    try {
        // 尝试加锁，最多等待100秒，锁300秒后自动释放
        if (lock.tryLock(100, 300, TimeUnit.SECONDS)) {
            try {
                // 执行任务
                doTask();
            } finally {
                lock.unlock();
            }
        }
    } catch (InterruptedException e) {
        Thread.currentThread().interrupt();
    }
}

// Redisson还支持：
// - 可重入锁
// - 公平锁
// - 读写锁
// - 闭锁（CountDownLatch）
// - 信号量（Semaphore）
```

### 8.2 限流

#### 场景

```
问题：API被恶意调用

例子：
- 用户每分钟最多调用100次
- IP每秒最多调用10次
```

#### 实现

```bash
# 方案1：计数器
# 每次请求+1，设置过期时间
INCR user:123:request:count
EXPIRE user:123:request:count 60

# 检查次数
GET user:123:request:count
# 如果 > 100，拒绝

# 方案2：滑动窗口（ZSet）
# 记录每次请求时间
ZADD user:123:request:times 1711527330 "req1"
ZADD user:123:request:times 1711527331 "req2"
ZADD user:123:request:times 1711527332 "req3"

# 删除1分钟前的记录
ZREMRANGEBYSCORE user:123:request:times 0 1711527270

# 统计当前请求数
ZCARD user:123:request:times
# 如果 > 100，拒绝

# 方案3：令牌桶（Lua脚本）
# 每秒放入令牌
# 请求时消费令牌
# 没有令牌就拒绝
```

#### Java实现

```java
// 基于Redis的限流器
@Component
public class RateLimiter {

    @Autowired
    private StringRedisTemplate redisTemplate;

    public boolean allowRequest(String key, int limit, int timeout) {
        // 当前时间戳
        long now = System.currentTimeMillis();

        // 记录本次请求
        redisTemplate.opsForZSet().add(key, UUID.randomUUID().toString(), now);

        // 删除超时的记录
        redisTemplate.opsForZSet().removeRangeByScore(key, 0, now - timeout * 1000);

        // 统计当前请求数
        Long count = redisTemplate.opsForZSet().size(key);

        return count <= limit;
    }
}

// 使用
if (!rateLimiter.allowRequest("user:123:limit", 100, 60)) {
    throw new RateLimitException("请求过于频繁");
}
```

### 8.3 消息队列

#### 场景

```
问题：异步处理任务

例子：
- 用户注册后，发送欢迎邮件
- 订单支付后，通知库存系统
```

#### 实现

```bash
# 生产者
LPUSH queue:email "{'to':'user@example.com','subject':'welcome'}"

# 消费者
while (true) {
    # 阻塞式弹出
    String message = BRPOP queue:email 0

    # 处理消息
    sendEmail(message)
}

# 确认机制（需要额外实现）
# 1. 弹出消息到临时队列
# 2. 处理成功，删除临时消息
# 3. 处理失败，消息放回原队列
```

#### Java实现（Spring Data Redis）

```java
// 消息监听器
@Component
public class EmailListener {

    @RedisListener(topic = "queue:email")
    public void onMessage(String message) {
        try {
            Email email = JSON.parseObject(message, Email.class);
            emailService.send(email);
        } catch (Exception e) {
            // 处理失败，记录日志
            log.error("发送邮件失败", e);
        }
    }
}

// 发送消息
@Service
public class EmailService {

    @Autowired
    private StringRedisTemplate redisTemplate;

    public void sendEmail(Email email) {
        String message = JSON.toJSONString(email);
        redisTemplate.opsForList().leftPush("queue:email", message);
    }
}

# 注意：
# Redis作为消息队列的缺点：
# - 消息确认机制复杂
# - 没有死信队列
# - 消息持久化需要额外处理

# 更好的选择：使用RabbitMQ或Kafka
```

### 8.4 排行榜

#### 场景

```
问题：实时排行榜

例子：
- 游戏排行榜
- 销售排行榜
- 热搜榜
```

#### 实现

```bash
# 添加/更新分数
ZADD ranking:daily 1500 "user:123"
ZINCRBY ranking:daily 100 "user:123"

# 获取Top 10
ZREVRANGE ranking:daily 0 9 WITHSCORES

# 获取用户排名
ZREVRANK ranking:daily "user:123"

# 获取用户分数
ZSCORE ranking:daily "user:123"

# 按分数范围查询
# 找到分数1000-2000的用户
ZRANGEBYSCORE ranking:daily 1000 2000 WITHSCORES

# 找到分数前10的用户
ZREVRANGEBYSCORE ranking:daily +inf 1000 LIMIT 0 10
```

#### Java实现

```java
@Service
public class RankingService {

    @Autowired
    private StringRedisTemplate redisTemplate;

    // 增加分数
    public void addScore(String userId, double score) {
        redisTemplate.opsForZSet().incrementScore(
            "ranking:daily",
            userId,
            score
        );
    }

    // 获取Top N
    public List<Ranking> getTopN(int n) {
        Set<ZSetOperations.TypedTuple<String>> set =
            redisTemplate.opsForZSet().reverseRangeWithScores(
                "ranking:daily",
                0,
                n - 1
            );

        return set.stream()
            .map(tuple -> new Ranking(
                tuple.getValue(),
                tuple.getScore()
            ))
            .collect(Collectors.toList());
    }

    // 获取用户排名
    public Long getUserRank(String userId) {
        Long rank = redisTemplate.opsForZSet().reverseRank(
            "ranking:daily",
            userId
        );
        return rank != null ? rank + 1 : null;  // 排名从1开始
    }

    // 获取用户分数
    public Double getUserScore(String userId) {
        return redisTemplate.opsForZSet().score(
            "ranking:daily",
            userId
        );
    }
}
```

### 8.5 Session共享

#### 场景

```
问题：分布式系统的Session共享

例子：
- 用户登录后，Session存在服务器1
- 下次请求负载均衡到服务器2
- 服务器2没有Session，需要重新登录
```

#### 实现

```bash
# 用户登录成功，生成token
SET session:token:abc123 "{'userId':123,'name':'张三'}" EX 3600

# 每次请求携带token
# 服务端验证
GET session:token:abc123
# 返回用户信息

# 用户登出
DEL session:token:abc123
```

#### Java实现（Spring Session + Redis）

```java
// 引入依赖
<dependency>
    <groupId>org.springframework.session</groupId>
    <artifactId>spring-session-data-redis</artifactId>
</dependency>

// 配置
@EnableRedisHttpSession
@Configuration
public class SessionConfig {

    @Bean
    public LettuceConnectionFactory redisConnectionFactory() {
        return new LettuceConnectionFactory(
            new RedisStandaloneConfiguration("localhost", 6379)
        );
    }
}

// 使用
@RestController
public class LoginController {

    @PostMapping("/login")
    public String login(
        @RequestParam String username,
        @RequestParam String password,
        HttpSession session
    ) {
        // 验证用户
        User user = userService.authenticate(username, password);
        if (user != null) {
            // Session会自动存到Redis
            session.setAttribute("user", user);
            return "登录成功";
        }
        return "登录失败";
    }

    @GetMapping("/user")
    public User getUser(HttpSession session) {
        // Session会自动从Redis读取
        return (User) session.getAttribute("user");
    }
}
```

---

## 总结

### Redis知识体系

```
基础
├─ 数据类型（5种）
│   ├─ String（字符串）
│   ├─ Hash（哈希）
│   ├─ List（列表）
│   ├─ Set（集合）
│   └─ ZSet（有序集合）
│
├─ 持久化
│   ├─ RDB（快照）
│   ├─ AOF（日志）
│   └─ 混合持久化
│
├─ 高可用
│   ├─ 主从复制
│   ├─ 哨兵模式
│   └─ 集群模式
│
├─ 缓存问题
│   ├─ 缓存穿透（布隆过滤器）
│   ├─ 缓存击穿（互斥锁）
│   └─ 缓存雪崩（过期时间随机）
│
└─ 实战应用
    ├─ 分布式锁
    ├─ 限流
    ├─ 消息队列
    ├─ 排行榜
    └─ Session共享
```

### 最佳实践

```
✅ 推荐做法：
- 设置过期时间，防止内存泄漏
- 使用连接池（Lettuce/Jedis）
- 批量操作使用Pipeline
- 大Key拆分
- 使用SCAN代替KEYS
- 慢查询监控
- 主从复制 + 哨兵保证高可用
- 集群模式保证可扩展

❌ 避免做法：
- KEYS * 命令（生产环境禁止）
- 存储大Key（>10MB）
- 不设置过期时间
- 单台Redis（无备份）
- 业务逻辑放在Lua脚本中
- 用Redis做消息队列（复杂场景）
```

### 常用命令速查

```bash
# 数据操作
SET/GET
HSET/HGET
LPUSH/RPOP
SADD/SMEMBERS
ZADD/ZRANGE

# 服务器操作
INFO
CONFIG GET
CONFIG SET
FLUSHDB  # 清空当前数据库
FLUSHALL # 清空所有数据库

# 持久化
BGSAVE
LASTSAVE
BGREWRITEAOF

# 主从复制
SLAVEOF
INFO replication

# 集群
CLUSTER INFO
CLUSTER NODES
CLUSTER KEYSLOT

# 慢查询
SLOWLOG GET
```

记住：**Redis是缓存，不是数据库！重要数据一定要持久化到MySQL！**
