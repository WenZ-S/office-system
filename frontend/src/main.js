// 前端启动入口：创建 Vue 应用并挂载 App.vue，全局样式从 styles.css 引入。
import { createApp } from 'vue'
import App from './App.vue'
import './styles.css'

createApp(App).mount('#app')
