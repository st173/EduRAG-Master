<template>
  <div class="chat-page">
    <!-- 顶部标题 -->
    <div class="chat-header">
      <div class="header-title">
        <span class="header-icon">💬</span>
        小予乐 · 智能问答
      </div>
      <div class="header-subtitle">你的智能备考助手</div>
    </div>

    <!-- 消息列表 -->
    <div class="message-list" ref="messageList">
      <!-- 欢迎消息 -->
      <div v-if="messages.length === 0 && !loading" class="welcome">
        <div class="welcome-icon">👋</div>
        <div class="welcome-title">你好，我是小予乐</div>
        <div class="welcome-desc">你的智能备考助手，帮你解答考研、托福、雅思相关的学习问题</div>
        <div class="quick-questions">
          <div
            v-for="q in quickQuestions"
            :key="q"
            class="quick-item"
            @click="quickAsk(q)"
          >
            {{ q }}
          </div>
        </div>
      </div>

      <!-- 消息 -->
      <div
        v-for="(msg, index) in messages"
        :key="index"
        :class="['message', msg.role]"
      >
        <div class="avatar">
          <span v-if="msg.role === 'user'">👤</span>
          <span v-else>🤖</span>
        </div>
        <div class="msg-content">
          <div class="msg-text" v-html="formatMessage(msg.content)"></div>
        </div>
      </div>

      <!-- 思考/加载动画 -->
      <div v-if="loading && !streamingContent" class="message assistant thinking">
        <div class="avatar">🤖</div>
        <div class="msg-content">
          <div class="thinking-box">
            <div class="thinking-icon">🧠</div>
            <div class="thinking-text">
              <span>正在思考</span>
              <span class="thinking-dots">
                <span>.</span><span>.</span><span>.</span>
              </span>
            </div>
            <div class="thinking-steps">
              <div class="step" :class="{ active: thinkingStep >= 1 }">
                <span class="step-icon">🔍</span>
                <span>检索知识库</span>
              </div>
              <div class="step" :class="{ active: thinkingStep >= 2 }">
                <span class="step-icon">🎯</span>
                <span>分析意图</span>
              </div>
              <div class="step" :class="{ active: thinkingStep >= 3 }">
                <span class="step-icon">✨</span>
                <span>生成回答</span>
              </div>
            </div>
          </div>
        </div>
      </div>

      <!-- 流式输出中的消息 -->
      <div v-if="streamingContent" class="message assistant streaming">
        <div class="avatar">🤖</div>
        <div class="msg-content">
          <div class="msg-text" v-html="formatMessage(streamingContent)"></div>
          <span class="streaming-cursor"></span>
        </div>
      </div>
    </div>

    <!-- 输入区域 -->
    <div class="input-area">
      <div class="input-wrapper">
        <van-field
          v-model="inputText"
          placeholder="输入你的问题..."
          :autosize="{ maxHeight: 100 }"
          type="textarea"
          rows="1"
          @keyup.enter.exact="sendMessage"
        />
      </div>
      <van-button
        type="primary"
        size="small"
        :loading="loading"
        :disabled="!inputText.trim()"
        @click="sendMessage"
        class="send-btn"
      >
        <span v-if="!loading">发送</span>
      </van-button>
    </div>
  </div>
</template>

<script setup>
import { ref, nextTick, watch, onUnmounted } from 'vue'
import { useRoute } from 'vue-router'
import { marked } from 'marked'

const route = useRoute()
const messages = ref([])
const inputText = ref('')
const loading = ref(false)
const messageList = ref(null)
const streamingContent = ref('')
const thinkingStep = ref(0)

const quickQuestions = ref([
  '考研英语阅读怎么提高？',
  '虚拟语气怎么用？',
  '托福听力技巧',
  '雅思口语话题',
  '帮我规划雅思7.0备考计划',
])

// 思考动画定时器
let thinkingTimer = null

// 监听路由参数
watch(() => route.query.q, (q) => {
  if (q) {
    inputText.value = q
    sendMessage()
  }
}, { immediate: true })

// 快捷提问
const quickAsk = (question) => {
  inputText.value = question
  sendMessage()
}

// 启动思考动画
const startThinkingAnimation = () => {
  thinkingStep.value = 0
  thinkingTimer = setInterval(() => {
    if (thinkingStep.value < 3) {
      thinkingStep.value++
    }
  }, 800)
}

// 停止思考动画
const stopThinkingAnimation = () => {
  if (thinkingTimer) {
    clearInterval(thinkingTimer)
    thinkingTimer = null
  }
}

// 发送消息
const sendMessage = async () => {
  const text = inputText.value.trim()
  if (!text || loading.value) return

  // 添加用户消息
  messages.value.push({ role: 'user', content: text })
  inputText.value = ''
  loading.value = true
  streamingContent.value = ''
  startThinkingAnimation()
  scrollToBottom()

  try {
    // 通过 Vite 代理连接后端 API
    const response = await fetch('/api/v1/chat/stream', {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        'Accept': 'text/event-stream',
      },
      body: JSON.stringify({ query: text }),
    })

    if (!response.ok) {
      throw new Error(`HTTP error! status: ${response.status}`)
    }

    // 停止思考动画，开始流式输出
    stopThinkingAnimation()

    const reader = response.body.getReader()
    const decoder = new TextDecoder()
    let buffer = ''

    while (true) {
      const { done, value } = await reader.read()

      if (done) {
        // 流结束，保存消息
        if (streamingContent.value) {
          messages.value.push({
            role: 'assistant',
            content: streamingContent.value,
          })
        }
        streamingContent.value = ''
        loading.value = false
        scrollToBottom()
        break
      }

      buffer += decoder.decode(value, { stream: true })
      const lines = buffer.split('\n')
      buffer = lines.pop() || ''

      for (const line of lines) {
        if (line.startsWith('data: ')) {
          try {
            const jsonStr = line.slice(6).trim()
            if (jsonStr) {
              const data = JSON.parse(jsonStr)
              if (data.type === 'content') {
                streamingContent.value += data.data
                scrollToBottom()
              } else if (data.type === 'done') {
                if (streamingContent.value) {
                  messages.value.push({
                    role: 'assistant',
                    content: streamingContent.value,
                  })
                }
                streamingContent.value = ''
                loading.value = false
                scrollToBottom()
                return
              } else if (data.type === 'error') {
                throw new Error(data.data)
              }
            }
          } catch (e) {
            // 忽略JSON解析错误
          }
        }
      }
    }
  } catch (error) {
    console.error('Stream error:', error)
    stopThinkingAnimation()
    messages.value.push({
      role: 'assistant',
      content: `抱歉，发生了错误: ${error.message || error}`,
    })
    streamingContent.value = ''
    loading.value = false
    scrollToBottom()
  }
}

// 格式化消息
const formatMessage = (text) => {
  if (!text) return ''
  try {
    return marked.parse(text)
  } catch {
    return text
  }
}

// 滚动到底部
const scrollToBottom = () => {
  nextTick(() => {
    if (messageList.value) {
      messageList.value.scrollTop = messageList.value.scrollHeight
    }
  })
}

// 组件卸载时清理
onUnmounted(() => {
  stopThinkingAnimation()
})
</script>

<style scoped>
.chat-page {
  display: flex;
  flex-direction: column;
  height: calc(100vh - 50px);
  background: #f5f7fa;
}

/* 头部 */
.chat-header {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  padding: 16px 20px;
  text-align: center;
}

.header-title {
  color: #fff;
  font-size: 18px;
  font-weight: 600;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 8px;
}

.header-icon {
  font-size: 20px;
}

.header-subtitle {
  color: rgba(255,255,255,0.8);
  font-size: 12px;
  margin-top: 4px;
}

/* 消息列表 */
.message-list {
  flex: 1;
  overflow-y: auto;
  padding: 16px;
  padding-bottom: 80px;
}

/* 欢迎区域 */
.welcome {
  text-align: center;
  padding: 40px 20px;
}

.welcome-icon {
  font-size: 48px;
  margin-bottom: 16px;
}

.welcome-title {
  font-size: 18px;
  font-weight: 600;
  color: #333;
  margin-bottom: 8px;
}

.welcome-desc {
  font-size: 14px;
  color: #999;
  margin-bottom: 24px;
}

.quick-questions {
  display: flex;
  flex-wrap: wrap;
  gap: 10px;
  justify-content: center;
}

.quick-item {
  background: #fff;
  padding: 10px 16px;
  border-radius: 20px;
  font-size: 13px;
  color: #667eea;
  border: 1px solid #e0e4ff;
  cursor: pointer;
  transition: all 0.2s;
}

.quick-item:hover {
  background: #667eea;
  color: #fff;
}

/* 消息 */
.message {
  display: flex;
  margin-bottom: 16px;
  gap: 10px;
}

.message.user {
  flex-direction: row-reverse;
}

.avatar {
  width: 36px;
  height: 36px;
  border-radius: 50%;
  background: #fff;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 18px;
  flex-shrink: 0;
  box-shadow: 0 2px 8px rgba(0,0,0,0.08);
}

.message.assistant .avatar {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
}

.msg-content {
  max-width: 75%;
}

.msg-text {
  background: #fff;
  padding: 14px 16px;
  border-radius: 16px;
  line-height: 1.7;
  font-size: 14px;
  color: #333;
  box-shadow: 0 2px 8px rgba(0,0,0,0.04);
}

.message.user .msg-text {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: #fff;
}

/* 思考动画 */
.thinking-box {
  background: linear-gradient(135deg, #f8f9ff 0%, #e8f0ff 100%);
  padding: 16px;
  border-radius: 16px;
  border: 1px solid #e0e4ff;
}

.thinking-icon {
  font-size: 24px;
  margin-bottom: 8px;
  animation: pulse 1.5s ease-in-out infinite;
}

@keyframes pulse {
  0%, 100% { transform: scale(1); opacity: 1; }
  50% { transform: scale(1.1); opacity: 0.8; }
}

.thinking-text {
  font-size: 14px;
  color: #667eea;
  font-weight: 500;
  margin-bottom: 12px;
}

.thinking-dots span {
  animation: dotBlink 1.4s infinite;
}

.thinking-dots span:nth-child(1) { animation-delay: 0s; }
.thinking-dots span:nth-child(2) { animation-delay: 0.2s; }
.thinking-dots span:nth-child(3) { animation-delay: 0.4s; }

@keyframes dotBlink {
  0%, 80%, 100% { opacity: 0; }
  40% { opacity: 1; }
}

.thinking-steps {
  display: flex;
  gap: 12px;
}

.step {
  display: flex;
  align-items: center;
  gap: 4px;
  padding: 6px 10px;
  background: #fff;
  border-radius: 8px;
  font-size: 12px;
  color: #999;
  transition: all 0.3s;
}

.step.active {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: #fff;
}

.step-icon {
  font-size: 14px;
}

/* 流式输出光标 */
.streaming-cursor {
  display: inline-block;
  width: 2px;
  height: 16px;
  background: #667eea;
  margin-left: 2px;
  animation: blink 1s infinite;
  vertical-align: middle;
}

@keyframes blink {
  0%, 50% { opacity: 1; }
  51%, 100% { opacity: 0; }
}

/* 输入区域 */
.input-area {
  position: fixed;
  bottom: 50px;
  left: 0;
  right: 0;
  display: flex;
  align-items: flex-end;
  padding: 12px 16px;
  background: #fff;
  border-top: 1px solid #eee;
  gap: 12px;
}

.input-wrapper {
  flex: 1;
  background: #f5f7fa;
  border-radius: 20px;
  padding: 4px 12px;
}

.input-wrapper :deep(.van-field) {
  background: transparent;
  padding: 8px 0;
}

.send-btn {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  border: none;
  border-radius: 20px;
  padding: 0 20px;
  height: 36px;
}
</style>