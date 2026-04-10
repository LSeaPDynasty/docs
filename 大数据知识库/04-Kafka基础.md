# Kafka基础

## 目录
1. [Kafka架构](#kafka架构)
2. [生产者](#生产者)
3. [消费者](#消费者)
4. [消息可靠性](#消息可靠性)
5. [Kafka优化](#kafka优化)

---

## Kafka架构

### 先看个真实场景：电商订单系统

**业务场景**：

```
真实案例：双11大促，订单系统架构

传统架构（单体应用）：
┌─────────────┐
│  用户下单   │
└──────┬──────┘
       │
       ▼
┌─────────────┐
│ MySQL订单表 │ ← ❌ 问题：双11流量暴增，MySQL扛不住
└─────────────┘

新架构（微服务 + Kafka）：
┌─────────────┐
│  用户下单   │
└──────┬──────┘
       │
       ▼
┌─────────────┐
│ 订单服务    │ ← 写MySQL（同步）
└──────┬──────┘
       │
       ▼ 发送消息到Kafka
┌────────────────────────────────┐
│         Kafka Cluster         │
│  Topic: orders                │
│  ├─ Partition 0               │
│  ├─ Partition 1               │
│  └─ Partition 2               │
└────────────────────────────────┘
       │
       ├────────────────────────────────┐
       ▼                                ▼
┌──────────────┐              ┌──────────────┐
│ 库存服务     │              │ 积分服务     │
│ 扣减库存     │              │ 增加积分     │
└──────────────┘              └──────────────┘
       │                                │
       ▼                                ▼
┌──────────────┐              ┌──────────────┐
│ 物流服务     │              │ 数据分析     │
│ 生成运单     │              │ Flink实时统计 │
└──────────────┘              └──────────────┘

优势：
✅ 解耦系统：订单服务不需要调用库存、积分、物流服务
✅ 削峰填谷：双11流量暴增，Kafka缓冲，下游服务慢慢消费
✅ 异步处理：下单成功后，库存、积分、物流异步处理，提升用户体验
✅ 容错性：某个下游服务挂了，消息还在Kafka，恢复后继续消费

我在上家公司做双11大促时，订单量从平时的1万单/分钟暴增到10万单/分钟，
多亏了Kafka削峰填谷，否则MySQL早就崩了。
```

### 核心概念

```
Kafka组件：
├── Broker（代理服务器）：Kafka节点
├── Topic（主题）：消息的分类（如：orders、user_events）
├── Partition（分区）：Topic的物理分片，提高并发
├── Producer（生产者）：发送消息到Kafka
├── Consumer（消费者）：从Kafka消费消息
├── Consumer Group（消费者组）：多个消费者组成一个组，共同消费
└── Zookeeper（协调）：管理Kafka集群元数据（新版本Kafka已移除Zookeeper依赖）
```

### 架构图

```
┌─────────┐  ┌─────────┐  ┌─────────┐
│订单服务 │  │用户服务 │  │日志服务 │
│Producer │  │Producer │  │Producer │
└────┬────┘  └────┬────┘  └────┬────┘
     │            │            │
     ▼            ▼            ▼
┌────────────────────────────────────────────────┐
│              Kafka Cluster (3个Broker)         │
│  ┌────────────┐  ┌────────────┐  ┌──────────┐ │
│  │  Broker1   │  │  Broker2   │  │ Broker3  │ │
│  │ ┌────────┐ │  │ ┌────────┐ │  │ ┌──────┐│ │
│  │ │p0 p1 p2│ │  │ │p0 p1 p2│ │  │ │p0 p1 ││ │
│  │ └────────┘ │  │ └────────┘ │  │ └──────┘│ │
│  │  Leader    │  │  Follower  │  │ Follower│ │
│  └────────────┘  └────────────┘  └──────────┘ │
│                                                │
│  Topic: orders (3个分区，2个副本)              │
│  ├─ Partition 0: Broker1(Leader), Broker2(Follower) │
│  ├─ Partition 1: Broker1(Leader), Broker3(Follower) │
│  └─ Partition 2: Broker2(Leader), Broker3(Follower) │
└────────────────────────────────────────────────┘
     │            │
     ▼            ▼
┌─────────────┐  ┌─────────────┐
│库存服务     │  │积分服务     │
│Consumer     │  │Consumer     │
│Group A      │  │Group B      │
└─────────────┘  └─────────────┘
```

### Topic和Partition（面试必考）

**Topic（主题）**：

```java
// Topic：逻辑概念，一类消息的集合
// 例如：orders（订单主题）、user_events（用户行为主题）、logs（日志主题）

// 创建Topic（命令行）
kafka-topics.sh --create \
  --topic orders \
  --partitions 3 \
  --replication-factor 2 \
  --bootstrap-server localhost:9092

// 查看Topic列表
kafka-topics.sh --list \
  --bootstrap-server localhost:9092

// 查看Topic详情
kafka-topics.sh --describe \
  --topic orders \
  --bootstrap-server localhost:9092

// 返回结果：
// Topic: orders
// PartitionCount: 3
// ReplicationFactor: 2
// Topic: orders
// 	Partition: 0	Leader: 1	Replicas: 1,2	Isr: 1,2
// 	Partition: 1	Leader: 1	Replicas: 1,3	Isr: 1,3
// 	Partition: 2	Leader: 2	Replicas: 2,3	Isr: 2,3
```

**Partition（分区）**：

```java
// 分区：物理概念，消息存储单元
// 作用：
// 1. 提高并发度（多个分区可以并行读写）
// 2. 支持水平扩展（一个Topic可以分布在多个Broker上）
// 3. 每个分区是一个有序队列（分区内有序，分区间无序）

// 真实案例：订单Topic分区设计
// 场景：双11大促，订单量10万单/分钟

// 设计1：按用户ID分区（推荐）
Properties props = new Properties();
props.put("bootstrap.servers", "localhost:9092");
props.put("key.serializer", "org.apache.kafka.common.serialization.StringSerializer");
props.put("value.serializer", "org.apache.kafka.common.serialization.StringSerializer");

Producer<String, String> producer = new KafkaProducer<>(props);

// 发送订单消息（Key是用户ID）
ProducerRecord<String, String> record = new ProducerRecord<>(
    "orders",           // Topic
    "user123",          // Key（用户ID）
    orderJson           // Value（订单JSON）
);

// 分区策略：
// 1. 如果指定了Key（用户ID），Kafka会对Key进行Hash计算
// 2. Hash值 % 分区数 = 分区编号
// 3. 相同用户ID的订单会被发送到同一个分区
// 4. 同一个用户的订单在分区内有序

// 优点：
// ✅ 同一个用户的订单在同一个分区，有序
// ✅ 消费者可以按用户维度处理（用户维度的状态管理）
// ✅ 分区数可以根据用户量扩展（10万用户 → 10个分区，1000万用户 → 100个分区）

// 缺点：
// ❌ 如果某个用户订单量特别大，会导致分区数据倾斜（热点问题）

// 设计2：轮询分区（不指定Key）
ProducerRecord<String, String> record = new ProducerRecord<>(
    "orders",           // Topic
    null,               // Key（不指定）
    orderJson           // Value（订单JSON）
);

// 分区策略：
// 1. 不指定Key，Kafka会轮询发送到各个分区
// 2. 订单会均匀分布到各个分区
// 3. 分区间无序（同一个用户的订单可能在不同分区）

// 优点：
// ✅ 数据均匀分布，不会倾斜
// ✅ 充分利用所有分区的并发能力

// 缺点：
// ❌ 同一个用户的订单在不同分区，无序
// ❌ 消费者需要处理同一个用户的并发问题

// 实战经验：
// 我在上家公司的订单系统，用的是按用户ID分区，
// 因为：
// 1. 需要保证同一个用户的订单有序（先下单再支付）
// 2. 需要按用户维度统计（用户日订单量、用户交易额）
// 3. 数据倾斜问题可以通过增加分区数解决
```

**副本机制（高可用核心）**：

```java
// 副本（Replica）：每个分区的副本，用于高可用
// 副本因子（Replication Factor）：每个分区的副本数
// 例如：replication-factor = 2，表示每个分区有2个副本

// 创建Topic时指定副本数
kafka-topics.sh --create \
  --topic orders \
  --partitions 3 \
  --replication-factor 2  // 每个分区2个副本

// 副本角色：
// 1. Leader副本：处理读写请求
// 2. Follower副本：只同步Leader的数据，不处理客户端请求

// ISR（In-Sync Replicas）：同步副本集合
// ISR = 所有同步的副本（Leader + 同步的Follower）
// 只有ISR中的副本才有资格被选为新的Leader

// 真实案例：Broker宕机，副本自动切换
// 初始状态：
// Partition 0: Broker1(Leader), Broker2(Follower) - ISR: [1, 2]
//
// Broker1宕机：
// Partition 0: Broker2(Leader) - ISR: [2]
//
// Broker1恢复：
// Partition 0: Broker2(Leader), Broker1(Follower) - ISR: [1, 2]

// 优点：
// ✅ 高可用：Broker宕机，副本自动切换
// ✅ 数据不丢失：副本机制保证数据可靠性
// ✅ 读写分离：Leader处理读写，Follower只同步（新版Kafka支持Follower读）

// 缺点：
// ❌ 存储成本：副本数越多，存储成本越高（2副本 = 2倍存储）
// ❌ 同步延迟：Follower同步Leader需要时间

// 实战经验：
// 我在上家公司的Kafka集群，设置replication-factor = 2，
// 原因：
// 1. 数据可靠性：保证数据不丢失（Broker宕机不影响）
// 2. 成本考虑：3副本存储成本太高（2副本足够）
// 3. 性能考虑：副本越多，同步开销越大（2副本性能最好）
```

---

## 生产者

### 发送方式

**1. 异步发送（默认）**

```java
Properties props = new Properties();
props.put("bootstrap.servers", "localhost:9092");
props.put("key.serializer", "org.apache.kafka.common.serialization.StringSerializer");
props.put("value.serializer", "org.apache.kafka.common.serialization.StringSerializer");

Producer<String, String> producer = new KafkaProducer<>(props);

// 异步发送
producer.send(new ProducerRecord<>("orders", "key1", "value1"),
    new Callback() {
        @Override
        public void onCompletion(RecordMetadata metadata, Exception exception) {
            if (exception == null) {
                // 发送成功
                System.out.println("offset: " + metadata.offset());
            } else {
                // 发送失败
                exception.printStackTrace();
            }
        }
    });
```

**2. 同步发送**

```java
// 同步发送（get()会阻塞）
Future<RecordMetadata> future = producer.send(
    new ProducerRecord<>("orders", "key1", "value1")
);

try {
    RecordMetadata metadata = future.get();  // 阻塞等待结果
    System.out.println("offset: " + metadata.offset());
} catch (Exception e) {
    e.printStackTrace();
}
```

### 生产者配置

```java
Properties props = new Properties();
props.put("bootstrap.servers", "localhost:9092");

// 必要配置
props.put("key.serializer", StringSerializer.class.getName());
props.put("value.serializer", StringSerializer.class.getName());

// 可选配置
props.put("acks", "1");  // 确认级别
// 0：不等待确认
// 1：leader确认
// -1（all）：所有ISR副本确认

props.put("retries", "3");  // 重试次数
props.put("batch.size", "16384");  // 批量大小
props.put("linger.ms", "10");  // 批量等待时间
props.put("buffer.memory", "33554432");  // 缓冲区大小
props.put("max.block.ms", "60000");  // 最大阻塞时间

// 压缩配置
props.put("compression.type", "snappy");  // 压缩算法
```

### 分区器

```java
// 自定义分区器
public class OrderPartitioner implements Partitioner<String, String> {

    @Override
    public int partition(String topic, String key, byte[] keyBytes, String value, Object valueBytes) {
        // 根据用户ID分区
        String userId = key;
        int partition = Math.abs(userId.hashCode()) % 3;
        return partition;
    }

    @Override
    public void close() {
        // 关闭资源
    }
}

// 使用分区器
props.put("partitioner.class", "com.example.OrderPartitioner");
```

---

## 消费者

### 消费方式

**1. 自动提交Offset**

```java
Properties props = new Properties();
props.put("bootstrap.servers", "localhost:9092");
props.put("group.id", "order-group");
props.put("enable.auto.commit", "true");  // 自动提交
props.put("auto.commit.interval.ms", "5000");  // 提交间隔

KafkaConsumer<String, String> consumer = new KafkaConsumer<>(props);
consumer.subscribe(Arrays.asList("orders"));

while (true) {
    ConsumerRecords<String, String> records = consumer.poll(Duration.ofMillis(100));
    for (ConsumerRecord<String, String> record : records) {
        System.out.println(record.value());
    }
}
```

**2. 手动提交Offset**

```java
props.put("enable.auto.commit", "false");  // 禁用自动提交

KafkaConsumer<String, String> consumer = new KafkaConsumer<>(props);
consumer.subscribe(Arrays.asList("orders"));

while (true) {
    ConsumerRecords<String, String> records = consumer.poll(Duration.ofMillis(100));

    for (ConsumerRecord<String, String> record : records) {
        System.out.println(record.value());
    }

    // 手动提交
    consumer.commitSync();   // 同步提交
    // 或
    consumer.commitAsync();   // 异步提交
}
```

### 消费者组

```java
// 消费者组：多个消费者组成一个组，共同消费一个Topic

// 特点：
// 1. 组内每个消费者负责不同的分区
// 2. 分区数 = 消费者数（理想情况）
// 3. 消费者数 > 分区数：部分消费者空闲
// 4. 分区数 > 消费者数：部分消费者负责多个分区

// 示例：
// Topic: orders（3个分区：p0, p1, p2）
// Consumer Group: group-a（3个消费者）
// 结果：消费者1→p0, 消费者2→p1, 消费者3→p2

props.put("group.id", "order-group");
```

### 消费者重平衡

```java
// 重平衡：分区在消费者之间的重新分配

// 触发条件：
// 1. 消费者加入或退出
// 2. 分区数变化
// 3. 订阅Topic变化

// 重平衡策略：
props.put("partition.assignment.strategy",
    "org.apache.kafka.clients.consumer.StickyAssignor");
// StickyAssignor：保留已有分配
// RangeAssignor：范围分配
// RoundRobinAssignor：轮询分配
// CooperativeStickyAssignor：增量重平衡
```

---

## 消息可靠性

### 生产者可靠性

```java
// acks配置
props.put("acks", "all");  // 等待所有ISR副本确认

// retries配置
props.put("retries", "3");  // 失败重试3次

// 幂等性配置
props.put("enable.idempotence", "true");  // 开启幂等性

// 幂等性原理：
// 1. 每条消息分配一个PID（Producer ID）
// 2. PID + 序号确定消息唯一性
// 3. Broker去重
```

### 消费者可靠性

```java
// 1. 手动提交Offset
props.put("enable.auto.commit", "false");

// 2. 消费成功后提交
try {
    // 处理消息
    process(record);

    // 处理成功，提交Offset
    consumer.commitSync();
} catch (Exception e) {
    // 处理失败，不提交
    // 下次消费会从上次的Offset开始
}

// 3. 幂等性消费
// 消费者端实现幂等性（使用唯一ID）
```

### 事务消息

```java
// 事务消息（生产者）
// 场景：本地事务 + Kafka消息需要一致

// 步骤：
// 1. 生产者发送事务消息到Topic
// 2. 执行本地事务
// 3. 提交事务消息

// 示例代码：
KafkaProducer<String, String> producer = new KafkaProducer<>(props);

// 开启事务
producer.beginTransaction();

try {
    // 发送消息到Topic
    producer.send(new ProducerRecord<>("orders", "order-123", "{}"));

    // 执行本地事务
    db.update("INSERT INTO orders ...");

    // 提交事务
    producer.commitTransaction();
} catch (Exception e) {
    // 回滚事务
    producer.abortTransaction();
}
```

---

## Kafka优化

### 性能优化

**1. 批量发送**

```java
props.put("batch.size", "16384");  // 16KB
props.put("linger.ms", "10");  // 等待10ms收集批量
```

**2. 压缩**

```java
props.put("compression.type", "snappy");
// 可选：none, gzip, snappy, lz4, zstd
```

**3. 消费者优化**

```java
// 一次拉取多条消息
props.put("max.poll.records", "500");

// 拉取间隔
props.put("max.poll.interval.ms", "100");

// 会话超时
props.put("session.timeout.ms", "30000");
```

### 可靠性优化

**1. 副本因子**

```bash
# 创建Topic时指定副本数
kafka-topics.sh --create \
  --topic orders \
  --partitions 3 \
  --replication-factor 3
```

**2. min.insync.replicas**

```java
// 最小同步副本数
props.put("min.insync.replicas", "2");
// ISR至少有2个副本才确认写入成功
```

**3. 不干净选举**

```java
// 允许非ISR副本成为Leader
props.put("unclean.leader.election.enable", "false");
```

### 监控指标

```java
// 关键指标
// 1. 生产者
// - record-send-rate：发送速率
// - request-latency-avg：平均延迟
// - record-error-rate：错误率

// 2. 消费者
// - records-lag：消费延迟（Lag）
// - records-consumed-rate：消费速率
// - consumer-lag：消费者Lag

// 3. Broker
// - UnderReplicatedPartitions：复制不足的分区
// - ISRShrink/ISRExpand：ISR变化
// - ActiveControllerCount：控制器数量
```

---

## 总结

### Kafka要点

```
架构：
├── Topic（主题）
├── Partition（分区）
├── Producer（生产者）
├── Consumer（消费者）
└── Consumer Group（消费者组）
```

### 可靠性要点

```
生产者：
├── acks = all
├── retries
└── idempotence

消费者：
├── 手动提交
├── 幂等性
└── 重平衡
```

### 优化要点

```
性能：
├── 批量发送
├── 压缩
└── 拉取批量

可靠性：
├── 副本因子
├── min.insync.replicas
└── 事务消息
```

Kafka是消息队列的**核心技术**，必须掌握！
