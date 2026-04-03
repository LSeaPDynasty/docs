# JVM调试与故障排查（图文并茂版）

## 目录
1. [JVM内存结构 - 用生活例子理解](#1-jvm内存结构---用生活例子理解)
2. [如何查看内存情况](#2-如何查看内存情况)
3. [内存溢出排查 - 真实案例](#3-内存溢出排查---真实案例)
4. [CPU高负载排查](#4-cpu高负载排查)
5. [线程问题排查](#5-线程问题排查)

---

## 1. JVM内存结构 - 用生活例子理解

### 1.1 先理解JVM是什么？

想象一下：
- **Java代码** = 建筑图纸（设计图）
- **JVM** = 建筑工地（负责实际建造）
- **操作系统** = 土地（提供基础设施）

```
你的Java代码（图纸）
      ↓
   JVM（工地）
      ↓
  操作系统（土地）
```

### 1.2 JVM内存 - 用"公司办公"来比喻

想象JVM是一家公司，内存就是公司的办公空间：

```
┌─────────────────────────────────────────────────────┐
│                  JVM公司（运行中的Java程序）          │
├─────────────────────────────────────────────────────┤
│                                                      │
│  【共享区域 - 所有员工共用】                          │
│  ┌───────────────────────────────────────────────┐  │
│  │   🏢 办公区（堆内存 Heap）                     │  │
│  │                                                │  │
│  │   ┌───────────┐                               │  │
│  │   │ 新员工区   │  新来的人在这里办公           │  │
│  │   │ (新生代)  │  ┌─────┐                      │  │
│  │   │           │  │Eden │  新员工培训区         │  │
│  │   │           │  │     │                      │  │
│  │   │           │  └─────┘                      │  │
│  │   │           │  ┌────┬────┐                  │  │
│  │   │           │  │ S0 │ S1 │  晋升考察区       │  │
│  │   │           │  └────┴────┘                  │  │
│  │   └───────────┘                               │  │
│  │                                                │  │
│  │   ┌───────────┐                               │  │
│  │   │ 老员工区   │  资深员工办公区               │  │
│  │   │ (老年代)  │  更大的办公空间                │  │
│  │   └───────────┘                               │  │
│  │                                                │  │
│  └───────────────────────────────────────────────┘  │
│                                                      │
│  ┌───────────────────────────────────────────────┐  │
│  │   📚 资料室（方法区 Method Area）             │  │
│  │   - 公司规章制度（类信息）                     │  │
│  │   - 操作手册（方法代码）                       │  │
│  │   - 常用数据（常量池）                         │  │
│  └───────────────────────────────────────────────┘  │
│                                                      │
│  【每个员工独立】                                    │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐         │
│  │ 员工A工位 │  │ 员工B工位 │  │ 员工C工位 │         │
│  │ (虚拟机栈)│  │ (虚拟机栈)│  │ (虚拟机栈)│         │
│  │          │  │          │  │          │         │
│  │ 记事本   │  │ 记事本   │  │ 记事本   │         │
│  │ (局部变量)│  │ (局部变量)│  │ (局部变量)│         │
│  └──────────┘  └──────────┘  └──────────┘         │
│                                                      │
└─────────────────────────────────────────────────────┘
```

### 1.3 各区域详解 - 用实际场景说明

#### 🏢 堆内存（Heap）- 最重要的地方

**比喻：公司办公区**

```
场景：一个电商平台系统

新生代（新员工区）：
┌─────────────────────────────────────┐
│ Eden区 - 新订单处理区               │
│ ┌─────────────────────────────────┐│
│ │ 订单1、订单2、订单3...          ││ ← 每秒几千个新订单
│ │ 这些对象都是刚创建的             ││
│ └─────────────────────────────────┘│
│                                   ││
│ S0/S1区 - 晋升考察区              ││
│ 存放：经过多次GC还存活的对象       ││
└─────────────────────────────────────┘

老年代（老员工区）：
┌─────────────────────────────────────┐
│ 存放：长期存活的对象                │
│ - 用户缓存信息                      │
│ - 系统配置                          │
│ - 数据库连接池                      │
│ - Spring Bean                       │
└─────────────────────────────────────┘

工作流程：
1. 新订单进入Eden区
2. Eden满了 → 触发Minor GC → 幸存者进入S0/S1
3. 经过多次GC还活着 → 晋升到老年代
4. 老年代满了 → 触发Full GC（很慢！）
```

**真实案例：**
```
问题：双11大促时，系统响应越来越慢

原因分析：
- 新订单太多 → Eden区秒满
- 频繁Minor GC → 系统卡顿
- 大量订单存活 → 晋升到老年代
- 老年代满了 → Full GC → 系统几乎停止

解决方案：
- 增大新生代大小：-XX:NewRatio=1（新生代占一半）
- 调整Eden区比例：-XX:SurvivorRatio=8
```

#### 📚 方法区（Method Area）- 公司资料室

**比喻：存储公司规章制度的地方**

```
存放内容：
┌─────────────────────────────────┐
│ 类信息（员工档案）              │
│ - User.class                    │
│ - OrderService.class            │
│ - PaymentController.class       │
└─────────────────────────────────┘
┌─────────────────────────────────┐
│ 常量池（常用联系方式）          │
│ - "Hello World"                 │
│ - 数据库URL                     │
│ - 配置参数                      │
└─────────────────────────────────┘
┌─────────────────────────────────┐
│ JIT编译代码（快速操作手册）     │
│ 热点方法编译后的本地代码        │
└─────────────────────────────────┘

什么时候会满？
❌ 使用cglib频繁创建代理类
❌ 使用反射大量生成类
❌ 加载过多第三方jar包
```

**真实案例：**
```
问题：系统运行一段时间后崩溃
错误：OutOfMemoryError: Metaspace

原因：
项目使用了Hibernate + Spring + Dubbo
这些框架会动态创建大量代理类
Metaspace默认只256MB，不够用

解决方案：
-XX:MetaspaceSize=512m
-XX:MaxMetaspaceSize=512m
```

#### 💼 虚拟机栈（VM Stack）- 每个员工的工位

**比喻：员工的办公桌和记事本**

```
每个线程都有自己独立的栈：

Thread-1（处理订单的线程）：
┌─────────────────────────────────┐
│ 栈帧1：createOrder()            │ ← 当前正在执行
│ - orderId: "12345"              │
│ - userId: "user001"             │
│ - amount: 99.99                 │
├─────────────────────────────────┤
│ 栈帧2：validateUser()           │ ← 调用的方法
│ - userId: "user001"             │
│ - isValid: true                 │
├─────────────────────────────────┤
│ 栈帧3：checkInventory()         │ ← 更底层的方法
│ - productId: "prod001"          │
│ - stock: 100                    │
└─────────────────────────────────┘

Thread-2（发送邮件的线程）：
┌─────────────────────────────────┐
│ 栈帧1：sendEmail()              │
│ - to: "user@example.com"        │
│ - subject: "订单确认"           │
└─────────────────────────────────┘

什么时候会栈溢出？
❌ 递归调用没有出口（无限递归）
❌ 方法调用层次太深（比如几千层）
```

**真实案例：**
```
问题：系统处理某个请求时崩溃
错误：StackOverflowError

代码：
public void parseXML(Node node) {
    parseXML(node.getChild());  // ❌ 没有判断是否为null
}

原因：
XML文件有10万个节点，递归深度超过栈大小

解决方案：
1. 改用循环而不是递归
2. 或者增大栈大小：-Xss2m
```

### 1.4 垃圾回收（GC）- 公司的清洁工

**比喻：公司保洁人员定期清理办公区**

```
Minor GC（小清扫）：
┌─────────────────────────────────┐
│ 只清理新生代（新员工区）        │
│                                 │
│ 频率：很频繁（几秒一次）        │
│ 速度：很快（几毫秒）            │
│ 影响：几乎无感知                │
│                                 │
│ 场景：每秒处理1000个订单       │
│ → 处理完就丢弃                 │
│ → Eden区满了就清理             │
└─────────────────────────────────┘

Full GC（大扫除）：
┌─────────────────────────────────┐
│ 清理整个堆（新生代+老年代）    │
│                                 │
│ 频率：很少（应该）              │
│ 速度：很慢（几百毫秒到几秒）    │
│ 影响：系统会卡顿               │
│                                 │
│ 触发条件：                      │
│ - 老年代满了                   │
│ - 方法区满了                   │
│ - 手动调用System.gc()          │
└─────────────────────────────────┘

❌ 健康的GC：
   Minor GC：每分钟几次
   Full GC：一天几次或更少

❌ 不健康的GC：
   Full GC：每分钟都有 → 内存泄漏！
```

---

## 2. 如何查看内存情况

### 2.1 最简单的方法 - 看日志

#### 场景：你的应用变慢了，想知道是不是内存问题

**第一步：开启GC日志（应用启动时配置）**

```bash
# 在启动脚本中添加这些参数
java -jar app.jar \
  -Xloggc:/app/logs/gc.log \
  -XX:+PrintGCDetails \
  -XX:+PrintGCDateStamps \
  -XX:+PrintGCTimeStamps
```

**第二步：查看GC日志**

```bash
# 查看实时GC日志
tail -f /app/logs/gc.log

# 你会看到这样的输出：
```

```
📊 GC日志解读示例：

[GC (Allocation Failure) 2024-03-26T10:15:30.123+0800: 50M->45M(100M), 0.0234567 secs]
 │                      │                          │    │    │     │       └─ 耗时23毫秒
 │                      │                          │    │    │     └── 回收后->回收前(总堆)
 │                      │                          │    └─ 回收了5MB
 │                      └─ 时间戳                 └─ 新生代GC（Minor GC）
 └─ 触发原因：分配失败

[Full GC (Metadata GC Threshold) 2024-03-26T10:15:35.456+0800: 85M->80M(100M), 0.4567890 secs]
 │                              │                          │    │    │      └─ 耗时456毫秒（很慢！）
 │                              │                          │    │    └─ 回收了5MB
 │                              └─ 时间戳                 └─ 老年代GC（Full GC）
 └─ 触发原因：元空间阈值

⚠️ 问题判断：
✅ 正常：Minor GC频繁，每次几毫秒
❌ 异常：Full GC频繁，每次几百毫秒
❌ 危险：Full GC每次回收很少内存 → 内存泄漏！
```

**第三步：快速判断是否健康**

```bash
# 统计GC频率和耗时
grep "Full GC" /app/logs/gc.log | wc -l        # Full GC次数
grep "GC (Allocation Failure)" /app/logs/gc.log | wc -l  # Minor GC次数

# 判断标准：
# - Full GC 1小时超过10次 → 有问题
# - Full GC耗时超过1秒 → 有问题
# - Full GC后内存没减少 → 内存泄漏
```

### 2.2 实时监控 - jstat命令

#### 场景：线上应用正在运行，想实时看内存使用

```bash
# 第一步：找到Java进程ID
jps -l
# 输出：
# 12345 com.example.Application
# 67890 org.apache.catalina.startup.Bootstrap

# 第二步：实时监控（每秒刷新一次）
jstat -gcutil 12345 1000

# 输出（每秒刷新）：
```

```
┌───┬────┬────┬────┬────┬────┬────┬────────┬────┬─────────┬─────┐
│ S0│ S1 │  E │  O │  M │ CCS│ YGC│ YGCT   │ FGC│  FGCT   │ GCT │
├───┼────┼────┼────┼────┼────┼────┼────────┼────┼─────────┼─────┤
│0.0│10.2│45.3│75.2│80.5│70.2│ 856│ 12.345 │  23│ 123.456 │135.8│
│0.0│10.2│50.1│75.3│80.5│70.2│ 857│ 12.367 │  23│ 123.456 │135.8│
│0.0│10.2│55.8│75.3│80.5│70.2│ 858│ 12.389 │  24│ 125.789 │138.1│ ← Full GC！
└───┴────┴────┴────┴────┴────┴────┴────────┴────┴─────────┴─────┘

字段解读（看百分比）：
S0/S1 = 幸存者区使用率（正常0-100%之间来回切换）
E    = Eden区使用率（正常会快速增长，然后清零）
O    = 老年代使用率（⚠️ 超过80%要关注，超过90%危险）
M    = 元空间使用率（⚠️ 超过90%要扩容）
YGC  = 年轻代GC次数（正常：每分钟几次）
FGC  = 老年代GC次数（⚠️ 应该很少，频繁就是问题）
YGCT = 年轻代GC总耗时
FGCT = 老年代GC总耗时（⚠️ 占比太高说明卡顿严重）

健康指标：
✅ 老年代（O）稳定在60%以下
✅ Full GC（FGC）1小时不超过5次
✅ GC耗时（GCT）占比小于5%

异常指标：
❌ 老年代（O）持续增长到90%+
❌ Full GC（FGC）每分钟都有
❌ 每次Full GC后内存几乎没降 → 内存泄漏！
```

### 2.3 查看详细内存分布 - jmap命令

#### 场景：想知道具体是哪些对象占用了内存

```bash
# 第一步：查看堆内存总体情况
jmap -heap 12345

# 输出示例：
```

```
📊 堆内存详细情况：

Heap Configuration:           # 配置
   MaxHeapSize              = 2147483648 (2048.0MB)    最大堆
   NewSize                  = 44564480 (42.5MB)        新生代
   MaxNewSize               = 715653120 (682.5MB)
   OldSize                  = 89653248 (85.5MB)        老年代
   NewRatio                 = 2                        新老比例 2:1
   SurvivorRatio           = 8                        Eden:S0:S1 = 8:1:1

Heap Usage:                 # 实际使用
PS Young Generation (新生代)
   Eden Space:              # Eden区
      capacity = 3659520 (3.49MB)           容量
      used     = 3145728 (3.0MB)           已用
      free     = 513792 (0.49MB)           空闲
      85.94% used                          使用率 ⚠️快满了

   From Space:             # S0区（当前使用的幸存区）
      capacity = 524288 (0.5MB)
      used     = 524288 (0.5MB)
      free     = 0 (0.0MB)
      100.0% used                          已满

   To Space:               # S1区（当前空的幸存区）
      capacity = 524288 (0.5MB)
      used     = 0 (0.0MB)
      free     = 524288 (0.5MB)
      0.0% used

PS Old Generation (老年代)
   capacity = 89653248 (85.5MB)
   used     = 72345678 (68.99MB)
   free     = 17307570 (16.51MB)
   80.68% used                          ⚠️使用率较高

判断：
✅ Eden区85%使用率，快满了，会触发GC
⚠️ 老年代80%使用率，需要关注
❌ 如果老年代继续增长，会触发Full GC
```

```bash
# 第二步：查看对象统计（哪些对象最多）
jmap -histo:live 12345 | head -20

# 输出：
```

```
📊 对象统计（Top 20）：

 num   #instances         #bytes  class name
--------------------------------------------
  1:      123456        56789012  [C                字符数组
  2:      234567        45678901  [B                字节数组
  3:      345678        34567890  java.lang.String  字符串
  4:       45678        23456789  java.util.HashMap$Node  HashMap节点
  5:       34567        12345678  com.example.Order         ⚠️业务对象
  6:       23456         9876543  java.util.ArrayList
  7:       12345         8765432  java.util.concurrent.ConcurrentHashMap$Node
  8:        9876         7654321  [Ljava.lang.Object;
  9:        8765         6543210  com.example.User
 10:        7654         5432109  java.util.LinkedList$Node

解读：
✅ String、HashMap等常见类排在前面 → 正常
⚠️ 如果业务对象（如Order）数量异常大 → 检查是否有内存泄漏
❌ 如果某个对象数量持续增长 → 内存泄漏！

案例：
发现com.example.Order有100万个实例
正常情况：应该只有几千个（活跃订单）
结论：Order对象没有被回收，可能被缓存或集合持有
```

### 2.4 导出堆转储文件 - 深度分析

#### 场景：应用出现OOM，需要详细分析

**方法1：手动导出（应用还在运行）**

```bash
# 导出堆快照（会暂停应用几秒）
jmap -dump:live,format=b,file=/tmp/heap.hprof 12345

# 参数说明：
# live         - 只导出存活对象（推荐，文件小）
# format=b     - 二进制格式
# file         - 输出文件

# 注意：堆转储文件很大，可能几GB
# 建议在业务低峰期执行
```

**方法2：OOM时自动导出（推荐）**

```bash
# 在启动参数中添加：
java -jar app.jar \
  -XX:+HeapDumpOnOutOfMemoryError \           # OOM时自动导出
  -XX:HeapDumpPath=/app/logs/heap.hprof \     # 文件位置
  -XX:OnOutOfMemoryError="kill -9 %p"         # 可选：OOM后杀掉进程

# 当发生OOM时，会自动生成堆转储文件
# 然后可以用MAT工具分析
```

---

## 3. 内存溢出排查 - 真实案例

### 3.1 案例1：电商系统订单缓存泄漏

#### 问题现象

```
时间线：
10:00  系统启动，内存使用率30%
11:00  内存使用率50%
12:00  内存使用率70%
13:00  内存使用率85%
14:00  内存使用率95%，频繁Full GC
15:00  崩溃：OutOfMemoryError: Java heap space

用户反馈：
- 上午系统正常
- 下午越来越慢
- 最终无法访问
```

#### 排查步骤

**第一步：查看GC日志**

```bash
# 分析gc.log
grep "Full GC" gc.log | tail -20

# 发现：
# 14:00 Full GC，回收前900M，回收后850M（只回收了50M）
# 14:01 Full GC，回收前920M，回收后870M（只回收了50M）
# 14:02 Full GC，回收前940M，回收后890M（只回收了50M）

# ⚠️ 关键发现：Full GC频繁，但回收很少 → 内存泄漏！
```

**第二步：导出堆转储并分析**

```bash
# 导出堆转储
jmap -dump:live,format=b,file=heap.hprof 12345

# 用MAT打开heap.hprof
# 自动报告：Leak Suspects
```

```
🔍 MAT分析结果：

Problem Suspect 1: 订单缓存占用85%堆内存
┌─────────────────────────────────────────┐
│ com.example.OrderCache                  │
│   └─ orders (ConcurrentHashMap)         │
│        └─ 1,234,567 个Order对象         │
│            └─ 每个约1KB                 │
│                总计：约1.2GB            │
└─────────────────────────────────────────┘

查看引用链（为什么对象无法回收）：
Order对象
  └─ 被OrderCache.orders持有
      └─ OrderCache是静态变量
          └─ 永远不会被GC！

❌ 根本原因：订单缓存没有过期策略，所有订单都留在内存中
```

**第三步：定位问题代码**

```java
// ❌ 问题代码：订单服务
@Service
public class OrderService {

    // 静态缓存，永不清理
    private static final Map<String, Order> CACHE = new ConcurrentHashMap<>();

    public Order createOrder(Order order) {
        // 保存订单
        orderDao.save(order);

        // 加入缓存
        CACHE.put(order.getId(), order);  // ❌ 永远不清理

        return order;
    }

    public Order getOrder(String id) {
        return CACHE.get(id);
    }
}

// 问题分析：
// 1. 每个订单都放入缓存
// 2. 缓存没有大小限制
// 3. 缓存没有过期时间
// 4. 订单对象永远不会被GC回收
// 5. 运行时间越长，内存占用越多
```

**第四步：修复方案**

```java
// ✅ 修复方案1：使用Caffeine缓存（推荐）
@Service
public class OrderService {

    // 使用Caffeine缓存，自动过期
    private final Cache<String, Order> cache = Caffeine.newBuilder()
        .maximumSize(10000)                          // 最多10000个订单
        .expireAfterWrite(30, TimeUnit.MINUTES)     // 30分钟后过期
        .build();

    public Order createOrder(Order order) {
        orderDao.save(order);
        cache.put(order.getId(), order);  // ✅ 会自动清理
        return order;
    }

    public Order getOrder(String id) {
        return cache.getIfPresent(id);
    }
}

// ✅ 修复方案2：使用Redis缓存
@Service
public class OrderService {

    @Autowired
    private RedisTemplate<String, Order> redisTemplate;

    public Order createOrder(Order order) {
        orderDao.save(order);

        // 存入Redis，30分钟过期
        redisTemplate.opsForValue().set(
            "order:" + order.getId(),
            order,
            30,
            TimeUnit.MINUTES
        );  // ✅ Redis内存自动管理

        return order;
    }
}

// ✅ 修复方案3：使用LRU策略
@Service
public class OrderService {

    // LinkedHashMap实现LRU缓存
    private static final int MAX_SIZE = 10000;
    private static final Map<String, Order> CACHE =
        new LinkedHashMap<>(MAX_SIZE, 0.75f, true) {
            @Override
            protected boolean removeEldestEntry(Map.Entry eldest) {
                return size() > MAX_SIZE;  // 超过10000个就删除最老的
            }
        };

    public Order createOrder(Order order) {
        orderDao.save(order);
        CACHE.put(order.getId(), order);  // ✅ 超过大小限制自动清理
        return order;
    }
}
```

**第五步：验证修复效果**

```bash
# 监控修复后的内存使用
jstat -gcutil 12345 5000

# 结果对比：

修复前：
时间   老年代使用率   Full GC次数
10:00   50%            5
11:00   70%            23
12:00   85%            56
13:00   95%            124  ❌ 持续增长

修复后：
时间   老年代使用率   Full GC次数
10:00   45%            3
11:00   48%            5
12:00   46%            4
13:00   47%            5    ✅ 稳定在正常范围
```

---

### 3.2 案例2：ThreadLocal内存泄漏

#### 问题现象

```
场景：使用线程池处理任务

现象：
- 应用运行一段时间后变慢
- 查看线程数量：200个（正常）
- 但内存占用持续增长
- 最终OOM

特点：
- 内存泄漏，但不是堆内存
- 线程相关的内存问题
```

#### 排查过程

**第一步：查看线程信息**

```bash
# 查看线程堆栈
jstack 12345 > thread.log

# 发现：
# 有200个线程一直停在线程池中等待
# 线程不会销毁（线程池复用）
# 但ThreadLocal中的数据没有被清理
```

**第二步：理解ThreadLocal内存泄漏原理**

```
🔍 ThreadLocal内存泄漏原理：

线程（Thread）:
├─ ThreadLocalMap (持有ThreadLocal的值)
│   ├─ key: ThreadLocalA (弱引用) → 可能被GC
│   │   value: 大对象1MB (强引用) → 无法回收！
│   ├─ key: ThreadLocalB (弱引用) → 可能被GC
│   │   value: 大对象1MB (强引用) → 无法回收！
│   └─ ...

内存泄漏原因：
1. ThreadLocal是key（弱引用）
2. ThreadLocal的value是强引用
3. 当ThreadLocal被GC后，key变为null
4. 但value还存在，无法被访问，也无法被回收
5. 线程池中的线程一直存在
6. 所以这些value对象永远占用内存

场景：
public void processRequest() {
    ThreadLocal<BigObject> threadLocal = new ThreadLocal<>();
    threadLocal.set(new BigObject());  // 1MB对象

    // 使用完后没有remove
    // threadLocal.remove();  // ❌ 忘记调用

    // 线程返回线程池，但ThreadLocal的value还在！
}
```

**第三步：定位问题代码**

```java
// ❌ 问题代码：用户上下文管理
@Component
public class UserContext {

    private static final ThreadLocal<User> CONTEXT = new ThreadLocal<>();

    public void setUser(User user) {
        CONTEXT.set(user);  // 设置用户信息
    }

    public User getUser() {
        return CONTEXT.get();
    }

    // ❌ 没有提供清理方法
}

// 在拦截器中使用：
public class AuthInterceptor implements HandlerInterceptor {

    @Autowired
    private UserContext userContext;

    @Override
    public boolean preHandle(HttpServletRequest request,
                            HttpServletResponse response,
                            Object handler) {
        // 从token解析用户
        User user = tokenService.parseUser(request.getHeader("token"));
        userContext.setUser(user);  // 设置到ThreadLocal
        return true;
    }

    // ❌ 没有在afterCompletion中清理
}

// 内存泄漏分析：
// 1. 每个请求设置User到ThreadLocal
// 2. 请求结束，线程返回线程池
// 3. ThreadLocal的User对象没有被清理
// 4. 下一个请求复用这个线程，又设置新的User
// 5. 但旧的User对象还在（如果有多个ThreadLocal）
// 6. 随着时间推移，泄漏越来越多
```

**第四步：修复方案**

```java
// ✅ 修复方案1：使用try-finally确保清理
@Component
public class UserContext {

    private static final ThreadLocal<User> CONTEXT = new ThreadLocal<>();

    public void setUser(User user) {
        CONTEXT.set(user);
    }

    public User getUser() {
        return CONTEXT.get();
    }

    // ✅ 提供清理方法
    public void clear() {
        CONTEXT.remove();
    }
}

// 在拦截器中确保清理：
@Override
public void afterCompletion(HttpServletRequest request,
                           HttpServletResponse response,
                           Object handler,
                           Exception ex) {
    // ✅ 请求结束后清理
    userContext.clear();
}

// 或者使用try-finally：
public void processRequest() {
    try {
        userContext.setUser(user);
        // 业务逻辑
    } finally {
        userContext.clear();  // ✅ 确保清理
    }
}

// ✅ 修复方案2：使用TransmittableThreadLib（阿里开源）
// 解决线程池场景下的ThreadLocal传递问题
```

---

### 3.3 案例3：数据库连接未关闭

#### 问题现象

```
场景：高并发查询订单

现象：
- 应用刚启动正常
- 运行几分钟后变慢
- 日志报错：Could not get JDBC Connection
- 查看数据库连接池：所有连接都被占用

特点：
- 不是内存泄漏，是资源泄漏
- 导致性能问题，最终也会OOM
```

#### 排查过程

**第一步：查看数据库连接池**

```bash
# 查看连接池状态
curl http://localhost:8080/actuator/druid/datasource.json

# 发现：
{
  "ActiveCount": 100,      // 活跃连接100个
  "PoolingCount": 0,       // 空闲连接0个
  "MaxActive": 100         // 最大连接100个
}

# ⚠️ 所有连接都被占用了！
```

**第二步：查看线程堆栈**

```bash
jstack 12345 | grep -A 10 "java.sql.Connection"

# 发现大量线程阻塞在：
"pool-1-thread-1" #123: waiting for connection
  at java.lang.Object.wait(Object.java:-2)
  at com.alibaba.druid.pool.DruidDataSource.getConnectionInternal

# 分析：
# 有100个线程在等待数据库连接
# 但连接池已经满了（MaxActive=100）
# 说明之前的连接没有释放
```

**第三步：定位问题代码**

```java
// ❌ 问题代码1：没有关闭连接
@Repository
public class OrderDao {

    @Autowired
    private DataSource dataSource;

    public List<Order> getOrders() throws SQLException {
        Connection conn = dataSource.getConnection();
        Statement stmt = conn.createStatement();
        ResultSet rs = stmt.executeQuery("SELECT * FROM orders");

        List<Order> orders = new ArrayList<>();
        while (rs.next()) {
            orders.add(extractOrder(rs));
        }

        // ❌ 没有关闭连接！
        // conn.close();
        // stmt.close();
        // rs.close();

        return orders;
    }
}

// ❌ 问题代码2：异常时没有关闭
public List<Order> getOrders() {
    Connection conn = null;
    Statement stmt = null;
    ResultSet rs = null;

    try {
        conn = dataSource.getConnection();
        stmt = conn.createStatement();
        rs = stmt.executeQuery("SELECT * FROM orders");

        List<Order> orders = new ArrayList<>();
        while (rs.next()) {
            orders.add(extractOrder(rs));
        }

        return orders;
    } catch (SQLException e) {
        throw new RuntimeException(e);
        // ❌ 异常时没有关闭连接
    } finally {
        // finally中没有关闭代码
    }
}

// ❌ 问题代码3：先关闭结果集，再关闭连接（顺序错误）
finally {
    rs.close();        // 可能抛异常
    stmt.close();      // 如果上面抛异常，这行不执行
    conn.close();      // 如果上面抛异常，这行不执行
}
```

**第四步：修复方案**

```java
// ✅ 修复方案1：使用try-with-resources（推荐）
@Repository
public class OrderDao {

    @Autowired
    private DataSource dataSource;

    public List<Order> getOrders() {
        // try-with-resources自动关闭
        try (Connection conn = dataSource.getConnection();
             Statement stmt = conn.createStatement();
             ResultSet rs = stmt.executeQuery("SELECT * FROM orders")) {

            List<Order> orders = new ArrayList<>();
            while (rs.next()) {
                orders.add(extractOrder(rs));
            }

            return orders;
        } catch (SQLException e) {
            throw new RuntimeException(e);
        }
        // ✅ 自动关闭 conn、stmt、rs
    }
}

// ✅ 修复方案2：使用Spring JdbcTemplate（最推荐）
@Repository
public class OrderDao {

    @Autowired
    private JdbcTemplate jdbcTemplate;

    public List<Order> getOrders() {
        // Spring自动管理连接
        return jdbcTemplate.query(
            "SELECT * FROM orders",
            new OrderRowMapper()
        );
        // ✅ 不需要手动关闭连接
    }
}

// ✅ 修复方案3：使用MyBatis
@Mapper
public interface OrderMapper {

    @Select("SELECT * FROM orders")
    List<Order> selectAll();

    // ✅ MyBatis自动管理连接
}

// ✅ 修复方案4：手动关闭（正确姿势）
finally {
    // 按顺序关闭，每个都try-catch
    if (rs != null) {
        try {
            rs.close();
        } catch (SQLException e) {
            log.error("关闭ResultSet失败", e);
        }
    }
    if (stmt != null) {
        try {
            stmt.close();
        } catch (SQLException e) {
            log.error("关闭Statement失败", e);
        }
    }
    if (conn != null) {
        try {
            conn.close();
        } catch (SQLException e) {
            log.error("关闭Connection失败", e);
        }
    }
}
```

---

## 4. CPU高负载排查

### 4.1 问题识别

#### 场景1：CPU使用率持续100%

```bash
# 第一步：查看系统CPU使用率
top

# 输出：
PID   USER  PR  NI  VIRT  RES  %CPU  %MEM  TIME+  COMMAND
12345 user  20   0   2.0g  1.5g 100.0 15.0  1:23.45 java

# 发现Java进程占用100% CPU

# 第二步：查看线程级别的CPU使用率
top -p 12345 -H

# 按Shift+H切换到线程视图

# 输出：
PID   USER  PR  NI  VIRT  RES  %CPU  %MEM  TIME+  COMMAND
12346 user  20   0   2.0g  1.5g  98.5 15.0  0:45.23 java  ← 最高的
12347 user  20   0   2.0g  1.5g  1.5  15.0  0:01.23 java

# 记下CPU最高的线程PID：12346
```

#### 场景2：系统响应慢，但CPU使用率不高

```bash
# 查看CPU负载
uptime

# 输出：
load average: 10.5, 8.3, 7.2

# 分析：
# load average: 1分钟、5分钟、15分钟平均负载
# 如果是4核CPU，负载超过4就说明负载高
# 这里负载10.5，说明很忙

# 但CPU使用率不高 → 可能是：
# 1. 大量线程在等待IO（数据库、网络）
# 2. 大量线程在等待锁
# 3. 频繁上下文切换
```

### 4.2 排查步骤

#### 死循环导致的CPU高

```bash
# 第一步：找到CPU高的线程PID
top -p 12345 -H
# 假设是：12346

# 第二步：转换为16进制
printf "%x\n" 12346
# 输出：303a

# 第三步：查看线程堆栈
jstack 12345 | grep -A 20 "303a"

# 输出：
"Thread-2" #23 prio=5 os_prio=0 tid=0x00007f1234ab8000 nid=0x303a runnable[0x00007f1234567000]
   java.lang.Thread.State: RUNNABLE
        at com.example.BadService.process(BadService.java:45)
        at com.example.BadService.run(BadService.java:30)
        at java.lang.Thread.run(Thread.java:748)

# 发现线程一直停在BadService.process方法的45行

# 第四步：查看代码
```

```java
// ❌ 问题代码：死循环
@Service
public class BadService {

    public void process() {
        while (true) {  // ❌ 死循环
            // 忘记了break或返回条件
            doSomething();
        }
    }

    // 或者：
    public void process() {
        while (hasData) {
            processData();
            // ❌ hasData永远不会变为false
        }
    }

    // 或者：
    public void process(List<String> data) {
        int i = 0;
        while (i < data.size()) {
            // ❌ 忘记了 i++
            System.out.println(data.get(i));
        }
    }
}

// ✅ 修复方案：
@Service
public class GoodService {

    private volatile boolean running = true;

    public void process() {
        while (running) {  // ✅ 可以退出
            doSomething();
        }
    }

    public void stop() {
        running = false;  // ✅ 停止循环
    }

    // 或者：
    public void process(List<String> data) {
        for (int i = 0; i < data.size(); i++) {  // ✅ 正确的循环
            System.out.println(data.get(i));
        }
    }
}
```

#### 正则表达式回溯导致CPU高

```bash
# 问题现象：
# 调用某个接口时，CPU突然100%
# 持续几秒甚至几十秒

# 排查：
jstack <pid> | grep -A 20 "RUNNABLE"

# 发现：
at java.util.regex.Pattern$GroupMatch.match(Pattern.java:1234)
at java.util.regex.Pattern$Loop.match(Pattern.java:2345)

# 定位到正则表达式问题
```

```java
// ❌ 问题代码：危险的嵌套量词
public boolean validateEmail(String email) {
    // ❌ 这个正则会导致回溯爆炸
    String regex = "^([a-zA-Z0-9]+)+@([a-zA-Z0-9]+)+$";
    return Pattern.matches(regex, email);
}

// 测试：
String email = "aaaaaaaaaaaaaaaaaaaaaaaaaaaa@b.com";
// 正则引擎会尝试所有可能的组合
// 时间复杂度：指数级增长
// 导致CPU长时间100%

// ✅ 修复方案：
public boolean validateEmailFixed(String email) {
    // 使用更简单的正则
    String regex = "^[a-zA-Z0-9]+@[a-zA-Z0-9]+$";
    return Pattern.matches(regex, email);
}

// 或者使用Apache Commons EmailValidator
public boolean validateEmailBest(String email) {
    return EmailValidator.getInstance().isValid(email);
}
```

#### 频繁Full GC导致CPU高

```bash
# 问题现象：
# CPU使用率高，但大部分是sys（系统CPU）
# 应用响应慢

# 查看：
jstat -gcutil 12345 1000

# 发现：
Full GC频繁，每秒都有

# 原因：
# Full GC需要CPU资源
# 如果堆内存设置过小
# 会导致频繁GC，CPU占用高
```

```bash
# 解决方案：
# 调整JVM参数，增大堆内存

# 之前：
-Xms512m -Xmx512m

# 之后：
-Xms2g -Xmx2g
-XX:+UseG1GC

# 重启应用后，GC频率降低，CPU使用率下降
```

---

## 5. 线程问题排查

### 5.1 死锁排查

#### 问题现象

```
现象：
- 某些请求一直不响应
- 日志停在某个地方不动
- CPU使用率正常，但业务卡住

用户反馈：
"我的订单一直处理中，都等了10分钟了"
```

#### 排查步骤

**第一步：自动检测死锁**

```bash
# 使用jstack自动检测
jstack 12345

# 输出末尾会有：
Found one Java-level deadlock:
============================:
"Thread-1":
  waiting to lock monitor 0x00007f1234ab7800 (object 0x000000076f3b8d30),
  which is held by "Thread-0"
"Thread-0":
  waiting to lock monitor 0x00007f1234ab7c00 (object 0x000000076f3b8e40),
  which is held by "Thread-1"

Java stack information for the threads listed above:
============================:

"Thread-1":
    at com.example.BadService.transferA(BadService.java:23)
    - waiting to lock <0x000000076f3b8d30> (a java.lang.Object)
    - locked <0x000000076f3b8e40> (a java.lang.Object)
"Thread-0":
    at com.example.BadService.transferB(BadService.java:31)
    - waiting to lock <0x000000076f3b8e40> (a java.lang.Object)
    - locked <0x000000076f3b8d30> (a java.lang.Object)

# ⚠️ 发现死锁！
# Thread-1持有锁B，等待锁A
# Thread-0持有锁A，等待锁B
# 互相等待，死锁！
```

**第二步：定位代码**

```java
// ❌ 问题代码：转账死锁
@Service
public class BadService {

    private final Object lockA = new Object();
    private final Object lockB = new Object();

    // 转账：从账户A转到账户B
    public void transferAtoB(Account a, Account b, double amount) {
        synchronized (lockA) {  // 先获取锁A
            try {
                Thread.sleep(100);  // 模拟处理时间
            } catch (InterruptedException e) {
                e.printStackTrace();
            }
            synchronized (lockB) {  // 再获取锁B
                a.debit(amount);
                b.credit(amount);
            }
        }
    }

    // 转账：从账户B转到账户A
    public void transferBtoA(Account a, Account b, double amount) {
        synchronized (lockB) {  // ❌ 先获取锁B（顺序不同！）
            try {
                Thread.sleep(100);  // 模拟处理时间
            } catch (InterruptedException e) {
                e.printStackTrace();
            }
            synchronized (lockA) {  // 再获取锁A
                b.debit(amount);
                a.credit(amount);
            }
        }
    }
}

// 死锁场景：
// 线程1：执行transferAtoB，获取了锁A，等待锁B
// 线程2：执行transferBtoA，获取了锁B，等待锁A
// 结果：互相等待，死锁！
```

**第三步：修复方案**

```java
// ✅ 修复方案1：统一锁顺序（最简单）
@Service
public class GoodService {

    private final Object lockA = new Object();
    private final Object lockB = new Object();

    // 转账：从账户A转到账户B
    public void transferAtoB(Account a, Account b, double amount) {
        // ✅ 总是先锁ID小的账户
        Object firstLock = a.getId() < b.getId() ? lockA : lockB;
        Object secondLock = a.getId() < b.getId() ? lockB : lockA;

        synchronized (firstLock) {
            synchronized (secondLock) {
                a.debit(amount);
                b.credit(amount);
            }
        }
    }

    // 转账：从账户B转到账户A
    public void transferBtoA(Account a, Account b, double amount) {
        // ✅ 同样的顺序
        Object firstLock = a.getId() < b.getId() ? lockA : lockB;
        Object secondLock = a.getId() < b.getId() ? lockB : lockA;

        synchronized (firstLock) {
            synchronized (secondLock) {
                b.debit(amount);
                a.credit(amount);
            }
        }
    }
}

// ✅ 修复方案2：使用tryLock（更灵活）
@Service
public class BetterService {

    private final ReentrantLock lockA = new ReentrantLock();
    private final ReentrantLock lockB = new ReentrantLock();

    public void transfer(Account a, Account b, double amount) {
        while (true) {
            // 尝试获取锁A
            if (lockA.tryLock()) {
                try {
                    // 尝试获取锁B
                    if (lockB.tryLock()) {
                        try {
                            // 业务逻辑
                            a.debit(amount);
                            b.credit(amount);
                            return;  // 成功，退出
                        } finally {
                            lockB.unlock();
                        }
                    }
                } finally {
                    lockA.unlock();
                }
            }

            // 随机休眠，避免活锁
            try {
                Thread.sleep(new Random().nextInt(10));
            } catch (InterruptedException e) {
                Thread.currentThread().interrupt();
                throw new RuntimeException(e);
            }
        }
    }
}
```

### 5.2 线程池耗尽

#### 问题现象

```
场景：高峰期，系统无法处理新请求

日志：
RejectedExecutionException: Task java.util.concurrent.FutureTask@7f3b8d30 rejected from java.util.concurrent.ThreadPoolExecutor@12345678[Running, pool size = 200, active threads = 200, queued tasks = 0, completed tasks = 5000]

原因：
线程池满了，无法接受新任务
```

#### 排查步骤

**第一步：查看线程池配置**

```bash
# 查看线程堆栈
jstack 12345 | grep "pool-" | wc -l

# 发现：有200个线程在运行

# 查看这些线程在做什么
jstack 12345 | grep -A 10 "pool-"

# 发现：大部分线程都卡在：
at java.net.SocketInputStream.socketRead0(Native Method)
at java.net.SocketInputStream.read(SocketInputStream.java:123)
- waiting to lock <...>

# 分析：线程在等待网络IO，无法处理新任务
```

**第二步：定位问题**

```java
// ❌ 问题代码：线程池配置不当
@Configuration
public class ThreadPoolConfig {

    @Bean
    public ThreadPoolTaskExecutor taskExecutor() {
        ThreadPoolTaskExecutor executor = new ThreadPoolTaskExecutor();
        executor.setCorePoolSize(200);      // ❌ 核心线程太多
        executor.setMaxPoolSize(200);       // ❌ 最大线程数=核心数
        executor.setQueueCapacity(0);       // ❌ 队列容量为0
        executor.setKeepAliveSeconds(60);
        executor.initialize();
        return executor;
    }
}

// 问题分析：
// 1. 核心线程数200，意味着创建200个线程
// 2. 队列容量0，新任务直接创建线程或拒绝
// 3. 最大线程数=核心数，意味着无法扩容
// 4. 如果这200个线程都在等待IO，新任务就被拒绝

// ❌ 问题代码：任务执行时间过长
@Service
public class LongRunningService {

    @Async("taskExecutor")
    public void processOrder(Order order) {
        // ❌ 调用外部API，可能很慢
        String result = httpClient.post("https://external-api.com", order);

        // ❌ 如果外部API响应慢（10秒），线程就阻塞10秒
        // 在这10秒内，这个线程无法处理其他任务

        // ❌ 如果200个线程都在等待外部API
        // 线程池就耗尽了
    }
}
```

**第三步：修复方案**

```java
// ✅ 修复方案1：合理配置线程池
@Configuration
public class ThreadPoolConfig {

    @Bean
    public ThreadPoolTaskExecutor taskExecutor() {
        ThreadPoolTaskExecutor executor = new ThreadPoolTaskExecutor();

        // CPU密集型：核心线程数 = CPU核心数 + 1
        // IO密集型：核心线程数 = CPU核心数 * 2
        executor.setCorePoolSize(20);      // ✅ 降低核心线程数
        executor.setMaxPoolSize(100);      // ✅ 允许扩容
        executor.setQueueCapacity(500);    // ✅ 增加队列容量
        executor.setKeepAliveSeconds(60);
        executor.setThreadNamePrefix("async-");
        executor.setRejectedExecutionHandler(new ThreadPoolExecutor.CallerRunsPolicy());
        executor.initialize();
        return executor;
    }
}

// ✅ 修复方案2：使用异步HTTP客户端
@Service
public class AsyncHttpService {

    @Autowired
    private AsyncRestTemplate restTemplate;

    @Async("taskExecutor")
    public CompletableFuture<Order> processOrderAsync(Order order) {
        // ✅ 使用异步HTTP，不阻塞线程
        return restTemplate.postForEntity(
            "https://external-api.com",
            order,
            Order.class
        ).thenApply(response -> response.getBody());
    }
}

// ✅ 修复方案3：设置超时
@Service
public class TimeoutService {

    @Autowired
    private RestTemplate restTemplate;

    @Async("taskExecutor")
    public void processOrder(Order order) {
        try {
            // ✅ 设置超时时间
            restTemplate.getRequestFactory().setConnectTimeout(3000);  // 3秒
            restTemplate.getRequestFactory().setReadTimeout(5000);     // 5秒

            String result = restTemplate.postForObject(
                "https://external-api.com",
                order,
                String.class
            );

        } catch (ResourceAccessException e) {
            // ✅ 超时后快速失败，不阻塞线程
            log.error("调用外部API超时", e);
        }
    }
}

// ✅ 修复方案4：使用熔断器（Resilience4j）
@Service
public class CircuitBreakerService {

    @Autowired
    private RestTemplate restTemplate;

    private final CircuitBreaker circuitBreaker = CircuitBreaker.ofDefaults("externalApi");

    @Async("taskExecutor")
    public void processOrder(Order order) {
        // ✅ 使用熔断器
        CircuitBreaker.decorateCallable(
            circuitBreaker,
            () -> restTemplate.postForObject(
                "https://external-api.com",
                order,
                String.class
            )
        ).call();
    }
}
```

---

## 总结

### 快速排查流程图

```
问题发生
    ↓
┌─────────────────────────────────────┐
│ 1. 看症状                           │
├─────────────────────────────────────┤
│ 内存占用高？CPU高？响应慢？          │
│ 记录时间、现象、错误日志             │
└─────────────────────────────────────┘
    ↓
┌─────────────────────────────────────┐
│ 2. 查看进程                         │
├─────────────────────────────────────┤
│ jps -l                              │
│ 找到问题进程PID                      │
└─────────────────────────────────────┘
    ↓
┌─────────────────────────────────────┐
│ 3. 根据症状选择工具                 │
├─────────────────────────────────────┤
│ 内存问题 → jmap, jstat, MAT         │
│ CPU问题  → top, jstack              │
│ 线程问题 → jstack                    │
└─────────────────────────────────────┘
    ↓
┌─────────────────────────────────────┐
│ 4. 分析定位                         │
├─────────────────────────────────────┤
│ 找到问题代码                        │
│ 分析根本原因                        │
└─────────────────────────────────────┘
    ↓
┌─────────────────────────────────────┐
│ 5. 修复验证                         │
├─────────────────────────────────────┤
│ 代码修复或参数调整                  │
│ 监控验证效果                        │
└─────────────────────────────────────┘
```

### 常用命令速查表

| 问题 | 命令 | 说明 |
|------|------|------|
| 找进程 | `jps -lvm` | 列出所有Java进程 |
| 看内存 | `jmap -heap <pid>` | 查看堆内存详情 |
| 看对象 | `jmap -histo:live <pid>` | 查看对象统计 |
| 导出堆 | `jmap -dump:live,format=b,file=heap.hprof <pid>` | 导出堆转储 |
| 看线程 | `jstack <pid>` | 查看线程堆栈 |
| 看GC | `jstat -gcutil <pid> 1000` | 实时监控GC |
| 看CPU | `top -p <pid> -H` | 查看线程CPU |
| 看配置 | `jinfo -flags <pid>` | 查看JVM参数 |

### JVM参数模板

```bash
# 生产环境推荐（G1 GC，4GB堆）
java -jar app.jar \
  -server \
  -Xms4g -Xmx4g \
  -XX:+UseG1GC \
  -XX:MaxGCPauseMillis=200 \
  -XX:+HeapDumpOnOutOfMemoryError \
  -XX:HeapDumpPath=/app/logs/heap.hprof \
  -XX:+PrintGCDetails \
  -XX:+PrintGCDateStamps \
  -Xloggc:/app/logs/gc.log \
  -XX:+UseGCLogFileRotation \
  -XX:NumberOfGCLogFiles=10 \
  -XX:GCLogFileSize=100M

# 开发环境推荐（快速启动）
java -jar app.jar \
  -Xms512m -Xmx512m \
  -XX:+UseG1GC \
  -XX:+PrintGCDetails
```

记住：
1. **工具是辅助，理解原理是关键**
2. **先看日志，再用工具**
3. **找到根因，对症下药**
4. **修复后要验证**
