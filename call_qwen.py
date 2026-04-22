import os
from dotenv import load_dotenv
import requests

# 加载环境变量
load_dotenv()

DASHSCOPE_API_KEY = os.getenv("DASHSCOPE_API_KEY", "")

if not DASHSCOPE_API_KEY:
    raise ValueError("请在 .env 文件中配置 DASHSCOPE_API_KEY")

def call_qwen_plus(prompt, system_prompt="You are a helpful assistant."):
    url = "https://dashscope.aliyuncs.com/compatible-mode/v1/chat/completions"
    headers = {
        "Authorization": f"Bearer {DASHSCOPE_API_KEY}",
        "Content-Type": "application/json"
    }
    data = {
        "model": "qwen-plus",
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": prompt}
        ]
    }

    response = requests.post(url, headers=headers, json=data, timeout=60)
    response.raise_for_status()
    result = response.json()

    return result["choices"][0]["message"]["content"]

if __name__ == "__main__":
    print("测试调用千问3.6 Plus...")
    print("-" * 50)

    try:
        result = call_qwen_plus("请介绍一下你自己")
        print("调用成功！")
        print("-" * 50)
        print("AI回复:")
        print(result)
    except Exception as e:
        print(f"调用失败: {e}")