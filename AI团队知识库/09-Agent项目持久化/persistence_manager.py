"""
Agent项目持久化管理器
解决Agent数据在终端关闭后的持久化存储问题
"""

import json
import pickle
from pathlib import Path
from datetime import datetime
from typing import Any, Dict, List, Optional
import chromadb
from chromadb.config import Settings


class PersistenceManager:
    """统一管理所有Agent数据的持久化"""

    def __init__(self, project_root: str = "./ai-agent-project"):
        self.project_root = Path(project_root)
        self._setup_directories()

        # 初始化存储
        self.vector_store = chromadb.Client(
            Settings(
                chroma_db_impl="duckdb+parquet",
                persist_directory=str(self.project_root / "memory" / "vector_store")
            )
        )

    def _setup_directories(self):
        """创建必要的目录结构"""
        directories = [
            "memory/conversations",
            "memory/agent_states",
            "memory/context",
            "artifacts/code",
            "artifacts/docs",
            "artifacts/tests",
            "checkpoints",
            "logs"
        ]

        for directory in directories:
            (self.project_root / directory).mkdir(parents=True, exist_ok=True)

    # ========== 对话历史管理 ==========
    def save_conversation(self, agent_name: str, role: str, content: str, metadata: dict = None):
        """保存单条对话消息"""
        conv_file = self.project_root / "memory" / "conversations" / f"{agent_name}.jsonl"

        message = {
            "timestamp": datetime.now().isoformat(),
            "role": role,
            "content": content,
            "metadata": metadata or {}
        }

        with open(conv_file, "a", encoding="utf-8") as f:
            f.write(json.dumps(message, ensure_ascii=False) + "\n")

    def load_conversation(self, agent_name: str, limit: Optional[int] = None) -> List[Dict]:
        """加载Agent的对话历史"""
        conv_file = self.project_root / "memory" / "conversations" / f"{agent_name}.jsonl"

        if not conv_file.exists():
            return []

        messages = []
        with open(conv_file, "r", encoding="utf-8") as f:
            for line in f:
                messages.append(json.loads(line))

        if limit:
            return messages[-limit:]
        return messages

    # ========== Agent状态管理 ==========
    def save_agent_state(self, agent_name: str, state: Dict):
        """保存Agent状态"""
        state_file = self.project_root / "memory" / "agent_states" / f"{agent_name}_state.json"

        state_data = {
            "last_updated": datetime.now().isoformat(),
            "state": state
        }

        with open(state_file, "w", encoding="utf-8") as f:
            json.dump(state_data, f, ensure_ascii=False, indent=2)

    def load_agent_state(self, agent_name: str) -> Optional[Dict]:
        """加载Agent状态"""
        state_file = self.project_root / "memory" / "agent_states" / f"{agent_name}_state.json"

        if not state_file.exists():
            return None

        with open(state_file, "r", encoding="utf-8") as f:
            data = json.load(f)
            return data["state"]

    # ========== 项目状态管理 ==========
    def save_project_state(self, state: Dict):
        """保存整体项目状态"""
        state_file = self.project_root / "memory" / "agent_states" / "project_state.json"

        state_data = {
            "last_updated": datetime.now().isoformat(),
            "state": state
        }

        with open(state_file, "w", encoding="utf-8") as f:
            json.dump(state_data, f, ensure_ascii=False, indent=2)

    def load_project_state(self) -> Dict:
        """加载项目状态"""
        state_file = self.project_root / "memory" / "agent_states" / "project_state.json"

        if not state_file.exists():
            return {
                "current_task": None,
                "completed_tasks": [],
                "artifacts": []
            }

        with open(state_file, "r", encoding="utf-8") as f:
            data = json.load(f)
            return data["state"]

    # ========== 向量记忆管理 ==========
    def save_memory(self, content: str, memory_type: str = "episodic", metadata: dict = None):
        """保存到向量数据库（语义记忆）"""
        collection_name = "semantic" if memory_type == "semantic" else "episodic"

        # 获取或创建collection
        try:
            collection = self.vector_store.get_collection(collection_name)
        except:
            collection = self.vector_store.create_collection(collection_name)

        # 添加记忆
        collection.add(
            documents=[content],
            metadatas=[metadata or {}],
            ids=[f"{memory_type}_{datetime.now().timestamp()}"]
        )

    def recall_memory(self, query: str, memory_type: str = "both", n_results: int = 5) -> List[Dict]:
        """从向量数据库检索记忆"""
        results = []

        if memory_type in ["semantic", "both"]:
            try:
                collection = self.vector_store.get_collection("semantic")
                semantic_results = collection.query(query_texts=[query], n_results=n_results)
                results.extend(semantic_results.get("documents", [[]])[0])
            except:
                pass

        if memory_type in ["episodic", "both"]:
            try:
                collection = self.vector_store.get_collection("episodic")
                episodic_results = collection.query(query_texts=[query], n_results=n_results)
                results.extend(episodic_results.get("documents", [[]])[0])
            except:
                pass

        return results

    # ========== 检查点管理 ==========
    def save_checkpoint(self, checkpoint_id: str, data: Dict):
        """保存检查点"""
        checkpoint_file = self.project_root / "checkpoints" / f"{checkpoint_id}.json"

        checkpoint_data = {
            "id": checkpoint_id,
            "timestamp": datetime.now().isoformat(),
            "data": data
        }

        with open(checkpoint_file, "w", encoding="utf-8") as f:
            json.dump(checkpoint_data, f, ensure_ascii=False, indent=2)

        # 更新latest
        latest_file = self.project_root / "checkpoints" / "latest.json"
        with open(latest_file, "w", encoding="utf-8") as f:
            json.dump({"latest_checkpoint": checkpoint_id}, f)

    def load_latest_checkpoint(self) -> Optional[Dict]:
        """加载最新检查点"""
        latest_file = self.project_root / "checkpoints" / "latest.json"

        if not latest_file.exists():
            return None

        with open(latest_file, "r", encoding="utf-8") as f:
            data = json.load(f)
            checkpoint_id = data["latest_checkpoint"]

        checkpoint_file = self.project_root / "checkpoints" / f"{checkpoint_id}.json"
        with open(checkpoint_file, "r", encoding="utf-8") as f:
            return json.load(f)

    # ========== 产物管理 ==========
    def save_artifact(self, artifact_type: str, name: str, content: str):
        """保存生成的产物（代码、文档等）"""
        artifact_dir = self.project_root / "artifacts" / artifact_type
        artifact_dir.mkdir(parents=True, exist_ok=True)

        artifact_file = artifact_dir / name
        with open(artifact_file, "w", encoding="utf-8") as f:
            f.write(content)

        # 记录到项目状态
        state = self.load_project_state()
        state["artifacts"].append({
            "type": artifact_type,
            "name": name,
            "path": str(artifact_file),
            "created_at": datetime.now().isoformat()
        })
        self.save_project_state(state)

    def load_artifact(self, artifact_type: str, name: str) -> Optional[str]:
        """加载产物"""
        artifact_file = self.project_root / "artifacts" / artifact_type / name

        if not artifact_file.exists():
            return None

        with open(artifact_file, "r", encoding="utf-8") as f:
            return f.read()

    # ========== 上下文管理 ==========
    def save_context(self, key: str, value: Any):
        """保存共享上下文"""
        context_file = self.project_root / "memory" / "context" / "shared_context.json"

        if context_file.exists():
            with open(context_file, "r", encoding="utf-8") as f:
                context = json.load(f)
        else:
            context = {}

        context[key] = {
            "value": value,
            "updated_at": datetime.now().isoformat()
        }

        with open(context_file, "w", encoding="utf-8") as f:
            json.dump(context, f, ensure_ascii=False, indent=2)

    def load_context(self, key: str = None) -> Any:
        """加载上下文"""
        context_file = self.project_root / "memory" / "context" / "shared_context.json"

        if not context_file.exists():
            return None

        with open(context_file, "r", encoding="utf-8") as f:
            context = json.load(f)

        if key:
            return context.get(key, {}).get("value")
        return context


# 使用示例
if __name__ == "__main__":
    pm = PersistenceManager()

    # 保存对话
    pm.save_conversation("manager", "user", "开发一个待办事项应用")
    pm.save_conversation("manager", "assistant", "好的，我来协调团队")

    # 保存Agent状态
    pm.save_agent_state("manager", {
        "current_task": "开发待办事项应用",
        "phase": "planning",
        "team_members": ["developer", "tester"]
    })

    # 保存记忆
    pm.save_memory("用户需要待办事项应用", memory_type="episodic")

    # 保存检查点
    pm.save_checkpoint("checkpoint_001", {
        "phase": "planning",
        "completed": ["requirement_analysis"],
        "next": "design"
    })

    print("数据已保存，关闭终端后可以恢复")
