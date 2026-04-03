# RAG技术

## 1. RAG基础概念

### 1.1 什么是RAG

RAG（Retrieval-Augmented Generation，检索增强生成）是一种结合信息检索和生成式AI的技术。

```
┌─────────────────────────────────────────────────────────┐
│                      RAG流程                            │
│                                                         │
│  用户查询                                               │
│     ↓                                                   │
│  ┌──────────────┐                                      │
│  │ 检索相关文档  │ ← 向量数据库                          │
│  └──────────────┘                                      │
│     ↓                                                   │
│  ┌──────────────┐                                      │
│  │ 构建增强Prompt│                                      │
│  └──────────────┘                                      │
│     ↓                                                   │
│  ┌──────────────┐                                      │
│  │ LLM生成回答  │                                      │
│  └──────────────┘                                      │
│     ↓                                                   │
│  返回答案 + 引用来源                                    │
└─────────────────────────────────────────────────────────┘
```

### 1.2 RAG vs 其他方案

| 方案 | 优势 | 劣势 | 适用场景 |
|------|------|------|----------|
| **纯提示** | 简单快速 | 受限于模型知识 | 通用问答 |
| **微调** | 学习领域知识 | 成本高、易过时 | 特定风格/格式 |
| **RAG** | 实时更新、可解释 | 需要维护知识库 | 知识密集型任务 |
| **RAG+微调** | 最优效果 | 复杂度高 | 企业级应用 |

### 1.3 RAG应用场景

✅ **适合RAG：**
- 文档问答（FAQ、手册、报告）
- 知识库查询（技术文档、法律条文）
- 实时信息（新闻、价格、库存）
- 需要引用来源的场景

❌ **不适合RAG：**
- 创意写作
- 逻辑推理
- 数学计算
- 闲聊对话

## 2. 向量数据库

### 2.1 嵌入模型

**文本嵌入：**
```python
from sentence_transformers import SentenceTransformer

# 加载嵌入模型
model = SentenceTransformer('all-MiniLM-L6-v2')

# 生成嵌入
text = "人工智能是计算机科学的一个分支"
embedding = model.encode(text)

print(embedding.shape)  # (384,) 向量维度
```

**主流嵌入模型对比：**
| 模型 | 维度 | 特点 | 适用场景 |
|------|------|------|----------|
| all-MiniLM-L6-v2 | 384 | 轻量、快速 | 通用英文 |
| text-embedding-3-small | 1536 | OpenAI出品 | 多语言 |
| bge-large-zh | 1024 | 中文优化 | 中文场景 |
| e5-large-v2 | 1024 | 指令微调 | 复杂查询 |
| jina-embeddings-v2 | 768 | 多语言支持 | 国际化应用 |

### 2.2 向量数据库选型

| 数据库 | 特点 | 部署 | 适用场景 |
|--------|------|------|----------|
| **Chroma** | 轻量、易用 | 本地/云端 | 原型开发 |
| **Pinecone** | 托管服务 | 云端 | 生产环境 |
| **Weaviate** | 功能丰富 | 自托管 | 企业应用 |
| **Qdrant** | 高性能 | 自托管/云端 | 大规模部署 |
| **Milvus** | 分布式 | 自托管 | 超大规模 |
| **FAISS** | 纯检索库 | 本地 | 嵌入式应用 |

### 2.3 Chroma使用

```python
import chromadb
from chromadb.utils import embedding_functions

# 创建客户端
client = chromadb.Client()

# 创建collection
collection = client.create_collection(
    name="documents",
    embedding_function=embedding_functions.DefaultEmbeddingFunction()
)

# 添加文档
collection.add(
    documents=[
        "Python是一种高级编程语言",
        "JavaScript主要用于Web开发",
        "Java适合企业级应用"
    ],
    ids=["doc1", "doc2", "doc3"],
    metadatas=[
        {"category": "programming", "language": "python"},
        {"category": "web", "language": "javascript"},
        {"category": "enterprise", "language": "java"}
    ]
)

# 查询
results = collection.query(
    query_texts=["什么是Python？"],
    n_results=2
)

print(results)
# {'documents': [['Python是一种高级编程语言', ...]],
#  'metadatas': [[{'category': 'programming', ...}], ...],
#  'distances': [[0.123, 0.456]]}
```

### 2.4 Pinecone使用

```python
import pinecone
from sentence_transformers import SentenceTransformer

# 初始化
pinecone.init(api_key="...", environment="us-west1-gcp")
index = pinecone.Index("my-index")

# 嵌入模型
embedder = SentenceTransformer('all-MiniLM-L6-v2')

# 上传向量
vectors = [
    {
        "id": "doc1",
        "values": embedder.encode("文档1内容").tolist(),
        "metadata": {"category": "tech"}
    },
    {
        "id": "doc2",
        "values": embedder.encode("文档2内容").tolist(),
        "metadata": {"category": "news"}
    }
]

index.upsert(vectors=vectors)

# 查询
query_vector = embedder.encode("搜索查询").tolist()
results = index.query(
    vector=query_vector,
    top_k=5,
    include_metadata=True
)

print(results['matches'])
```

### 2.5 Qdrant使用

```python
from qdrant_client import QdrantClient
from qdrant_client.models import Distance, VectorParams, PointStruct

# 创建客户端
client = QdrantClient(url="http://localhost:6333")

# 创建collection
client.create_collection(
    collection_name="documents",
    vectors_config=VectorParams(size=384, distance=Distance.COSINE)
)

# 插入数据
client.upsert(
    collection_name="documents",
    points=[
        PointStruct(
            id=1,
            vector=[0.1, 0.2, ...],  # 384维
            payload={"text": "文档内容", "category": "tech"}
        )
    ]
)

# 搜索
results = client.search(
    collection_name="documents",
    query_vector=[0.1, 0.2, ...],
    limit=5,
    query_filter={
        "must": [
            {"key": "category", "match": {"value": "tech"}}
        ]
    }
)
```

## 3. 文档处理

### 3.1 文档加载

```python
from langchain.document_loaders import (
    TextLoader,
    PyPDFLoader,
    DirectoryLoader,
    WebBaseLoader
)

# 单个文本文件
loader = TextLoader("document.txt")
documents = loader.load()

# PDF文件
loader = PyPDFLoader("report.pdf")
documents = loader.load()

# 整个目录
loader = DirectoryLoader(
    'data/',
    glob="**/*.txt",
    loader_cls=TextLoader
)
documents = loader.load()

# 网页
loader = WebBaseLoader("https://example.com")
documents = loader.load()
```

### 3.2 文档分割

```python
from langchain.text_splitter import (
    RecursiveCharacterTextSplitter,
    CharacterTextSplitter
)

# 递归分割（推荐）
splitter = RecursiveCharacterTextSplitter(
    chunk_size=1000,          # 每块最大字符数
    chunk_overlap=200,        # 重叠字符数
    length_function=len,      # 长度计算函数
    separators=["\n\n", "\n", "。", "！", "？", " ", ""]
)

chunks = splitter.split_documents(documents)

# 按字符分割
char_splitter = CharacterTextSplitter(
    separator="\n\n",
    chunk_size=1000,
    chunk_overlap=200
)

# 按Token分割
from langchain.text_splitter import TokenTextSplitter

token_splitter = TokenTextSplitter(
    chunk_size=500,  # Token数
    chunk_overlap=50
)
```

### 3.3 自定义分割器

```python
from langchain.text_splitter import TextSplitter
from typing import List

class SemanticSplitter(TextSplitter):
    """基于语义的分割器"""

    def __init__(self, embedding_model, threshold=0.7):
        self.embedding_model = embedding_model
        self.threshold = threshold

    def split_text(self, text: str) -> List[str]:
        # 按段落分割
        paragraphs = text.split('\n\n')

        chunks = []
        current_chunk = []

        for i, para in enumerate(paragraphs):
            if not current_chunk:
                current_chunk.append(para)
                continue

            # 计算与当前chunk的相似度
            last_embedding = self.embedding_model.encode(current_chunk[-1])
            current_embedding = self.embedding_model.encode(para)

            similarity = cosine_similarity([last_embedding], [current_embedding])[0][0]

            if similarity >= self.threshold:
                # 语义连贯，继续添加
                current_chunk.append(para)
            else:
                # 语义变化大，保存当前chunk
                chunks.append('\n\n'.join(current_chunk))
                current_chunk = [para]

        # 保存最后的chunk
        if current_chunk:
            chunks.append('\n\n'.join(current_chunk))

        return chunks

# 使用
from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity

model = SentenceTransformer('all-MiniLM-L6-v2')
splitter = SemanticSplitter(model)
chunks = splitter.split_text(long_text)
```

## 4. 检索策略

### 4.1 相似度检索

```python
# 基础相似度检索
def similarity_search(query, vector_db, top_k=5):
    # 嵌入查询
    query_embedding = embed_model.encode(query)

    # 向量检索
    results = vector_db.similarity_search_by_vector(
        query_embedding,
        k=top_k
    )

    return results
```

### 4.2 混合检索（Hybrid Search）

```python
def hybrid_search(query, vector_db, keyword_index, top_k=5):
    """结合向量和关键词检索"""

    # 向量检索
    vector_results = vector_db.similarity_search(query, k=top_k*2)

    # 关键词检索
    keyword_results = keyword_index.search(query, k=top_k*2)

    # 融合（RRF - Reciprocal Rank Fusion）
    def rrf_score(rank, k=60):
        return 1 / (k + rank)

    # 计算融合分数
    scores = {}
    for rank, doc in enumerate(vector_results):
        doc_id = doc.metadata['id']
        scores[doc_id] = scores.get(doc_id, 0) + rrf_score(rank)

    for rank, doc in enumerate(keyword_results):
        doc_id = doc.metadata['id']
        scores[doc_id] = scores.get(doc_id, 0) + rrf_score(rank)

    # 排序
    ranked = sorted(scores.items(), key=lambda x: x[1], reverse=True)

    return [doc for doc, _ in ranked[:top_k]]
```

### 4.3 重排序（Reranking）

```python
from sentence_transformers import CrossEncoder

# 加载重排序模型
reranker = CrossEncoder('cross-encoder/ms-marco-MiniLM-L-2-v2')

def rerank_documents(query, documents, top_k=5):
    """对检索结果重新排序"""

    # 计算查询-文档分数
    pairs = [[query, doc.page_content] for doc in documents]
    scores = reranker.predict(pairs)

    # 排序
    ranked_docs = sorted(
        zip(documents, scores),
        key=lambda x: x[1],
        reverse=True
    )

    return [doc for doc, _ in ranked_docs[:top_k]]

# 完整流程
query = "如何使用Python进行数据分析"

# 1. 初步检索（快速）
initial_results = vector_db.similarity_search(query, k=20)

# 2. 重排序（精准）
final_results = rerank_documents(query, initial_results, top_k=5)
```

### 4.4 查询扩展

```python
def query_expansion(query, llm):
    """扩展查询以改善检索"""

    # 生成相关查询
    prompt = f"""
    为以下查询生成3个相关的查询变体，用于改善信息检索：
    查询：{query}

    相关查询（每行一个）：
    """

    expanded_queries = llm.generate(prompt).strip().split('\n')

    # 合并原始查询和扩展查询
    all_queries = [query] + expanded_queries

    # 对每个查询检索
    all_results = []
    for q in all_queries:
        results = vector_db.similarity_search(q, k=3)
        all_results.extend(results)

    # 去重
    seen = set()
    unique_results = []
    for doc in all_results:
        doc_id = doc.metadata.get('id', doc.page_content)
        if doc_id not in seen:
            seen.add(doc_id)
            unique_results.append(doc)

    return unique_results[:5]
```

### 4.5 自适应检索

```python
def adaptive_retrieval(query, vector_db):
    """根据查询复杂度自适应检索"""

    # 1. 分析查询复杂度
    complexity_prompt = f"""
    分析以下查询的复杂度（简单/中等/复杂）：
    {query}

    只返回复杂度级别：
    """

    complexity = llm.generate(complexity_prompt).strip()

    # 2. 根据复杂度调整检索策略
    if "简单" in complexity:
        # 简单查询：少量高精度结果
        results = vector_db.similarity_search(query, k=3)

    elif "中等" in complexity:
        # 中等查询：标准检索
        results = vector_db.similarity_search(query, k=5)

    else:  # 复杂
        # 复杂查询：多策略组合
        # 检索更多结果
        initial = vector_db.similarity_search(query, k=10)
        # 重排序
        results = rerank_documents(query, initial, top_k=5)

    return results
```

## 5. Prompt构建

### 5.1 基础Prompt模板

```python
def build_rag_prompt(query, context):
    """构建RAG Prompt"""

    prompt = f"""
你是一个专业的问答助手。请基于以下参考文档回答用户问题。

参考文档：
{context}

用户问题：{query}

请基于参考文档回答，如果文档中没有相关信息，请明确说明。

答案：
"""

    return prompt
```

### 5.2 引用来源

```python
def build_prompt_with_citations(query, retrieved_docs):
    """构建带引用的Prompt"""

    # 格式化文档（带编号）
    formatted_docs = []
    for i, doc in enumerate(retrieved_docs, 1):
        source = doc.metadata.get('source', '未知')
        formatted_docs.append(f"[{i}] {doc.page_content}\n来源：{source}")

    context = "\n\n".join(formatted_docs)

    prompt = f"""
基于以下参考文档回答问题，并在答案中引用来源编号。

参考文档：
{context}

问题：{query}

要求：
1. 基于文档内容回答
2. 在相关陈述后标注来源，如[1][2]
3. 如果文档中没有答案，明确说明

答案：
"""

    return prompt
```

### 5.3 多轮对话

```python
def build_conversational_prompt(query, context, chat_history):
    """构建对话式Prompt"""

    # 格式化历史
    history_str = ""
    for turn in chat_history:
        history_str += f"用户：{turn['user']}\n"
        history_str += f"助手：{turn['assistant']}\n"

    prompt = f"""
你是一个有用的助手。请基于参考文档和历史对话回答问题。

参考文档：
{context}

对话历史：
{history_str}

当前问题：{query}

答案：
"""

    return prompt
```

### 5.4 结构化输出

```python
def build_structured_prompt(query, context):
    """构建结构化输出Prompt"""

    prompt = f"""
基于参考文档回答问题，并以JSON格式返回。

参考文档：
{context}

问题：{query}

返回格式：
{{
  "answer": "答案内容",
  "confidence": "高/中/低",
  "sources": ["来源1", "来源2"],
  "missing_info": ["如果文档中缺少的关键信息"]
}}

JSON：
"""

    return prompt
```

## 6. RAG实现

### 6.1 基础RAG

```python
from langchain_community.vectorstores import Chroma
from langchain_openai import ChatOpenAI, OpenAIEmbeddings
from langchain_community.document_loaders import TextLoader
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain.chains import RetrievalQA

# 1. 加载文档
loader = TextLoader("documents.txt")
documents = loader.load()

# 2. 分割文档
text_splitter = RecursiveCharacterTextSplitter(
    chunk_size=1000,
    chunk_overlap=200
)
splits = text_splitter.split_documents(documents)

# 3. 创建向量存储
vectorstore = Chroma.from_documents(
    documents=splits,
    embedding=OpenAIEmbeddings()
)

# 4. 创建检索器
retriever = vectorstore.as_retriever(
    search_type="similarity",
    search_kwargs={"k": 4}
)

# 5. 创建QA链
llm = ChatOpenAI(model="gpt-4")
qa_chain = RetrievalQA.from_chain_type(
    llm=llm,
    chain_type="stuff",
    retriever=retriever,
    return_source_documents=True
)

# 6. 查询
query = "什么是机器学习？"
result = qa_chain.invoke({"query": query})

print(result['result'])
print("来源：", [doc.metadata for doc in result['source_documents']])
```

### 6.2 高级RAG（带重排序）

```python
from sentence_transformers import CrossEncoder

class AdvancedRAG:
    def __init__(self, vectorstore, llm, reranker=None):
        self.vectorstore = vectorstore
        self.llm = llm
        self.reranker = reranker or CrossEncoder('cross-encoder/ms-marco-MiniLM-L-2-v2')

    def retrieve(self, query, top_k=20, rerank_top_k=5):
        """检索并重排序"""

        # 1. 初步检索
        initial_docs = self.vectorstore.similarity_search(query, k=top_k)

        # 2. 重排序
        pairs = [[query, doc.page_content] for doc in initial_docs]
        scores = self.reranker.predict(pairs)

        # 3. 排序
        ranked = sorted(zip(initial_docs, scores), key=lambda x: x[1], reverse=True)

        return [doc for doc, _ in ranked[:rerank_top_k]]

    def generate(self, query, context):
        """生成答案"""

        prompt = self.build_prompt(query, context)
        response = self.llm.generate(prompt)

        return response

    def query(self, query):
        """完整流程"""

        # 检索
        docs = self.retrieve(query)

        # 构建上下文
        context = "\n\n".join([doc.page_content for doc in docs])

        # 生成
        answer = self.generate(query, context)

        return {
            "answer": answer,
            "sources": [doc.metadata for doc in docs]
        }

# 使用
rag = AdvancedRAG(vectorstore, llm)
result = rag.query("如何优化RAG系统？")
print(result['answer'])
```

### 6.3 自查询检索

```python
from langchain.chains import RetrievalQA
from langchain.retrievers.self_query.base import SelfQueryRetriever
from langchain.chains.query_constructor.base import AttributeInfo

# 定义元数据字段
metadata_field_info = [
    AttributeInfo(
        name="category",
        description="文档类别",
        type="string"
    ),
    AttributeInfo(
        name="date",
        description="文档日期",
        type="string"
    ),
    AttributeInfo(
        name="author",
        description="作者",
        type="string"
    )
]

# 创建自查询检索器
retriever = SelfQueryRetriever.from_llm(
    llm,
    vectorstore,
    document_contents="技术文档",
    metadata_field_info=metadata_field_info
)

# 查询（自动解析过滤条件）
results = retriever.get_relevant_documents(
    "关于Python的2023年文档"
)

# 会自动转换为：
# query: "Python"
# filter: {"category": "技术文档", "date": "2023"}
```

## 7. 评估与优化

### 7.1 评估指标

```python
# 检索质量评估
def evaluate_retrieval(queries, ground_truth, retriever):
    """评估检索质量"""

    metrics = {
        "precision_at_k": [],
        "recall_at_k": [],
        "mrr": []  # Mean Reciprocal Rank
    }

    for query, relevant_docs in ground_truth.items():
        retrieved = retriever.search(query, k=10)

        # Precision@K
        relevant_retrieved = set(retrieved) & set(relevant_docs)
        precision = len(relevant_retrieved) / len(retrieved)
        metrics["precision_at_k"].append(precision)

        # Recall@K
        recall = len(relevant_retrieved) / len(relevant_docs)
        metrics["recall_at_k"].append(recall)

        # MRR
        for i, doc in enumerate(retrieved, 1):
            if doc in relevant_docs:
                metrics["mrr"].append(1 / i)
                break
        else:
            metrics["mrr"].append(0)

    return {k: sum(v) / len(v) for k, v in metrics.items()}

# 生成质量评估
def evaluate_generation(query, reference, generated):
    """评估生成质量"""

    from rouge import Rouge
    from nltk.translate.bleu_score import sentence_bleu

    # ROUGE
    rouge = Rouge()
    rouge_scores = rouge.get_scores(generated, reference)

    # BLEU
    bleu = sentence_bleu([reference.split()], generated.split())

    # 相似度
    similarity = compute_similarity(reference, generated)

    return {
        "rouge": rouge_scores[0],
        "bleu": bleu,
        "similarity": similarity
    }
```

### 7.2 A/B测试

```python
# 比较不同检索策略
def compare_retrieval_strategies(query, strategies):
    """比较不同检索策略"""

    results = {}

    for name, retriever in strategies.items():
        docs = retriever.search(query, k=5)
        results[name] = docs

        print(f"\n{name}:")
        for i, doc in enumerate(docs, 1):
            print(f"{i}. {doc.page_content[:100]}...")

    return results

# 使用
strategies = {
    "基础检索": basic_retriever,
    "混合检索": hybrid_retriever,
    "重排序": reranking_retriever
}

compare_retrieval_strategies("如何优化数据库查询？", strategies)
```

### 7.3 优化技巧

**检索优化：**
1. **调整chunk大小**：500-1500字符之间实验
2. **增加重叠**：10-20%的chunk重叠
3. **使用混合检索**：向量+关键词
4. **添加重排序**：提升精度
5. **查询扩展**：改善召回

**生成优化：**
1. **优化Prompt**：明确指令和格式
2. **调整温度**：降低温度提高准确性
3. **添加引用**：增强可信度
4. **长上下文模型**：利用更长窗口

**整体优化：**
1. **数据质量**：清洗、去重、验证
2. **元数据过滤**：减少检索范围
3. **缓存**：缓存常见查询
4. **监控**：追踪性能指标

## 8. 高级主题

### 8.1 多模态RAG

```python
# 图像+文本RAG
from transformers import CLIPProcessor, CLIPModel

# 多模态嵌入
model = CLIPModel.from_pretrained("openai/clip-vit-base-patch32")
processor = CLIPProcessor.from_pretrained("openai/clip-vit-base-patch32")

def embed_image(image):
    inputs = processor(images=image, return_tensors="pt")
    return model.get_image_features(**inputs)

def embed_text(text):
    inputs = processor(text=text, return_tensors="pt")
    return model.get_text_features(**inputs)

# 混合检索
def multimodal_search(query, vector_db):
    # 文本查询
    text_embedding = embed_text(query)

    # 检索
    results = vector_db.search(text_embedding)

    return results
```

### 8.2 聚合检索（Aggregation RAG）

```python
# 多次检索+聚合
def aggregate_rag(query, vector_db, n_rounds=3):
    """多轮检索聚合"""

    all_docs = []

    for round in range(n_rounds):
        # 检索
        docs = vector_db.similarity_search(query, k=3)
        all_docs.extend(docs)

        # 基于检索结果生成新查询
        context = "\n".join([d.page_content for d in docs])
        prompt = f"基于以下内容生成新的搜索查询：\n{context}"
        query = llm.generate(prompt)

    # 去重并排序
    unique_docs = list({d.metadata['id']: d for d in all_docs}.values())

    return unique_docs[:5]
```

### 8.3 动态Few-Shot RAG

```python
def dynamic_fewshot_rag(query, vector_db, n_shots=3):
    """动态选择示例"""

    # 1. 检索相似的历史QA对
    similar_qas = vector_db.similarity_search(query, k=n_shots)

    # 2. 构建few-shot prompt
    examples = []
    for doc in similar_qas:
        qa_pair = doc.metadata
        examples.append(f"""
Q: {qa_pair['question']}
A: {qa_pair['answer']}
""")

    prompt = f"""
参考以下示例回答问题：

{''.join(examples)}

Q: {query}
A:"""

    return llm.generate(prompt)
```

## 9. 生产部署

### 9.1 API服务

```python
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

app = FastAPI()

class QueryRequest(BaseModel):
    query: str
    top_k: int = 5

class QueryResponse(BaseModel):
    answer: str
    sources: list

@app.post("/query", response_model=QueryResponse)
async def query_rag(request: QueryRequest):
    try:
        # 检索
        docs = vectorstore.similarity_search(request.query, k=request.top_k)

        # 构建
        context = "\n\n".join([d.page_content for d in docs])

        # 生成
        answer = llm.generate(f"基于以下内容回答：{context}\n问题：{request.query}")

        return QueryResponse(
            answer=answer,
            sources=[d.metadata for d in docs]
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
```

### 9.2 性能优化

```python
# 批量处理
def batch_query(queries, batch_size=10):
    """批量查询"""

    results = []
    for i in range(0, len(queries), batch_size):
        batch = queries[i:i+batch_size]

        # 批量嵌入
        embeddings = embed_model.encode(batch)

        # 批量检索
        batch_results = vectorstore.similarity_search_by_vector(embeddings)

        results.extend(batch_results)

    return results

# 缓存
from functools import lru_cache

@lru_cache(maxsize=1000)
def cached_query(query):
    """缓存查询结果"""
    return rag_system.query(query)

# 异步处理
import asyncio

async def async_query(query):
    """异步查询"""
    loop = asyncio.get_event_loop()
    return await loop.run_in_executor(None, rag_system.query, query)
```

---

**更新时间**: 2026-03-30
**相关文档**: 01-AI基础概念.md, 02-Agent开发.md, 03-AI框架详解.md
