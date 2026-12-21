# Capstone v2.0 启动（W14）

## 1. 作品集盘点（W6–W14，至少4件可运行）

| 周次 | 产出 | 能否运行 | 证据/备注 |
|---|---|---|---|
| W6 | 双引擎 llm.py | 是 | 本地/云端切换 |
| W7 | RAG 映射与反思 | 是 | rag_mapping.md / reflect.md / 官方RAG对照.md |
| W8 | 助手v1.0 assistant_v1.py | 是 | RAG/纯对话开关；截图见answer_log |
| W9 | 工具调用 tool_agent.py | 是 | 3工具+多步连环调用；轨迹记录.md |
| W12 | HSK作文批改（Dify） | 是 | system_prompt.md + 选型反思.md + 截图 |
| W13 | subject_game.html | 是 | 成语接龙小游戏；含改动说明/迭代记录/形象说明 |
| W14 | multimodal.py | 是 | 智谱图像理解+语音转写+点评 |
| 开源项目 | Hanzi Writer test_hanzi.html | 是 | 笔顺动画跑通 |

## 2. Capstone v2.0 范围（一句话）

把 W8 助手v1.0 + W9 工具调用 + W12 作文批改反馈（情绪标签）+ W13 成语游戏 + W14 多模态（看图出题+语音转写点评）装进 Streamlit 页面，最后一周演示助手v2.0：能查词、能批改、能看能听、能反馈。

## 3. 上线方式

- [x] Streamlit 本地（streamlit run app.py）
- [ ] 局域网
- [ ] 隧道链接

说明：课堂演示以本地 localhost 为准；浏览器麦克风需 HTTPS 或 localhost，本机演示 localhost 即可。

## 4. README 三节草稿

### 安装
pip install -r requirements.txt

### 启动
streamlit run app.py

### 已知限制
- 本地 qwen2.5:3b 小模型在密集数字资料上会产生幻觉（如2245答成500）
- Windows 智能应用控制拦截 chromadb 的 cygrpc，当前环境降级
- 云端链路需联网（智谱 open.bigmodel.cn / DeepSeek API）
- 语音转写限制：单声道、≤30秒、≤25MB
- 智谱key.txt / .env 不入仓