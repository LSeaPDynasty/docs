# Elasticsearch详解

## 目录
1. [ES基础概念](#es基础概念)
2. [核心功能](#核心功能)
3. [倒排索引原理](#倒排索引原理)
4. [索引设计](#索引设计)
5. [查询DSL](#查询dsl)
6. [聚合分析](#聚合分析)
7. [集群架构](#集群架构)
8. [分布式特性](#分布式特性)
9. [与RAG结合](#与rag结合)
10. [性能优化](#性能优化)
11. [监控运维](#监控运维)
12. [实战应用场景](#实战应用场景)
13. [常见问题与解决方案](#常见问题与解决方案)
14. [最佳实践](#最佳实践)

---

## ES基础概念

### 1.1 什么是Elasticsearch

**比喻**：Elasticsearch就像一个"超级图书管理员"

```
传统图书馆管理员：
├── 只能按书名查找
├── 只能按分类查找
├── 只能按作者查找
└── 需要逐本翻阅

Elasticsearch（超级管理员）：
├── 可以按内容查找
├── "找一本提到Spring Boot的Java书"
├── 搜索"Spring Boot 应用开发"
├── 几秒钟找到相关书籍
├── 还能高亮显示关键词
└── 甚至支持模糊搜索和智能推荐
```

**技术定义**：
```
Elasticsearch是基于Lucene的分布式
搜索和分析引擎

特点：
├── 全文搜索（Full-Text Search）
├── 分布式（Distributed）
├── 实时性（Real-Time）
├── 可扩展（Scalable）
└── 高性能（High Performance）
```

### 1.2 ES的应用场景

```
1. 搜索引擎
   ├── 网站搜索
   ├── 电商搜索
   └── 文档搜索

2. 日志分析
   ├── 应用日志
   ├── 访问日志
   └── 安全日志

3. 数据分析
   ├── 指标分析
   ├── 趋势分析
   └── 用户行为分析

4. 监控告警
   ├── 系统监控
   ├── 应用监控
   └── 业务监控

5. 向量搜索（ES 8.0+）
   ├── 语义搜索
   ├── 推荐系统
   └── 与RAG结合
```

### 1.3 ES核心概念

**文档（Document）**：

```
什么是文档：
├── ES中的最小数据单位
├── 类似数据库中的一行记录
├── 用JSON格式表示
└── 示例：一个商品信息

文档示例：
{
  "product_id": 1001,
  "name": "iPhone 15",
  "category": "手机",
  "price": 5999,
  "description": "最新的苹果手机",
  "in_stock": true
}
```

**索引（Index）**：

```
什么是索引：
├── 类似数据库中的一个表
├── 存储相似类型的文档
├── 有自己的Mapping（结构定义）
└── 示例：products索引

索引 vs 表：
├── Index ≈ Table
├── Type ≈ Table（ES 7.x后Type废弃）
├── Document ≈ Row
├── Field ≈ Column
└── Mapping ≈ Schema
```

**分片（Shard）**：

```
为什么需要分片：
├── 单台机器存不下所有数据
├── 单台机器处理能力有限
└── 需要分布式存储

分片：
├── 索引被分割成多个分片
├── 每个分片是一个独立的Lucene索引
├── 分布式存储在不同节点
└── 提供分布式能力

比喻：
一本厚书
├── 分成多个章节
├── 多个人同时阅读不同章节
├── 读完速度快
└── 容量更大
```

**副本（Replica）**：

```
为什么需要副本：
├── 防止数据丢失
├── 提高可用性
└── 提高查询性能

副本：
├── 每个分片可以有多个副本
├── 主分片（Primary Shard）
├── 副本分片（Replica Shard）
├── 默认每个索引有1个副本
└── 保证高可用

比喻：
书籍备份：
├── 原本书（主分片）
├── 复印本（副本分片）
├── 原本丢失，用复印件
└── 多个人可以同时阅读
```

---

## 核心功能

### 2.1 全文搜索

**什么是全文搜索**：

```
传统数据库搜索：
WHERE name LIKE '%手机%'
├── 无法按内容搜索
├── 无法处理复杂查询
└── 性能差

全文搜索：
├── 可以搜索文本内容
├── 支持复杂查询
├── 支持高亮显示
└── 性能优异
```

**全文搜索的能力**：

```
1. 基础搜索
   ├── 精确匹配
   ├── 模糊匹配
   ├── 前缀搜索
   └── 通配符搜索

2. 智能搜索
   ├── 分词
   ├── 词干提取
   ├── 同义词
   └── 模糊匹配

3. 高级搜索
   ├── 短语搜索
   ├── 邻近搜索
   ├── 组合查询
   └── 权重排序
```

### 2.2 分析能力

**聚合分析**：

```
类似SQL的GROUP BY：
1. 指标聚合
   ├── 平均值
   ├── 求和
   ├── 最大值
   └── 最小值

2. 分桶聚合
   ├── 按值分组
   ├── 按范围分组
   ├── 按日期分组
   └── 嵌套分组

3. 管道聚合
   ├── 过滤
   ├── 排序
   └── 聚合链
```

---

## 倒排索引原理

### 3.1 什么是倒排索引

**比喻**：书的"索引页"

```
正向索引（页码 → 词）：
第1页：Elasticsearch是基于Lucene的...
第2页：Lucene是全文搜索库...
第3页：全文搜索可以搜索文本内容...
问题：找哪些页提到"Lucene"
→ 需要逐页查找

倒排索引（词 → 页码）：
Elasticsearch：第1页
Lucene：第1页、第2页
全文搜索：第1页、第3页
查找：哪些页提到"Lucene"
→ 直接查看倒排索引
```

**技术原理**：

```
倒排索引结构：
{
  "Elasticsearch": [1, 5, 10],
  "Lucene": [1, 2, 8],
  "全文搜索": [1, 3],
  "分布式": [5, 6, 7]
}

搜索"Lucene 搜索"：
1. 查询倒排索引：
   "Lucene": [1, 2, 8]
   "搜索": [1, 3, 7, 9]

2. 取交集：
   文档1：同时包含"Lucene"和"搜索"

3. 返回结果
   文档1（最相关）
```

### 3.2 分词与分析

**什么是分词**：

```
分词：
├── 将文本切分成词语
├── "Elasticsearch是基于Lucene的"
├── 分词后：
│   ├── Elasticsearch
│   ├── 是
│   ├── 基于
│   ├── Lucene
│   └── 的
└── 去除停用词（是、的、了...）

分析器（Analyzer）：
├── 字符过滤器
│   ├── 去除HTML标签
│   └── 转换字符
├── 分词器
│   ├── 按规则切分词语
│   └── 中文分词（IK、jieba）
└── Token过滤器
    ├── 转小写
    ├── 去停用词
    └── 词干提取
```

### 3.3 相关性评分

**TF-IDF**：

```
TF（Term Frequency）：
├── 词频
├── 词在文档中出现的次数
└── 出现越多，越重要

IDF（Inverse Document Frequency）：
├── 逆文档频率
├── 包含该词的文档越少，越重要
└── 稀有词比常见词重要

TF-IDF = TF × IDF

示例：
文档1："Elasticsearch 搜索引擎"
文档2："Elasticsearch 是搜索引擎"
文档3："搜索引擎很多"

搜索"Elasticsearch 搜索引擎"：
"Elasticsearch"：
├── TF：在所有文档中都出现
├── IDF：较低（常见词）
└── 重要性：低

"搜索引擎"：
├── TF：只在文档1、2中出现
├── IDF：较高
└── 重要性：高

评分：文档1 > 文档2 > 文档3
```

---

## 索引设计

### 4.1 Mapping设计

**字段类型选择**：

```
1. 文本字段（text）
   • 需要全文搜索
   • 会分词
   • 不能用于排序/聚合
   示例：商品描述、文章内容

2. 关键字字段（keyword）
   • 精确匹配
   • 不分词
   • 可以用于排序/聚合
   示例：状态码、标签、ID

3. 数值字段
   • 整数：integer, long
   • 浮点：float, double
   示例：价格、库存、数量

4. 日期字段
   • date类型
   • 可以格式化
   示例：创建时间、更新时间

5. 布尔字段
   • boolean类型
   示例：是否上架、是否删除
```

**Mapping示例**：

```
PUT /products
{
  "mappings": {
    "properties": {
      "product_id": {
        "type": "long"
      },
      "name": {
        "type": "text",
        "fields": {
          "keyword": {
            "type": "keyword",
            "ignore_above": 256
          }
        }
      },
      "description": {
        "type": "text",
        "analyzer": "ik_max_word"
      },
      "price": {
        "type": "double"
      },
      "category": {
        "type": "keyword"
      },
      "in_stock": {
        "type": "boolean"
      },
      "created_at": {
        "type": "date",
        "format": "yyyy-MM-dd HH:mm:ss"
      }
    }
  }
}
```

### 4.2 分片设计

**分片数量**：

```
分片数选择原则：
1. 每个分片不超过50GB
2. 分片数 <= 节点数 × 3
3. 过多分片增加开销
4. 过少分片影响扩展性

计算公式：
分片数 = 目标数据量 / 50GB

示例：
数据量：500GB
分片数：500GB / 50GB = 10个分片

节点数：3个节点
10个分片，3个节点
每个节点：(10/3) ≈ 3-4个分片
```

### 4.3 副本设计

**副本数量**：

```
副本数选择：
├── 默认副本数：1
├── 主分片 + 副本分片
└── 总分片数 = 主分片数 × (1 + 副本数)

示例：
3个主分片，1个副本
├── 主分片：3个
├── 副本分片：3个
└── 总分片：6个

高可用配置：
├── 至少2个副本
├── 保证每个分片有2个副本
└── 即使1个节点故障，仍可服务

写入性能 vs 查询性能：
├── 副本多 → 写入慢（需要同步）
├── 副本多 → 查询快（并行读取）
└── 需要权衡
```

---

## 查询DSL

### 5.1 基础查询

**Match查询（全文搜索）**：

```
# 基础匹配
GET /products/_search
{
  "query": {
    "match": {
      "description": "智能手机"
    }
  }
}

# 短语匹配（精确匹配短语）
GET /products/_search
{
  "query": {
    "match_phrase": {
      "description": "苹果手机"
    }
  }
}

# 多字段匹配
GET /products/_search
{
  "query": {
    "multi_match": {
      "query": "iPhone",
      "fields": ["name", "description"]
    }
  }
}
```

**Term查询（精确匹配）**：

```
# 精确匹配
GET /products/_search
{
  "query": {
    "term": {
      "category": "手机"
    }
  }
}

# 多值精确匹配
GET /products/_search
{
  "query": {
    "terms": {
      "category": ["手机", "电脑"]
    }
  }
}
```

**Range查询（范围查询）**：

```
# 数值范围
GET /products/_search
{
  "query": {
    "range": {
      "price": {
        "gte": 1000,
        "lte": 5000
      }
    }
  }
}

# 日期范围
GET /orders/_search
{
  "query": {
    "range": {
      "created_at": {
        "gte": "2024-01-01",
        "lte": "2024-12-31"
      }
    }
  }
}
```

### 5.2 布尔查询

**组合查询**：

```
# must（必须匹配）
GET /products/_search
{
  "query": {
    "bool": {
      "must": [
        {"match": {"description": "手机"}},
        {"range": {"price": {"lte": 5000}}}
      ]
    }
  }
}

# should（应该匹配）
GET /products/_search
{
  "query": {
    "bool": {
      "should": [
        {"match": {"description": "苹果"}},
        {"match": {"description": "华为"}}
      ]
    }
  }
}

# must_not（必须不匹配）
GET /products/_search
{
  "query": {
    "bool": {
      "must_not": [
        {"term": {"in_stock": false}}
      ]
    }
  }
}

# filter（过滤，不计算评分）
GET /products/_search
{
  "query": {
    "bool": {
      "must": {"match": {"description": "手机"}},
      "filter": {"term": {"in_stock": true}}
    }
  }
}
```

### 5.3 复杂查询

**嵌套查询**：

```
GET /products/_search
{
  "query": {
    "bool": {
      "must": [
        {
          "bool": {
            "should": [
              {"match": {"name": "iPhone"}},
              {"match": {"description": "苹果"}}
            ],
            "minimum_should_match": 1
          }
        }
      ],
      "filter": [
        {"term": {"in_stock": true}},
        {"range": {"price": {"lte": 10000}}}
      ]
    }
  }
}
```

---

## 聚合分析

### 6.1 指标聚合

**基础聚合**：

```
# 平均值
GET /products/_search
{
  "size": 0,
  "aggs": {
    "avg_price": {
      "avg": {
        "field": "price"
      }
    }
  }
}

# 统计
GET /products/_search
{
  "size": 0,
  "aggs": {
    "stats": {
      "stats": {
        "field": "price"
      }
    }
  }
}

# 极值
GET /products/_search
{
  "size": 0,
  "aggs": {
    "max_price": {
      "max": {
        "field": "price"
      }
    }
  }
}
```

### 6.2 分桶聚合

**Terms聚合**：

```
# 按类别分组统计
GET /products/_search
{
  "size": 0,
  "aggs": {
    "by_category": {
      "terms": {
        "field": "category.keyword",
        "size": 10
      }
    }
  }
}
```

**Date Histogram聚合**：

```
# 按日期统计
GET /orders/_search
{
  "size": 0,
  "aggs": {
    "by_day": {
      "date_histogram": {
        "field": "created_at",
        "calendar_interval": "day"
      }
    }
  }
}
```

**Range聚合**：

```
# 价格区间统计
GET /products/_search
{
  "size": 0,
  "aggs": {
    "price_range": {
      "range": {
        "field": "price",
        "ranges": [
          {"to": 1000, "key": "低价"},
          {"from": 1000, "to": 5000, "key": "中价"},
          {"from": 5000, "key": "高价"}
        ]
      }
    }
  }
}
```

---

## 集群架构

### 7.1 节点类型

**节点角色**：

```
1. Master Node
   ├── 集群状态管理
   ├── 索引创建/删除
   ├── 分片分配
   └── 轻量级操作

2. Data Node
   ├── 存储数据
   ├── 执行搜索
   ├── 执行聚合
   └── 资源密集

3. Coordinating Node
   ├── 接收客户端请求
   ├── 分发请求
   ├── 汇总结果
   └── 减轻Data Node负担

4. Ingest Node
   ├── 专门处理数据导入
   ├── 执行预处理
   └── 类似Logstash
```

**集群配置**：

```
3节点集群配置：

节点1：Master + Data
节点2：Master + Data
节点3：Master + Data + Coordinating

优点：
├── 高可用（无单点故障）
├── 负载均衡
└── 可扩展
```

### 7.2 集群状态

**健康状态**：

```
Green（绿色）：
├── 所有主分片和副本分片都正常
├── 集群健康
└── 正常运行

Yellow（黄色）：
├── 主分片正常
├── 副本分片未分配
├── 数据完整，但有风险
└── 需要修复

Red（红色）：
├── 主分片未分配
├── 数据丢失
├── 集群不可用
└── 紧急修复
```

### 7.3 分片分配

**分片分配算法**：

```
document_id = _routing
└── shard_num = hash(_routing) % num_primary_shards

分片分配：
1. 计算文档ID的哈希值
2. 对主分片数取模
3. 确定主分片位置
4. 复制到副本分片

优势：
├── 均衡分布
├── 扩展方便
└── 负载均衡
```

---

## 分布式特性

### 8.1 水平扩展

**添加节点**：

```
扩容流程：
1. 添加新节点到集群
2. 集群自动重新平衡分片
3. 部分分片迁移到新节点
4. 新节点分担查询压力
5. 集群容量增加

好处：
├── 数据量增长
├── 查询量增长
└── 无缝扩容
```

### 8.2 数据复制

**复制机制**：

```
文档写入流程：
1. 选择主分片（根据文档ID）
2. 写入主分片
3. 并行复制到所有副本分片
4. 等待所有副本确认
5. 返回成功

保证：
├── 数据冗余
├── 故障转移
└── 高可用性
```

### 8.3 故障转移

**节点故障处理**：

```
故障检测：
├── 节点定期发送心跳
├── Master节点监控
└── 3次心跳未响应 → 标记故障

故障恢复：
1. 提升副本为主分片
2. 重新分配分片
3. 恢复副本数量
4. 集群恢复正常

时间：
├── 检测：秒级
├── 恢复：分钟级
└── 快速自动恢复
```

---

## 与RAG结合

### 9.1 ES在RAG中的作用

**ES vs 向量数据库**：

```
向量数据库：
├── 语义搜索
├── 向量相似度
└── 适合RAG的主要检索

Elasticsearch：
├── 关键词搜索
├── 全文搜索
├── 聚合分析
└── 适合补充检索

组合使用：
├── 向量检索：找到语义相关文档
├── ES检索：找到精确匹配文档
└── 混合检索：提高召回率
```

### 9.2 混合检索方案

**向量 + ES**：

```
方案1：ES作为主存储
1. 文档存储在ES
2. 生成Embedding后存储在ES
3. ES 8.0+支持向量搜索
4. 同时支持关键词和向量搜索

方案2：ES + 向量库
1. 文档存储在ES
2. 向量存储在向量数据库
3. ES处理关键词搜索
4. 向量库处理语义搜索
5. 合并结果（Rerank）
```

### 9.3 ES Dense Vector

**ES 8.0+ 向量搜索**：

```
索引定义：
PUT /documents
{
  "mappings": {
    "properties": {
      "content": {
        "type": "text"
      },
      "content_embedding": {
        "type": "dense_vector",
        "dims": 1536,
        "index": true,
        "similarity": "cosine"
      }
    }
  }
}

向量搜索：
GET /documents/_search
{
  "knn": {
    "field": "content_embedding",
    "query_vector": [0.1, 0.2, ...],
    "k": 10,
    "num_candidates": 100
  }
}
```

---

## 性能优化

### 10.1 索引优化

**Mapping优化**：

```
1. 只索引需要的字段
   {description: "text"}
   {title: "text"}

2. 不必要的字段不存储
   {"type": "text", "store": false}

3. 使用keyword子字段
   {"name": {"type": "text", "fields": {"keyword": {"type": "keyword"}}}}

4. 禁用_source（不需要原始内容时）
   {"_source": {"enabled": false}}
```

### 10.2 查询优化

**查询优化技巧**：

```
1. 使用filter上下文（不计算评分）
{
  "query": {
    "bool": {
      "must": {"match": {"content": "手机"}},
      "filter": {"term": {"status": "published"}}
    }
  }
}

2. 限制返回字段
{
  "_source": ["title", "url", "published_date"]
}

3. 分页限制大小
{
  "size": 20,
  "from": 0
}

4. 使用scroll代替大分页
{
  "size": 1000,
  "scroll": "1m"
}
```

### 10.3 硬件优化

**内存配置**：

```
JVM Heap大小：
├── 不要超过32GB
├── 设置为系统内存的50%
├── 留一半给系统缓存
└── heap = min(32GB, 内存/2)

线程池配置：
thread_pool:
  search.size: 8
  write.size: 3
```

---

## 监控运维

### 11.1 集群监控

**关键指标**：

```
1. 集群健康
   GET /_cluster/health

2. 节点状态
   GET /_nodes/stats

3. 索引状态
   GET /_indices/stats

4. 性能指标
   GET /_nodes/stats
   查询：indices.search.query_current
   写入：indices.indexing.index_total
```

### 11.2 索引管理

**索引生命周期**：

```
1. 创建索引
   PUT /my-index

2. 删除索引
   DELETE /my-index

3. 关闭索引
   POST /my-index/_close

4. 打开索引
   POST /my-index/_open

5. 重建索引
   POST /_reindex
   {
     "source": {"index": "old-index"},
     "dest": {"index": "new-index"}
   }
```

---

## 实战应用场景

### 12.1 电商搜索

**场景**：商品搜索

```
实现方案：
1. 创建商品索引
2. 存储商品信息
   ├── 商品名称
   ├── 商品描述
   ├── 价格
   ├── 分类
   └── 库存

3. 搜索功能
   ├── 关键词搜索
   ├── 价格区间筛选
   ├── 分类筛选
   └── 排序（价格、销量）

4. 聚合分析
   ├── 分类销量统计
   ├── 价格区间分析
   └── 品牌分布
```

### 12.2 日志分析

**场景**：应用日志查询

```
实现方案：
1. 日志采集
   ├── Filebeat采集日志
   ├── Logstash处理
   └── 存储到ES

2. 日志查询
   ├── 关键词搜索
   ├── 时间范围筛选
   ├── 日志级别筛选
   └── 正则表达式搜索

3. 日志分析
   ├── 错误统计
   ├── 性能分析
   └── 趋势分析
```

### 12.3 监控告警

**场景**：系统监控

```
实现方案：
1. 指标采集
   ├── 应用指标
   ├── 系统指标
   └── 业务指标

2. 存储到ES
   ├── 时间序列数据
   ├── 结构化日志
   └── 实时写入

3. 可视化
   ├── Kibana仪表板
   ├── Grafana集成
   └── 自定义仪表板

4. 告警
   ├── 阈值告警
   ├── 趋势告警
   └── 通知（邮件、短信）
```

---

## 常见问题与解决方案

### 13.1 查询慢

**问题**：查询响应慢

```
原因：
├── 数据量太大
├── 查询复杂
├── 分片不合理
└── 集群负载高

解决方案：
1. 优化查询
   ├── 使用filter代替must
   ├── 限制返回字段
   └── 分页查询

2. 优化索引
   ├── 增加分片
   ├── 调整副本
   └── 优化Mapping

3. 优化集群
   ├── 增加节点
   ├── 升级硬件
   └── 调整配置
```

### 13.2 集群Yellow状态

**问题**：集群状态Yellow

```
原因：
├── 副本分片未分配
├── 节点数不足
└── 网络分区

解决方案：
1. 检查未分配的分片
   GET /_cat/shards?v

2. 手动分配分片
   POST /_cluster/reroute

3. 增加副本数
   PUT /_all/_settings
   {
     "index": {
     "number_of_replicas": 1
     }
   }
```

### 13.3 集群Out of Memory

**问题**：内存溢出

```
原因：
├── Heap设置太小
├── 数据量太大
├── 查询太多
└── 聚合复杂

解决方案：
1. 调整Heap大小
   -Xms16g -Xmx16g

2. 限制查询并发
   thread_pool.search.size: 8

3. 优化聚合
   ├── 减少分桶数量
   ├── 使用采样
   └── 缩小时间范围
```

---

## 最佳实践

### 14.1 设计原则

**索引设计**：

```
1. 分片策略
   ├── 每个分片20-50GB
   ├── 分片数 = 节点数 × (1-3)
   └── 定期评估调整

2. 副本策略
   ├── 生产环境：>=2个副本
   ├── 重要数据：>=3个副本
   └── 平衡成本和可用性

3. Mapping设计
   ├── 严格定义字段类型
   ├── 禁用_all字段
   ├── 只索引需要的字段
   └── 使用keyword子字段
```

### 14.2 查询原则

**查询优化**：

```
1. 使用filter上下文
   ├── 不计算评分
   ├── 提高性能
   └── 适合精确匹配

2. 限制结果数量
   ├── size: 20
   ├── 避免深度分页
   └── 使用scroll

3. 避免通配符
   ├── 前缀通配符性能差
   ├── 正则表达式性能差
   └── 谨慎使用

4. 使用查询缓存
   ├── 缓存常见查询
   ├── 使用query DSL
   └── 减少重复计算
```

### 14.3 运维原则

**集群管理**：

```
1. 监控告警
   ├── 监控集群健康
   ├── 监控节点负载
   ├── 监控索引状态
   └── 异常告警

2. 定期维护
   ├── 清理过期索引
   ├── 优化索引
   └── 数据备份

3. 容量规划
   ├── 数据量预估
   ├── 查询量预估
   ├── 性能测试
   └── 提前扩容
```

---

## 总结

### ES核心价值

```
1. 强大的全文搜索
   └── 毫秒级响应

2. 分布式架构
   └── 高可用、可扩展

3. 丰富的分析能力
   └── 聚合、分析、可视化

4. 实时性
   └── 实时索引、实时搜索

5. 易用性
   └── RESTful API
```

### 与RAG结合

```
ES在RAG中的应用：
1. 作为知识库存储
   ├── 文档管理
   ├── 元数据管理
   └── 版本管理

2. 混合检索
   ├── 向量检索：语义搜索
   ├── ES检索：关键词搜索
   └── 互补结合

3. 元数据过滤
   ├── 先用ES过滤
   ├── 再用向量检索
   └── 提高精度

4. 高亮显示
   ├── 高亮关键词
   ├── 显示上下文
   └── 提升体验
```

### 技术栈

```
核心：Elasticsearch
可视化：Kibana
采集：Logstash、Filebeat
监控：Elastic APM
开发：官方SDK
语言：Java、Python、Go、PHP
```

### 记忆口诀

```
ES全文搜索强，倒排索引是核心
分片副本分布式，高可用能扩展
查询DSL语法多，bool组合查得准
聚合分析功能全，指标分桶管道连
集群监控少不了，Kibana可视化
与RAG结合用，混合检索效果显
性能优化有技巧，设计合理更稳定
```

Elasticsearch是全文搜索的首选方案，掌握ES能让你的应用拥有强大的搜索和分析能力！
