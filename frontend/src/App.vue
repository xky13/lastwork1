<template>
  <div class="app-container">
    <!-- 左侧悬浮仪表盘 -->
    <aside class="sidebar">
      <div class="sidebar-header">
        <div class="logo">
          <el-icon size="24"><DataAnalysis /></el-icon>
          <span>客诉分析</span>
        </div>
      </div>

      <nav class="sidebar-nav">
        <div class="nav-section">
          <div class="nav-label">功能</div>
          <el-menu
            :default-active="activeMenu"
            background-color="transparent"
            text-color="#606266"
            active-text-color="#409EFF"
            @select="handleMenuSelect"
          >
            <el-menu-item index="chat">
              <el-icon><ChatDotRound /></el-icon>
              <span>智能对话</span>
            </el-menu-item>
            <el-menu-item index="list">
              <el-icon><Document /></el-icon>
              <span>客诉列表</span>
            </el-menu-item>
            <el-menu-item index="topics">
              <el-icon><Collection /></el-icon>
              <span>主题归纳</span>
            </el-menu-item>
            <el-menu-item index="analysis">
              <el-icon><TrendCharts /></el-icon>
              <span>数据分析</span>
            </el-menu-item>
          </el-menu>
        </div>

        <div class="nav-section" style="margin-top: 24px;">
          <div class="nav-label-with-action">
            <span class="nav-label">历史对话</span>
            <el-button type="primary" size="small" circle @click="createNewChat" title="新建对话">
              <el-icon><Plus /></el-icon>
            </el-button>
          </div>
          <div class="history-list">
            <div
              v-for="(item, index) in historyList"
              :key="item.id"
              class="history-item"
              :class="{ active: currentHistoryId === item.id }"
              @click="selectHistory(index)"
            >
              <el-icon><ChatLineSquare /></el-icon>
              <span class="history-title">{{ item.title }}</span>
              <span class="history-time">{{ item.time }}</span>
              <el-icon class="history-delete" @click.stop="deleteHistory(index)" title="删除对话"><Close /></el-icon>
            </div>
            <div v-if="historyList.length === 0" class="history-empty">
              <span>暂无历史对话</span>
            </div>
          </div>
        </div>
      </nav>

      <div class="sidebar-footer">
        <div class="user-info">
          <el-avatar :size="32" style="background: #409EFF;">U</el-avatar>
          <span class="user-name">用户</span>
        </div>
      </div>
    </aside>

    <!-- 主内容区 -->
    <main class="main-content">
      <!-- 聊天模式 -->
      <div v-if="activeMenu === 'chat'" class="chat-container">
        <div class="chat-messages" ref="messagesContainer">
          <div v-if="messages.length === 0" class="welcome-state">
            <div class="welcome-icon">
              <el-icon size="48"><DataAnalysis /></el-icon>
            </div>
            <h2>欢迎使用客诉分析智能体</h2>
            <p>我可以帮您分析客诉内容、定位根因、提供处理建议</p>
            
            <div class="quick-actions">
              <div class="quick-action" @click="useQuickAction('分析这个客诉')">
                <el-icon><Search /></el-icon>
                <span>分析这个客诉</span>
              </div>
              <div class="quick-action" @click="useQuickAction('生成分析报告')">
                <el-icon><Document /></el-icon>
                <span>生成分析报告</span>
              </div>
              <div class="quick-action" @click="useQuickAction('查看负面评价趋势')">
                <el-icon><TrendCharts /></el-icon>
                <span>查看负面评价趋势</span>
              </div>
              <div class="quick-action" @click="useQuickAction('提取关键词')">
                <el-icon><Key /></el-icon>
                <span>提取关键词</span>
              </div>
            </div>
          </div>

          <div v-else class="messages-list">
            <div
              v-for="(message, index) in messages"
              :key="index"
              class="message"
              :class="message.role"
            >
              <div class="message-avatar">
                <el-avatar v-if="message.role === 'user'" :size="36" style="background: #409EFF;">
                  U
                </el-avatar>
                <el-avatar v-else :size="36" style="background: linear-gradient(135deg, #409EFF, #66b1ff);">
                  <el-icon><DataAnalysis /></el-icon>
                </el-avatar>
              </div>
              <div class="message-content">
                <div class="message-text">{{ message.content }}</div>
                <div class="message-time">{{ message.time }}</div>
              </div>
            </div>

            <div v-if="loading" class="message ai">
              <div class="message-avatar">
                <el-avatar :size="36" style="background: linear-gradient(135deg, #409EFF, #66b1ff);">
                  <el-icon><DataAnalysis /></el-icon>
                </el-avatar>
              </div>
              <div class="message-content">
                <div class="typing-indicator">
                  <span></span>
                  <span></span>
                  <span></span>
                </div>
              </div>
            </div>
          </div>
        </div>

        <div class="chat-input-container">
          <div class="input-wrapper">
            <el-input
              v-model="inputMessage"
              type="textarea"
              :rows="1"
              placeholder="给 AI 助手发送消息..."
              @keydown.enter.exact.prevent="sendMessage"
              resize="none"
              ref="inputRef"
            />
            <div class="input-actions">
              <el-button type="primary" :loading="loading" @click="sendMessage" :disabled="!inputMessage.trim()">
                <el-icon><Promotion /></el-icon>
                发送
              </el-button>
            </div>
          </div>
          <div class="input-tips">
            <span>AI 生成的内容可能不准确，请仔细甄别</span>
          </div>
        </div>
      </div>

      <!-- 客诉列表模式 -->
      <div v-else-if="activeMenu === 'list'" class="list-container">
        <div class="page-header">
          <h2>客诉列表</h2>
          <div style="display: flex; gap: 12px;">
            <el-button @click="loadComplaints" :loading="loading">
              <el-icon><Refresh /></el-icon>
              刷新
            </el-button>
            <el-button type="primary" @click="activeMenu = 'chat'">
              <el-icon><Plus /></el-icon>
              新增客诉
            </el-button>
          </div>
        </div>

        <el-table :data="complaints" style="width: 100%" v-loading="loading">
          <el-table-column prop="id" label="ID" width="80" />
          <el-table-column prop="customer_name" label="客户" width="120" />
          <el-table-column prop="source" label="来源" width="100" />
          <el-table-column prop="product_name" label="产品" width="150" />
          <el-table-column label="客诉内容" min-width="300">
            <template #default="{ row }">
              <el-text type="secondary" style="font-size: 13px;">
                {{ row.content.substring(0, 80) }}{{ row.content.length > 80 ? '...' : '' }}
              </el-text>
            </template>
          </el-table-column>
          <el-table-column label="状态" width="120">
            <template #default="{ row }">
              <el-tag :type="getStatusType(row.status)" size="small">
                {{ getStatusText(row.status) }}
              </el-tag>
            </template>
          </el-table-column>
          <el-table-column label="操作" width="120" fixed="right">
            <template #default="{ row }">
              <el-button size="small" @click="viewDetail(row)">
                查看详情
              </el-button>
            </template>
          </el-table-column>
        </el-table>
        
        <!-- 分页 -->
        <div class="pagination-container">
          <el-pagination
            v-model:current-page="currentPage"
            v-model:page-size="pageSize"
            :page-sizes="[10, 20, 50, 100]"
            :total="totalComplaints"
            layout="total, sizes, prev, pager, next, jumper"
            @size-change="handleSizeChange"
            @current-change="handleCurrentChange"
          />
        </div>
      </div>

      <!-- 主题归纳模式 -->
      <div v-else-if="activeMenu === 'topics'" class="topics-container">
        <div class="page-header">
          <h2>主题归纳</h2>
          <el-button @click="loadTopics" :loading="loading">
            <el-icon><Refresh /></el-icon>
            刷新
          </el-button>
        </div>

        <!-- 主题统计 -->
        <div class="topics-summary">
          <div class="summary-item">
            <div class="summary-value">{{ topicsData.totalCategories }}</div>
            <div class="summary-label">主题分类数</div>
          </div>
          <div class="summary-item">
            <div class="summary-value">{{ topicsData.totalComplaints }}</div>
            <div class="summary-label">已归类客诉</div>
          </div>
          <div class="summary-item">
            <div class="summary-value">{{ topicsData.topCategory }}</div>
            <div class="summary-label">最多客诉主题</div>
          </div>
        </div>

        <!-- 主题详情 -->
        <div class="content-card" v-if="topicsData.categories.length > 0">
          <div class="card-title">
            <el-icon><Document /></el-icon>
            主题详情
          </div>
          <div class="topic-details">
            <div
              v-for="(category, index) in topicsData.categories"
              :key="category.id"
              class="topic-detail-card"
            >
              <div class="topic-detail-header" @click="toggleCategory(index)">
                <div class="topic-detail-name">
                  <el-icon size="18" color="#409EFF">
                    <Folder v-if="!expandedCategories[index]" />
                    <FolderOpened v-else />
                  </el-icon>
                  <span>{{ category.name }}</span>
                </div>
                <div style="display: flex; align-items: center; gap: 8px;">
                  <el-tag type="primary" size="small">{{ category.count || 0 }}条客诉</el-tag>
                  <el-icon size="16" :class="{ 'rotate-180': expandedCategories[index] }">
                    <ArrowDown />
                  </el-icon>
                </div>
              </div>
              <div class="topic-detail-description">{{ category.description }}</div>
              
              <!-- 该主题下的客诉列表 -->
              <div class="topic-complaints" v-if="expandedCategories[index] && category.complaints && category.complaints.length > 0">
                <div class="complaints-list">
                  <div
                    v-for="complaint in category.complaints"
                    :key="complaint.id"
                    class="complaint-item"
                    @click="viewComplaintDetail(complaint)"
                  >
                    <div class="complaint-header">
                      <div class="complaint-meta">
                        <span class="complaint-customer">
                          <el-icon size="14"><User /></el-icon>
                          {{ complaint.customer_name }}
                        </span>
                        <span class="complaint-source">
                          <el-icon size="14"><Position /></el-icon>
                          {{ complaint.source }}
                        </span>
                      </div>
                      <div class="complaint-tags">
                        <el-tag :type="getSentimentType(complaint.sentiment)" size="small">
                          {{ getSentimentText(complaint.sentiment) }}
                        </el-tag>
                        <el-tag :type="getStatusType(complaint.status)" size="small">
                          {{ getStatusText(complaint.status) }}
                        </el-tag>
                      </div>
                    </div>
                    <div class="complaint-content">{{ complaint.content }}</div>
                    <div class="complaint-footer">
                      <div class="complaint-keywords" v-if="complaint.keywords && complaint.keywords.length > 0">
                        <el-tag
                          v-for="(keyword, kIndex) in complaint.keywords"
                          :key="kIndex"
                          size="small"
                          effect="plain"
                          class="keyword-tag"
                        >
                          {{ keyword }}
                        </el-tag>
                      </div>
                      <span class="complaint-date">{{ formatDate(complaint.created_at) }}</span>
                    </div>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>

      <!-- 数据分析模式 -->
      <div v-else-if="activeMenu === 'analysis'" class="analysis-container">
        <div class="page-header">
          <h2>数据分析</h2>
          <el-button @click="loadClustering" :loading="loading">
            <el-icon><Refresh /></el-icon>
            刷新聚类分析
          </el-button>
        </div>

        <!-- 统计卡片 -->
        <div class="stats-grid">
          <div class="stat-card">
            <div class="stat-icon">
              <el-icon size="32"><Document /></el-icon>
            </div>
            <div class="stat-value">{{ stats.total }}</div>
            <div class="stat-label">总客诉数</div>
          </div>
          <div class="stat-card">
            <div class="stat-icon success">
              <el-icon size="32"><CircleCheck /></el-icon>
            </div>
            <div class="stat-value">{{ stats.resolved }}</div>
            <div class="stat-label">已解决</div>
          </div>
          <div class="stat-card">
            <div class="stat-icon warning">
              <el-icon size="32"><Clock /></el-icon>
            </div>
            <div class="stat-value">{{ stats.pending }}</div>
            <div class="stat-label">待处理</div>
          </div>
          <div class="stat-card">
            <div class="stat-icon danger">
              <el-icon size="32"><WarningFilled /></el-icon>
            </div>
            <div class="stat-value">{{ stats.negative }}</div>
            <div class="stat-label">负面评价</div>
          </div>
        </div>

        <!-- 热点话题 -->
        <div class="content-card" v-if="clusteringData.hot_topics && clusteringData.hot_topics.length > 0">
          <div class="card-title">
            <el-icon><TrendCharts /></el-icon>
            热点话题 TOP5
          </div>
          <div class="topics-grid">
            <div
              v-for="(topic, index) in clusteringData.hot_topics"
              :key="index"
              class="topic-item"
            >
              <div class="topic-header">
                <el-tag :type="getTopicType(index)" size="large" class="topic-rank">#{{ index + 1 }}</el-tag>
                <span class="topic-name">{{ topic.topic }}</span>
              </div>
              <div class="topic-stats">
                <span class="topic-count">{{ topic.count }}条</span>
                <span class="topic-percentage">{{ topic.percentage }}%</span>
                <el-tag :type="getTrendType(topic.trend)" size="small" class="topic-trend">
                  {{ getTrendText(topic.trend) }}
                </el-tag>
              </div>
              <el-progress :percentage="topic.percentage" :show-text="false" :stroke-width="6" />
            </div>
          </div>
        </div>

        <!-- 聚类分组 -->
        <div class="content-card" v-if="clusteringData.clusters && clusteringData.clusters.length > 0">
          <div class="card-title">
            <el-icon><FolderOpened /></el-icon>
            客诉聚类分组
          </div>
          <div class="clusters-list">
            <div
              v-for="(cluster, index) in clusteringData.clusters"
              :key="index"
              class="cluster-card"
            >
              <div class="cluster-header">
                <div class="cluster-name">
                  <el-icon size="20" color="#409EFF"><Folder /></el-icon>
                  <span>{{ cluster.name }}</span>
                </div>
                <el-tag type="info" size="small">{{ cluster.count }}条客诉</el-tag>
              </div>
              <div class="cluster-description">{{ cluster.description }}</div>
              <div class="cluster-keywords">
                <el-tag
                  v-for="(keyword, kIndex) in cluster.keywords"
                  :key="kIndex"
                  size="small"
                  effect="plain"
                  class="cluster-keyword"
                >
                  {{ keyword }}
                </el-tag>
              </div>
            </div>
          </div>
        </div>

        <!-- 关键洞察 -->
        <div class="content-card" v-if="clusteringData.insights && clusteringData.insights.length > 0">
          <div class="card-title">
            <el-icon><Star /></el-icon>
            AI 关键洞察
          </div>
          <div class="insights-list">
            <div
              v-for="(insight, index) in clusteringData.insights"
              :key="index"
              class="insight-item"
            >
              <el-icon size="18" color="#E6A23C"><Warning /></el-icon>
              <span>{{ insight }}</span>
            </div>
          </div>
        </div>
      </div>
    </main>

    <!-- 详情对话框 -->
    <el-dialog v-model="detailVisible" title="客诉详情" width="700px">
      <div v-if="currentComplaint">
        <el-descriptions :column="1" border>
          <el-descriptions-item label="客户">{{ currentComplaint.customer_name }}</el-descriptions-item>
          <el-descriptions-item label="联系方式">{{ currentComplaint.contact_info }}</el-descriptions-item>
          <el-descriptions-item label="来源">{{ currentComplaint.source }}</el-descriptions-item>
          <el-descriptions-item label="产品">{{ currentComplaint.product_name }}</el-descriptions-item>
          <el-descriptions-item label="状态">
            <el-tag :type="getStatusType(currentComplaint.status)" size="small">
              {{ getStatusText(currentComplaint.status) }}
            </el-tag>
          </el-descriptions-item>
        </el-descriptions>

        <div style="margin-top: 16px;">
          <div class="section-title">客诉内容</div>
          <div class="content-box">{{ currentComplaint.content }}</div>
        </div>

        <div v-if="currentComplaint.analysis_results && currentComplaint.analysis_results.length > 0">
          <div class="section-title" style="margin-top: 20px;">AI 分析结果</div>
          <div class="analysis-box">
            <div class="analysis-row">
              <span class="analysis-label">情感分析:</span>
              <el-tag :type="getSentimentType(currentComplaint.analysis_results[0].sentiment)" size="small">
                {{ getSentimentText(currentComplaint.analysis_results[0].sentiment) }}
              </el-tag>
              <span class="confidence">置信度 {{ currentComplaint.analysis_results[0].confidence_score }}%</span>
            </div>
            <div class="analysis-row">
              <span class="analysis-label">关键词:</span>
              <div class="keywords">
                <el-tag
                  v-for="(keyword, index) in currentComplaint.analysis_results[0].keywords"
                  :key="index"
                  size="small"
                  style="margin-right: 6px; margin-bottom: 6px;"
                >
                  {{ keyword }}
                </el-tag>
              </div>
            </div>
            <div class="analysis-row">
              <span class="analysis-label">根因分析:</span>
              <div class="analysis-text">{{ currentComplaint.analysis_results[0].root_cause }}</div>
            </div>
            <div class="analysis-row">
              <span class="analysis-label">处理建议:</span>
              <div class="suggestions">
                <div v-for="(suggestion, index) in currentComplaint.analysis_results[0].suggestions" :key="index" class="suggestion-item">
                  <el-icon size="14" style="margin-right: 6px;"><CircleCheck /></el-icon>
                  {{ suggestion }}
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted, nextTick } from 'vue'
import { ElMessage } from 'element-plus'
import {
  DataAnalysis, ChatDotRound, Document, TrendCharts, ChatLineSquare,
  Search, Key, Plus, Promotion, CircleCheck, Clock, WarningFilled, Refresh,
  FolderOpened, Folder, Star, Warning, Collection, Close, ArrowDown,
  User, Position
} from '@element-plus/icons-vue'
import axios from 'axios'

const API_BASE = 'http://localhost:8000'

const activeMenu = ref('chat')
const inputMessage = ref('')
const loading = ref(false)
const messages = ref([])
const messagesContainer = ref(null)
const inputRef = ref(null)

// 历史对话管理
const historyList = ref([])
const currentHistoryId = ref(null)
const historyCounter = ref(0)

// 从 localStorage 加载历史对话
const loadHistoryFromStorage = () => {
  try {
    const saved = localStorage.getItem('chatHistory')
    if (saved) {
      const parsed = JSON.parse(saved)
      historyList.value = parsed.history || []
      historyCounter.value = parsed.counter || 0
      const lastSelectedId = parsed.currentHistoryId
      if (lastSelectedId && historyList.value.length > 0) {
        const found = historyList.value.findIndex(h => h.id === lastSelectedId)
        if (found !== -1) {
          currentHistoryId.value = lastSelectedId
          messages.value = historyList.value[found].messages || []
        } else {
          currentHistoryId.value = historyList.value[0]?.id || null
          messages.value = historyList.value[0]?.messages || []
        }
      } else if (historyList.value.length > 0) {
        currentHistoryId.value = historyList.value[0]?.id || null
        messages.value = historyList.value[0]?.messages || []
      }
    }
  } catch (e) {
    console.error('加载历史对话失败:', e)
    // 如果加载失败，清空 localStorage 并重新开始
    localStorage.removeItem('chatHistory')
    historyList.value = []
    currentHistoryId.value = null
    messages.value = []
  }
}

// 保存历史对话到 localStorage
const saveHistoryToStorage = () => {
  const data = {
    history: historyList.value,
    counter: historyCounter.value,
    currentHistoryId: currentHistoryId.value
  }
  localStorage.setItem('chatHistory', JSON.stringify(data))
}

// 创建新对话
const createNewChat = () => {
  const newId = Date.now()
  const newHistory = {
    id: newId,
    title: '新对话',
    time: '刚刚',
    messages: []
  }
  historyList.value.unshift(newHistory)
  currentHistoryId.value = newId
  messages.value = []
  saveHistoryToStorage()
  ElMessage.success('已创建新对话')
}

// 选择历史对话
const selectHistory = (index) => {
  const item = historyList.value[index]
  if (!item) return
  
  currentHistoryId.value = item.id
  messages.value = item.messages || []
  saveHistoryToStorage()
}

// 删除历史对话
const deleteHistory = (index) => {
  const item = historyList.value[index]
  if (!item) return
  
  historyList.value.splice(index, 1)
  
  // 如果删除的是当前对话，切换到第一个或清空
  if (currentHistoryId.value === item.id) {
    if (historyList.value.length > 0) {
      currentHistoryId.value = historyList.value[0].id
      messages.value = historyList.value[0].messages || []
    } else {
      currentHistoryId.value = null
      messages.value = []
    }
  }
  
  saveHistoryToStorage()
  ElMessage.success('已删除对话')
}

// 更新当前对话标题（基于第一条消息）
const updateHistoryTitle = (message) => {
  const current = historyList.value.find(h => h.id === currentHistoryId.value)
  if (current && current.title.startsWith('新对话')) {
    const title = message.length > 20 ? message.substring(0, 20) + '...' : message
    current.title = title
    saveHistoryToStorage()
  }
}

// 保存当前对话消息
const saveCurrentMessages = () => {
  const current = historyList.value.find(h => h.id === currentHistoryId.value)
  if (current) {
    current.messages = [...messages.value]
    current.time = '刚刚'
    saveHistoryToStorage()
  }
}

const stats = reactive({ total: 0, resolved: 0, pending: 0, negative: 0 })
const complaints = ref([])
const detailVisible = ref(false)
const currentComplaint = ref(null)
const clusteringData = reactive({
  hot_topics: [],
  clusters: [],
  insights: [],
  total_analyzed: 0
})

const topicsData = reactive({
  categories: [],
  totalCategories: 0,
  totalComplaints: 0,
  topCategory: '-'
})

const expandedCategories = ref([])

// 分页相关
const currentPage = ref(1)
const pageSize = ref(10)
const totalComplaints = ref(0)

const getStatusType = (status) => {
  const map = { pending: 'warning', processing: '', resolved: 'success' }
  return map[status] || ''
}

const getStatusText = (status) => {
  const map = { pending: '待处理', processing: '处理中', resolved: '已解决' }
  return map[status] || '待处理'
}

const getSentimentType = (sentiment) => {
  const map = { positive: 'success', neutral: '', negative: 'danger' }
  return map[sentiment] || ''
}

const getSentimentText = (sentiment) => {
  const map = { positive: '正面', neutral: '中性', negative: '负面' }
  return map[sentiment] || '未知'
}

const handleMenuSelect = (index) => {
  activeMenu.value = index
  // 所有页面都不再自动刷新，需要手动点击刷新按钮
}

const useQuickAction = (text) => {
  inputMessage.value = text
  sendMessage()
}

const sendMessage = async () => {
  if (!inputMessage.value.trim()) return

  const userMessage = {
    role: 'user',
    content: inputMessage.value,
    time: new Date().toLocaleTimeString('zh-CN', { hour: '2-digit', minute: '2-digit' })
  }
  messages.value.push(userMessage)
  
  // 更新对话标题
  if (messages.value.length === 1) {
    updateHistoryTitle(inputMessage.value)
  }
  
  inputMessage.value = ''
  loading.value = true

  await nextTick()
  scrollToBottom()

  try {
    // 直接调用聊天接口，由后端 AI 自动识别和提取信息
    const response = await axios.post(`${API_BASE}/api/chat`, { message: userMessage.content })
    const aiMessage = {
      role: 'ai',
      content: response.data.reply,
      time: new Date().toLocaleTimeString('zh-CN', { hour: '2-digit', minute: '2-digit' })
    }
    messages.value.push(aiMessage)
  } catch (error) {
    const errorMessage = {
      role: 'ai',
      content: '抱歉，暂时无法连接到 AI 服务，请稍后再试。',
      time: new Date().toLocaleTimeString('zh-CN', { hour: '2-digit', minute: '2-digit' })
    }
    messages.value.push(errorMessage)
  } finally {
    loading.value = false
    saveCurrentMessages()
    await nextTick()
    scrollToBottom()
  }
}

const scrollToBottom = () => {
  if (messagesContainer.value) {
    messagesContainer.value.scrollTop = messagesContainer.value.scrollHeight
  }
}

const loadComplaints = async () => {
  loading.value = true
  try {
    const response = await axios.get(`${API_BASE}/api/complaints`, {
      params: {
        page: currentPage.value,
        page_size: pageSize.value
      }
    })
    complaints.value = response.data.items || []
    totalComplaints.value = response.data.total || 0
    updateStats()
  } catch (error) {
    console.error('加载失败:', error)
    complaints.value = []
    totalComplaints.value = 0
  } finally {
    loading.value = false
  }
}

// 处理每页数量变化
const handleSizeChange = (size) => {
  pageSize.value = size
  currentPage.value = 1
  loadComplaints()
}

// 处理页码变化
const handleCurrentChange = (page) => {
  currentPage.value = page
  loadComplaints()
}

const updateStats = () => {
  if (!complaints.value) {
    complaints.value = []
  }
  stats.total = complaints.value.length
  stats.resolved = complaints.value.filter(c => c.status === 'resolved').length
  stats.pending = complaints.value.filter(c => c.status === 'pending').length
  stats.negative = complaints.value.filter(c =>
    c.analysis_results && c.analysis_results.length > 0 &&
    c.analysis_results[0].sentiment === 'negative'
  ).length
}

const loadClustering = async () => {
  loading.value = true
  try {
    const response = await axios.get(`${API_BASE}/api/clustering`)
    console.log('聚类分析结果:', response.data)
    
    if (response.data) {
      clusteringData.hot_topics = response.data.hot_topics || []
      clusteringData.clusters = response.data.clusters || []
      clusteringData.insights = response.data.insights || []
      clusteringData.total_analyzed = response.data.total_analyzed || 0
      
      // 从数据库获取完整的统计数据
      const statsResponse = await axios.get(`${API_BASE}/api/stats`)
      stats.total = statsResponse.data.total
      stats.resolved = statsResponse.data.resolved
      stats.pending = statsResponse.data.pending
      stats.negative = statsResponse.data.negative
      
      if (clusteringData.hot_topics.length === 0 && clusteringData.clusters.length === 0) {
        ElMessage.warning('暂无聚类数据，请先提交一些客诉')
      } else {
        ElMessage.success('聚类分析完成')
      }
    }
  } catch (error) {
    console.error('加载聚类分析失败:', error)
    ElMessage.error('加载聚类分析失败：' + (error.message || '未知错误'))
  } finally {
    loading.value = false
  }
}

const getTopicType = (index) => {
  const types = ['danger', 'warning', '', 'success', 'info']
  return types[index] || 'info'
}

const getTrendType = (trend) => {
  const map = { increasing: 'danger', stable: '', decreasing: 'success' }
  return map[trend] || ''
}

const getTrendText = (trend) => {
  const map = { increasing: '上升', stable: '稳定', decreasing: '下降' }
  return map[trend] || trend
}

const loadTopics = async () => {
  loading.value = true
  try {
    const response = await axios.get(`${API_BASE}/api/topics`)
    console.log('主题归纳数据:', response.data)
    
    if (response.data) {
      topicsData.categories = response.data.categories || []
      topicsData.totalCategories = response.data.totalCategories || 0
      topicsData.totalComplaints = response.data.totalComplaints || 0
      topicsData.topCategory = response.data.topCategory || '-'
      
      // 调试：检查第一个分类的客诉数据
      if (topicsData.categories.length > 0 && topicsData.categories[0].complaints) {
        console.log('第一个分类的客诉示例:', topicsData.categories[0].complaints[0])
      }
      
      // 初始化所有分类为展开状态
      expandedCategories.value = new Array(topicsData.categories.length).fill(true)
    }
  } catch (error) {
    console.error('加载主题归纳失败:', error)
    ElMessage.error('加载主题归纳失败')
  } finally {
    loading.value = false
  }
}

// 切换分类的展开/折叠状态
const toggleCategory = (index) => {
  expandedCategories.value[index] = !expandedCategories.value[index]
}

const formatDate = (dateStr) => {
  if (!dateStr) return ''
  const date = new Date(dateStr)
  return date.toLocaleDateString('zh-CN')
}

const viewComplaintDetail = async (complaint) => {
  try {
    // 从数据库加载完整的客诉数据
    const response = await axios.get(`${API_BASE}/api/complaints/${complaint.id}`)
    currentComplaint.value = response.data
    detailVisible.value = true
  } catch (error) {
    console.error('加载客诉详情失败:', error)
    ElMessage.error('加载客诉详情失败')
  }
}

const viewDetail = (complaint) => {
  currentComplaint.value = complaint
  detailVisible.value = true
}

onMounted(() => {
  if (inputRef.value) {
    inputRef.value.focus()
  }
  // 加载历史对话
  loadHistoryFromStorage()
  
  // 如果没有历史对话，创建一个默认的
  if (historyList.value.length === 0) {
    createNewChat()
  }
})
</script>

<style scoped>
* {
  margin: 0;
  padding: 0;
  box-sizing: border-box;
}

.app-container {
  display: flex;
  height: 100vh;
  background: #FFFFFF;
}

.sidebar {
  width: 280px;
  background: #F7F9FB;
  border-right: 1px solid #E8EAED;
  display: flex;
  flex-direction: column;
  position: relative;
}

.sidebar-header {
  padding: 20px;
  border-bottom: 1px solid #E8EAED;
}

.logo {
  display: flex;
  align-items: center;
  gap: 10px;
  font-size: 18px;
  font-weight: 600;
  color: #409EFF;
}

.sidebar-nav {
  flex: 1;
  overflow-y: auto;
  padding: 16px;
}

.nav-section {
  margin-bottom: 16px;
}

.nav-label-with-action {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 12px;
  padding-left: 12px;
}

.nav-label {
  font-size: 12px;
  color: #909399;
}

.history-list {
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.history-item {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 10px 12px;
  border-radius: 8px;
  cursor: pointer;
  transition: all 0.2s;
  color: #606266;
  position: relative;
}

.history-item:hover {
  background: #ECF5FF;
  color: #409EFF;
}

.history-item.active {
  background: transparent;
  color: #606266;
}

.history-item:hover .history-delete {
  opacity: 1;
}

.history-delete {
  opacity: 0;
  font-size: 14px;
  color: #909399;
  transition: all 0.2s;
}

.history-delete:hover {
  color: #F56C6C;
}

.history-title {
  flex: 1;
  font-size: 13px;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.history-time {
  font-size: 11px;
  color: #909399;
}

.history-empty {
  text-align: center;
  padding: 20px 12px;
  font-size: 12px;
  color: #909399;
}

.sidebar-footer {
  padding: 16px;
  border-top: 1px solid #E8EAED;
}

.user-info {
  display: flex;
  align-items: center;
  gap: 10px;
}

.user-name {
  font-size: 14px;
  color: #606266;
}

.main-content {
  flex: 1;
  display: flex;
  flex-direction: column;
  background: #FFFFFF;
  overflow: hidden;
}

.chat-container {
  flex: 1;
  display: flex;
  flex-direction: column;
  height: calc(100vh - 40px);
  overflow: hidden;
}

.chat-messages {
  flex: 1;
  overflow-y: auto;
  padding: 40px;
  min-height: 0;
}

.welcome-state {
  text-align: center;
  padding: 60px 20px;
}

.welcome-icon {
  color: #409EFF;
  margin-bottom: 20px;
}

.welcome-state h2 {
  font-size: 24px;
  color: #303133;
  margin-bottom: 12px;
}

.welcome-state p {
  color: #909399;
  margin-bottom: 32px;
}

.quick-actions {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 12px;
  max-width: 600px;
  margin: 0 auto;
}

.quick-action {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 16px 20px;
  background: #F7F9FB;
  border-radius: 12px;
  cursor: pointer;
  transition: all 0.2s;
  color: #606266;
  border: 1px solid transparent;
}

.quick-action:hover {
  background: #ECF5FF;
  border-color: #409EFF;
  color: #409EFF;
}

.messages-list {
  display: flex;
  flex-direction: column;
  gap: 24px;
  max-width: 800px;
  margin: 0 auto;
  width: 100%;
  padding-bottom: 20px;
}

.message {
  display: flex;
  gap: 12px;
  align-items: flex-start;
}

.message.user {
  flex-direction: row-reverse;
}

.message-content {
  max-width: 70%;
}

.message-text {
  padding: 12px 16px;
  border-radius: 12px;
  line-height: 1.6;
  font-size: 14px;
}

.message.ai .message-text {
  background: #F7F9FB;
  color: #303133;
  border-top-left-radius: 4px;
}

.message.user .message-text {
  background: #409EFF;
  color: #FFFFFF;
  border-top-right-radius: 4px;
}

.message-time {
  font-size: 12px;
  color: #909399;
  margin-top: 6px;
  text-align: center;
}

.typing-indicator {
  display: flex;
  gap: 4px;
  padding: 12px 16px;
}

.typing-indicator span {
  width: 8px;
  height: 8px;
  background: #909399;
  border-radius: 50%;
  animation: typing 1.4s infinite;
}

.typing-indicator span:nth-child(2) {
  animation-delay: 0.2s;
}

.typing-indicator span:nth-child(3) {
  animation-delay: 0.4s;
}

@keyframes typing {
  0%, 60%, 100% {
    transform: translateY(0);
  }
  30% {
    transform: translateY(-8px);
  }
}

.rotate-180 {
  transform: rotate(180deg);
  transition: transform 0.3s;
}

.chat-input-container {
  padding: 24px 40px;
  border-top: 1px solid #E8EAED;
  background: #FFFFFF;
  flex-shrink: 0;
}

.input-wrapper {
  max-width: 800px;
  margin: 0 auto;
  display: flex;
  gap: 12px;
  align-items: flex-end;
}

.input-wrapper :deep(.el-textarea__inner) {
  border-radius: 12px;
  padding: 12px 16px;
  font-size: 14px;
  line-height: 1.6;
  resize: none;
}

.input-actions {
  display: flex;
  gap: 8px;
}

.input-tips {
  text-align: center;
  margin-top: 12px;
  font-size: 12px;
  color: #909399;
}

.list-container,
.analysis-container {
  flex: 1;
  overflow-y: auto;
  padding: 40px;
}

.pagination-container {
  margin-top: 20px;
  display: flex;
  justify-content: flex-end;
}

.page-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 24px;
}

.page-header h2 {
  font-size: 24px;
  color: #303133;
}

.stats-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
  gap: 20px;
  margin-bottom: 24px;
}

.stat-card {
  background: #FFFFFF;
  border: 1px solid #E8EAED;
  border-radius: 8px;
  padding: 16px;
  text-align: center;
  transition: all 0.3s;
}

.stat-card:hover {
  box-shadow: 0 2px 12px rgba(64, 158, 255, 0.1);
  border-color: #409EFF;
}

.stat-icon {
  width: 40px;
  height: 40px;
  margin: 0 auto 12px;
  display: flex;
  align-items: center;
  justify-content: center;
  background: #F5F7FA;
  border-radius: 8px;
  color: #409EFF;
}

.stat-icon.success {
  background: #f0f9eb;
  color: #67C23A;
}

.stat-icon.warning {
  background: #fdf6ec;
  color: #E6A23C;
}

.stat-icon.danger {
  background: #fef0f0;
  color: #F56C6C;
}

.stat-value {
  font-size: 28px;
  font-weight: 700;
  margin-bottom: 4px;
  color: #303133;
}

.stat-label {
  font-size: 13px;
  color: #909399;
}

.section-title {
  font-size: 14px;
  font-weight: 600;
  color: #303133;
  margin-bottom: 12px;
}

.content-box,
.analysis-box {
  background: #F7F9FB;
  border-radius: 8px;
  padding: 16px;
  line-height: 1.8;
  color: #606266;
}

.analysis-row {
  margin-bottom: 16px;
}

.analysis-row:last-child {
  margin-bottom: 0;
}

.analysis-label {
  font-weight: 600;
  color: #303133;
  margin-right: 8px;
}

.analysis-text {
  display: inline;
  color: #606266;
}

.confidence {
  margin-left: 12px;
  font-size: 12px;
  color: #909399;
}

.keywords {
  display: inline;
}

.suggestion-item {
  display: flex;
  align-items: flex-start;
  margin-bottom: 8px;
  color: #606266;
  font-size: 14px;
}

.suggestion-item:last-child {
  margin-bottom: 0;
}

.topics-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
  gap: 16px;
}

.topic-item {
  padding: 16px;
  background: #F7F9FB;
  border-radius: 8px;
  border: 1px solid #E8EAED;
}

.topic-header {
  display: flex;
  align-items: center;
  gap: 10px;
  margin-bottom: 12px;
}

.topic-rank {
  font-weight: 700;
}

.topic-name {
  flex: 1;
  font-weight: 600;
  font-size: 14px;
  color: #303133;
}

.topic-stats {
  display: flex;
  align-items: center;
  gap: 12px;
  margin-bottom: 8px;
  font-size: 13px;
}

.topic-count {
  color: #606266;
}

.topic-percentage {
  color: #409EFF;
  font-weight: 600;
}

.topic-trend {
  margin-left: auto;
}

.clusters-list {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
  gap: 16px;
}

.cluster-card {
  padding: 16px;
  background: #F7F9FB;
  border-radius: 8px;
  border: 1px solid #E8EAED;
}

.cluster-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 12px;
}

.cluster-name {
  display: flex;
  align-items: center;
  gap: 8px;
  font-weight: 600;
  font-size: 15px;
  color: #303133;
}

.cluster-description {
  font-size: 13px;
  color: #606266;
  line-height: 1.6;
  margin-bottom: 12px;
}

.cluster-keywords {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
}

.cluster-keyword {
  font-size: 12px;
}

.insights-list {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.insight-item {
  display: flex;
  align-items: flex-start;
  gap: 10px;
  padding: 12px;
  background: #fdf6ec;
  border-radius: 6px;
  border-left: 3px solid #E6A23C;
  font-size: 14px;
  color: #606266;
  line-height: 1.6;
}

.topics-container {
  flex: 1;
  overflow-y: auto;
  padding: 40px;
}

.topics-summary {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
  gap: 20px;
  margin-bottom: 24px;
}

.summary-item {
  background: linear-gradient(135deg, #409EFF 0%, #66b1ff 100%);
  border-radius: 12px;
  padding: 24px;
  color: #FFFFFF;
  text-align: center;
}

.summary-value {
  font-size: 36px;
  font-weight: 700;
  margin-bottom: 8px;
}

.summary-label {
  font-size: 14px;
  opacity: 0.9;
}

.topic-tree {
  background: #F7F9FB;
  padding: 16px;
  border-radius: 8px;
}

.topic-tree-node {
  display: flex;
  align-items: center;
  gap: 8px;
  flex: 1;
}

.topic-name {
  font-weight: 600;
  color: #303133;
}

.topic-description {
  color: #909399;
  font-size: 13px;
  margin-left: 8px;
}

.topic-details {
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.topic-detail-card {
  background: #F7F9FB;
  border-radius: 8px;
  padding: 16px;
  border: 1px solid #E8EAED;
}

.topic-detail-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 12px;
  cursor: pointer;
  padding: 8px;
  border-radius: 8px;
  transition: background-color 0.2s;
}

.topic-detail-header:hover {
  background-color: #F5F7FA;
}

.topic-detail-name {
  display: flex;
  align-items: center;
  gap: 8px;
  font-weight: 600;
  font-size: 15px;
  color: #303133;
}

.topic-detail-description {
  font-size: 13px;
  color: #606266;
  line-height: 1.6;
  margin-bottom: 16px;
}

.topic-complaints {
  margin-top: 16px;
  padding-top: 16px;
  border-top: 1px solid #E8EAED;
}

.complaints-title {
  font-size: 13px;
  font-weight: 600;
  color: #606266;
  margin-bottom: 12px;
}

.complaints-list {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.complaint-item {
  display: flex;
  flex-direction: column;
  gap: 8px;
  padding: 12px;
  background: #FFFFFF;
  border-radius: 8px;
  border: 1px solid #E8EAED;
  cursor: pointer;
  transition: all 0.2s;
}

.complaint-item:hover {
  border-color: #409EFF;
  box-shadow: 0 2px 8px rgba(64, 158, 255, 0.1);
}

.complaint-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.complaint-meta {
  display: flex;
  align-items: center;
  gap: 12px;
  font-size: 12px;
  color: #606266;
}

.complaint-customer,
.complaint-source {
  display: flex;
  align-items: center;
  gap: 4px;
}

.complaint-tags {
  display: flex;
  gap: 6px;
}

.complaint-content {
  font-size: 13px;
  color: #303133;
  line-height: 1.6;
}

.complaint-footer {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.complaint-keywords {
  display: flex;
  gap: 6px;
  flex-wrap: wrap;
}

.keyword-tag {
  font-size: 11px;
}

.complaint-date {
  font-size: 12px;
  color: #909399;
}
</style>
