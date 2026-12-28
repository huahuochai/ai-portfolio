# f25210204_陈乐盈_CapstoneV2.0

学科教学智能助手 · 国际中文备课 Agent（Capstone v2.0）

## 安装

- Python 3.10+（实测 3.15）
- 安装依赖：运行 `pip install -r requirements.txt` 和 `pip install streamlit langchain`
- 配置环境变量：复制 `.env.example` 为 `.env`，填入 `DEEPSEEK_API_KEY`（或你使用的云端 key）
- 本地 Ollama（可选）：需已启动 Ollama 服务并拉取模型；本演示默认走云端优先

## 启动

在终端进入部署目录并启动：

    cd week15_部署
    streamlit run app.py

打开 http://localhost:8501 ，输入课文名称（如「愚公移山」），点击「生成备课方案」。

测试项：
- 开/关「启用知识库（RAG）」对比输出
- 切换「云端优先 / 本地优先」
- 开关「自动执行」

## 已知限制

1. 原 `planner_agent` 多步规划在本地 Ollama + ChromaDB 组合下曾出现检索阻塞/超时，本版主入口改为轻量直连 + 45 秒超时兜底，保证演示稳定。
2. RAG 当前为本地教材文本读取演示模式（`data/` 下 `愚公移山.txt`、`生词表.csv`、`等级标准节选.txt`），ChromaDB 向量检索未作为主链路。
3. 本地 Ollama 0.5b 模型能力有限，备课质量以云端 DeepSeek 为准；本地模式作为离线兜底。
4. 未做多用户并发与权限管理。
5. 演示视频：`演示视频.mp4`（若仓库页面支持预览可直接点击播放，否则下载到本地播放）