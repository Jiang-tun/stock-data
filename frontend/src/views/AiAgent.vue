<template>
  <div class="ai-agent">
    <!-- 页面标题 -->
    <h1 class="page-title">AI智能体</h1>

    <!-- 智能体功能说明 -->
    <div class="agent-info">
      <el-card shadow="hover">
        <template #header>
          <div class="card-header">
            <span>智能体功能</span>
          </div>
        </template>
        <div class="info-content">
          <p>本AI智能体基于千问接口，可帮助您分析股票数据、预测市场趋势、解读财经新闻等。</p>
          <div class="feature-list">
            <div class="feature-item">
              <span class="feature-icon">📊</span>
              <span class="feature-text">股票数据分析</span>
            </div>
            <div class="feature-item">
              <span class="feature-icon">📈</span>
              <span class="feature-text">市场趋势预测</span>
            </div>
            <div class="feature-item">
              <span class="feature-icon">📰</span>
              <span class="feature-text">财经新闻解读</span>
            </div>
            <div class="feature-item">
              <span class="feature-icon">💡</span>
              <span class="feature-text">投资建议生成</span>
            </div>
          </div>
        </div>
      </el-card>
    </div>

    <!-- 对话区域 -->
    <div class="chat-area">
      <!-- 聊天记录 -->
      <div class="chat-history" ref="chatHistory">
        <div :class="['message-wrapper', msg.sender === '用户' ? 'user-message-wrapper' : 'ai-message-wrapper']"
          v-for="(msg, index) in messages" :key="index">
          <div :class="['message', msg.sender === '用户' ? 'user-message' : 'ai-message']">
            <div class="message-header">
              <span class="message-sender">{{ msg.sender }}</span>
              <span class="message-time">{{ msg.time }}</span>
            </div>
            <div class="message-content">{{ msg.content }}</div>
          </div>
        </div>
        <div class="message-wrapper ai-message-wrapper" v-if="isLoading">
          <div class="message loading">
            <div class="message-header">
              <span class="message-sender">AI智能体</span>
              <span class="message-time">{{ new Date().toLocaleTimeString() }}</span>
            </div>
            <div class="message-content">
              <el-icon class="is-loading"><i class="el-icon-loading"></i></el-icon>
              <span>正在思考中...</span>
            </div>
          </div>
        </div>
      </div>

      <!-- 输入区域 -->
      <div class="chat-input">
        <el-input v-model="inputMessage" placeholder="输入您的问题，例如：分析一下浦发银行的走势" @keyup.enter="sendMessage" type="textarea"
          :rows="3" />
        <div class="input-actions">
          <el-button type="primary" @click="sendMessage" :loading="isLoading">发送</el-button>
          <el-button @click="clearChat">清空</el-button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, nextTick } from 'vue'

// 聊天记录
const messages = ref([
  {
    sender: 'AI智能体',
    content: '您好！我是股票分析智能体，可以帮您分析股票数据、预测市场趋势、解读财经新闻等。请问有什么可以帮助您的？',
    time: new Date().toLocaleTimeString()
  }
])

// 输入消息
const inputMessage = ref('')

// 加载状态
const isLoading = ref(false)

// 聊天历史引用
const chatHistory = ref(null)

// 发送消息
const sendMessage = async () => {
  if (!inputMessage.value.trim()) return

  // 添加用户消息
  messages.value.push({
    sender: '用户',
    content: inputMessage.value,
    time: new Date().toLocaleTimeString()
  })

  // 清空输入框
  const message = inputMessage.value
  inputMessage.value = ''

  // 滚动到底部
  scrollToBottom()

  // 调用API
  isLoading.value = true

  try {
    const response = await fetch('/api/ai/chat', {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json'
      },
      body: JSON.stringify({ question: message })
    })

    const data = await response.json()

    if (data.code === 200) {
      // 添加AI回复
      messages.value.push({
        sender: 'AI智能体',
        content: data.data.response,
        time: new Date().toLocaleTimeString()
      })
    } else {
      // 添加错误回复
      messages.value.push({
        sender: 'AI智能体',
        content: '抱歉，我暂时无法回答您的问题，请稍后再试。',
        time: new Date().toLocaleTimeString()
      })
    }
  } catch (error) {
    console.error('API调用失败:', error)
    // 添加错误回复
    messages.value.push({
      sender: 'AI智能体',
      content: '抱歉，系统出现错误，请稍后再试。',
      time: new Date().toLocaleTimeString()
    })
  } finally {
    isLoading.value = false
    // 滚动到底部
    scrollToBottom()
  }
}

// 清空聊天
const clearChat = () => {
  messages.value = [
    {
      sender: 'AI智能体',
      content: '您好！我是股票分析智能体，可以帮您分析股票数据、预测市场趋势、解读财经新闻等。请问有什么可以帮助您的？',
      time: new Date().toLocaleTimeString()
    }
  ]
}

// 滚动到底部
const scrollToBottom = () => {
  nextTick(() => {
    if (chatHistory.value) {
      chatHistory.value.scrollTop = chatHistory.value.scrollHeight
    }
  })
}
</script>

<style scoped>
.ai-agent {
  width: 100%;
}

.page-title {
  font-size: 24px;
  font-weight: 600;
  margin-bottom: 20px;
  color: #ffffff;
}

.agent-info {
  margin-bottom: 24px;
}

:deep(.el-card) {
  background: rgba(255, 255, 255, 0.08);
  backdrop-filter: blur(20px);
  -webkit-backdrop-filter: blur(20px);
  border: 1px solid rgba(255, 255, 255, 0.1);
  border-radius: 16px;
}

:deep(.el-card__header) {
  background: rgba(79, 172, 254, 0.1);
  border-bottom: 1px solid rgba(255, 255, 255, 0.1);
  color: #ffffff;
}

:deep(.el-card__body) {
  color: rgba(255, 255, 255, 0.8);
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.info-content {
  line-height: 1.6;
}

.feature-list {
  display: flex;
  flex-wrap: wrap;
  gap: 12px;
  margin-top: 12px;
}

.feature-item {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 6px 12px;
  background-color: rgba(255, 255, 255, 0.05);
  border: 1px solid rgba(255, 255, 255, 0.1);
  border-radius: 16px;
  font-size: 14px;
  color: rgba(255, 255, 255, 0.8);
}

.feature-icon {
  font-size: 16px;
}

.chat-area {
  background: rgba(255, 255, 255, 0.08);
  backdrop-filter: blur(20px);
  -webkit-backdrop-filter: blur(20px);
  border: 1px solid rgba(255, 255, 255, 0.1);
  border-radius: 16px;
  overflow: hidden;
}

.chat-history {
  height: 450px;
  overflow-y: auto;
  padding: 16px;
  border-bottom: 1px solid rgba(255, 255, 255, 0.1);
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.message-wrapper {
  display: flex;
  width: 100%;
}

.ai-message-wrapper {
  justify-content: flex-start;
}

.user-message-wrapper {
  justify-content: flex-end;
}

.message {
  max-width: 80%;
}

.ai-message {
  align-self: flex-start;
}

.user-message {
  align-self: flex-end;
}

.message-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 6px;
  font-size: 12px;
  color: rgba(255, 255, 255, 0.4);
}

.ai-message .message-header {
  flex-direction: row;
}

.user-message .message-header {
  flex-direction: row-reverse;
}

.message-sender {
  font-weight: 500;
  color: rgba(255, 255, 255, 0.7);
}

.message-content {
  padding: 10px 14px;
  border-radius: 6px;
  background-color: rgba(255, 255, 255, 0.05);
  line-height: 1.5;
  color: rgba(255, 255, 255, 0.9);
}

.user-message .message-content {
  background: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%);
  color: #ffffff;
  border-radius: 6px;
}

.loading .message-content {
  display: flex;
  align-items: center;
  gap: 8px;
}

.loading .message-header {
  flex-direction: row;
}

.chat-input {
  padding: 16px;
}

:deep(.el-textarea__inner) {
  background: rgba(255, 255, 255, 0.06) !important;
  border: 1px solid rgba(255, 255, 255, 0.1) !important;
  color: #ffffff !important;
}

:deep(.el-textarea__inner::placeholder) {
  color: rgba(255, 255, 255, 0.3) !important;
}

:deep(.el-button--primary) {
  background: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%) !important;
  border: none !important;
}

.input-actions {
  display: flex;
  justify-content: flex-end;
  gap: 8px;
  margin-top: 8px;
}

@media (max-width: 768px) {
  .feature-list {
    flex-direction: column;
  }

  .feature-item {
    width: 100%;
  }

  .chat-history {
    height: 400px;
  }

  .message {
    max-width: 90%;
  }
}
</style>