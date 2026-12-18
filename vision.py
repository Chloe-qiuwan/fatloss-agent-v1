import base64
import os
from pathlib import Path
from dotenv import load_dotenv
from openai import OpenAI

env_path = Path(__file__).resolve().parent / ".env"
load_dotenv(dotenv_path=env_path, override=True)

client = OpenAI(
    api_key=os.getenv("DASHSCOPE_API_KEY"),
    base_url="https://dashscope.aliyuncs.com/compatible-mode/v1",
)

VISION_MODEL = os.getenv("VISION_MODEL", "qwen-vl-plus")

def image_to_food_text(image_bytes: bytes, mime_type: str = "image/jpeg") -> str:
    """把食物图片识别为结构化文字描述，供主 Agent 后续解析与记录。"""
    b64 = base64.b64encode(image_bytes).decode("utf-8")
    data_url = f"data:{mime_type};base64,{b64}"

    resp = client.chat.completions.create(
        model=VISION_MODEL,
        messages=[
            {
                "role": "user",
                "content": [
                    {
                        "type": "text",
                        "text": (
                            "请识别图片中的食物。只输出简洁的食物名称和大致份量，"
                            "用中文顿号或逗号分隔，不要输出热量、不要分析、不要编造没看到的食物。"
                            "例如：一碗牛肉面、一个卤蛋、一杯牛奶。"
                        ),
                    },
                    {"type": "image_url", "image_url": {"url": data_url}},
                ],
            }
        ],
        temperature=0,
        max_tokens=200,
    )
    return resp.choices[0].message.content.strip()