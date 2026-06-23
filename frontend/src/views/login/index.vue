<template>
  <div class="login-container">
    <div class="login-box">
      <div class="login-header">
        <h1>{{ appTitle }}</h1>
        <p class="subtitle">微信智能客服系统</p>
      </div>
      
      <div class="login-body">
        <el-form
          ref="loginFormRef"
          :model="loginForm"
          :rules="loginRules"
          class="login-form"
          @keyup.enter="handleLogin"
        >
          <el-form-item prop="username">
            <el-input
              v-model="loginForm.username"
              placeholder="请输入用户名"
              size="large"
              :prefix-icon="User"
            />
          </el-form-item>
          
          <el-form-item prop="password">
            <el-input
              v-model="loginForm.password"
              type="password"
              placeholder="请输入密码"
              size="large"
              :prefix-icon="Lock"
              show-password
            />
          </el-form-item>
          
          <el-form-item prop="captcha">
            <div class="captcha-wrapper">
              <el-input
                v-model="loginForm.captcha"
                placeholder="请输入验证码"
                size="large"
                :prefix-icon="Key"
                class="captcha-input"
              />
              <div class="captcha-image" @click="refreshCaptcha">
                <img v-if="captchaImage" :src="captchaImage" alt="验证码">
                <div v-else class="captcha-loading">
                  <el-icon><Loading /></el-icon>
                </div>
              </div>
            </div>
          </el-form-item>
          
          <el-form-item>
            <el-button
              type="primary"
              size="large"
              class="login-button"
              :loading="loading"
              @click="handleLogin"
            >
              登录
            </el-button>
          </el-form-item>
        </el-form>
        
        <div class="login-footer">
          <p class="version">版本: {{ appVersion }}</p>
          <div class="login-options">
            <el-link type="primary" :underline="false" @click="handleWeChatLogin">
              微信扫码登录
            </el-link>
            <el-divider direction="vertical" />
            <el-link type="info" :underline="false" @click="handleForgotPassword">
              忘记密码?
            </el-link>
          </div>
        </div>
      </div>
    </div>
    
    <!-- 微信登录弹窗 -->
    <el-dialog
      v-model="showWeChatDialog"
      title="微信扫码登录"
      width="350px"
      center
      :show-close="false"
    >
      <div class="wechat-login-dialog">
        <div class="qrcode-container">
          <div v-if="wechatQrcode" class="qrcode">
            <img :src="wechatQrcode" alt="微信登录二维码">
          </div>
          <div v-else class="qrcode-loading">
            <el-icon class="loading-icon"><Loading /></el-icon>
            <p>正在生成二维码...</p>
          </div>
        </div>
        <p class="qrcode-tip">请使用微信扫描二维码登录</p>
        <div class="dialog-footer">
          <el-button @click="showWeChatDialog = false">取消</el-button>
        </div>
      </div>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { useStore } from 'vuex'
import { ElMessage } from 'element-plus'
import { User, Lock, Key, Loading } from '@element-plus/icons-vue'

const router = useRouter()
const store = useStore()

// 应用配置
const appTitle = process.env.VUE_APP_TITLE
const appVersion = process.env.VUE_APP_VERSION

// 登录表单
const loginFormRef = ref()
const loginForm = reactive({
  username: '',
  password: '',
  captcha: ''
})

// 表单验证规则
const loginRules = reactive({
  username: [
    { required: true, message: '请输入用户名', trigger: 'blur' },
    { min: 3, max: 20, message: '用户名长度在 3 到 20 个字符', trigger: 'blur' }
  ],
  password: [
    { required: true, message: '请输入密码', trigger: 'blur' },
    { min: 6, max: 20, message: '密码长度在 6 到 20 个字符', trigger: 'blur' }
  ],
  captcha: [
    { required: true, message: '请输入验证码', trigger: 'blur' },
    { len: 4, message: '验证码长度为4位', trigger: 'blur' }
  ]
})

// 状态
const loading = ref(false)
const captchaImage = ref('')
const showWeChatDialog = ref(false)
const wechatQrcode = ref('')

// 生命周期
onMounted(() => {
  refreshCaptcha()
})

// 刷新验证码
const refreshCaptcha = () => {
  // TODO: 实现验证码获取逻辑
  captchaImage.value = `https://picsum.photos/120/40?t=${Date.now()}`
}

// 处理登录
const handleLogin = () => {
  loginFormRef.value.validate(async (valid) => {
    if (!valid) return
    
    loading.value = true
    
    try {
      // 模拟登录请求
      await new Promise(resolve => setTimeout(resolve, 1000))
      
      // 存储用户信息和token
      const userInfo = {
        id: 1,
        username: loginForm.username,
        nickname: '管理员',
        avatar: 'https://picsum.photos/100/100',
        roles: ['admin']
      }
      
      store.commit('user/SET_TOKEN', 'mock-jwt-token')
      store.commit('user/SET_USER_INFO', userInfo)
      
      ElMessage.success('登录成功')
      
      // 跳转到首页
      await router.push('/dashboard')
      
    } catch (error) {
      console.error('登录失败:', error)
      ElMessage.error('登录失败，请检查用户名、密码和验证码')
      refreshCaptcha()
    } finally {
      loading.value = false
    }
  })
}

// 微信登录
const handleWeChatLogin = () => {
  showWeChatDialog.value = true
  
  // TODO: 获取微信登录二维码
  wechatQrcode.value = 'https://api.qrserver.com/v1/create-qr-code/?size=200x200&data=https://example.com/wechat-login'
}

// 忘记密码
const handleForgotPassword = () => {
  ElMessage.info('请联系系统管理员重置密码')
}
</script>

<style lang="scss" scoped>
.login-container {
  min-height: 100vh;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 20px;
  
  .login-box {
    width: 100%;
    max-width: 400px;
    background: white;
    border-radius: 12px;
    box-shadow: 0 20px 60px rgba(0, 0, 0, 0.2);
    overflow: hidden;
    
    .login-header {
      padding: 40px 30px 20px;
      text-align: center;
      background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
      color: white;
      
      h1 {
        font-size: 28px;
        font-weight: 600;
        margin: 0 0 10px;
      }
      
      .subtitle {
        font-size: 14px;
        opacity: 0.9;
        margin: 0;
      }
    }
    
    .login-body {
      padding: 30px;
      
      .login-form {
        .captcha-wrapper {
          display: flex;
          gap: 10px;
          align-items: center;
          
          .captcha-input {
            flex: 1;
          }
          
          .captcha-image {
            width: 120px;
            height: 40px;
            background: #f5f7fa;
            border-radius: 4px;
            border: 1px solid #dcdfe6;
            cursor: pointer;
            display: flex;
            align-items: center;
            justify-content: center;
            overflow: hidden;
            
            img {
              width: 100%;
              height: 100%;
              object-fit: cover;
            }
            
            .captcha-loading {
              display: flex;
              align-items: center;
              justify-content: center;
              height: 100%;
              color: #909399;
            }
          }
        }
        
        .login-button {
          width: 100%;
          margin-top: 10px;
        }
      }
      
      .login-footer {
        margin-top: 20px;
        text-align: center;
        
        .version {
          font-size: 12px;
          color: #909399;
          margin-bottom: 15px;
        }
        
        .login-options {
          display: flex;
          justify-content: center;
          align-items: center;
          gap: 15px;
        }
      }
    }
  }
}

.wechat-login-dialog {
  text-align: center;
  
  .qrcode-container {
    margin-bottom: 20px;
    
    .qrcode {
      width: 200px;
      height: 200px;
      margin: 0 auto;
      background: #f5f7fa;
      border-radius: 8px;
      padding: 10px;
      
      img {
        width: 100%;
        height: 100%;
        object-fit: contain;
      }
    }
    
    .qrcode-loading {
      width: 200px;
      height: 200px;
      margin: 0 auto;
      display: flex;
      flex-direction: column;
      align-items: center;
      justify-content: center;
      color: #909399;
      
      .loading-icon {
        font-size: 40px;
        margin-bottom: 10px;
        animation: spin 2s linear infinite;
      }
      
      @keyframes spin {
        0% { transform: rotate(0deg); }
        100% { transform: rotate(360deg); }
      }
    }
  }
  
  .qrcode-tip {
    color: #606266;
    margin-bottom: 20px;
  }
  
  .dialog-footer {
    text-align: center;
  }
}
</style>