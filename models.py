from sqlalchemy import Column, Integer, String, Text, DateTime, JSON, ForeignKey
from sqlalchemy.orm import relationship, declarative_base
from datetime import datetime
from config import Base, engine


def init_db():
    Base.metadata.create_all(bind=engine)
    print("数据库表创建成功！")


if __name__ == "__main__":
    init_db()


class Complaint(Base):
    """
    客诉数据表 - 存储原始客诉信息
    
    用途：记录所有客户投诉的原始数据，包括客户信息、产品信息、投诉内容等
    数据来源：客服系统、电话录音转文字、在线聊天记录、邮件等
    """
    __tablename__ = "complaints"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    content = Column(Text, nullable=False, comment="客诉内容 - 客户投诉的详细描述")
    source = Column(String(50), comment="来源渠道 - 电话/邮件/APP/微信/网站/线下门店等")
    customer_id = Column(String(100), comment="客户 ID - 客户唯一标识")
    customer_name = Column(String(100), comment="客户姓名")
    contact_info = Column(String(100), comment="联系方式 - 电话/邮箱/微信等")
    product_id = Column(String(100), comment="产品 ID - 涉及的产品唯一标识")
    product_name = Column(String(200), comment="产品名称")
    status = Column(String(20), default="pending", comment="处理状态 - pending(待处理)/processing(处理中)/resolved(已解决)")
    created_at = Column(DateTime, default=datetime.now, comment="创建时间 - 客诉提交时间")
    updated_at = Column(DateTime, default=datetime.now, onupdate=datetime.now, comment="更新时间 - 最后修改时间")
    
    analysis_results = relationship("AnalysisResult", back_populates="complaint")


class Category(Base):
    """
    客诉分类表 - 存储问题分类体系
    
    用途：建立客诉问题的分类层级结构，用于问题归类和统计分析
    示例：产品质量 > 外观问题 > 划痕；服务态度 > 客服响应慢
    """
    __tablename__ = "categories"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(100), nullable=False, unique=True, comment="分类名称 - 如：产品质量、物流服务、售后服务等")
    parent_id = Column(Integer, ForeignKey("categories.id"), comment="父分类 ID - 支持多级分类，NULL 表示一级分类")
    description = Column(Text, comment="分类描述 - 详细说明该分类的定义和范围")
    created_at = Column(DateTime, default=datetime.now, comment="创建时间")
    
    parent = relationship("Category", remote_side=[id], backref="children")


class AnalysisResult(Base):
    """
    AI 分析结果表 - 存储千问模型对客诉的分析结果
    
    用途：保存 AI 对每条客诉的智能分析结果，包括分类、情感、根因、建议等
    数据来源：调用阿里百炼千问 API 生成
    """
    __tablename__ = "analysis_results"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    complaint_id = Column(Integer, ForeignKey("complaints.id"), nullable=False, comment="关联的客诉 ID")
    category_id = Column(Integer, ForeignKey("categories.id"), comment="分类 ID - AI 识别的问题分类")
    sentiment = Column(String(20), comment="情感分析 - positive(正面)/neutral(中性)/negative(负面)")
    keywords = Column(JSON, comment="关键词列表 - AI 提取的关键信息，如 ['发货慢', '包装破损', '客服态度差']")
    summary = Column(Text, comment="AI 摘要 - 对客诉内容的精简总结")
    root_cause = Column(Text, comment="根因分析 - AI 分析的问题根本原因")
    suggestions = Column(JSON, comment="处理建议 - AI 给出的解决方案建议列表")
    confidence_score = Column(Integer, comment="置信度分数 - AI 对分析结果的可信度评分 (0-100)")
    model_used = Column(String(50), comment="使用的 AI 模型 - 如 qwen-plus")
    raw_response = Column(JSON, comment="AI 原始响应 - 保存千问 API 的完整返回结果，便于追溯")
    created_at = Column(DateTime, default=datetime.now, comment="分析时间")
    updated_at = Column(DateTime, default=datetime.now, onupdate=datetime.now, comment="更新时间")
    
    complaint = relationship("Complaint", back_populates="analysis_results")
    category = relationship("Category")


class Report(Base):
    """
    分析报告表 - 存储定期生成的客诉分析报告
    
    用途：保存按日/周/月生成的统计分析报告，支持管理层决策
    内容：包含趋势分析、TOP 问题、根因汇总、改进建议等
    """
    __tablename__ = "reports"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    title = Column(String(200), nullable=False, comment="报告标题 - 如：2024 年 4 月客诉分析报告")
    report_type = Column(String(50), comment="报告类型 - daily(日报)/weekly(周报)/monthly(月报)/custom(自定义)")
    time_range_start = Column(DateTime, comment="统计起始时间")
    time_range_end = Column(DateTime, comment="统计结束时间")
    total_complaints = Column(Integer, comment="总客诉数 - 统计周期内的客诉总量")
    category_distribution = Column(JSON, comment="分类分布 - 各分类的占比数据，用于饼图展示")
    trend_data = Column(JSON, comment="趋势数据 - 按时间序列的客诉数量，用于折线图展示")
    top_issues = Column(JSON, comment="TOP 问题列表 - 出现频率最高的问题排名")
    root_causes = Column(JSON, comment="根因汇总 - 统计周期内的主要根因分类")
    recommendations = Column(Text, comment="改进建议 - AI 给出的产品和运营改进建议")
    file_path = Column(String(500), comment="报告文件路径 - 生成的 PDF/Excel 报告存储路径")
    created_at = Column(DateTime, default=datetime.now, comment="报告生成时间")
    created_by = Column(String(100), comment="创建人 - 生成报告的用户或系统")
