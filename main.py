from fastapi import FastAPI, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from typing import List, Optional
from pydantic import BaseModel
from datetime import datetime
import json

from config import engine, get_db, Base
from models import Complaint, AnalysisResult, Category
from call_qwen import call_qwen_plus

app = FastAPI(title="客诉分析智能体 API", version="1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

Base.metadata.create_all(bind=engine)


class ComplaintCreate(BaseModel):
    customer_name: str = ""
    contact_info: str = ""
    source: str = ""
    product_name: str = ""
    content: str


class AnalysisResultResponse(BaseModel):
    id: int
    sentiment: str
    keywords: list
    summary: Optional[str] = None
    root_cause: str
    suggestions: list
    confidence_score: int
    model_used: str

    class Config:
        from_attributes = True


class ComplaintResponse(BaseModel):
    id: int
    customer_name: str
    contact_info: str
    source: str
    product_name: str
    content: str
    status: str
    created_at: datetime
    analysis_results: List[AnalysisResultResponse] = []

    class Config:
        from_attributes = True


class ChatRequest(BaseModel):
    message: str


class ChatResponse(BaseModel):
    reply: str


@app.get("/")
def read_root():
    return {"message": "客诉分析智能体 API", "version": "1.0"}


@app.get("/api/complaints")
def get_complaints(page: int = 1, page_size: int = 10, db: Session = Depends(get_db)):
    """
    获取客诉列表（支持分页）
    """
    # 计算偏移量
    offset = (page - 1) * page_size
    
    # 查询总数
    total = db.query(Complaint).count()
    
    # 分页查询
    complaints = db.query(Complaint).order_by(Complaint.created_at.desc()).offset(offset).limit(page_size).all()
    
    return {
        "items": complaints,
        "total": total,
        "page": page,
        "page_size": page_size
    }


@app.get("/api/complaints/{complaint_id}", response_model=ComplaintResponse)
def get_complaint(complaint_id: int, db: Session = Depends(get_db)):
    complaint = db.query(Complaint).filter(Complaint.id == complaint_id).first()
    if not complaint:
        raise HTTPException(status_code=404, detail="客诉不存在")
    return complaint


@app.post("/api/complaints", response_model=ComplaintResponse)
def create_complaint(complaint: ComplaintCreate, db: Session = Depends(get_db)):
    db_complaint = Complaint(**complaint.model_dump())
    db.add(db_complaint)
    db.commit()
    db.refresh(db_complaint)
    return db_complaint


@app.post("/api/complaints/analyze", response_model=ComplaintResponse)
def create_and_analyze(complaint: ComplaintCreate, db: Session = Depends(get_db)):
    db_complaint = Complaint(**complaint.model_dump())
    db.add(db_complaint)
    db.commit()
    db.refresh(db_complaint)

    try:
        ai_prompt = f"""请分析以下客户投诉，并以 JSON 格式返回分析结果：

客诉内容：{db_complaint.content}

请返回以下字段：
- sentiment: 情感分析（positive/neutral/negative）
- keywords: 关键词列表（数组）
- summary: 摘要（100 字以内）
- root_cause: 根因分析
- suggestions: 处理建议（数组，至少 3 条）
- category: 问题分类（如：产品质量、物流服务、售后服务等）
- confidence_score: 置信度分数（0-100）

只返回 JSON，不要其他内容。"""

        ai_response = call_qwen_plus(ai_prompt)

        import re
        json_match = re.search(r'\{.*\}', ai_response, re.DOTALL)
        if json_match:
            ai_data = json.loads(json_match.group())
        else:
            ai_data = json.loads(ai_response)

        category_name = ai_data.get('category', '其他')
        category = db.query(Category).filter(Category.name == category_name).first()
        if not category:
            category = Category(name=category_name, description=f"自动创建的分类：{category_name}")
            db.add(category)
            db.commit()
            db.refresh(category)

        analysis = AnalysisResult(
            complaint_id=db_complaint.id,
            category_id=category.id,
            sentiment=ai_data.get('sentiment', 'neutral'),
            keywords=ai_data.get('keywords', []),
            summary=ai_data.get('summary', ''),
            root_cause=ai_data.get('root_cause', ''),
            suggestions=ai_data.get('suggestions', []),
            confidence_score=ai_data.get('confidence_score', 80),
            model_used='qwen-plus',
            raw_response=ai_data
        )
        db.add(analysis)
        db.commit()
        db.refresh(db_complaint)

    except Exception as e:
        print(f"AI 分析失败：{e}")

    return db_complaint


@app.post("/api/chat", response_model=ChatResponse)
def chat(request: ChatRequest, db: Session = Depends(get_db)):
    try:
        # 第一步：使用 AI 提取客诉信息
        extract_prompt = f"""请分析以下用户消息，提取客诉相关信息。

用户消息：{request.message}

请提取以下信息（如果消息中没有提到，对应字段留空字符串）：
1. customer_name: 客户姓名（如：张先生、李女士）
2. contact_info: 联系方式（电话/微信/邮箱，注意隐私保护，可部分隐藏）
3. source: 客诉来源（APP/网站/电话/邮件/微信/门店，根据上下文推断）
4. product_name: 产品名称
5. content: 客诉内容摘要（50 字以内）

只返回 JSON 格式，不要其他内容。示例：
{{
  "customer_name": "张先生",
  "contact_info": "138****1234",
  "source": "APP",
  "product_name": "空气炸锅",
  "content": "空气炸锅使用不到一周冒烟，温度控制不准"
}}"""

        # 调用 AI 提取信息
        extracted_json = call_qwen_plus(extract_prompt)
        
        # 解析 AI 返回的 JSON
        try:
            import json
            # 清理可能的 markdown 格式
            extracted_json = extracted_json.replace('```json', '').replace('```', '').strip()
            extracted_info = json.loads(extracted_json)
        except Exception as e:
            print(f"解析提取结果失败：{e}")
            extracted_info = {}
        
        # 判断是否是客诉内容（有产品名称和内容）
        is_complaint = bool(extracted_info.get('product_name') and extracted_info.get('content'))
        
        # 准备回复
        if is_complaint:
            # 创建客诉记录
            complaint_data = {
                'customer_name': extracted_info.get('customer_name', '未知客户'),
                'contact_info': extracted_info.get('contact_info', '未提供'),
                'source': extracted_info.get('source', '在线咨询'),
                'product_name': extracted_info.get('product_name', '未指定'),
                'content': extracted_info.get('content', request.message)
            }
            
            # 提交客诉
            complaint = Complaint(**complaint_data)
            db.add(complaint)
            db.commit()
            db.refresh(complaint)
            
            # AI 分析（复用 create_and_analyze 中的逻辑）
            try:
                ai_prompt = f"""请分析以下客户投诉，并以 JSON 格式返回分析结果：

客诉内容：{complaint.content}

请返回以下字段：
- sentiment: 情感分析（positive/neutral/negative）
- keywords: 关键词列表（数组）
- root_cause: 根因分析
- suggestions: 处理建议（数组，至少 3 条）
- confidence_score: 置信度分数（0-100）
- category: 问题分类（如：产品质量、物流服务、售后服务、客服态度、价格问题等）

只返回 JSON，不要其他内容。"""

                ai_response = call_qwen_plus(ai_prompt)
                
                import re, json
                json_match = re.search(r'\{.*\}', ai_response, re.DOTALL)
                if json_match:
                    ai_data = json.loads(json_match.group())
                else:
                    ai_data = json.loads(ai_response)
                
                # 处理分类
                category_name = ai_data.get('category', '其他')
                category = db.query(Category).filter(Category.name == category_name).first()
                if not category:
                    category = Category(name=category_name, description=f"自动创建的分类：{category_name}")
                    db.add(category)
                    db.commit()
                    db.refresh(category)
                
                analysis = AnalysisResult(
                    complaint_id=complaint.id,
                    category_id=category.id,
                    sentiment=ai_data.get('sentiment', 'neutral'),
                    keywords=ai_data.get('keywords', []),
                    root_cause=ai_data.get('root_cause', ''),
                    suggestions=ai_data.get('suggestions', []),
                    confidence_score=ai_data.get('confidence_score', 80),
                    summary=ai_data.get('summary', '') or '',
                    model_used='qwen-plus'
                )
                db.add(analysis)
                db.commit()
                
                analysis_result = ai_data
            except Exception as e:
                print(f"AI 分析失败：{e}")
                analysis_result = {
                    'sentiment': 'neutral',
                    'keywords': [],
                    'root_cause': '分析失败',
                    'suggestions': ['请稍后查看']
                }
            
            # 构建回复
            reply = f"""✅ 客诉已自动提交并分析！

📋 客诉信息：
• 客户：{complaint.customer_name}
• 产品：{complaint.product_name}
• 来源：{complaint.source}

🔍 AI 分析结果：
• 情感：{analysis_result.get('sentiment', 'neutral')}
• 关键词：{', '.join(analysis_result.get('keywords', [])[:3])}
• 根因：{analysis_result.get('root_cause', '分析中')[:50]}...

💡 建议：{analysis_result.get('suggestions', ['请稍后查看'])[0]}"""
        else:
            # 普通对话模式
            # 获取最近的对话历史作为上下文
            recent_complaints = db.query(Complaint).order_by(Complaint.created_at.desc()).limit(3).all()
            
            # 准备上下文数据
            stats = {
                'total': db.query(Complaint).count(),
                'pending': db.query(Complaint).filter(Complaint.status == 'pending').count(),
                'resolved': db.query(Complaint).filter(Complaint.status == 'resolved').count()
            }
            
            recent_text = "\n".join([
                f"- {c.customer_name} ({c.source}): {c.content[:50]}..."
                for c in recent_complaints
            ])
            
            # 构建简洁的提示词
            prompt = f"""【角色】客诉分析助手，为客服团队提供内部支持

【数据概览】
总客诉：{stats['total']} | 待处理：{stats['pending']} | 已解决：{stats['resolved']}

【最近客诉】
{recent_text if recent_text else '暂无数据'}

【用户问题】
{request.message}

【回复要求】
• 语气专业简洁，避免客套话
• 直接给出可操作建议
• 使用"您"称呼客服人员
• 涉及具体客诉时引用数据
• 分点陈述，条理清晰"""

            reply = call_qwen_plus(prompt)
        
        return ChatResponse(reply=reply)
    except Exception as e:
        print(f"聊天失败：{e}")
        return ChatResponse(reply="抱歉，我遇到了一些问题，请稍后再试。")


@app.get("/api/stats")
def get_stats(db: Session = Depends(get_db)):
    total = db.query(Complaint).count()
    resolved = db.query(Complaint).filter(Complaint.status == 'resolved').count()
    pending = db.query(Complaint).filter(Complaint.status == 'pending').count()
    negative = db.query(AnalysisResult).filter(AnalysisResult.sentiment == 'negative').count()

    return {
        "total": total,
        "resolved": resolved,
        "pending": pending,
        "negative": negative
    }


@app.get("/api/clustering")
def analyze_clustering(db: Session = Depends(get_db)):
    """
    文本聚类分析 API
    自动分析客诉数据，发现热点话题和相似客诉分组
    """
    try:
        # 获取所有客诉及其分析结果
        complaints = db.query(Complaint).join(AnalysisResult).all()
        
        if not complaints or len(complaints) == 0:
            return {
                "clusters": [],
                "hot_topics": [],
                "total_analyzed": 0
            }
        
        # 准备聚类分析的数据
        complaint_data = []
        for complaint in complaints:
            if complaint.analysis_results and len(complaint.analysis_results) > 0:
                analysis = complaint.analysis_results[0]
                complaint_data.append({
                    "id": complaint.id,
                    "content": complaint.content,
                    "keywords": analysis.keywords,
                    "category_id": analysis.category_id,
                    "sentiment": analysis.sentiment,
                    "created_at": str(complaint.created_at)
                })
        
        # 调用 AI 进行聚类分析
        ai_prompt = f"""请对以下客诉数据进行文本聚类和热点话题分析：

客诉数据（共{len(complaint_data)}条）：
"""
        for i, data in enumerate(complaint_data, 1):
            ai_prompt += f"{i}. ID:{data['id']} - {data['content'][:100]}... (关键词：{', '.join(data['keywords'][:5]) if data['keywords'] else '无'})\n"
        
        ai_prompt += """
请完成以下任务：

1. 【热点话题识别】找出出现频率最高的 5 个话题/问题类型
2. 【文本聚类】将相似的客诉分为 3-5 个群组
3. 【趋势分析】指出哪些问题在增加

请以 JSON 格式返回，结构如下：
{
  "hot_topics": [
    {"topic": "话题名称", "count": 数量， "percentage": 占比百分比， "trend": "increasing/stable/decreasing"}
  ],
  "clusters": [
    {
      "name": "聚类名称",
      "description": "聚类描述",
      "complaint_ids": [客诉 ID 列表],
      "count": 数量，
      "keywords": ["关键词列表"],
      "sentiment_distribution": {"positive": 数量，"neutral": 数量，"negative": 数量}
    }
  ],
  "insights": ["关键洞察 1", "关键洞察 2"]
}

只返回 JSON，不要其他内容。"""

        ai_response = call_qwen_plus(ai_prompt)
        
        # 解析 AI 返回的 JSON
        import re
        import json
        json_match = re.search(r'\{.*\}', ai_response, re.DOTALL)
        if json_match:
            clustering_result = json.loads(json_match.group())
        else:
            clustering_result = json.loads(ai_response)
        
        # 返回聚类结果
        return {
            "clusters": clustering_result.get("clusters", []),
            "hot_topics": clustering_result.get("hot_topics", []),
            "insights": clustering_result.get("insights", []),
            "total_analyzed": len(complaint_data),
            "timestamp": datetime.now().isoformat()
        }
        
    except Exception as e:
        print(f"聚类分析失败：{e}")
        raise HTTPException(status_code=500, detail=f"聚类分析失败：{str(e)}")


@app.get("/api/topics")
def get_topics(db: Session = Depends(get_db)):
    """
    主题归纳 API
    获取所有主题分类及其树状结构
    """
    try:
        # 获取所有分类
        categories = db.query(Category).all()
        
        # 统计每个分类下的客诉数量
        category_data = []
        total_complaints = 0
        max_count = 0
        top_category = "-"
        
        for category in categories:
            # 查询该分类下的客诉
            analysis_results = db.query(AnalysisResult).filter(
                AnalysisResult.category_id == category.id
            ).all()
            
            complaint_ids = [ar.complaint_id for ar in analysis_results]
            complaints = db.query(Complaint).filter(Complaint.id.in_(complaint_ids)).all()
            
            count = len(complaints)
            total_complaints += count
            
            if count > max_count:
                max_count = count
                top_category = category.name
            
            # 准备客诉详情
            complaint_details = []
            for complaint in complaints:
                analysis = next((ar for ar in analysis_results if ar.complaint_id == complaint.id), None)
                complaint_details.append({
                    "id": complaint.id,
                    "content": complaint.content,
                    "customer_name": complaint.customer_name,
                    "source": complaint.source,
                    "status": complaint.status,
                    "sentiment": analysis.sentiment if analysis else "neutral",
                    "keywords": analysis.keywords if analysis else [],
                    "created_at": str(complaint.created_at)
                })
            
            category_data.append({
                "id": category.id,
                "name": category.name,
                "description": category.description,
                "count": count,
                "complaints": complaint_details,
                "isLeaf": True
            })
        
        return {
            "categories": category_data,
            "totalCategories": len(category_data),
            "totalComplaints": total_complaints,
            "topCategory": top_category
        }
        
    except Exception as e:
        print(f"获取主题归纳失败：{e}")
        raise HTTPException(status_code=500, detail=f"获取主题归纳失败：{str(e)}")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
