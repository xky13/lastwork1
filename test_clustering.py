import requests

url = "http://localhost:8000/api/clustering"

print("正在调用聚类分析 API...")
print("=" * 60)

response = requests.get(url)

if response.status_code == 200:
    result = response.json()
    print(f"✅ 聚类分析成功！")
    print(f"分析客诉数：{result.get('total_analyzed', 0)}")
    print(f"\n📊 热点话题:")
    for topic in result.get('hot_topics', [])[:5]:
        print(f"  - {topic.get('topic')}: {topic.get('count')}条 ({topic.get('percentage')}%) - 趋势：{topic.get('trend')}")
    
    print(f"\n🔍 聚类分组:")
    for cluster in result.get('clusters', []):
        print(f"  📁 {cluster.get('name')}")
        print(f"     描述：{cluster.get('description')}")
        print(f"     数量：{cluster.get('count')}条")
        print(f"     关键词：{', '.join(cluster.get('keywords', [])[:5])}")
        print()
    
    print(f"\n💡 关键洞察:")
    for insight in result.get('insights', []):
        print(f"  - {insight}")
else:
    print(f"❌ 失败：{response.status_code}")
    print(response.text)
