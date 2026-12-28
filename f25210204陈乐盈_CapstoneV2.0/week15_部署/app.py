import os
import time
import streamlit as st
from dotenv import load_dotenv

# 加载根目录的 .env
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
load_dotenv(os.path.join(BASE_DIR, ".env"))

st.set_page_config(page_title="华文小助手", page_icon="📚", layout="wide")
st.title("华文小助手 · 国际中文备课 Agent (Capstone v2.0)")
st.caption("学科教学智能助手 · 极简稳定演示版")

# ================= 侧边/顶部配置 =================
lesson = st.text_input("输入课文名称", "愚公移山")
use_rag = st.checkbox("启用知识库（RAG）", value=False)
engine = st.radio("引擎", ["云端优先", "本地优先"], index=0)
auto_confirm = st.checkbox("自动执行（关闭则每步在终端等待确认）", value=True)

# ================= 简单知识库读取（本地文本） =================
def load_local_knowledge(lesson_name):
    data_dir = os.path.join(BASE_DIR, "data")
    candidates = [
        os.path.join(data_dir, f"{lesson_name}.txt"),
        os.path.join(data_dir, "愚公移山.txt"),
        os.path.join(data_dir, "等级标准节选.txt"),
        os.path.join(data_dir, "生词表.csv"),
    ]
    chunks = []
    for p in candidates:
        if os.path.exists(p):
            try:
                with open(p, "r", encoding="utf-8") as f:
                    content = f.read()[:1500]
                    chunks.append(f"【材料：{os.path.basename(p)}】\n{content}")
            except Exception:
                pass
    return "\n\n".join(chunks) if chunks else "（未找到本地知识库文件，使用通用教学知识）"

# ================= 云端/本地模型调用（带超时保护） =================
def call_llm(prompt, prefer="api", timeout=45):
    start = time.time()

    # 1. 云端优先：尝试 DeepSeek / OpenAI 兼容接口
    if prefer == "api":
        api_key = os.getenv("DEEPSEEK_API_KEY") or os.getenv("OPENAI_API_KEY") or os.getenv("DASHSCOPE_API_KEY")
        base_url = os.getenv("DEEPSEEK_BASE_URL") or os.getenv("OPENAI_BASE_URL") or "https://api.deepseek.com"
        model = os.getenv("MODEL_NAME") or "deepseek-chat"

        if api_key:
            try:
                from openai import OpenAI
                client = OpenAI(api_key=api_key, base_url=base_url, timeout=timeout)
                resp = client.chat.completions.create(
                    model=model,
                    messages=[
                        {"role": "system", "content": "你是一位资深国际中文教学专家，擅长为HSK学习者设计备课方案。"},
                        {"role": "user", "content": prompt}
                    ],
                    temperature=0.7,
                    max_tokens=1500,
                )
                content = resp.choices[0].message.content
                if content:
                    return content, f"云端模型({model}) 用时 {time.time()-start:.1f}s"
            except Exception as e:
                st.warning(f"云端调用失败，尝试本地：{e}")

    # 2. 本地 Ollama 兜底
    try:
        import ollama
        models = ollama.list()
        available = [m.get("model", "") for m in models.get("models", [])] if isinstance(models, dict) else []
        target = None
        for m in available:
            if "qwen" in m.lower():
                target = m
                break
        if not target and available:
            target = available[0]

        if target:
            resp = ollama.chat(
                model=target,
                messages=[{"role": "user", "content": prompt}],
                options={"num_predict": 800},
            )
            return resp["message"]["content"], f"本地模型({target}) 用时 {time.time()-start:.1f}s"
    except Exception as e:
        st.warning(f"本地模型调用失败：{e}")

    # 3. 最终兜底：规则生成（保证不卡死、有输出）
    fallback = f"""【{lesson} 备课方案（离线兜底模板）】

一、教学目标
1. 掌握课文《{lesson}》核心词汇与重点句型。
2. 理解课文主旨，能用中文进行简单复述与讨论。

二、教学重点与难点
- 重点：重点词汇辨析、课文朗读与理解。
- 难点：文化背景理解与口语表达。

三、教学过程（45分钟）
1. 导入（5分钟）：图片/故事引入主题。
2. 生词讲解（15分钟）：结合例句讲解核心词汇。
3. 课文精读（15分钟）：分段朗读、提问互动。
4. 练习与小结（10分钟）：角色扮演、复述课文。

四、作业布置
- 朗读课文并录音；用所学词汇写3句话。

（注：当前未获取到可用模型响应，以上为保底演示模板）"""
    return fallback, "离线兜底模板（未调用模型）"

# ================= 主流程 =================
if st.button("生成备课方案", type="primary"):
    prefer = "api" if engine == "云端优先" else "local"

    with st.spinner("正在生成备课方案..."):
        if use_rag:
            knowledge = load_local_knowledge(lesson)
            prompt = f"""请为国际中文教学课文《{lesson}》写一份备课方案。
请优先参考以下知识库材料：
{knowledge}

要求：
1. 包含教学目标、重难点、教学过程、作业布置。
2. 结合HSK教学特点，语言简洁实用。
3. 明确标注哪些内容引用了知识库材料。"""
        else:
            prompt = f"""请为国际中文教学课文《{lesson}》写一份备课方案。
（注意：本次未启用知识库，请仅依据通用教学知识生成，便于课上做"幻觉对比"。）
要求：包含教学目标、重难点、教学过程、作业布置。"""

        out, info = call_llm(prompt, prefer=prefer)
        st.success(f"生成完成：{info}")
        st.markdown(out)

        if use_rag:
            with st.expander("查看本次 RAG 检索到的本地材料"):
                st.text(load_local_knowledge(lesson))