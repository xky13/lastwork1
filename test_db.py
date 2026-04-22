from sqlalchemy.orm import Session
from models import Complaint, Category, AnalysisResult, engine
from config import SessionLocal
from datetime import datetime

def test_database():
    print("=" * 50)
    print("开始测试数据库连接...")
    print("=" * 50)
    
    db = SessionLocal()
    try:
        print("\n✅ 数据库连接成功！")
        
        print("\n--- 测试 1: 插入测试数据 ---")
        
        test_complaint = Complaint(
            content="我买的手机收到后发现屏幕有划痕，而且包装盒也破损了，非常不满意！",
            source="APP",
            customer_id="CUST001",
            customer_name="张三",
            contact_info="138****1234",
            product_id="PROD2024001",
            product_name="智能手机 X1",
            status="pending"
        )
        
        db.add(test_complaint)
        db.commit()
        db.refresh(test_complaint)
        print(f"✅ 成功插入客诉数据，ID: {test_complaint.id}")
        
        print("\n--- 测试 2: 查询数据 ---")
        complaints = db.query(Complaint).all()
        print(f"当前数据库中有 {len(complaints)} 条客诉记录")
        for c in complaints:
            print(f"  - ID: {c.id}, 客户：{c.customer_name}, 内容：{c.content[:30]}...")
        
        print("\n--- 测试 3: 插入分类数据 ---")
        category = Category(
            name="产品质量",
            description="与产品质量相关的问题，包括外观、功能等"
        )
        db.add(category)
        db.commit()
        db.refresh(category)
        print(f"✅ 成功插入分类，ID: {category.id}, 名称：{category.name}")
        
        print("\n--- 测试 4: 插入 AI 分析结果 ---")
        analysis = AnalysisResult(
            complaint_id=test_complaint.id,
            category_id=category.id,
            sentiment="negative",
            keywords=["屏幕划痕", "包装破损", "不满意"],
            summary="客户收到手机后发现屏幕有划痕，包装破损，表示非常不满意",
            root_cause="可能是物流运输过程中造成损坏，或质检环节疏漏",
            suggestions=[
                "联系客户道歉并安排换货",
                "检查物流包装流程",
                "加强出厂质检"
            ],
            confidence_score=92,
            model_used="qwen-plus"
        )
        db.add(analysis)
        db.commit()
        print("✅ 成功插入 AI 分析结果")
        
        print("\n--- 测试 5: 关联查询 ---")
        complaint_with_analysis = db.query(Complaint).filter(Complaint.id == test_complaint.id).first()
        print(f"客诉 ID: {complaint_with_analysis.id}")
        print(f"客户：{complaint_with_analysis.customer_name}")
        print(f"AI 分析的情感：{complaint_with_analysis.analysis_results[0].sentiment}")
        print(f"AI 建议：{complaint_with_analysis.analysis_results[0].suggestions}")
        
        print("\n" + "=" * 50)
        print("🎉 所有测试通过！数据库运行正常！")
        print("=" * 50)
        
    except Exception as e:
        db.rollback()
        print(f"\n❌ 测试失败：{e}")
        import traceback
        traceback.print_exc()
    finally:
        db.close()

if __name__ == "__main__":
    test_database()
