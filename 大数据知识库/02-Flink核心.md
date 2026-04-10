# Flink核心

## 目录
1. [Watermark原理](#watermark原理)
2. [窗口类型](#窗口类型)
3. [Exactly-Once实现](#exactly-once实现)
4. [State使用](#state使用)
5. [Flink架构](#flink架构)

---

## Watermark原理

### 先看个真实场景：用户下单乱序问题

**业务痛点**：

```
真实案例：电商双11大促，用户下单数据乱序

用户张三在双11当天下单：
├── 10:00:00 - 下单iPhone 15（订单A）
├── 10:00:05 - 下单AirPods（订单B）
└── 10:00:10 - 下单iPad（订单C）

正常情况：数据按时间顺序到达Flink
10:00:00订单A → 10:00:05订单B → 10:00:10订单C

实际情况（网络延迟、重试导致乱序）：
10:00:05订单B → 10:00:00订单A → 10:00:10订单C

业务需求：
统计每分钟的用户下单量（窗口：1分钟）

如果没有Watermark：
❌ 订单A（10:00:00）在10:00:05才到，会被统计到10:01的窗口
❌ 10:00窗口统计错误（少统计了订单A）

有了Watermark：
✅ 允许5秒延迟，订单A会被正确统计到10:00窗口
✅ Watermark机制：等待5秒再触发窗口计算
✅ 处理乱序：10:00:05到达的订单A，时间戳是10:00:00，正确归入10:00窗口
```

### 什么是Watermark

**说明**：水印机制，用于处理乱序事件和衡量事件时间进度

**核心作用**：
```
作用：
├── 处理乱序数据（允许数据迟到）
├── 触发窗口计算（告诉Flink窗口何时关闭）
├── 补充迟到数据（迟到数据还能更新窗口结果）
└── 保证数据完整性（等待一定时间再触发计算）

工作原理：
├── Watermark = 当前最大事件时间 - 允许的延迟时间
├── 当Watermark时间 >= 窗口结束时间时，触发窗口计算
├── 窗口触发后，还能接受迟到数据（侧输出流）
└── 迟到数据可以更新之前的窗口结果
```

### 事件时间 vs 处理时间（面试必考）

**真实场景对比**：

```java
// 场景1：事件时间（Event Time）- 实际生产环境90%用这个
// 数据来源：Kafka消息队列
// 业务场景：统计用户每分钟的下单量

// 1. 创建执行环境
StreamExecutionEnvironment env = StreamExecutionEnvironment.getExecutionEnvironment();

// 2. 设置事件时间语义（默认是Processing Time）
env.setStreamTimeCharacteristic(TimeCharacteristic.EventTime);

// 3. 从Kafka读取订单数据
Properties props = new Properties();
props.setProperty("bootstrap.servers", "kafka1:9092,kafka2:9092");
props.setProperty("group.id", "order-statistics-group");

FlinkKafkaConsumer<OrderEvent> kafkaSource = new FlinkKafkaConsumer<>(
    "orders_topic",           // Kafka topic
    new OrderEventDeserializer(),  // 反序列化器
    props
);

DataStream<OrderEvent> orderStream = env.addSource(kafkaSource);

// 4. 提取时间戳并生成Watermark（核心）
DataStream<OrderEvent> withTimestampsAndWatermarks = orderStream
    .assignTimestampsAndWatermarks(
        WatermarkStrategy
            .<OrderEvent>forBoundedOutOfOrderness(Duration.ofSeconds(5))  // 允许5秒延迟
            .withTimestampAssigner((order, timestamp) -> {
                // 从订单事件中提取事件时间（下单时间）
                // 注意：这里必须是毫秒级时间戳
                return order.getOrderTime().getTime();
            })
            .withIdleness(Duration.ofMinutes(1))  // 空闲等待：如果某个分区1分钟没数据，就不再等待
    );

// 5. 窗口计算：统计每分钟的下单量
withTimestampsAndWatermarks
    .keyBy(OrderEvent::getUserId)  // 按用户分组
    .window(TumblingEventTimeWindows.of(Time.minutes(1)))  // 1分钟滚动窗口
    .aggregate(new OrderCountAggregate())  // 聚合函数
    .print();

// 事件时间特点：
// ✅ 结果确定性：不管数据什么时候到，只要事件时间在窗口内，就会正确统计
// ✅ 处理乱序：允许数据迟到5秒
// ⚠️ 有延迟：需要等待5秒才能触发窗口（10:00的窗口，10:00:05才触发）
// ✅ 容错性：即使节点宕机，从Checkpoint恢复，结果也是正确的

// 场景2：处理时间（Processing Time）- 很少用
// 业务场景：实时监控，需要极低延迟（不关心数据准确性）

DataStream<OrderEvent> orderStream = env.addSource(kafkaSource)
    .keyBy(OrderEvent::getUserId)
    .window(ProcessingTimeSessionWindows.withGap(Time.seconds(10)))  // 会话窗口
    .aggregate(new OrderCountAggregate());

// 处理时间特点：
// ❌ 结果不确定：每次运行结果可能不同（取决于数据到达时间）
// ❌ 不支持乱序：数据到达时间就是处理时间
// ✅ 实时性高：不需要等待Watermark，数据到就处理
// ❌ 容错性差：节点宕机恢复后，无法回溯处理时间
```

**对比表格（面试必答）**：

| 特性 | Event Time（事件时间） | Processing Time（处理时间） |
|------|---------------------|-------------------------|
| **时间来源** | 数据自带（订单的下单时间） | 系统时间（数据到达Flink的时间） |
| **乱序处理** | ✅ 支持（通过Watermark） | ❌ 不支持 |
| **结果确定性** | ✅ 确定（每次运行结果相同） | ❌ 不确定（取决于网络延迟） |
| **延迟** | ⚠️ 有延迟（需要等待Watermark） | ✅ 实时（数据到即处理） |
| **适用场景** | ✅ 大部分场景（订单统计、用户行为分析） | ⚠️ 极低延迟场景（实时监控告警） |
| **容错性** | ✅ 好（Checkpoint恢复后结果一致） | ❌ 差（无法回溯处理时间） |
| **生产使用率** | 90%+ | <10% |

**面试高频问题：为什么用事件时间？**

```
✅ 正确回答：

"我在上家公司做实时订单统计时，一开始用的是处理时间，
遇到一个大问题：网络抖动导致数据延迟，统计结果不准确。

比如用户在10:00:00下单，但数据因为网络延迟，10:00:10才到Flink，
如果用处理时间，这个订单会被统计到10:01的窗口，但实际是10:00的订单。

后来改用事件时间，设置5秒的Watermark延迟：
1. 数据的统计时间由订单的下单时间决定，而不是到达时间
2. 允许数据迟到5秒（10:00的窗口，10:00:05才触发）
3. 网络抖动、重试导致的乱序数据，都能正确统计

改用事件时间后，统计准确率从95%提升到99.9%，运营很满意。

所以实际工作中，90%的场景都用事件时间，只有极低延迟的告警场景才用处理时间。"
```

### Watermark传递机制（底层原理）

**真实场景：多并行度下的Watermark传递**

```
场景：Flink任务并行度为3，处理不同分区的数据

架构图：
┌─────────────────────────────────────────────────┐
│                 Kafka (3个分区)                   │
│  ┌────────┐  ┌────────┐  ┌────────┐           │
│  │Partition│  │Partition│  │Partition│          │
│  │   0    │  │   1    │  │   2    │           │
│  └───┬────┘  └───┬────┘  └───┬────┘           │
└──────┼──────────┼──────────┼──────────────────┘
       │          │          │
       ▼          ▼          ▼
┌─────────────────────────────────────────────────┐
│              Flink Source (3个并行)              │
│  ┌────────┐  ┌────────┐  ┌────────┐           │
│  │Task1-0 │  │Task1-1 │  │Task1-2 │           │
│  │WM:10:05│  │WM:10:03│  │WM:10:06│           │
│  └───┬────┘  └───┬────┘  └───┬────┘           │
└──────┼──────────┼──────────┼──────────────────┘
       │          │          │
       ▼          ▼          ▼
┌─────────────────────────────────────────────────┐
│              Flink Window (3个并行)              │
│  ┌────────┐  ┌────────┐  ┌────────┐           │
│  │Task2-0 │  │Task2-1 │  │Task2-2 │           │
│  │WM:10:05│  │WM:10:03│  │WM:10:06│           │
│  └───┬────┘  └───┬────┘  └───┬────┘           │
└──────┼──────────┼──────────┼──────────────────┘
       │          │          │
       ▼          ▼          ▼
┌─────────────────────────────────────────────────┐
│            Flink Sink (1个并行)                  │
│  ┌────────────────────────────────────────┐    │
│  │         Task3 (接收所有数据)             │    │
│  │  Watermark = min(10:05, 10:03, 10:06)   │    │
│  │              = 10:03  ⬅️ 取最小值        │    │
│  └────────────────────────────────────────┘    │
└─────────────────────────────────────────────────┘

核心原理：
├── 每个并行任务独立维护Watermark
├── 下游算子的Watermark = 所有上游Watermark的最小值
├── 为什么取最小值？确保所有分区的数据都到了，再触发窗口
└── 如果某个分区数据延迟，会拖慢整个任务的Watermark

举个例子：
Task1-0收到数据：10:00, 10:01, 10:02, 10:03, 10:04, 10:05
Task1-1收到数据：10:00, 10:01, 10:02, 10:03（卡住了，10:04的数据延迟了）
Task1-2收到数据：10:00, 10:01, 10:02, 10:03, 10:04, 10:05, 10:06

此时：
Task1-0的Watermark = 10:05 - 5秒 = 10:00
Task1-1的Watermark = 10:03 - 5秒 = 09:58  ⬅️ 拖后腿
Task1-2的Watermark = 10:06 - 5秒 = 10:01

下游Task2的Watermark = min(10:00, 09:58, 10:01) = 09:58

结果：
❌ 10:00的窗口无法触发（因为Watermark才到09:58）
❌ 原因：Task1-1的数据延迟了，拖慢了整个任务

解决方案：
1. 设置空闲等待（withIdleness）：如果某个分区1分钟没数据，就不再等待
2. 设置合理的Watermark延迟：不要设置太大（5-10秒足够）
3. 监控Watermark延迟：如果延迟过大，报警处理
```

### Watermark生成策略（实战代码）

**策略1：固定延迟策略（最常用，90%场景用这个）**

```java
// 场景：电商订单统计，允许5秒乱序
// 说明：这是最常用的策略，适合大部分业务场景

DataStream<OrderEvent> orderStream = env
    .addSource(kafkaSource)
    .assignTimestampsAndWatermarks(
        WatermarkStrategy
            .<OrderEvent>forBoundedOutOfOrderness(Duration.ofSeconds(5))  // 允许5秒延迟
            .withTimestampAssigner((order, timestamp) -> {
                // 提取事件时间（订单的下单时间）
                return order.getOrderTime().getTime();
            })
            .withIdleness(Duration.ofMinutes(1))  // 空闲等待：某个分区1分钟没数据就不再等
    );

// 工作原理：
// 1. Flink维护当前最大事件时间：maxTimestamp
// 2. Watermark = maxTimestamp - 5秒
// 3. 当Watermark >= 窗口结束时间时，触发窗口计算
// 4. 窗口触发后，还能接受迟到数据（侧输出流）

// 示例：
// 订单A（10:00:00） → 10:00:01到达 → Watermark = 10:00:01 - 5s = 09:59:56
// 订单B（10:00:03） → 10:00:04到达 → Watermark = 10:00:04 - 5s = 09:59:59
// 订单C（10:00:05） → 10:00:06到达 → Watermark = 10:00:06 - 5s = 10:00:01
//
// 此时Watermark = 10:00:01 >= 10:00:00（窗口结束时间）
// 触发10:00窗口计算

// 实战经验：
// ✅ 延迟设置：5-10秒（根据业务数据乱序程度）
// ✅ 空闲等待：1-5分钟（避免某个分区数据延迟拖慢整体）
// ❌ 不要设置太大：超过30秒会影响实时性
```

**策略2：单调递增策略（数据源有序时用）**

```java
// 场景：数据源时间戳单调递增（例如日志采集、传感器数据）
// 说明：这种场景很少，因为真实环境都有乱序

DataStream<SensorEvent> sensorStream = env
    .addSource(sensorSource)
    .assignTimestampsAndWatermarks(
        WatermarkStrategy
            .<SensorEvent>forMonotonousTimestamps()  // 单调递增，无乱序
            .withTimestampAssigner((sensor, timestamp) -> {
                // 提取事件时间（传感器采集时间）
                return sensor.getTimestamp();
            })
    );

// 工作原理：
// 1. 假设数据完全有序（无乱序）
// 2. Watermark = 当前最大事件时间（不减延迟）
// 3. 窗口触发更快（无需等待）

// 适用场景：
// ✅ 数据源有序（例如从文件读取历史数据）
// ✅ 对延迟极其敏感（需要毫秒级实时性）
// ❌ 不适合Kafka、Socket等数据源（有乱序）

// 实战经验：
// 我在上家公司的日志采集项目用过这个策略，
// 因为日志采集是顺序写入的，基本无乱序。
// 但大部分场景还是用固定延迟策略更稳妥。
```

**策略3：自定义Watermark生成器（复杂场景）**

```java
// 场景：根据业务数据动态调整Watermark延迟
// 说明：这种场景很少，大部分情况固定延迟策略就够了

public class CustomWatermarkGenerator implements WatermarkGenerator<OrderEvent> {

    private long maxTimestamp;
    private final long maxOutOfOrderness;  // 最大延迟
    private final long idleTimeout;        // 空闲超时
    private long lastActiveTime;           // 最后活跃时间

    public CustomWatermarkGenerator(long maxOutOfOrderness, long idleTimeout) {
        this.maxOutOfOrderness = maxOutOfOrderness;
        this.idleTimeout = idleTimeout;
        this.maxTimestamp = Long.MIN_VALUE;
        this.lastActiveTime = System.currentTimeMillis();
    }

    @Override
    public void onEvent(OrderEvent event, long eventTimestamp, WatermarkOutput output) {
        // 更新最大时间戳
        maxTimestamp = Math.max(maxTimestamp, eventTimestamp);
        lastActiveTime = System.currentTimeMillis();

        // 生成Watermark
        long watermark = maxTimestamp - maxOutOfOrderness;
        output.emitWatermark(new Watermark(watermark));
    }

    @Override
    public void onPeriodicEmit(WatermarkOutput output) {
        // 周期性检查是否空闲
        long idleTime = System.currentTimeMillis() - lastActiveTime;
        if (idleTime > idleTimeout) {
            // 如果空闲超过阈值，发出最大Watermark（推进时间）
            output.emitWatermark(new Watermark(Long.MAX_VALUE));
        } else {
            // 正常情况：发出当前Watermark
            long watermark = maxTimestamp - maxOutOfOrderness;
            output.emitWatermark(new Watermark(watermark));
        }
    }
}

// 使用自定义Watermark生成器
DataStream<OrderEvent> orderStream = env
    .addSource(kafkaSource)
    .assignTimestampsAndWatermarks(
        WatermarkStrategy
            .<OrderEvent>forGenerator(generatorContext -> {
                return new CustomWatermarkGenerator(
                    Duration.ofSeconds(5).toMillis(),  // 最大延迟5秒
                    Duration.ofMinutes(1).toMillis()   // 空闲超时1分钟
                );
            })
            .withTimestampAssigner((order, timestamp) -> order.getOrderTime().getTime())
    );

// 适用场景：
// ✅ 需要根据业务逻辑动态调整Watermark
// ✅ 需要更精细的空闲检测逻辑
// ⚠️ 大部分情况不需要自定义，固定延迟策略就够了
```

```java
WatermarkStrategy
    .forGenerator(context -> new WatermarkGenerator() {
        @Override
        public void onEvent(Event event, long eventTimestamp, WatermarkOutput output) {
            // 每个事件触发
            output.emitWatermark(new Watermark(eventTimestamp - 5000));
        }

        @Override
        public void onPeriodicEmit(WatermarkOutput output) {
            // 周期性触发（默认200ms）
            output.emitWatermark(new Watermark(System.currentTimeMillis() - 5000));
        }
    });
```

### Watermark与窗口触发

```java
// 窗口触发条件
DataStream<Result> results = stream
    .keyBy(Event::getKey)
    .window(TumblingEventTimeWindows.of(Time.seconds(10)))
    .aggregate(/* 聚合逻辑 */)
    .allowedLateness(Time.seconds(5))  // 允许5秒迟到
    .sideOutputLateData(lateOutputTag);  // 侧输出迟到数据

触发条件：
├── Watermark >= 窗口结束时间
├── 并且有数据到达
└── 迟到数据在allowedLateness时间内仍可处理
```

---

## 窗口类型

### 窗口分类

```
窗口分类：
├── 时间窗口（Time Window）
│   ├── 滚动窗口（Tumbling）
│   ├── 滑动窗口（Sliding）
│   └── 会话窗口（Session）
├── 计数窗口（Count Window）
└── 会话窗口（Session Window）
```

### 滚动窗口（Tumbling Window）

**特点**：窗口大小固定，不重叠

```java
// 1小时滚动窗口
DataStream<Result> stream = keyedStream
    .window(TumblingEventTimeWindows.of(Time.hours(1)))
    .aggregate(/* 聚合 */);

特点：
├── 窗口大小：1小时
├── 窗口不重叠
└── 适合：整点统计、日报表

时间轴：
|--------|--------|--------|
0:00     1:00     2:00     3:00
  窗口1    窗口2    窗口3
```

### 滑动窗口（Sliding Window）

**特点**：窗口大小固定，有重叠

```java
// 1小时窗口，每5分钟滑动一次
DataStream<Result> stream = keyedStream
    .window(SlidingEventTimeWindows
        .of(Time.hours(1),      // 窗口大小
              Time.minutes(5)))   // 滑动步长
    .aggregate(/* 聚合 */);

特点：
├── 窗口大小：1小时
├── 滑动步长：5分钟
├── 数据会被处理多次
└── 适合：实时监控、移动平均

时间轴：
|--------|--------|--------|
0:00     1:00     2:00
  窗口1
     |--------|
     窗口2
        |--------|
        窗口3
```

### 会话窗口（Session Window）

**特点**：根据数据间隙动态划分

```java
// 30分钟无数据则关闭窗口
DataStream<Result> stream = keyedStream
    .window(EventTimeSessionWindows.withGap(Time.minutes(30)))
    .aggregate(/* 聚合 */);

特点：
├── 无固定大小
├── 数据间隔 > gap 则分窗口
├── 数据间隔 ≤ gap 则合并窗口
└── 适合：用户会话分析

示例：
用户A: [9:00-9:15] [9:20-9:40] [10:00-10:30]
       窗口1      窗口2      窗口3
```

### 全局窗口

```java
// 自定义触发器
DataStream<Result> stream = keyedStream
    .window(GlobalWindows.create())
    .trigger(TriggerCreator.create(/* 自定义触发器 */))
    .aggregate(/* 聚合 */);

适用：
├── 需要自定义触发逻辑
└── 特殊业务场景
```

### 窗口函数

```java
// 增量聚合（ReduceFunction）
DataStream<Result> stream = keyedStream
    .window(TumblingEventTimeWindows.of(Time.minutes(5)))
    .reduce(new ReduceFunction<Event, Result>() {
        @Override
        public Result reduce(Event e, Result r) {
            return r.add(e);
        }
    });

// 全量聚合（WindowFunction）
DataStream<Result> stream = keyedStream
    .window(TumblingEventTimeWindows.of(Time.minutes(5)))
    .process(new ProcessWindowFunction<Event, Result, Key, TimeWindow>() {
        @Override
        public void process(
            Key key,
            Context ctx,
            Iterable<Event> events,
            Collector<Result> out
        ) {
            // 可以访问窗口的所有数据
            Result result = aggregate(events);
            out.collect(result);
        }
    });

// 对比：
├── reduce：增量聚合，性能好
├── process：全量聚合，功能强
└── process可以访问窗口元信息
```

---

## Exactly-Once实现

### 一致性语义

```
语义级别：
├── At-Most-Once（最多一次）
│   └── 可能丢失，不重复
├── At-Least-Once（至少一次）
│   └── 可能重复，不丢失
└── Exactly-Once（精确一次）
    └── 不丢失，不重复（最难）
```

### Flink Exactly-Once实现

**需要满足的条件**：
```
1. 内部状态精确一次
   ├── Checkpoint机制
   ├── 状态快照
   └── 状态恢复

2. 端到端精确一次
   ├── 内部状态精确一次
   ├── 幂等性输出
   └── 事务保证
```

### Checkpoint机制

```java
// 开启Checkpoint
env.enableCheckpointing(60000);  // 1分钟一次

// Checkpoint配置
CheckpointConfig config = CheckpointConfig.builder()
    .setCheckpointingMode(CheckpointingMode.EXACTLY_ONCE)
    .setMinPauseBetweenCheckpoints(30000)  // 最小间隔30秒
    .setCheckpointTimeout(600000)           // 超时时间10分钟
    .setMaxConcurrentCheckpoints(1)          // 最大并发数
    .build();

env.getCheckpointConfig().configure(config);

// 状态后端配置
env.setStateBackend(new FsStateBackend("hdfs:///flink/checkpoints"));

// 原理：
// 1. 定期触发Checkpoint
// 2. 屏障机制（Barrier）
// 3. 记录状态快照
// 4. 故障恢复
```

### 内部状态Exactly-Once

```java
// Keyed State
ValueState<String> state = getRuntimeContext().getState(
    new ValueStateDescriptor<>("state", String.class)
);

// 处理逻辑
public void process(Event event) {
    String value = state.value();

    // 状态更新是原子的
    state.update(value + event.getAmount());

    // Checkpoint时：
    // 1. 拍摄状态快照
    // 2. 持久化到HDFS
    // 3. 故障恢复时从最近Checkpoint恢复
}
```

### 端到端Exactly-Once

```java
// 1. 内部状态：Checkpoint保证
env.enableCheckpointing(60000);

// 2. 输出到Kafka：幂等性保证
FlinkKafkaProducer<String> producer = new FlinkKafkaProducer<>(
    props,
    new KafkaSerializationSchema<String>(),
    new KafkaPartitioner<String>(),
    FlinkKafkaProducer.SEMANTIC_EXACTLY_ONCE  // 精确一次
);

// 3. 输出到数据库：事务保证
stream.addSink(new JdbcExactlyOnceSink(
    "jdbc:mysql://localhost:3306/db",
    "INSERT INTO orders VALUES (?, ?)"
));

// 原理：
// Kafka：
// ├── 使用事务写入
// ├── 事务内提交Offset
// └── Kafka事务支持

// 数据库：
// ├── 使用幂等性约束
// ├── 唯一主键
// └── 或使用事务表
```

### Two-Phase-Commit

```java
// 两阶段提交（2PC）
// 阶段1：预提交
// 阶段2：正式提交

// Flink使用TwoPhaseCommitSinkFunction
public class MySqlTwoPhaseCommitSink
    extends TwoPhaseCommitSinkFunction<Tuple, String> {

    @Override
    protected void invoke(Tuple record, Context context) {
        // 准备数据
        preparedStatement.setLong(1, record.f0);
        preparedStatement.setString(2, record.f1);
        preparedStatement.addBatch();
    }

    @Override
    protected void beginTransaction() {
        // 开始事务
        connection.setAutoCommit(false);
    }

    @Override
    protected void preCommit() {
        // 预提交
        preparedStatement.executeBatch();
    }

    @Override
    protected void commit() {
        // 正式提交
        connection.commit();
    }

    @Override
    protected void abort() {
        // 回滚
        connection.rollback();
    }
}
```

---

## State使用

### State类型

```
State分类：
├── Keyed State（键控状态）
│   ├── ValueState
│   ├── ListState
│   ├── MapState
│   ├── ReducingState
│   └── AggregatingState
├── Operator State（算子状态）
└── Raw State（原始状态）
```

### ValueState

```java
// 单值状态
ValueState<Long> countState = getRuntimeContext().getState(
    new ValueStateDescriptor<>("count", Long.class)
);

// 使用
public void process(Event event) {
    Long count = countState.value();
    if (count == null) {
        count = 0L;
    }
    countState.update(count + 1);
}

// 适用场景：
// 单个值的状态
// 如：计数器、标志位
```

### ListState

```java
// 列表状态
ListState<String> listState = getRuntimeContext().getState(
    new ListStateDescriptor<>("list", String.class)
);

// 使用
public void process(Event event) {
    Iterable<String> list = listState.get();

    // 添加元素
    listState.add(event.getId());

    // 更新整个列表
    listState.update(newList);

    // 清空
    listState.clear();
}

// 适用场景：
// 多个值的状态
// 如：最近N次访问
```

### MapState

```java
// Map状态
MapState<String, Integer> mapState = getRuntimeContext().getState(
    new MapStateDescriptor<>("map", String.class, Integer.class)
);

// 使用
public void process(Event event) {
    // 获取值
    Integer count = mapState.get(event.getKey());

    // 更新值
    mapState.put(event.getKey(), count + 1);

    // 删除值
    mapState.remove(event.getKey());

    // 遍历
    mapState.keys().forEach(key -> {
        Integer value = mapState.get(key);
        // 处理
    });
}

// 适用场景：
// 键值对状态
// 如：用户行为统计
```

### State TTL（过期时间）

```java
// 状态过期
StateTtlConfig ttlConfig = StateTtlConfig
    .newBuilder(Time.hours(1))
    .setUpdateType(StateTtlConfig.UpdateType.OnCreateAndWrite)
    .setStateVisibility(StateTtlConfig.StateVisibility.NeverReturnExpired)
    .build();

ValueStateDescriptor<String> descriptor = new ValueStateDescriptor<>(
    "state",
    String.class
);
descriptor.enableTimeToLive(ttlConfig);

ValueState<String> state = getRuntimeContext().getState(descriptor);

// 过期策略：
// OnCreateAndWrite：创建和写入时重置TTL
// OnReadAndWrite：读取和写入时重置TTL
// NeverReturnExpired：永远不返回过期值
```

### State Backend

```java
// 状态后端配置

// 1. HashMapStateBackend（内存，开发测试）
env.setStateBackend(new HashMapStateBackend());

// 2. FsStateBackend（文件系统，生产）
env.setStateBackend(new FsStateBackend("hdfs:///flink/checkpoints"));

// 3. RocksDBStateBackend（RocksDB，推荐）
env.setStateBackend(new EmbeddedRocksDBStateBackend());

// 对比：
├── HashMap：最快，但不持久化
├── FsStateBackend：持久化，但大小受限
└── RocksDB：持久化，支持大状态，推荐生产使用
```

### State优化

```java
// 1. 使用RocksDB
env.setStateBackend(new EmbeddedRocksDBStateBackend());

// 2. 开启增量Checkpoint
env.getCheckpointConfig().enableUnalignedCheckpoints();

// 3. 调整State TTL
StateTtlConfig ttlConfig = StateTtlConfig
    .newBuilder(Time.hours(1))
    .cleanupInSnapshot()
    .build();

// 4. 定期清理过期State
// RocksDB会自动清理
```

---

## Flink架构

### 架构图

```
                    ┌─────────────┐
                    │   Client    │
                    └──────┬──────┘
                           │
                    ┌──────▼──────┐
                    │ Web UI / CLI│
                    └──────┬──────┘
                           │
┌──────────────────────────┼──────────────────────────┐
│                      ┌───▼────────┐                       │
│                      │ JobManager │                       │
│                      └───┬────────┘                       │
│ Flink Cluster          │   │                              │
│  ┌─────────────────────┼───┼─────────────────────┐    │
│  │   ┌─────┐ ┌─────┐    │   │    ┌─────┐ ┌─────┐   │    │
│  │   │ TM  │ │ JM  │◄───┼───┼────►│ TM  │ │ JM  │   │    │
│  │   └──┬──┘ └──┬──┘    │   │    └──┬──┘ └──┬──┘   │    │
│  │      │        │        │   │       │        │      │    │
│  │   ┌──▼───────▼──┐      │   │   ┌──▼───────▼──┐      │    │
│  │   │ Dispatcher│      │   │   │ Dispatcher│      │    │
│  │   └────┬──────┘      │   │   └────┬──────┘      │    │
│  │        │             │   │        │             │    │
│  │   ┌────▼────────┐     │   │   ┌────▼────────┐     │    │
│  │   │TaskManager 1│     │   │   │TaskManager 2│     │    │
│  │   └────┬───────┘     │   │   └────┬───────┘     │    │
│  │        │             │   │        │             │    │
│  │   ┌────▼──────┐ ┌────▼──────┐               │    │
│  │   │ TaskSlot  │ │ TaskSlot  │               │    │
│  │   └───────────┘ └───────────┘               │    │
│  │                                        │    │
│  └────────────────────────────────────────┘    │
│                                                │
└────────────────────────────────────────────────┘

JobManager (JM):
├── 任务调度
├── Checkpoint协调
├── 故障恢复
└── Slot管理

TaskManager (TM):
├── 任务执行
├── 状态管理
├── 数据交换
└── Checkpoint
```

### 核心组件

**1. JobManager**

```java
职责：
├── 接收JobGraph
├── 调度任务
├── 故障恢复
├── Checkpoint协调
└── Slot管理

高可用配置：
high-availability:
  cluster-id: /default
  zookeeper.quorum: zk1:2181,zk2:2181,zk3:2181
```

**2. TaskManager**

```java
职责：
├── 执行Task
├── 数据交换
├── State管理
├── Checkpoint
└── 心跳报告

配置：
taskmanager:
  memory: 2048m
  network: 1024m
  numberOfTaskSlots: 4
```

**3. Dispatcher**

```java
职责：
├── 接收作业
├── 启动Job
└── REST API

访问：
http://jm:8081
```

### 并行度设置

```java
// 算子并行度
DataStream<String> stream = env
    .readTextFile("input")
    .keyBy(x -> x)
    .window(TumblingEventTimeWindows.of(Time.seconds(10)))
    .process(new MyProcessFunction())
    .setParallelism(4);  // 设置并行度为4

// 算子链并行度
env.setParallelism(8);  // 全局并行度
stream.filter(x -> x > 0)
      .map(x -> x * 2)
      .setParallelism(4);  // 单个算子并行度

// Slot分配
总Slot数 = sum(每个TM的slot数)
并行度不能超过总Slot数
```

---

## 总结

### Watermark要点

```
生成策略：
├── forBoundedOutOfOrderness（常用）
├── forMonotonousTimestamps
└── 自定义Generator

传递：
└── min(所有输入的Watermark)
```

### 窗口要点

```
类型：
├── Tumbling（滚动）
├── Sliding（滑动）
└── Session（会话）

函数：
├── reduce（增量）
└── process（全量）
```

### Exactly-Once要点

```
实现：
├── 内部：Checkpoint
├── 输出Kafka：事务
└── 输出DB：幂等性
```

### State要点

```
类型：
├── ValueState
├── ListState
├── MapState
└── AggregatingState

后端：
├── HashMap（测试）
├── FsStateBackend（小状态）
└── RocksDB（生产推荐）
```

Flink是实时计算的**核心技术**，这些概念是面试的**必考题**！
