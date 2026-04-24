import { createApp } from 'vue'
import App from './App.vue'
import router from './router'

// Vant 组件自动导入
import 'vant/lib/index.css'

const app = createApp(App)
app.use(router)
app.mount('#app')
