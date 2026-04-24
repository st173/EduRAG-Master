<template>
  <div class="home">
    <!-- 头部横幅 -->
    <div class="banner">
      <div class="banner-content">
        <div class="logo-area">
          <div class="logo-icon">📚</div>
          <div class="logo-text">
            <h1>小予乐</h1>
            <p>智能备考辅导系统</p>
          </div>
        </div>
        <div class="banner-slogan">
          让学习更高效，让备考更轻松
        </div>
      </div>
      <div class="banner-decoration">
        <span class="deco-item">🎯</span>
        <span class="deco-item">📖</span>
        <span class="deco-item">✨</span>
      </div>
    </div>

    <!-- 考试类型选择 -->
    <div class="section">
      <h3 class="section-title">
        <span class="icon">🎓</span>
        选择考试类型
      </h3>
      <div class="exam-cards">
        <div
          v-for="exam in examTypes"
          :key="exam.value"
          class="exam-card"
          :class="{ active: selectedExam === exam.value }"
          @click="selectExam(exam)"
        >
          <div class="exam-icon">{{ exam.emoji }}</div>
          <div class="exam-name">{{ exam.label }}</div>
          <div class="exam-desc">{{ exam.desc }}</div>
        </div>
      </div>
    </div>

    <!-- 功能入口 -->
    <div class="section">
      <h3 class="section-title">
        <span class="icon">⚡</span>
        核心功能
      </h3>
      <div class="feature-grid">
        <div class="feature-card" @click="$router.push('/chat')">
          <div class="feature-icon" style="background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);">
            💬
          </div>
          <div class="feature-info">
            <div class="feature-name">智能问答</div>
            <div class="feature-desc">真题解析 · 知识讲解</div>
          </div>
          <van-icon name="arrow" class="feature-arrow" />
        </div>

        <div class="feature-card" @click="$router.push('/vocab')">
          <div class="feature-icon" style="background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);">
            📝
          </div>
          <div class="feature-info">
            <div class="feature-name">词汇查询</div>
            <div class="feature-desc">释义 · 例句 · 记忆法</div>
          </div>
          <van-icon name="arrow" class="feature-arrow" />
        </div>

        <div class="feature-card" @click="$router.push('/news')">
          <div class="feature-icon" style="background: linear-gradient(135deg, #11998e 0%, #38ef7d 100%);">
            📰
          </div>
          <div class="feature-info">
            <div class="feature-name">每日资讯</div>
            <div class="feature-desc">考研 · 托福 · 雅思</div>
          </div>
          <van-icon name="arrow" class="feature-arrow" />
        </div>

        <div class="feature-card" @click="$router.push('/learning')">
          <div class="feature-icon" style="background: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%);">
            📊
          </div>
          <div class="feature-info">
            <div class="feature-name">学习中心</div>
            <div class="feature-desc">进度 · 错题 · 计划</div>
          </div>
          <van-icon name="arrow" class="feature-arrow" />
        </div>

        <div class="feature-card" @click="$router.push('/doc-qa')">
          <div class="feature-icon" style="background: linear-gradient(135deg, #fa709a 0%, #fee140 100%);">
            📄
          </div>
          <div class="feature-info">
            <div class="feature-name">文档问答</div>
            <div class="feature-desc">上传文档 · 智能问答</div>
          </div>
          <van-icon name="arrow" class="feature-arrow" />
        </div>
      </div>
    </div>

    <!-- 今日资讯预览 -->
    <div class="section" v-if="latestNews.length">
      <div class="section-header">
        <h3 class="section-title">
          <span class="icon">📰</span>
          今日资讯
        </h3>
        <span class="more-link" @click="$router.push('/news')">更多 ></span>
      </div>
      <div class="news-preview">
        <div
          v-for="item in latestNews.slice(0, 3)"
          :key="item.id"
          class="news-item"
          @click="$router.push('/news')"
        >
          <span class="news-tag" :class="item.category">{{ getCategoryLabel(item.category) }}</span>
          <span class="news-text">{{ item.title }}</span>
        </div>
      </div>
    </div>

    <!-- 热门问题 -->
    <div class="section">
      <h3 class="section-title">
        <span class="icon">🔥</span>
        热门问题
      </h3>
      <div class="question-list">
        <div
          v-for="(q, i) in hotQuestions"
          :key="i"
          class="question-item"
          @click="askQuestion(q)"
        >
          <span class="question-index">{{ i + 1 }}</span>
          <span class="question-text">{{ q }}</span>
          <van-icon name="arrow" class="question-arrow" />
        </div>
      </div>
    </div>

    <!-- 学习小贴士 -->
    <div class="tips-card">
      <div class="tips-header">
        <span class="icon">💡</span>
        今日学习小贴士
      </div>
      <div class="tips-content">
        每天坚持30分钟阅读练习，一个月后阅读速度可提升20%！
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { showToast } from 'vant'
import httpx from 'axios'

const router = useRouter()

const selectedExam = ref('kaoyan')
const latestNews = ref([])

const examTypes = ref([
  { label: '考研', value: 'kaoyan', emoji: '📚', desc: '英语一/二' },
  { label: '托福', value: 'toefl', emoji: '🌍', desc: 'TOEFL iBT' },
  { label: '雅思', value: 'ielts', emoji: '✈️', desc: 'IELTS' },
])

const hotQuestions = ref([
  '考研英语阅读理解怎么提高？',
  '虚拟语气有哪些用法？',
  '托福听力怎么做笔记？',
  '雅思口语Part 1有哪些话题？',
  '定语从句怎么分析？',
])

const selectExam = (exam) => {
  selectedExam.value = exam.value
  localStorage.setItem('examType', exam.value)
  showToast({
    message: `已选择: ${exam.label}`,
    icon: 'success',
  })
}

const askQuestion = (question) => {
  router.push({ path: '/chat', query: { q: question } })
}

const getCategoryLabel = (category) => {
  const map = { kaoyan: '考研', toefl: '托福', ielts: '雅思' }
  return map[category] || category
}

const fetchNews = async () => {
  try {
    const response = await httpx.get('/api/v1/news/')
    latestNews.value = response.data.news || []
  } catch (error) {
    console.error('获取新闻失败:', error)
  }
}

onMounted(() => {
  fetchNews()
})
</script>

<style scoped>
.home {
  min-height: 100vh;
  background: linear-gradient(180deg, #f0f4ff 0%, #fff 30%);
  padding-bottom: 80px;
}

/* 横幅 */
.banner {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  padding: 30px 20px;
  position: relative;
  overflow: hidden;
}

.banner-content {
  position: relative;
  z-index: 1;
}

.logo-area {
  display: flex;
  align-items: center;
  gap: 12px;
}

.logo-icon {
  width: 50px;
  height: 50px;
  background: rgba(255,255,255,0.2);
  border-radius: 12px;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 28px;
}

.logo-text h1 {
  color: #fff;
  font-size: 22px;
  margin: 0;
}

.logo-text p {
  color: rgba(255,255,255,0.8);
  font-size: 12px;
  margin: 4px 0 0;
}

.banner-slogan {
  color: rgba(255,255,255,0.9);
  font-size: 14px;
  margin-top: 16px;
}

.banner-decoration {
  position: absolute;
  right: 20px;
  top: 50%;
  transform: translateY(-50%);
  display: flex;
  gap: 8px;
}

.deco-item {
  font-size: 24px;
  opacity: 0.6;
}

/* 通用区块 */
.section {
  padding: 20px 16px;
}

.section-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 12px;
}

.section-title {
  font-size: 16px;
  font-weight: 600;
  color: #333;
  margin-bottom: 16px;
  display: flex;
  align-items: center;
  gap: 8px;
}

.section-header .section-title {
  margin-bottom: 0;
}

.section-title .icon {
  font-size: 18px;
}

.more-link {
  font-size: 13px;
  color: #667eea;
}

/* 考试类型卡片 */
.exam-cards {
  display: flex;
  gap: 12px;
}

.exam-card {
  flex: 1;
  background: #fff;
  border-radius: 16px;
  padding: 16px 12px;
  text-align: center;
  box-shadow: 0 2px 12px rgba(0,0,0,0.06);
  border: 2px solid transparent;
  transition: all 0.3s;
}

.exam-card.active {
  border-color: #667eea;
  background: linear-gradient(135deg, rgba(102,126,234,0.1) 0%, rgba(118,75,162,0.1) 100%);
}

.exam-icon {
  font-size: 32px;
  margin-bottom: 8px;
}

.exam-name {
  font-size: 15px;
  font-weight: 600;
  color: #333;
}

.exam-desc {
  font-size: 11px;
  color: #999;
  margin-top: 4px;
}

/* 功能网格 */
.feature-grid {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 12px;
}

.feature-card {
  background: #fff;
  border-radius: 16px;
  padding: 16px;
  display: flex;
  align-items: center;
  gap: 12px;
  box-shadow: 0 2px 12px rgba(0,0,0,0.06);
}

.feature-icon {
  width: 44px;
  height: 44px;
  border-radius: 12px;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 20px;
}

.feature-info {
  flex: 1;
}

.feature-name {
  font-size: 14px;
  font-weight: 600;
  color: #333;
}

.feature-desc {
  font-size: 11px;
  color: #999;
  margin-top: 2px;
}

.feature-arrow {
  color: #ccc;
}

/* 新闻预览 */
.news-preview {
  background: #fff;
  border-radius: 16px;
  overflow: hidden;
  box-shadow: 0 2px 12px rgba(0,0,0,0.06);
}

.news-item {
  display: flex;
  align-items: center;
  padding: 12px 16px;
  border-bottom: 1px solid #f5f5f5;
  gap: 10px;
}

.news-item:last-child {
  border-bottom: none;
}

.news-tag {
  font-size: 10px;
  padding: 2px 6px;
  border-radius: 4px;
  flex-shrink: 0;
}

.news-tag.kaoyan { background: #e8f4fd; color: #4facfe; }
.news-tag.toefl { background: #fff0e6; color: #ff9500; }
.news-tag.ielts { background: #f0e6ff; color: #9b59b6; }

.news-text {
  font-size: 13px;
  color: #333;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

/* 问题列表 */
.question-list {
  background: #fff;
  border-radius: 16px;
  overflow: hidden;
  box-shadow: 0 2px 12px rgba(0,0,0,0.06);
}

.question-item {
  display: flex;
  align-items: center;
  padding: 14px 16px;
  border-bottom: 1px solid #f5f5f5;
}

.question-item:last-child {
  border-bottom: none;
}

.question-index {
  width: 22px;
  height: 22px;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: #fff;
  border-radius: 6px;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 12px;
  font-weight: 600;
  margin-right: 12px;
}

.question-text {
  flex: 1;
  font-size: 14px;
  color: #333;
}

.question-arrow {
  color: #ccc;
}

/* 小贴士 */
.tips-card {
  margin: 0 16px 20px;
  background: linear-gradient(135deg, #fff9e6 0%, #fff3cd 100%);
  border-radius: 16px;
  padding: 16px;
  border: 1px solid #ffe066;
}

.tips-header {
  font-size: 14px;
  font-weight: 600;
  color: #d48806;
  display: flex;
  align-items: center;
  gap: 6px;
  margin-bottom: 8px;
}

.tips-content {
  font-size: 13px;
  color: #8c6e00;
  line-height: 1.6;
}
</style>
