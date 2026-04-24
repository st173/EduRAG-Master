# EduRAG-Master

> 企业级 RAG 智能辅导系统 - 面向考研、托福、雅思备考

## 快速开始

### 一键启动

双击 `start.bat` 启动服务，或手动执行：

```bash
# 启动后端
python run.py

# 访问 API 文档
http://localhost:8000/docs
```

### 前端启动（可选）

```bash
cd frontend
npm install
npm run dev

# 访问前端
http://localhost:3000
```

## 功能特性

### 已完成功能 ✅

| 功能 | 状态 | 说明 |
|------|------|------|
| 智能问答 | ✅ | 意图识别 + RAG 检索 + LLM 回答 |
| 知识库检索 | ✅ | ChromaDB 向量检索 + BM25 |
| 词汇查询 | ✅ | 单词释义、例句、记忆技巧 |
| 引用溯源 | ✅ | 每个回答标注来源 |
| 流式输出 | ✅ | SSE 实时响应 |
| 数据库 | ✅ | SQLite + SQLModel |
| API 接口 | ✅ | FastAPI + OpenAPI 文档 |
| 前端界面 | ✅ | Vue3 + Vant4 |

### 知识库内容

已预置 9 篇备考资料：
- 考研英语阅读理解解题技巧
- 考研英语翻译技巧
- 虚拟语气详解
- 定语从句详解
- 托福听力笔记技巧
- 托福独立写作模板
- 雅思口语Part 1常见话题
- 雅思写作Task 2评分标准
- 考研英语高频词汇

## API 使用示例

### 聊天问答

```bash
curl -X POST "http://localhost:8000/api/v1/chat/query" \
  -H "Content-Type: application/json" \
  -d '{"query": "考研英语阅读理解怎么提高？"}'
```

### 响应示例

```json
{
  "answer": "基于提供的资料，提高考研英语阅读理解可以从...",
  "intent": "knowledge_explain",
  "sources": [
    {"metadata": {"title": "考研英语阅读理解解题技巧"}}
  ],
  "related_questions": [...]
}
```

## 项目结构

```
EduRAG-Master/
├── src/
│   ├── api/              # FastAPI 路由
│   ├── core/             # 配置、安全
│   ├── models/           # 数据模型
│   ├── services/         # 业务逻辑
│   │   ├── agents/       # Agent 编排
│   │   ├── retrieval/    # 混合检索
│   │   ├── parsing/      # 文档解析
│   │   └── cache/        # 缓存
│   └── workers/          # 异步任务
├── frontend/             # Vue3 前端
├── data/                 # 数据存储
├── scripts/              # 工具脚本
└── tests/                # 单元测试
```

## 添加知识库

编辑 `scripts/add_sample_knowledge.py` 添加新文档，或使用 API：

```bash
curl -X POST "http://localhost:8000/api/v1/documents/upload" \
  -F "file=@your_document.pdf"
```

## 技术栈

- **Backend**: Python 3.10+, FastAPI, SQLModel
- **LLM**: 智谱 GLM-5 (中转站 API)
- **Vector DB**: ChromaDB
- **Frontend**: Vue 3 + Vant 4

## 配置

编辑 `.env` 文件：

```env
API_KEY=your-api-key
BASE_URL=https://api.svips.org/v1
MODEL_NAME=GLM-5
```

## License

MIT
