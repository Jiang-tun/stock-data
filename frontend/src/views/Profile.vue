<template>
  <div class="profile">
    <!-- 页面标题 -->
    <div class="page-header">
      <h1 class="page-title">个人中心</h1>
      <p class="page-subtitle">管理您的账户和通知设置</p>
    </div>

    <!-- 个人信息卡片 -->
    <div class="profile-card">
      <div class="profile-header">
        <el-avatar size="80" :src="userAvatar" class="avatar" />
        <div class="profile-info">
          <h2 class="username">用户</h2>
          <p class="user-email">user@example.com</p>
          <el-button type="primary" size="small" class="edit-btn">编辑资料</el-button>
        </div>
      </div>
    </div>

    <!-- 定时任务配置 -->
    <div class="scheduler-section">
      <div class="section-header">
        <h2 class="section-title">定时任务配置</h2>
        <p class="section-subtitle">设置自动采集股票数据的时间和参数</p>
      </div>

      <el-card shadow="hover" class="scheduler-card">
        <div class="scheduler-form">
          <el-form :model="schedulerForm" label-width="120px" class="form-wrapper">
            <el-form-item label="启用定时任务">
              <el-switch v-model="schedulerForm.enabled" active-color="#1890ff" @change="handleSchedulerToggle" />
            </el-form-item>

            <el-form-item label="股票市场">
              <el-select v-model="schedulerForm.type" placeholder="选择股票市场" class="custom-select"
                :disabled="!schedulerForm.enabled">
                <el-option label="全部股票" value="all" />
                <el-option label="上证A股" value="hs" />
                <el-option label="深证A股" value="ss" />
                <el-option label="创业板" value="cyb" />
                <el-option label="科创板" value="kcb" />
              </el-select>
            </el-form-item>

            <el-form-item label="采集页数">
              <el-input-number v-model="schedulerForm.pages" :min="1" :max="100" :step="1" placeholder="请输入采集页数"
                class="custom-input" :disabled="!schedulerForm.enabled" />
            </el-form-item>

            <el-form-item label="执行时间">
              <el-time-picker v-model="schedulerForm.executeTime" format="HH:mm" value-format="HH:mm"
                placeholder="选择执行时间" class="custom-input" :disabled="!schedulerForm.enabled" />
            </el-form-item>

            <el-form-item>
              <el-button type="primary" @click="saveSchedulerConfig" :loading="savingScheduler"
                :disabled="!schedulerForm.enabled">
                保存配置
              </el-button>
              <el-button @click="runNow" :loading="runningNow" :disabled="!schedulerForm.enabled">
                立即执行
              </el-button>
            </el-form-item>
          </el-form>
        </div>

        <!-- 任务状态 -->
        <div class="scheduler-status" v-if="schedulerStatus">
          <el-alert :title="schedulerStatusText" :type="schedulerForm.enabled ? 'success' : 'info'" show-icon
            :closable="false" />
        </div>
      </el-card>
    </div>

    <!-- 消息推送设置 -->
    <div class="notification-section">
      <div class="section-header">
        <h2 class="section-title">消息推送设置</h2>
        <p class="section-subtitle">管理您的通知偏好</p>
      </div>

      <div class="notification-settings">
        <el-card shadow="hover" class="settings-card">
          <template #header>
            <div class="card-header">
              <span>通知类型</span>
            </div>
          </template>

          <div class="setting-item">
            <div class="setting-info">
              <h3 class="setting-title">股票价格提醒</h3>
              <p class="setting-desc">当关注的股票价格发生重大变化时通知您</p>
            </div>
            <el-switch v-model="notifications.stockPrice" active-color="#1890ff" />
          </div>

          <div class="setting-item">
            <div class="setting-info">
              <h3 class="setting-title">采集任务完成</h3>
              <p class="setting-desc">当数据采集任务完成时通知您</p>
            </div>
            <el-switch v-model="notifications.collectionComplete" active-color="#1890ff" />
          </div>

          <div class="setting-item">
            <div class="setting-info">
              <h3 class="setting-title">财经新闻推送</h3>
              <p class="setting-desc">推送与您关注的股票相关的财经新闻</p>
            </div>
            <el-switch v-model="notifications.financialNews" active-color="#1890ff" />
          </div>

          <div class="setting-item">
            <div class="setting-info">
              <h3 class="setting-title">AI分析报告</h3>
              <p class="setting-desc">当AI智能体生成新的分析报告时通知您</p>
            </div>
            <el-switch v-model="notifications.aiReport" active-color="#1890ff" />
          </div>

          <div class="setting-item">
            <div class="setting-info">
              <h3 class="setting-title">消息音效</h3>
              <p class="setting-desc">收到消息时播放提示音效</p>
            </div>
            <el-switch v-model="notifications.sound" active-color="#1890ff" />
          </div>
        </el-card>

        <!-- 消息历史 -->
        <div class="message-history">
          <h3 class="history-title">消息历史</h3>
          <el-card shadow="hover" class="messages-card">
            <div class="message-item" v-for="(message, index) in messages" :key="index">
              <div class="message-icon" :class="message.type">
                {{ message.icon }}
              </div>
              <div class="message-content">
                <div class="message-header">
                  <span class="message-title">{{ message.title }}</span>
                  <span class="message-time">{{ message.time }}</span>
                </div>
                <p class="message-desc">{{ message.description }}</p>
              </div>
              <el-button size="small" type="text" @click="markAsRead(message.id)">已读</el-button>
            </div>

            <div v-if="messages.length === 0" class="empty-messages">
              <el-empty description="暂无消息" />
            </div>
          </el-card>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'

// 用户信息
const userAvatar = 'https://randomuser.me/api/portraits/men/32.jpg'

// 定时任务表单
const schedulerForm = ref({
  enabled: false,
  type: 'all',
  pages: 1,
  executeTime: '09:30'
})

// 定时任务状态
const schedulerStatus = ref(false)
const schedulerStatusText = ref('')
const savingScheduler = ref(false)
const runningNow = ref(false)

// 通知设置
const notifications = ref({
  stockPrice: true,
  collectionComplete: true,
  financialNews: false,
  aiReport: true,
  sound: true
})

// 消息历史
const messages = ref([
  {
    id: 1,
    title: '采集任务完成',
    description: '浦发银行（600000）的历史K线数据采集已完成',
    time: '2023-07-21 15:30:00',
    type: 'success',
    icon: '✅'
  },
  {
    id: 2,
    title: '股票价格提醒',
    description: '贵州茅台（600519）股价上涨超过5%',
    time: '2023-07-21 14:15:00',
    type: 'warning',
    icon: '📈'
  },
  {
    id: 3,
    title: '财经新闻',
    description: '央行发布最新货币政策，对银行业影响分析',
    time: '2023-07-21 10:00:00',
    type: 'info',
    icon: '📰'
  }
])

// 获取定时任务状态
const fetchSchedulerStatus = async () => {
  try {
    const response = await fetch('/api/scheduler/status')
    const data = await response.json()
    if (data.code === 200) {
      const config = data.data.config
      schedulerForm.value = {
        enabled: config.enabled,
        type: config.type,
        pages: config.pages,
        executeTime: `${String(config.hour).padStart(2, '0')}:${String(config.minute).padStart(2, '0')}`
      }
      schedulerStatus.value = data.data.running
      schedulerStatusText.value = data.data.job_exists
        ? `调度器运行中，下次执行时间: ${data.data.next_run_time}`
        : '调度器已停止'
    }
  } catch (error) {
    console.error('获取定时任务状态失败:', error)
  }
}

// 保存定时任务配置
const saveSchedulerConfig = async () => {
  savingScheduler.value = true
  try {
    const [hour, minute] = schedulerForm.value.executeTime.split(':').map(Number)
    const response = await fetch('/api/scheduler/config', {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json'
      },
      body: JSON.stringify({
        enabled: schedulerForm.value.enabled,
        type: schedulerForm.value.type,
        pages: schedulerForm.value.pages,
        hour: hour,
        minute: minute,
        interval_hours: 2
      })
    })
    const data = await response.json()
    if (data.code === 200) {
      ElMessage.success(data.msg)
      fetchSchedulerStatus()
    } else {
      ElMessage.error(data.msg)
    }
  } catch (error) {
    ElMessage.error('保存配置失败')
    console.error('保存配置失败:', error)
  } finally {
    savingScheduler.value = false
  }
}

// 切换定时任务开关
const handleSchedulerToggle = (enabled) => {
  if (enabled) {
    saveSchedulerConfig()
  } else {
    saveSchedulerConfig()
  }
}

// 立即执行
const runNow = async () => {
  runningNow.value = true
  try {
    const response = await fetch('/api/scheduler/run', {
      method: 'POST'
    })
    const data = await response.json()
    if (data.code === 200) {
      ElMessage.success(data.msg)
    } else {
      ElMessage.error(data.msg)
    }
  } catch (error) {
    ElMessage.error('执行失败')
    console.error('执行失败:', error)
  } finally {
    runningNow.value = false
  }
}

// 播放音效
const playSound = () => {
  if (notifications.value.sound) {
    try {
      const audio = new Audio('/audio.MP3')
      audio.play().catch(error => {
        console.log('播放音效失败:', error.message)
      })
    } catch (error) {
      console.log('创建音频对象失败:', error.message)
    }
  }
}

// 标记为已读
const markAsRead = (id) => {
  console.log('标记为已读:', id)
  playSound()
}

// 页面加载时获取状态
onMounted(() => {
  fetchSchedulerStatus()
})
</script>

<style scoped>
.profile {
  width: 100%;
  padding: 24px;
  min-height: calc(100vh - 64px);
  background: transparent;
}

.page-header {
  margin-bottom: 24px;
}

.page-title {
  font-size: 24px;
  font-weight: 600;
  margin-bottom: 8px;
  color: #ffffff;
}

.page-subtitle {
  font-size: 14px;
  color: rgba(255, 255, 255, 0.7);
  margin: 0;
}

.profile-card {
  background: rgba(255, 255, 255, 0.08);
  backdrop-filter: blur(20px);
  -webkit-backdrop-filter: blur(20px);
  border: 1px solid rgba(255, 255, 255, 0.1);
  border-radius: 16px;
  padding: 24px;
  margin-bottom: 24px;
}

.profile-header {
  display: flex;
  align-items: center;
  gap: 20px;
}

.avatar {
  border: 2px solid rgba(79, 172, 254, 0.5);
}

.profile-info {
  flex: 1;
}

.username {
  font-size: 20px;
  font-weight: 600;
  margin: 0 0 6px 0;
  color: #ffffff;
}

.user-email {
  font-size: 14px;
  color: rgba(255, 255, 255, 0.7);
  margin: 0 0 12px 0;
}

.edit-btn {
  border-radius: 8px;
  background: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%) !important;
  border: none !important;
  color: #ffffff;
  font-weight: 600;
}

.edit-btn:hover {
  opacity: 0.9;
  transform: translateY(-1px);
}

/* 定时任务配置 */
.scheduler-section {
  background: rgba(255, 255, 255, 0.08);
  backdrop-filter: blur(20px);
  -webkit-backdrop-filter: blur(20px);
  border: 1px solid rgba(255, 255, 255, 0.1);
  border-radius: 16px;
  padding: 24px;
  margin-bottom: 24px;
}

.section-header {
  margin-bottom: 20px;
}

.section-title {
  font-size: 18px;
  font-weight: 600;
  margin-bottom: 4px;
  color: #ffffff;
}

.section-subtitle {
  font-size: 14px;
  color: rgba(255, 255, 255, 0.7);
  margin: 0;
}

:deep(.el-card) {
  background: rgba(30, 30, 60, 0.8) !important;
  backdrop-filter: blur(20px);
  -webkit-backdrop-filter: blur(20px);
  border: 1px solid rgba(255, 255, 255, 0.1) !important;
  border-radius: 16px;
  box-shadow: none;
}

:deep(.el-card__body) {
  background: transparent !important;
}

:deep(.el-card__header) {
  background: rgba(79, 172, 254, 0.1) !important;
  border-bottom: 1px solid rgba(255, 255, 255, 0.1) !important;
  color: #ffffff !important;
}

.scheduler-card :deep(.el-card__body) {
  background: transparent !important;
}

.settings-card :deep(.el-card__body) {
  background: transparent !important;
}

:deep(.el-form-item__label) {
  color: rgba(255, 255, 255, 0.9);
}

:deep(.el-input__wrapper) {
  background: rgba(255, 255, 255, 0.1);
  border: 1px solid rgba(255, 255, 255, 0.2);
  box-shadow: none;
}

:deep(.el-input__inner) {
  color: #ffffff;
}

:deep(.el-input__inner::placeholder) {
  color: rgba(255, 255, 255, 0.5);
}

:deep(.el-select .el-input__wrapper) {
  background: rgba(255, 255, 255, 0.1);
}

:deep(.el-select-dropdown) {
  background: rgba(30, 30, 60, 0.95);
  border: 1px solid rgba(255, 255, 255, 0.1);
}

:deep(.el-select-dropdown__item) {
  color: rgba(255, 255, 255, 0.9);
}

:deep(.el-select-dropdown__item.hover),
:deep(.el-select-dropdown__item:hover) {
  background: rgba(79, 172, 254, 0.2);
}

:deep(.el-button--primary) {
  background: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%) !important;
  border: none !important;
  color: #ffffff;
  font-weight: 600;
}

:deep(.el-button--primary:hover) {
  opacity: 0.9;
  transform: translateY(-1px);
}

:deep(.el-button) {
  background: rgba(255, 255, 255, 0.1);
  border: 1px solid rgba(255, 255, 255, 0.2);
  color: rgba(255, 255, 255, 0.9);
}

:deep(.el-button:hover) {
  background: rgba(255, 255, 255, 0.15);
  border-color: rgba(79, 172, 254, 0.5);
  color: #4facfe;
}

:deep(.el-switch.is-checked .el-switch__core) {
  background: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%);
  border-color: #4facfe;
}

.scheduler-card {
  border-radius: 16px;
}

.scheduler-form {
  padding: 10px 0;
}

.form-wrapper {
  max-width: 600px;
}

.custom-select {
  width: 100%;
}

.custom-input {
  width: 100%;
}

.scheduler-status {
  margin-top: 20px;
}

:deep(.el-alert) {
  background: rgba(255, 255, 255, 0.1);
  border: 1px solid rgba(255, 255, 255, 0.1);
  border-radius: 12px;
}

:deep(.el-alert__title) {
  color: rgba(255, 255, 255, 0.9);
}

/* 消息推送设置 */
.notification-section {
  background: rgba(255, 255, 255, 0.08);
  backdrop-filter: blur(20px);
  -webkit-backdrop-filter: blur(20px);
  border: 1px solid rgba(255, 255, 255, 0.1);
  border-radius: 16px;
  padding: 24px;
}

.settings-card {
  margin-bottom: 24px;
  border-radius: 16px;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  color: #ffffff;
}

.setting-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 12px 0;
  border-bottom: 1px solid rgba(255, 255, 255, 0.1);
}

.setting-item:last-child {
  border-bottom: none;
}

.setting-info {
  flex: 1;
}

.setting-title {
  font-size: 14px;
  font-weight: 500;
  margin: 0 0 4px 0;
  color: #ffffff;
}

.setting-desc {
  font-size: 12px;
  color: rgba(255, 255, 255, 0.7);
  margin: 0;
}

.message-history {
  margin-top: 24px;
}

.history-title {
  font-size: 16px;
  font-weight: 600;
  margin: 0 0 12px 0;
  color: #ffffff;
}

.messages-card {
  border-radius: 16px;
}

.message-item {
  display: flex;
  align-items: flex-start;
  gap: 12px;
  padding: 12px 0;
  border-bottom: 1px solid rgba(255, 255, 255, 0.1);
}

.message-item:last-child {
  border-bottom: none;
}

.message-icon {
  width: 32px;
  height: 32px;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 16px;
  flex-shrink: 0;
}

.message-icon.success {
  background: rgba(103, 194, 58, 0.2);
  color: #67c23a;
}

.message-icon.warning {
  background: rgba(230, 162, 60, 0.2);
  color: #e6a23c;
}

.message-icon.info {
  background: rgba(79, 172, 254, 0.2);
  color: #4facfe;
}

.message-content {
  flex: 1;
}

.message-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 4px;
}

.message-title {
  font-size: 14px;
  font-weight: 500;
  color: #ffffff;
}

.message-time {
  font-size: 12px;
  color: rgba(255, 255, 255, 0.5);
}

.message-desc {
  font-size: 13px;
  color: rgba(255, 255, 255, 0.7);
  margin: 0;
  line-height: 1.4;
}

.empty-messages {
  padding: 32px 0;
}

:deep(.el-empty__description) {
  color: rgba(255, 255, 255, 0.7);
}

@media (max-width: 768px) {
  .page-title {
    font-size: 20px;
  }

  .profile-card {
    padding: 20px;
  }

  .profile-header {
    flex-direction: column;
    text-align: center;
    gap: 12px;
  }

  .notification-section {
    padding: 20px;
  }

  .setting-item {
    flex-direction: column;
    align-items: flex-start;
    gap: 8px;
  }

  .message-item {
    flex-direction: column;
    align-items: flex-start;
    gap: 8px;
  }

  .message-header {
    flex-direction: column;
    align-items: flex-start;
    gap: 4px;
  }

  .scheduler-section {
    padding: 20px;
  }
}
</style>
