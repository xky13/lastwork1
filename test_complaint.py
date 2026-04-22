import requests
import json

url = "http://localhost:8000/api/complaints/analyze"

data = {
    "content": "我在你们旗舰店买的空气炸锅，用了不到一周就开始冒烟，而且温度控制不准确，食物经常烤焦。联系客服说要我自己寄回检测，运费还要我出。这明显是产品质量问题，为什么让消费者承担？我要求全额退款并承担运费！",
    "customer_name": "李女士",
    "contact_info": "139****5678",
    "source": "天猫旗舰店",
    "product_name": "智能空气炸锅 Pro"
}

print("正在提交客诉并进行 AI 分析...")
print("=" * 60)

response = requests.post(url, json=data)

if response.status_code == 200:
    result = response.json()
    print(f"✅ 提交成功！")
    print(f"客诉 ID: {result['id']}")
    print(f"客户：{result['customer_name']}")
    print(f"产品：{result['product_name']}")
    print(f"\n📊 AI 分析结果:")
    
    if result.get('analysis_results') and len(result['analysis_results']) > 0:
        analysis = result['analysis_results'][0]
        print(f"  情感：{analysis.get('sentiment')}")
        print(f"  关键词：{', '.join(analysis.get('keywords', []))}")
        print(f"\n  根因分析:")
        print(f"  {analysis.get('root_cause')}")
        print(f"\n  处理建议:")
        for i, suggestion in enumerate(analysis.get('suggestions', []), 1):
            print(f"  {i}. {suggestion}")
    else:
        print("  AI 分析中...")
else:
    print(f"❌ 失败：{response.status_code}")
    print(response.text)
