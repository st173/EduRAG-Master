<template>
  <div class="app">
    <!-- 主内容 -->
    <router-view v-slot="{ Component }">
      <keep-alive>
        <component :is="Component" />
      </keep-alive>
    </router-view>

    <!-- 底部导航 -->
    <van-tabbar v-model="active" fixed active-color="#667eea" inactive-color="#999">
      <van-tabbar-item icon="home-o" to="/">首页</van-tabbar-item>
      <van-tabbar-item icon="chat-o" to="/chat">问答</van-tabbar-item>
      <van-tabbar-item icon="newspaper-o" to="/news">资讯</van-tabbar-item>
      <van-tabbar-item icon="user-o" to="/learning">我的</van-tabbar-item>
    </van-tabbar>
  </div>
</template>

<script setup>
import { ref, watch } from 'vue'
import { useRoute } from 'vue-router'

const route = useRoute()
const active = ref(0)

const tabMap = { '/': 0, '/chat': 1, '/news': 2, '/learning': 3 }

watch(() => route.path, (path) => {
  active.value = tabMap[path] || 0
}, { immediate: true })
</script>

<style>
* {
  margin: 0;
  padding: 0;
  box-sizing: border-box;
}

body {
  font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, 'Helvetica Neue', Arial, 'PingFang SC', 'Microsoft YaHei', sans-serif;
  background-color: #f7f8fa;
  min-height: 100vh;
  -webkit-font-smoothing: antialiased;
}

.app {
  min-height: 100vh;
}

/* 全局滚动条样式 */
::-webkit-scrollbar {
  width: 4px;
  height: 4px;
}

::-webkit-scrollbar-thumb {
  background: #ddd;
  border-radius: 2px;
}

::-webkit-scrollbar-track {
  background: transparent;
}

/* Markdown 样式 */
.msg-text h1, .msg-text h2, .msg-text h3 {
  margin: 12px 0 8px;
  font-size: 16px;
}

.msg-text h1 { font-size: 18px; }
.msg-text h2 { font-size: 16px; }
.msg-text h3 { font-size: 15px; }

.msg-text p {
  margin: 8px 0;
  line-height: 1.7;
}

.msg-text ul, .msg-text ol {
  margin: 8px 0;
  padding-left: 20px;
}

.msg-text li {
  margin: 4px 0;
}

.msg-text code {
  background: rgba(0,0,0,0.05);
  padding: 2px 6px;
  border-radius: 4px;
  font-size: 13px;
}

.msg-text pre {
  background: #f5f5f5;
  padding: 12px;
  border-radius: 8px;
  overflow-x: auto;
  margin: 8px 0;
}

.msg-text pre code {
  background: none;
  padding: 0;
}
</style>
