<template>
  <div class="doc-qa-page">
    <!-- 顶部标题 -->
    <div class="page-header">
      <div class="header-title">
        <span class="header-icon">📄</span>
        文档问答
      </div>
      <div class="header-subtitle">上传文档，智能问答</div>
    </div>

    <!-- 文档上传区域 -->
    <div class="upload-section">
      <div class="upload-box" @click="triggerUpload" :class="{ 'has-file': uploadedDoc }">
        <input
          type="file"
          ref="fileInput"
          @change="handleFileSelect"
          accept=".pdf,.txt,.md"
          style="display: none"
        />
        <div v-if="!uploadedDoc" class="upload-placeholder">
          <div class="upload-icon">📁</div>
          <div class="upload-text">点击或拖拽上传文档</div>
          <div class="upload-hint">支持 PDF、TXT、MD 格式</div>
        </div>
        <div v-else class="uploaded-info">
          <div class="doc-icon">📄</div>
          <div class="doc-details">
            <div class="doc-name">{{ uploadedDoc.filename }}</div>
            <div class="doc-meta">
              {{ formatSize(uploadedDoc.file_size) }} · {{ uploadedDoc.chunk_count }} 个片段
            </div>
          </div>
          <van-button size="small" type="danger" @click.stop="clearDocument">删除</van-button>
        </div>
      </div>
    </div>

    <!-- 已上传文档列表 -->
    <div v-if="documentList.length > 0" class="doc-list-section">
      <div class="section-title">已上传文档</div>
      <div class="doc-list">
        <div
          v-for="doc in documentList"
          :key="doc.filename"
          class="doc-item"
          @click="selectDocument(doc)"
        >
          <span class="doc-icon">📄</span>
          <span class="doc-name">{{ doc.filename }}</span>
          <span class="doc-size">{{ formatSize(doc.file_size) }}</span>
        </div>
      </div>
    </div>

    <!-- 问答区域 -->
    <div class="qa-section">
      <div class="section-title">基于文档提问</div>

      <!-- 消息列表 -->
      <div class="message-list" ref="messageList">
        <div v-if="messages.length === 0 && !loading" class="qa-placeholder">
          <div class="placeholder-icon">💬</div>
          <div class="placeholder-text">上传文档后，可以针对文档内容提问</div>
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

        <!-- 流式输出 -->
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
        <van-field
          v-model="inputText"
          placeholder="针对文档内容提问..."
          :autosize="{ maxHeight: 80 }"
          type="textarea"
          rows="1"
          @keyup.enter.exact="askQuestion"
        />
        <van-button
          type="primary"
          size="small"
          :loading="loading"
          :disabled="!inputText.trim() || !uploadedDoc"
          @click="askQuestion"
        >
          提问
        </van-button>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, nextTick } from 'vue'
import { marked } from 'marked'
import { showToast, showLoadingToast, closeToast } from 'vant'

const fileInput = ref(null)
const uploadedDoc = ref(null)
const documentList = ref([])
const messages = ref([])
const inputText = ref('')
const loading = ref(false)
const streamingContent = ref('')
const messageList = ref(null)

// 触发文件选择
const triggerUpload = () => {
  fileInput.value?.click()
}

// 处理文件选择
const handleFileSelect = async (event) => {
  const file = event.target.files[0]
  if (!file) return

  // 验证文件大小
  if (file.size > 50 * 1024 * 1024) {
    showToast('文件大小不能超过50MB')
    return
  }

  const toast = showLoadingToast({
    message: '正在上传处理...',
    forbidClick: true,
    duration: 0,
  })

  try {
    const formData = new FormData()
    formData.append('file', file)

    const response = await fetch('/api/v1/documents/upload', {
      method: 'POST',
      body: formData,
    })

    const result = await response.json()

    if (result.status === 'completed') {
      uploadedDoc.value = result
      showToast('文档处理成功')
      // 刷新文档列表
      await loadDocumentList()
    } else {
      showToast(result.message || '处理失败')
    }
  } catch (error) {
    showToast('上传失败: ' + error.message)
  } finally {
    closeToast()
    // 清空文件输入
    event.target.value = ''
  }
}

// 清除文档
const clearDocument = () => {
  uploadedDoc.value = null
}

// 加载文档列表
const loadDocumentList = async () => {
  try {
    const response = await fetch('/api/v1/documents/list')
    const result = await response.json()
    documentList.value = result.documents || []
  } catch (error) {
    console.error('加载文档列表失败:', error)
  }
}

// 选择文档
const selectDocument = (doc) => {
  uploadedDoc.value = {
    id: doc.filename.split('.')[0],
    filename: doc.filename,
    file_size: doc.file_size,
    chunk_count: 0,
  }
  showToast(`已选择: ${doc.filename}`)
}

// 提问
const askQuestion = async () => {
  const text = inputText.value.trim()
  if (!text || loading.value || !uploadedDoc.value) return

  messages.value.push({ role: 'user', content: text })
  inputText.value = ''
  loading.value = true
  streamingContent.value = ''
  scrollToBottom()

  try {
    const response = await fetch('/api/v1/documents/ask/stream', {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        'Accept': 'text/event-stream',
      },
      body: JSON.stringify({
        question: text,
        doc_id: uploadedDoc.value.id,
      }),
    })

    if (!response.ok) {
      throw new Error(`HTTP error! status: ${response.status}`)
    }

    const reader = response.body.getReader()
    const decoder = new TextDecoder()
    let buffer = ''

    while (true) {
      const { done, value } = await reader.read()

      if (done) {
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

// 格式化文件大小
const formatSize = (bytes) => {
  if (bytes < 1024) return bytes + ' B'
  if (bytes < 1024 * 1024) return (bytes / 1024).toFixed(1) + ' KB'
  return (bytes / 1024 / 1024).toFixed(1) + ' MB'
}

// 滚动到底部
const scrollToBottom = () => {
  nextTick(() => {
    if (messageList.value) {
      messageList.value.scrollTop = messageList.value.scrollHeight
    }
  })
}

// 初始化
onMounted(() => {
  loadDocumentList()
})
</script>

<style scoped>
.doc-qa-page {
  display: flex;
  flex-direction: column;
  min-height: calc(100vh - 50px);
  background: #f5f7fa;
  padding: 16px;
}

.page-header {
  text-align: center;
  margin-bottom: 20px;
}

.header-title {
  font-size: 20px;
  font-weight: bold;
  color: #333;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 8px;
}

.header-icon {
  font-size: 24px;
}

.header-subtitle {
  font-size: 14px;
  color: #666;
  margin-top: 4px;
}

.upload-section {
  margin-bottom: 20px;
}

.upload-box {
  background: white;
  border: 2px dashed #ddd;
  border-radius: 12px;
  padding: 24px;
  text-align: center;
  cursor: pointer;
  transition: all 0.3s;
}

.upload-box:hover {
  border-color: #1989fa;
  background: #f0f7ff;
}

.upload-box.has-file {
  border-style: solid;
  border-color: #07c160;
}

.upload-placeholder {
  color: #666;
}

.upload-icon {
  font-size: 48px;
  margin-bottom: 12px;
}

.upload-text {
  font-size: 16px;
  margin-bottom: 8px;
}

.upload-hint {
  font-size: 12px;
  color: #999;
}

.uploaded-info {
  display: flex;
  align-items: center;
  gap: 12px;
  text-align: left;
}

.doc-details {
  flex: 1;
}

.doc-name {
  font-size: 16px;
  font-weight: 500;
  color: #333;
}

.doc-meta {
  font-size: 12px;
  color: #666;
  margin-top: 4px;
}

.doc-list-section {
  margin-bottom: 20px;
}

.section-title {
  font-size: 14px;
  font-weight: 500;
  color: #666;
  margin-bottom: 12px;
}

.doc-list {
  background: white;
  border-radius: 8px;
  overflow: hidden;
}

.doc-item {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 12px 16px;
  border-bottom: 1px solid #f0f0f0;
  cursor: pointer;
}

.doc-item:last-child {
  border-bottom: none;
}

.doc-item:hover {
  background: #f5f5f5;
}

.doc-item .doc-name {
  flex: 1;
  font-size: 14px;
  color: #333;
}

.doc-item .doc-size {
  font-size: 12px;
  color: #999;
}

.qa-section {
  flex: 1;
  display: flex;
  flex-direction: column;
  background: white;
  border-radius: 12px;
  overflow: hidden;
}

.message-list {
  flex: 1;
  overflow-y: auto;
  padding: 16px;
  min-height: 200px;
}

.qa-placeholder {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  height: 100%;
  color: #999;
}

.placeholder-icon {
  font-size: 48px;
  margin-bottom: 12px;
}

.placeholder-text {
  font-size: 14px;
}

.message {
  display: flex;
  gap: 12px;
  margin-bottom: 16px;
}

.message.user {
  flex-direction: row-reverse;
}

.avatar {
  width: 36px;
  height: 36px;
  border-radius: 50%;
  background: #f0f0f0;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 20px;
  flex-shrink: 0;
}

.msg-content {
  flex: 1;
  max-width: 80%;
}

.msg-text {
  background: #f5f5f5;
  padding: 12px 16px;
  border-radius: 12px;
  font-size: 14px;
  line-height: 1.6;
}

.message.user .msg-text {
  background: #1989fa;
  color: white;
}

.message.assistant .msg-text {
  background: #f0f0f0;
}

.streaming-cursor {
  display: inline-block;
  width: 2px;
  height: 16px;
  background: #1989fa;
  animation: blink 1s infinite;
}

@keyframes blink {
  0%, 50% { opacity: 1; }
  51%, 100% { opacity: 0; }
}

.input-area {
  display: flex;
  gap: 12px;
  padding: 12px 16px;
  border-top: 1px solid #f0f0f0;
  background: #fafafa;
}
</style>
