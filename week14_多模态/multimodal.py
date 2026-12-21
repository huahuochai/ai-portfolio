# week14_多模态/multimodal.py
# 完整版：智谱API，图像理解(glm-4v) + 语音转写(glm-asr) + LLM点评
# 支持音频：.m4a / .mp3 / .wav
# 运行：cd week14_多模态 && python multimodal.py
import os
import sys
import json
import base64
import urllib.request
import urllib.error
from pathlib import Path

# ---------- 1. 路径与密钥 ----------
HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
DATA_DIR = ROOT / "data"

def load_zhipu_key():
    candidates = [
        HERE / "智谱key.txt",
        ROOT / "智谱key.txt",
    ]
    for p in candidates:
        if p.exists():
            key = p.read_text(encoding="utf-8").strip()
            if key:
                return key
    return os.getenv("ZHIPU_API_KEY") or os.getenv("DASHSCOPE_API_KEY") or ""

API_KEY = load_zhipu_key()
BASE_URL = "https://open.bigmodel.cn/api/paas/v4"

if not API_KEY:
    raise RuntimeError(
        "未找到密钥：请把智谱key放入 week14_多模态/智谱key.txt，"
        "或设置环境变量 ZHIPU_API_KEY"
    )

# ---------- 2. 通用 JSON 请求（图像 / 点评） ----------
def post_json(url, payload):
    data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(url, data=data, method="POST")
    req.add_header("Content-Type", "application/json")
    req.add_header("Authorization", f"Bearer {API_KEY}")
    try:
        with urllib.request.urlopen(req, timeout=120) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        err = e.read().decode("utf-8", errors="ignore")
        raise RuntimeError(f"请求失败 HTTP {e.code}: {err}") from e

# ---------- 3. 图像理解（GLM-4V） ----------
def image_to_exercise(image_path):
    image_path = Path(image_path)
    img_b64 = base64.b64encode(image_path.read_bytes()).decode()
    payload = {
        "model": "glm-4v-plus",
        "messages": [
            {
                "role": "user",
                "content": [
                    {"type": "text", "text": "基于这张图出一道国际中文‘看图写话’练习题，并附3条评分要点。"},
                    {"type": "image_url", "image_url": {"url": f"data:image/jpeg;base64,{img_b64}"}},
                ],
            }
        ],
        "temperature": 0.7,
    }
    r = post_json(f"{BASE_URL}/chat/completions", payload)
    return r["choices"][0]["message"]["content"]

# ---------- 4. 语音转写（智谱 ASR，multipart/form-data，支持 m4a/mp3/wav） ----------
def speech_to_text(audio_path):
    audio_path = Path(audio_path)
    if not audio_path.exists():
        raise FileNotFoundError(f"未找到音频文件：{audio_path}")

    # 音频文件字段
    ext = audio_path.suffix.lower()
    mime_map = {
        ".mp3": "audio/mpeg",
        ".wav": "audio/wav",
        ".m4a": "audio/mp4",
        ".aac": "audio/aac",
    }
    content_type = mime_map.get(ext, "application/octet-stream")

    boundary = "----ZhipuASRBoundary7MA4YWxkTrZu0gW"
    file_bytes = audio_path.read_bytes()

    # 构造 multipart/form-data
    body_parts = []
    # model
    body_parts.append(f"--{boundary}\r\n".encode())
    body_parts.append(b'Content-Disposition: form-data; name="model"\r\n\r\n')
    body_parts.append(b"glm-asr-2512\r\n")
    # stream
    body_parts.append(f"--{boundary}\r\n".encode())
    body_parts.append(b'Content-Disposition: form-data; name="stream"\r\n\r\n')
    body_parts.append(b"false\r\n")
    # file
    body_parts.append(f"--{boundary}\r\n".encode())
    body_parts.append(
        f'Content-Disposition: form-data; name="file"; filename="{audio_path.name}"\r\n'.encode()
    )
    body_parts.append(f"Content-Type: {content_type}\r\n\r\n".encode())
    body_parts.append(file_bytes)
    body_parts.append(f"\r\n--{boundary}--\r\n".encode())

    body = b"".join(body_parts)

    req = urllib.request.Request(
        f"{BASE_URL}/audio/transcriptions",
        data=body,
        method="POST",
    )
    req.add_header("Content-Type", f"multipart/form-data; boundary={boundary}")
    req.add_header("Authorization", f"Bearer {API_KEY}")

    try:
        with urllib.request.urlopen(req, timeout=120) as resp:
            result = json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        err = e.read().decode("utf-8", errors="ignore")
        raise RuntimeError(f"智谱ASR请求失败 HTTP {e.code}: {err}") from e

    # 智谱返回通常为 {"text": "..."}，兼容其他字段
    return result.get("text") or result.get("result") or json.dumps(result, ensure_ascii=False)

# ---------- 5. 文本点评（GLM-4-Flash） ----------
def llm_comment(text):
    payload = {
        "model": "glm-4-flash",
        "messages": [
            {"role": "user", "content": "请按口语流利度框架点评这段转写文本：\n" + text}
        ],
        "temperature": 0.5,
    }
    r = post_json(f"{BASE_URL}/chat/completions", payload)
    return r["choices"][0]["message"]["content"]

# ---------- 6. 主流程 ----------
if __name__ == "__main__":
    pic = DATA_DIR / "pic1.jpg"

    # 自动找语音文件：优先 mp3，其次 m4a，其次 wav
    audio = None
    for name in ["student_speech.mp3", "student_speech.m4a", "student_speech.wav"]:
        p = DATA_DIR / name
        if p.exists():
            audio = p
            break

    if pic.exists():
        print("【看图写话】\n", image_to_exercise(pic))
    else:
        print(f"跳过图像：未找到 {pic}（自行放入一张教学图片即可）")

    if audio is not None:
        try:
            text = speech_to_text(audio)
            print("【转写文本】\n", text)
            print("【口语点评】\n", llm_comment(text))
        except Exception as e:
            print(f"语音链路出错：{e}")
    else:
        print(f"跳过语音：未找到 data/student_speech.mp3 或 .m4a/.wav")