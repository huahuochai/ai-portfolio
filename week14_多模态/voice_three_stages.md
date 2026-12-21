# 作业2：语音三段链路留档（M3 定稿）

## 一、L0 能说：TTS朗读

- 状态：课堂演示已见；本地未提供 demo_week14_multimodal.py，未单独运行。
- 验收点：朗读可听、可停。
- 延迟参考：TTS首包 < 900ms（云端口径）。
- 留痕：课堂演示记录（本地无截图）。

## 二、L1 能听：ASR输入（本地已跑通）

- 运行命令：python multimodal.py
- 模型：智谱 glm-asr-2512（/audio/transcriptions，multipart/form-data）
- 输入素材：data/student_speech.mp3（本人自录，单声道，≤30秒，已脱敏）
- 验收点：转写准确、延迟可测。
- 输出摘要：转写文本为“亡羊补牢……”寓言朗读，并由 glm-4-flash 完成流利度点评。
- 留痕：截图 multimodal_run.png

## 三、L2 能打断：barge-in

- 状态：课堂演示已见；本地未提供 demo_week14_realtime.py，未单独运行。
- 验收点：说话即停、听新问题、状态回退；打断响应 < 300ms。
- 留痕：课堂演示记录（本地无截图）。

## 四、M3 服务边界说明（VAD→ASR→LLM→TTS→播放的取消语义）

语音三段链路延迟来源：
VAD判停 → ASR转写 → LLM推理 → TTS首包 → 播放

任何一环慢，用户都会觉得“它没在听我说话”。

打断的难点不在“停止播放”，而在“旧管线作废”：
1. 取消生成（response.cancel）
2. 丢弃待播音频
3. 状态切回 listening

验收口径（8.1通用基线）：
- 打断响应 < 300ms
- 连续30轮无崩溃
- 课堂演示用云端链路（延迟达标稳定）
- 本地链路（Kokoro TTS + 本地ASR）作断网兜底
- 浏览器麦克风需 HTTPS 或 localhost