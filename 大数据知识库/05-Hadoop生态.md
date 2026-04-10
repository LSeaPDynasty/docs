# Hadoop生态

## 目录
1. [HDFS](#hdfs)
2. [MapReduce](#mapreduce)
3. [YARN](#yarn)
4. [Hive](#hive)
5. [HBase](#hbase)

---

## HDFS

### 什么是HDFS

**全称**：Hadoop Distributed File System

**说明**：分布式文件系统，存储大规模数据

**特点**：
```
优点：
├── 高容错性（副本机制）
├── 高吞吐量
├── 适合大文件
└── 低成本

缺点：
├── 不适合小文件
├── 延迟高
└── 不支持随机写
```

### HDFS架构

```
NameNode（主节点）：
├── 管理元数据
├── 管理文件系统命名空间
└── 处理客户端请求

DataNode（数据节点）：
├── 存储实际数据
├── 执行数据读写
└── 定期向NameNode汇报

Secondary NameNode（备用主节点）：
├── 元数据热备份
├── 定期合并FsImage
└── 故障恢复
```

### HDFS副本机制

```bash
# 副本配置
<property>
    <name>dfs.replication</name>
    <value>3</value>
</property>

# 副本存放策略
# 1. 第一个副本：客户端所在节点（如果客户端在集群内）
# 2. 第二个副本：不同机架
# 3. 第三个副本：不同机架

# 副本读取策略
# 优先读取最近的副本
```

### HDFS命令

```bash
# 查看文件
hdfs dfs -ls /path/to/file

# 上传文件
hdfs dfs -put local_file /remote_path

# 下载文件
hdfs dfs -get /remote_path local_file

# 删除文件
hdfs dfs -rm /path/to/file

# 查看文件副本数
hdfs dfs -stat /path/to/file

# 设置副本数
hdfs dfs -setrep 3 /path/to/file

# 查看目录使用情况
hdfs dfs -du -h /path/to/directory
```

---

## MapReduce

### MapReduce原理

```
MapReduce：分布式计算框架

阶段：
1. Map（映射）
   └── 输入分片 → Map函数 → 中间结果

2. Shuffle（洗牌）
   └── 分区、排序、分组

3. Reduce（归约）
   └── 中间结果 → Reduce函数 → 最终结果

执行流程：
┌─────────┐
│  Input  │
└────┬────┘
     │
     ▼
┌─────────┐     ┌─────────┐
│  Map    │ ───►│  Shuffle │
└────┬────┘     └────┬────┘
     │               │
     ▼               ▼
┌─────────┐     ┌─────────┐
│ Reduce  │ ◄──┤ Shuffle  │
└────┬────┘     └─────────┘
     │
     ▼
┌─────────┐
│ Output  │
└─────────┘
```

### WordCount示例

```java
// Map函数
public class WordCountMapper extends Mapper<Object, Text, Text, IntWritable> {

    private final static IntWritable one = new IntWritable(1);
    private Text word = new Text();

    @Override
    protected void map(Object key, Text value, Context context)
            throws IOException, InterruptedException {

        // 分词
        String[] words = value.toString().split("\\s+");

        for (String w : words) {
            word.set(w);
            context.write(word, one);
        }
    }
}

// Reduce函数
public class WordCountReducer extends Reducer<Text, IntWritable, Text, IntWritable> {

    private IntWritable result = new IntWritable();

    @Override
    protected void reduce(Text key, Iterable<IntWritable> values,
            Context context) throws IOException, InterruptedException {

        int sum = 0;
        for (IntWritable val : values) {
            sum += val.get();
        }

        result.set(sum);
        context.write(key, result);
    }
}
```

### MapReduce优化

**1. Combiner（本地聚合）**

```java
// 在Map端进行本地聚合，减少网络传输
public class WordCountCombiner extends Reducer<Text, IntWritable, Text, IntWritable> {

    @Override
    protected void reduce(Text key, Iterable<IntWritable> values,
            Context context) throws IOException, InterruptedException {

        int sum = 0;
        for (IntWritable val : values) {
            sum += val.get();
        }

        context.write(key, new IntWritable(sum));
    }
}

// 配置Combiner
job.setCombinerClass(WordCountCombiner.class);
```

**2. 压缩**

```java
// 开启Map输出压缩
conf.set("mapreduce.map.output.compress", "true");
conf.set("mapreduce.map.output.compress.codec",
    "org.apache.hadoop.io.compress.SnappyCodec");

// 开启Shuffle压缩
conf.set("mapreduce.reduce.shuffle.compress", "true");
```

**3. 小文件优化**

```java
// CombineFileInputFormat合并小文件
job.setInputFormatClass(CombineFileInputFormat.class);

// 设置最大分割大小
FileInputFormat.setMaxInputSplitSize(128 * 1024 * 1024);
```

---

## YARN

### YARN架构

```
YARN：资源管理器

组件：
├── ResourceManager（RM）
│   ├── 资源调度
│   └── 应用管理
├── NodeManager（NM）
│   ├── 资源汇报
│   └── 任务执行
└── ApplicationMaster（AM）
    ├── 任务调度
    └── 任务监控
```

### YARN工作流程

```
1. 客户端提交应用
   ↓
2. ResourceManager启动ApplicationMaster
   ↓
3. ApplicationMaster向ResourceManager申请资源
   ↓
4. ResourceManager分配Container
   ↓
5. ApplicationMaster在NodeManager上启动任务
   ↓
6. NodeManager汇报任务状态
   ↓
7. 应用完成，ApplicationMaster注销
```

### YARN命令

```bash
# 查看应用列表
yarn application -list

# 查看应用状态
yarn application -status app_id

# 查看应用日志
yarn logs -applicationId app_id

# 杀死应用
yarn application -kill app_id

# 提交应用
yarn jar app.jar com.example.WordCount /input /output
```

---

## Hive

### 什么是Hive

**说明**：SQL on Hadoop，将SQL转换为MapReduce

**特点**：
```
优点：
├── SQL接口，易用
├── 元数据管理
├── UDF扩展
└── 支持多种格式

缺点：
├── 延迟高
├── 不适合低延迟查询
└── 不支持事务
```

### Hive数据类型

```sql
-- 基本类型
INT
BIGINT
FLOAT
DOUBLE
STRING
BOOLEAN
TIMESTAMP

-- 复杂类型
ARRAY<INT>
MAP<STRING, INT>
STRUCT<name STRING, age INT>
```

### Hive建表

```sql
-- 内部表
CREATE TABLE orders (
    order_id BIGINT,
    user_id BIGINT,
    amount DECIMAL(10,2),
    order_time STRING
)
PARTITIONED BY (dt STRING)
CLUSTERED BY (user_id)
STORED AS ORC;

-- 外部表
CREATE EXTERNAL TABLE orders_ext (
    order_id BIGINT,
    user_id BIGINT,
    amount DECIMAL(10,2),
    order_time STRING
)
PARTITIONED BY (dt STRING)
ROW FORMAT DELIMITED FIELDS TERMINATED BY ','
STORED AS TEXTFILE
LOCATION '/data/orders';
```

### Hive优化

**1. 分区表**

```sql
-- 按日期分区，支持分区裁剪
CREATE TABLE orders (
    order_id BIGINT,
    user_id BIGINT,
    amount DECIMAL(10,2)
)
PARTITIONED BY (dt STRING);

-- 查询时只扫描相关分区
SELECT * FROM orders WHERE dt = '2024-01-01';
```

**2. 分桶表**

```sql
-- 按用户ID分桶
CREATE TABLE orders_bucketed (
    order_id BIGINT,
    user_id BIGINT,
    amount DECIMAL(10,2)
)
CLUSTERED BY (user_id) INTO 32 BUCKETS;
```

**3. ORC格式**

```sql
-- ORC格式：列式存储，压缩比高
STORED AS ORC;

-- Parquet格式
STORED AS PARQUET;
```

**4. 向量化查询**

```sql
-- 开启向量化查询
set hive.vectorized.execution.enabled = true;

-- 设置批大小
set hive.vectorized.execution.reduce.enabled = true;
```

---

## HBase

### 什么是HBase

**说明**：NoSQL数据库，基于HDFS，支持海量数据实时读写

**特点****
```
优点：
├── 列式存储
├── 高可靠性（副本）
├── 实时读写
├── 海量数据
└── 自动分片

缺点：
├── 不支持复杂查询
├── 不支持二级索引（原生）
└── Schema不灵活
```

### HBase数据模型

```
RowKey → ColumnFamily → Column → Timestamp
   │           │            │         │
   ▼           ▼            ▼         ▼
user1 | info |     | name      |   t1  | v1
      |      |     | age       |   t2  | v2
      |      |     | city      |   t3  | v3
      |      └─────┴───────────┴──────┴──┘

RowKey：
├── 按字典排序
├── 设计很重要
└── 避免热点问题

ColumnFamily：
├── 列族的集合
├── 物理控制
└── 独立存储
```

### HBase Shell命令

```bash
# 连接HBase
hbase shell

# 查看表
list

# 创建表
create 'orders', 'cf'

# 插入数据
put 'orders', 'order123', 'cf:amount', '100.00'

# 查询数据
get 'orders', 'order123'

# 扫描表
scan 'orders'

# 删除数据
delete 'orders', 'order123', 'cf:amount'

# 禁用表
disable 'orders'

# 删除表
drop 'orders'
```

### HBase优化

**1. RowKey设计**

```java
// 反转时间戳避免热点
String rowKey = userId + "_" + (Long.MAX_VALUE - timestamp);

// 加盐避免热点
String rowKey = userId + "_" + salt + "_" + timestamp;
```

**2. 预分区**

```bash
# 创建预分区表
create 'orders', 'cf',
    {SPLITS => ['001', '002', '003', '004']}
```

**3. 版本数**

```xml
<property>
    <name>hbase.versions</name>
    <value>3</value>
</property>

<!-- 设置最大版本数 -->
```

---

## 总结

### HDFS要点

```
特点：
├── 分布式存储
├── 副本机制
└── 高容错
```

### MapReduce要点

```
阶段：
├── Map（映射）
├── Shuffle（洗牌）
└── Reduce（归约）

优化：
├── Combiner
├── 压缩
└── 小文件优化
```

### Hive要点

```
优化：
├── 分区表
├── 分桶表
├── ORC格式
└── 向量化查询
```

### HBase要点

```
数据模型：
├── RowKey
├── ColumnFamily
└── Timestamp

优化：
├── RowKey设计
├── 预分区
└── 版本数
```

Hadoop生态是大数据的**基础设施**，必须掌握！
