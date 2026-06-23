import { createStore } from 'vuex'
import app from './modules/app'
import user from './modules/user'
import chat from './modules/chat'
import knowledge from './modules/knowledge'

export default createStore({
  modules: {
    app,
    user,
    chat,
    knowledge
  },
  
  // 严格模式，在开发环境下检测状态变更
  strict: process.env.NODE_ENV !== 'production'
})