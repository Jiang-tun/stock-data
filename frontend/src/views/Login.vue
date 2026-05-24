<template>
  <div class="login-page">
    <div class="background">
      <div class="particles">
        <div v-for="i in 20" :key="i" class="particle" :style="getParticleStyle(i)"></div>
      </div>
      <div class="grid-lines"></div>
    </div>

    <div class="login-container">
      <div class="login-card">
        <div class="card-header">
          <div class="logo">
            <span class="logo-icon">📈</span>
            <span class="logo-text">股票数据分析系统</span>
          </div>
          <p class="subtitle">智能 · 高效 · 专业</p>
        </div>

        <el-form
          ref="loginFormRef"
          :model="loginForm"
          :rules="rules"
          class="login-form"
          @submit.prevent="handleLogin"
        >
          <el-form-item prop="username">
            <div class="input-wrapper">
              <span class="input-icon">👤</span>
              <el-input
                v-model="loginForm.username"
                placeholder="请输入用户名"
                size="large"
                :prefix-icon="User"
              />
            </div>
          </el-form-item>

          <el-form-item prop="password">
            <div class="input-wrapper">
              <span class="input-icon">🔒</span>
              <el-input
                v-model="loginForm.password"
                type="password"
                placeholder="请输入密码"
                size="large"
                show-password
                :prefix-icon="Lock"
                @keyup.enter="handleLogin"
              />
            </div>
          </el-form-item>

          <el-form-item>
            <el-checkbox v-model="rememberMe">记住我</el-checkbox>
          </el-form-item>

          <el-form-item>
            <el-button
              type="primary"
              size="large"
              :loading="loading"
              class="login-button"
              @click="handleLogin"
            >
              {{ loading ? '登录中...' : '登 录' }}
            </el-button>
          </el-form-item>
        </el-form>

        <div class="card-footer">
          <span class="copyright">© 2024 股票数据分析系统</span>
        </div>
      </div>

      <div class="decoration">
        <div class="chart-mock">
          <div class="mock-line line1"></div>
          <div class="mock-line line2"></div>
          <div class="mock-line line3"></div>
          <div class="mock-bar"></div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { User, Lock } from '@element-plus/icons-vue'

const router = useRouter()
const loginFormRef = ref(null)
const loading = ref(false)
const rememberMe = ref(false)

const loginForm = reactive({
  username: '',
  password: ''
})

const rules = {
  username: [
    { required: true, message: '请输入用户名', trigger: 'blur' }
  ],
  password: [
    { required: true, message: '请输入密码', trigger: 'blur' }
  ]
}

const getParticleStyle = (index) => {
  const size = Math.random() * 6 + 2
  const delay = Math.random() * 5
  const duration = Math.random() * 10 + 10
  const left = Math.random() * 100

  return {
    width: `${size}px`,
    height: `${size}px`,
    left: `${left}%`,
    animationDelay: `${delay}s`,
    animationDuration: `${duration}s`
  }
}

const handleLogin = async () => {
  if (!loginFormRef.value) return

  await loginFormRef.value.validate(async (valid) => {
    if (!valid) return

    loading.value = true

    try {
      const response = await fetch('/api/user/login', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json'
        },
        body: JSON.stringify({
          username: loginForm.username,
          password: loginForm.password
        })
      })

      const data = await response.json()

      if (data.code === 200) {
        localStorage.setItem('isLoggedIn', 'true')
        localStorage.setItem('username', data.data.username)
        localStorage.setItem('nickname', data.data.nickname)

        ElMessage.success({
          message: '登录成功，欢迎回来！',
          duration: 1500
        })

        router.push('/')
      } else {
        ElMessage.error({
          message: data.msg || '用户名或密码错误',
          duration: 2000
        })
      }
    } catch (error) {
      console.error('登录失败:', error)
      ElMessage.error({
        message: '登录失败，请检查网络连接',
        duration: 2000
      })
    } finally {
      loading.value = false
    }
  })
}
</script>

<style scoped>
.login-page {
  min-height: 100vh;
  display: flex;
  align-items: center;
  justify-content: center;
  background: linear-gradient(135deg, #0c0c1e 0%, #1a1a3e 50%, #0d0d2b 100%);
  position: relative;
  overflow: hidden;
}

.background {
  position: absolute;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  pointer-events: none;
}

.particles {
  position: absolute;
  width: 100%;
  height: 100%;
}

.particle {
  position: absolute;
  background: rgba(79, 172, 254, 0.6);
  border-radius: 50%;
  animation: float linear infinite;
}

@keyframes float {
  0% {
    transform: translateY(100vh) scale(0);
    opacity: 0;
  }
  10% {
    opacity: 1;
  }
  90% {
    opacity: 1;
  }
  100% {
    transform: translateY(-10vh) scale(1);
    opacity: 0;
  }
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

.login-container {
  display: flex;
  align-items: center;
  gap: 80px;
  z-index: 10;
  padding: 20px;
}

.login-card {
  width: 400px;
  padding: 48px 40px;
  background: rgba(255, 255, 255, 0.08);
  backdrop-filter: blur(20px);
  -webkit-backdrop-filter: blur(20px);
  border-radius: 24px;
  border: 1px solid rgba(255, 255, 255, 0.12);
  box-shadow:
    0 25px 50px rgba(0, 0, 0, 0.3),
    inset 0 1px 1px rgba(255, 255, 255, 0.1);
}

.card-header {
  text-align: center;
  margin-bottom: 40px;
}

.logo {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 12px;
  margin-bottom: 12px;
}

.logo-icon {
  font-size: 36px;
}

.logo-text {
  font-size: 24px;
  font-weight: 700;
  color: #ffffff;
  letter-spacing: 2px;
}

.subtitle {
  font-size: 14px;
  color: rgba(255, 255, 255, 0.5);
  letter-spacing: 8px;
  margin-top: 8px;
}

.login-form {
  margin-top: 20px;
}

.input-wrapper {
  position: relative;
  width: 100%;
}

.input-icon {
  position: absolute;
  left: 16px;
  top: 50%;
  transform: translateY(-50%);
  font-size: 18px;
  z-index: 1;
  pointer-events: none;
}

.login-form :deep(.el-input__wrapper) {
  padding-left: 48px;
  background: rgba(255, 255, 255, 0.06) !important;
  border: 1px solid rgba(255, 255, 255, 0.1);
  border-radius: 12px;
  box-shadow: none !important;
  transition: all 0.3s ease;
}

.login-form :deep(.el-input__wrapper:hover) {
  border-color: rgba(79, 172, 254, 0.5);
}

.login-form :deep(.el-input__wrapper.is-focus) {
  border-color: #4facfe !important;
  background: rgba(79, 172, 254, 0.1) !important;
}

.login-form :deep(.el-input__inner) {
  color: #ffffff;
  font-size: 15px;
}

.login-form :deep(.el-input__inner::placeholder) {
  color: rgba(255, 255, 255, 0.4);
}

.login-form :deep(.el-checkbox__label) {
  color: rgba(255, 255, 255, 0.6);
}

.login-form :deep(.el-checkbox__input.is-checked .el-checkbox__inner) {
  background-color: #4facfe;
  border-color: #4facfe;
}

.login-button {
  width: 100%;
  height: 52px;
  font-size: 18px;
  font-weight: 600;
  letter-spacing: 4px;
  background: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%) !important;
  border: none;
  border-radius: 12px;
  color: #ffffff;
  cursor: pointer;
  transition: all 0.3s ease;
  box-shadow: 0 8px 25px rgba(79, 172, 254, 0.35);
}

.login-button:hover {
  transform: translateY(-2px);
  box-shadow: 0 12px 35px rgba(79, 172, 254, 0.5);
}

.login-button:active {
  transform: translateY(0);
}

.card-footer {
  text-align: center;
  margin-top: 32px;
  padding-top: 24px;
  border-top: 1px solid rgba(255, 255, 255, 0.08);
}

.copyright {
  font-size: 12px;
  color: rgba(255, 255, 255, 0.3);
}

.decoration {
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.chart-mock {
  width: 280px;
  height: 180px;
  background: rgba(255, 255, 255, 0.05);
  border-radius: 16px;
  border: 1px solid rgba(255, 255, 255, 0.08);
  padding: 24px;
  position: relative;
  overflow: hidden;
}

.mock-line {
  position: absolute;
  height: 2px;
  border-radius: 2px;
  animation: growWidth 2s ease-out forwards;
}

.line1 {
  width: 60%;
  background: linear-gradient(90deg, #4facfe, #00f2fe);
  top: 30%;
  left: 10%;
  animation-delay: 0.5s;
}

.line2 {
  width: 45%;
  background: linear-gradient(90deg, #667eea, #764ba2);
  top: 45%;
  left: 15%;
  animation-delay: 0.8s;
}

.line3 {
  width: 75%;
  background: linear-gradient(90deg, #f093fb, #f5576c);
  top: 60%;
  left: 8%;
  animation-delay: 1.1s;
}

.mock-bar {
  position: absolute;
  bottom: 20%;
  right: 15%;
  width: 50px;
  height: 80px;
  background: linear-gradient(180deg, rgba(79, 172, 254, 0.6), rgba(79, 172, 254, 0.1));
  border-radius: 8px 8px 0 0;
  animation: growHeight 1.5s ease-out forwards;
  animation-delay: 0.3s;
  transform-origin: bottom;
  transform: scaleY(0);
}

@keyframes growWidth {
  from {
    width: 0;
    opacity: 0;
  }
  to {
    opacity: 1;
  }
}

@keyframes growHeight {
  from {
    transform: scaleY(0);
    opacity: 0;
  }
  to {
    transform: scaleY(1);
    opacity: 1;
  }
}

@media (max-width: 900px) {
  .decoration {
    display: none;
  }

  .login-card {
    width: 380px;
    padding: 40px 32px;
  }
}

@media (max-width: 480px) {
  .login-card {
    width: 100%;
    max-width: 340px;
    padding: 32px 24px;
  }

  .logo-text {
    font-size: 20px;
  }
}
</style>
