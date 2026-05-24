<template>
  <div class="app-container">
    <div class="background">
      <div class="grid-lines"></div>
    </div>

    <header class="app-header">
      <div class="logo" @click="router.push('/')">
        <span class="logo-icon">📈</span>
        <span class="logo-text">股票数据系统</span>
      </div>
      <nav class="nav-menu">
        <router-link to="/" class="nav-item">
          <span class="nav-icon">📊</span>
          <span class="nav-text">数据仪表盘</span>
        </router-link>
        <router-link to="/stock-list" class="nav-item">
          <span class="nav-icon">📋</span>
          <span class="nav-text">股票列表</span>
        </router-link>
        <router-link to="/analysis" class="nav-item">
          <span class="nav-icon">📈</span>
          <span class="nav-text">数据分析</span>
        </router-link>
        <router-link to="/ai-agent" class="nav-item">
          <span class="nav-icon">🤖</span>
          <span class="nav-text">AI智能体</span>
        </router-link>
      </nav>
      <div class="header-actions">
        <el-dropdown trigger="click">
          <div class="user-menu">
            <el-avatar size="small" :src="userAvatar"></el-avatar>
            <span class="user-name">{{ username }}</span>
          </div>
          <template #dropdown>
            <el-dropdown-menu>
              <el-dropdown-item @click="navigateToProfile">个人中心</el-dropdown-item>
              <el-dropdown-item divided @click="handleLogout">退出登录</el-dropdown-item>
            </el-dropdown-menu>
          </template>
        </el-dropdown>
      </div>
    </header>

    <main class="app-main">
      <router-view v-slot="{ Component }">
        <transition name="fade" mode="out-in">
          <component :is="Component" />
        </transition>
      </router-view>
    </main>
  </div>
</template>

<script setup>
import { ref, watch } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'

const router = useRouter()
const userAvatar = 'https://randomuser.me/api/portraits/men/32.jpg'

const username = ref(localStorage.getItem('username') || '用户')

watch(() => localStorage.getItem('username'), (newVal) => {
  username.value = newVal || '用户'
})

const navigateToProfile = () => {
  router.push('/profile')
}

const handleLogout = () => {
  ElMessageBox.confirm('确定要退出登录吗？', '提示', {
    confirmButtonText: '确定',
    cancelButtonText: '取消',
    type: 'warning'
  }).then(() => {
    localStorage.removeItem('isLoggedIn')
    localStorage.removeItem('username')
    ElMessage.success('已退出登录')
    router.push('/login')
  }).catch(() => {})
}
</script>

<style scoped>
.app-container {
  min-height: 100vh;
  background: linear-gradient(135deg, #0c0c1e 0%, #1a1a3e 50%, #0d0d2b 100%);
  position: relative;
}

.background {
  position: fixed;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  pointer-events: none;
  z-index: 0;
}

.grid-lines {
  position: absolute;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  background-image:
    linear-gradient(rgba(79, 172, 254, 0.03) 1px, transparent 1px),
    linear-gradient(90deg, rgba(79, 172, 254, 0.03) 1px, transparent 1px);
  background-size: 50px 50px;
}

.app-header {
  background: rgba(255, 255, 255, 0.05);
  backdrop-filter: blur(20px);
  -webkit-backdrop-filter: blur(20px);
  border-bottom: 1px solid rgba(255, 255, 255, 0.1);
  padding: 0 30px;
  display: flex;
  align-items: center;
  justify-content: space-between;
  height: 64px;
  position: sticky;
  top: 0;
  z-index: 100;
}

.logo {
  display: flex;
  align-items: center;
  gap: 12px;
  cursor: pointer;
}

.logo-icon {
  font-size: 24px;
}

.logo-text {
  font-size: 18px;
  font-weight: 600;
  color: #ffffff;
}

.nav-menu {
  display: flex;
  gap: 4px;
}

.nav-item {
  text-decoration: none;
  color: rgba(255, 255, 255, 0.6);
  font-size: 14px;
  font-weight: 500;
  padding: 8px 16px;
  border-radius: 8px;
  display: flex;
  align-items: center;
  gap: 6px;
  transition: all 0.3s ease;
}

.nav-item:hover {
  color: #4facfe;
  background-color: rgba(79, 172, 254, 0.1);
}

.nav-item.router-link-active {
  color: #4facfe;
  background-color: rgba(79, 172, 254, 0.15);
  font-weight: 600;
}

.nav-icon {
  font-size: 16px;
}

.header-actions {
  display: flex;
  align-items: center;
  gap: 16px;
}

.user-menu {
  display: flex;
  align-items: center;
  gap: 8px;
  cursor: pointer;
  padding: 6px 12px;
  border-radius: 8px;
  transition: all 0.3s ease;
  background: rgba(255, 255, 255, 0.05);
}

.user-menu:hover {
  background-color: rgba(79, 172, 254, 0.1);
}

.user-name {
  font-size: 14px;
  font-weight: 500;
  color: #ffffff;
}

:deep(.el-dropdown .el-dropdown-menu) {
  background: rgba(30, 30, 60, 0.98) !important;
  border: 1px solid rgba(255, 255, 255, 0.1) !important;
  backdrop-filter: blur(20px);
  -webkit-backdrop-filter: blur(20px);
}

:deep(.el-dropdown .el-dropdown-menu__item) {
  color: rgba(255, 255, 255, 0.9) !important;
  background: rgba(30, 30, 60, 0.98) !important;
}

:deep(.el-dropdown .el-dropdown-menu__item:hover) {
  background-color: rgba(79, 172, 254, 0.2) !important;
  color: #4facfe !important;
}

:deep(.el-dropdown .el-dropdown-menu__item--divided) {
  border-color: rgba(255, 255, 255, 0.1) !important;
  background: rgba(30, 30, 60, 0.98) !important;
}

.app-main {
  padding: 24px;
  max-width: 1400px;
  margin: 0 auto;
  width: 100%;
  position: relative;
  z-index: 1;
}

.fade-enter-active,
.fade-leave-active {
  transition: opacity 0.3s ease;
}

.fade-enter-from,
.fade-leave-to {
  opacity: 0;
}

@media (max-width: 768px) {
  .app-header {
    padding: 0 20px;
  }

  .nav-text {
    display: none;
  }

  .nav-item {
    padding: 10px;
    border-radius: 50%;
  }

  .logo-text {
    font-size: 16px;
  }

  .user-name {
    display: none;
  }

  .app-main {
    padding: 20px;
  }
}
</style>
