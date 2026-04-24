<template>
  <div class="vocab-page">
    <!-- 头部 -->
    <div class="vocab-header">
      <div class="header-title">
        <span class="header-icon">📝</span>
        词汇查询
      </div>
      <div class="header-subtitle">查词义、看例句、学记忆法</div>
    </div>

    <!-- 搜索框 -->
    <div class="search-area">
      <van-search
        v-model="searchWord"
        placeholder="输入要查询的单词..."
        shape="round"
        show-action
        @search="lookup"
        @clear="clear"
      >
        <template #action>
          <van-button size="small" type="primary" @click="lookup" :loading="loading">
            查询
          </van-button>
        </template>
      </van-search>
    </div>

    <!-- 搜索结果 -->
    <div v-if="result" class="result-area">
      <!-- 单词卡片 -->
      <div class="word-card">
        <div class="word-main">
          <div class="word-text">{{ searchWord }}</div>
          <div class="word-phonetic" v-if="phonetic">{{ phonetic }}</div>
        </div>
        <div class="word-actions">
          <van-icon name="star-o" size="22" @click="addToVocab" />
          <van-icon name="volume-o" size="22" class="ml-16" @click="speak" />
        </div>
      </div>

      <!-- 释义 -->
      <div class="section-card" v-if="meaning">
        <div class="section-header">
          <span class="section-icon">📖</span>
          释义
        </div>
        <div class="meaning-content" v-html="formatMeaning(meaning)"></div>
      </div>

      <!-- 例句 -->
      <div class="section-card" v-if="examples.length">
        <div class="section-header">
          <span class="section-icon">💬</span>
          例句
        </div>
        <div class="examples-list">
          <div v-for="(ex, i) in examples" :key="i" class="example-item">
            <div class="example-en">{{ ex.en }}</div>
            <div class="example-cn">{{ ex.cn }}</div>
          </div>
        </div>
      </div>
    </div>

    <!-- 热门词汇 -->
    <div v-else class="hot-words-area">
      <div class="section-header">
        <span class="section-icon">🔥</span>
        热门词汇
      </div>
      <div class="hot-words-grid">
        <div
          v-for="word in hotWords"
          :key="word"
          class="hot-word-item"
          @click="quickSearch(word)"
        >
          {{ word }}
        </div>
      </div>

      <!-- 分类词汇 -->
      <div class="category-section">
        <div class="section-header">
          <span class="section-icon">📚</span>
          分类词汇
        </div>
        <div class="category-list">
          <div
            v-for="cat in categories"
            :key="cat.name"
            class="category-item"
            @click="showCategory(cat)"
          >
            <div class="category-icon">{{ cat.icon }}</div>
            <div class="category-info">
              <div class="category-name">{{ cat.name }}</div>
              <div class="category-count">{{ cat.count }}词</div>
            </div>
            <van-icon name="arrow" />
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { vocabApi } from '../api'
import { showLoadingToast, closeToast, showToast } from 'vant'

const searchWord = ref('')
const result = ref(null)
const loading = ref(false)
const phonetic = ref('')
const meaning = ref('')
const examples = ref([])

const hotWords = ref([
  'elaborate', 'comprehensive', 'significant',
  'demonstrate', 'evaluate', 'perspective',
  'implement', 'substantial', 'contribute',
  'phenomenon', 'hypothesis', 'methodology',
])

const categories = ref([
  { name: '考研核心词汇', icon: '📖', count: 5500 },
  { name: '托福高频词', icon: '🌍', count: 3500 },
  { name: '雅思核心词', icon: '✈️', count: 3000 },
  { name: '学术写作词汇', icon: '✏️', count: 1200 },
])

const lookup = async () => {
  const word = searchWord.value.trim()
  if (!word) return

  loading.value = true
  showLoadingToast({ message: '查询中...', forbidClick: true })

  try {
    const response = await vocabApi.lookup(word)
    result.value = response
    meaning.value = response.answer || ''
    // 简单解析
    examples.value = []
  } catch (error) {
    showToast('查询失败，请重试')
  } finally {
    closeToast()
    loading.value = false
  }
}

const quickSearch = (word) => {
  searchWord.value = word
  lookup()
}

const clear = () => {
  searchWord.value = ''
  result.value = null
  meaning.value = ''
  examples.value = []
}

const formatMeaning = (text) => {
  if (!text) return ''
  return text.replace(/\n/g, '<br>')
}

const addToVocab = () => {
  showToast('已添加到生词本')
}

const speak = () => {
  if ('speechSynthesis' in window && searchWord.value) {
    const utterance = new SpeechSynthesisUtterance(searchWord.value)
    utterance.lang = 'en-US'
    speechSynthesis.speak(utterance)
  }
}

const showCategory = (cat) => {
  showToast(`${cat.name} 功能开发中`)
}
</script>

<style scoped>
.vocab-page {
  min-height: 100vh;
  background: linear-gradient(180deg, #fff5f5 0%, #fff 30%);
  padding-bottom: 80px;
}

/* 头部 */
.vocab-header {
  background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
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

/* 搜索区域 */
.search-area {
  padding: 16px;
  background: #fff;
}

/* 单词卡片 */
.word-card {
  background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
  margin: 16px;
  border-radius: 16px;
  padding: 20px;
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.word-text {
  font-size: 28px;
  font-weight: 700;
  color: #fff;
}

.word-phonetic {
  color: rgba(255,255,255,0.8);
  font-size: 14px;
  margin-top: 4px;
}

.word-actions {
  display: flex;
  gap: 16px;
}

.word-actions .van-icon {
  color: #fff;
}

.ml-16 {
  margin-left: 16px;
}

/* 区块卡片 */
.section-card {
  background: #fff;
  margin: 16px;
  border-radius: 16px;
  padding: 16px;
  box-shadow: 0 2px 12px rgba(0,0,0,0.06);
}

.section-header {
  font-size: 15px;
  font-weight: 600;
  color: #333;
  display: flex;
  align-items: center;
  gap: 8px;
  margin-bottom: 12px;
}

.section-icon {
  font-size: 16px;
}

.meaning-content {
  font-size: 14px;
  color: #666;
  line-height: 1.8;
}

/* 例句 */
.examples-list {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.example-item {
  background: #fafafa;
  padding: 12px;
  border-radius: 10px;
  border-left: 3px solid #f5576c;
}

.example-en {
  font-size: 14px;
  color: #333;
  line-height: 1.5;
}

.example-cn {
  font-size: 12px;
  color: #999;
  margin-top: 6px;
}

/* 热门词汇 */
.hot-words-area {
  padding: 16px;
}

.hot-words-grid {
  display: flex;
  flex-wrap: wrap;
  gap: 10px;
}

.hot-word-item {
  background: #fff;
  padding: 10px 16px;
  border-radius: 20px;
  font-size: 13px;
  color: #f5576c;
  border: 1px solid #ffe0e6;
  box-shadow: 0 2px 8px rgba(245,87,108,0.1);
}

/* 分类 */
.category-section {
  margin-top: 24px;
}

.category-list {
  background: #fff;
  border-radius: 16px;
  overflow: hidden;
  box-shadow: 0 2px 12px rgba(0,0,0,0.06);
}

.category-item {
  display: flex;
  align-items: center;
  padding: 14px 16px;
  border-bottom: 1px solid #f5f5f5;
}

.category-item:last-child {
  border-bottom: none;
}

.category-icon {
  font-size: 24px;
  margin-right: 12px;
}

.category-info {
  flex: 1;
}

.category-name {
  font-size: 14px;
  font-weight: 500;
  color: #333;
}

.category-count {
  font-size: 12px;
  color: #999;
  margin-top: 2px;
}
</style>
