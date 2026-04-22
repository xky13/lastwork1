from sqlalchemy.orm import Session
from config import SessionLocal
from models import Complaint, AnalysisResult, Category
from datetime import datetime, timedelta
import random

db = SessionLocal()

# 预定义的主题分类
categories_data = [
    {"name": "产品质量", "description": "与产品质量相关的问题，包括外观、功能等"},
    {"name": "物流服务", "description": "物流配送相关的问题，包括配送速度、包装等"},
    {"name": "售后服务", "description": "售后服务相关的问题，包括维修、退换货等"},
    {"name": "客服态度", "description": "客服人员服务态度相关的问题"},
    {"name": "价格问题", "description": "价格相关的问题，包括定价、优惠等"},
]

# 创建分类
print("创建主题分类...")
categories = {}
for cat_data in categories_data:
    category = db.query(Category).filter(Category.name == cat_data["name"]).first()
    if not category:
        category = Category(**cat_data)
        db.add(category)
        db.commit()
        db.refresh(category)
        print(f"  ✅ 创建分类：{category.name}")
    else:
        print(f"  ⏭️  分类已存在：{category.name}")
    categories[cat_data["name"]] = category

# 测试客诉数据
test_complaints = [
    # 产品质量类
    {
        "category": "产品质量",
        "content": "我买的空气炸锅用了不到一周就开始冒烟，温度控制也不准确，食物经常烤焦。这明显是产品质量问题！",
        "customer": "张先生",
        "product": "智能空气炸锅 Pro",
        "source": "天猫旗舰店",
        "sentiment": "negative",
        "keywords": ["空气炸锅", "冒烟", "温度控制", "质量问题"],
        "root_cause": "产品存在设计或制造缺陷，温控模块可能故障",
        "suggestions": ["立即召回该批次产品", "联系客户道歉并换货", "加强出厂质检"]
    },
    {
        "category": "产品质量",
        "content": "手机屏幕收到就有划痕，包装盒也破损了。怀疑是二手货或者运输过程中损坏。",
        "customer": "李女士",
        "product": "智能手机 X1",
        "source": "京东自营",
        "sentiment": "negative",
        "keywords": ["手机", "屏幕划痕", "包装破损", "二手货"],
        "root_cause": "物流运输不当或出厂质检疏漏",
        "suggestions": ["为客户办理退换货", "检查物流包装流程", "加强出厂前质检"]
    },
    {
        "category": "产品质量",
        "content": "笔记本电脑屏幕有两个坏点，键盘也有松动。这个价位买到这样的产品太失望了。",
        "customer": "王同学",
        "product": "游戏本 Pro 15",
        "source": "官网商城",
        "sentiment": "negative",
        "keywords": ["笔记本", "屏幕坏点", "键盘松动", "失望"],
        "root_cause": "生产质量控制不严，可能存在批量性问题",
        "suggestions": ["安排上门检测", "提供退换货服务", "检查同批次产品"]
    },
    
    # 物流服务类
    {
        "category": "物流服务",
        "content": "下单已经一周了还没发货，客服说在催，但一点进展都没有。太慢了！",
        "customer": "赵女士",
        "product": "儿童玩具套装",
        "source": "拼多多",
        "sentiment": "negative",
        "keywords": ["发货慢", "一周未发", "催促进度", "太慢"],
        "root_cause": "库存管理或供应链问题导致发货延迟",
        "suggestions": ["优先处理该订单", "提供物流补偿", "优化库存管理"]
    },
    {
        "category": "物流服务",
        "content": "快递员直接把包裹扔在门口，连个电话都不打。东西丢了谁负责？",
        "customer": "刘先生",
        "product": "蓝牙耳机",
        "source": "淘宝",
        "sentiment": "negative",
        "keywords": ["快递", "扔门口", "不打电话", "丢失风险"],
        "root_cause": "快递员服务不规范，缺乏配送标准",
        "suggestions": ["联系快递公司投诉", "为客户补发", "规范配送流程"]
    },
    
    # 售后服务类
    {
        "category": "售后服务",
        "content": "产品坏了要维修，客服说要自己寄回去，运费还要我出。这不是质量问题吗？为什么要消费者承担？",
        "customer": "陈先生",
        "product": "电动牙刷",
        "source": "京东",
        "sentiment": "negative",
        "keywords": ["维修", "寄回", "运费", "消费者承担"],
        "root_cause": "售后政策不合理，转嫁成本给消费者",
        "suggestions": ["承担往返运费", "优化售后政策", "提供上门取件服务"]
    },
    {
        "category": "售后服务",
        "content": "申请退换货一个星期了还没处理，客服总是说在走流程。这效率也太差了！",
        "customer": "周女士",
        "product": "连衣裙",
        "source": "唯品会",
        "sentiment": "negative",
        "keywords": ["退换货", "一周未处理", "走流程", "效率差"],
        "root_cause": "售后流程繁琐，处理时效不达标",
        "suggestions": ["加快处理速度", "优化审批流程", "设置处理时效标准"]
    },
    
    # 客服态度类
    {
        "category": "客服态度",
        "content": "客服态度太差了，问什么都不耐烦。我说要投诉，她直接说'那你投诉吧'。这是什么服务态度？",
        "customer": "吴先生",
        "product": "智能手表",
        "source": "天猫",
        "sentiment": "negative",
        "keywords": ["客服态度", "不耐烦", "投诉", "服务态度差"],
        "root_cause": "客服培训不足，服务意识淡薄",
        "suggestions": ["加强客服培训", "建立服务考核", "对客户道歉"]
    },
    {
        "category": "客服态度",
        "content": "联系客服永远是在线的机器人，转人工要等半小时。好不容易转过去了，还说解决不了。",
        "customer": "郑女士",
        "product": "空气净化器",
        "source": "苏宁易购",
        "sentiment": "negative",
        "keywords": ["客服", "机器人", "转人工", "等半小时"],
        "root_cause": "客服人力不足，过度依赖机器人",
        "suggestions": ["增加人工客服", "优化机器人应答", "提升首次解决率"]
    },
    
    # 价格问题类
    {
        "category": "价格问题",
        "content": "刚买完就降价 200 块，这才三天啊！找客服补差价，说没有这个政策。太坑了！",
        "customer": "孙先生",
        "product": "平板电脑",
        "source": "京东自营",
        "sentiment": "negative",
        "keywords": ["降价", "补差价", "三天", "太坑"],
        "root_cause": "价格保护政策缺失或执行不到位",
        "suggestions": ["提供价格保护", "补偿差价或优惠券", "完善价格政策"]
    },
    {
        "category": "价格问题",
        "content": "页面显示的活动价和结算价格不一样，多了 50 块钱。这不是虚假宣传吗？",
        "customer": "钱女士",
        "product": "护肤品套装",
        "source": "天猫国际",
        "sentiment": "negative",
        "keywords": ["活动价", "结算价", "不一致", "虚假宣传"],
        "root_cause": "价格系统错误或活动规则不清晰",
        "suggestions": ["退还差价", "检查价格系统", "明确活动规则"]
    },
]

# 创建客诉和分析结果
print("\n创建测试客诉数据...")
for complaint_data in test_complaints:
    category = categories.get(complaint_data["category"])
    if not category:
        continue
    
    # 创建客诉
    complaint = Complaint(
        content=complaint_data["content"],
        source=complaint_data["source"],
        customer_name=complaint_data["customer"],
        contact_info="138****1234",
        product_name=complaint_data["product"],
        status="pending",
        created_at=datetime.now() - timedelta(days=random.randint(0, 15))
    )
    db.add(complaint)
    db.commit()
    db.refresh(complaint)
    
    # 创建分析结果
    analysis = AnalysisResult(
        complaint_id=complaint.id,
        category_id=category.id,
        sentiment=complaint_data["sentiment"],
        keywords=complaint_data["keywords"],
        summary=complaint_data["content"][:50] + "...",
        root_cause=complaint_data["root_cause"],
        suggestions=complaint_data["suggestions"],
        confidence_score=random.randint(85, 98),
        model_used="qwen-plus"
    )
    db.add(analysis)
    db.commit()
    
    print(f"  ✅ 创建客诉：{complaint.customer_name} - {complaint_data['category']}")

print("\n✅ 测试数据生成完成！")
print(f"共创建 {len(categories)} 个主题分类，{len(test_complaints)} 条客诉数据")

db.close()
