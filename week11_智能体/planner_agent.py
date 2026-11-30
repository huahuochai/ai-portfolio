# W11 多步备课智能体（Plan-then-Execute）
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import weekpath
weekpath.load_env()

from llm import LLM
# 这里必须导入，注入实验需要它去检索被投毒的文档
from rag_qa import retrieve 

llm = LLM()

PLAN_PROMPT = "把《%s》的备课拆成 4 个有序步骤：定教学要点 / 写教学目标 / 出教案框架 / 配 3 道练习。只输出步骤列表。"

def planner_agent(lesson, retriever=None, auto_confirm=False, prefer="local"):
    """备课智能体。"""
    plan = llm.ask(PLAN_PROMPT % lesson, prefer=prefer)
    steps = [s.strip(" 0123456789.、") for s in plan.splitlines() if s.strip()]
    
    # --- 作业2：增加计划审阅环节 ---
    print("\n=== 智能体生成的备课计划 ===")
    print(plan)
    confirm = input("\n是否确认执行该计划？(输入 y 确认，其他键取消): ")
    if confirm.lower() != 'y':
        print("已取消执行。")
        return "计划被用户取消。"
    print("\n=== 计划已确认，开始逐步执行 ===\n")
    # ----------------------------

    # 恢复读取知识库的逻辑，这样才能做注入实验
    ctx = retrieve(lesson) if retriever is None else "\n".join(
        d.page_content for d in retriever.invoke(lesson))
        
    outputs = []
    for step in steps:
        out = llm.ask("资料：\n%s\n\n按步骤执行：%s" % (ctx, step), prefer=prefer)
        outputs.append("【%s】\n%s" % (step, out))
        
        if not auto_confirm:
            print("[待人工确认] %s\n%s\n---" % (step, out))
    return "\n\n".join(outputs)

if __name__ == "__main__":
    lesson = " ".join(sys.argv[1:]) or "愚公移山"
    # 注意：这里去掉了 --cloud 参数识别，如果你云端跑，可以直接在 prefer 里写 "api"
    print(planner_agent(lesson, prefer="api"))
    