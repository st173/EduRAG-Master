<template>
  <div class="news-page">
    <!-- 头部 -->
    <div class="news-header">
      <div class="header-title">
        <span class="header-icon">📰</span>
        每日资讯
      </div>
      <div class="header-subtitle">{{ todayDate }}</div>
    </div>

    <!-- 分类标签 -->
    <div class="category-tabs">
      <div
        v-for="cat in categories"
        :key="cat.key"
        class="category-tab"
        :class="{ active: selectedCategory === cat.key }"
        @click="selectCategory(cat.key)"
      >
        <span class="cat-icon">{{ cat.icon }}</span>
        {{ cat.name }}
      </div>
    </div>

    <!-- 刷新按钮 -->
    <div class="refresh-bar">
      <van-button size="small" plain @click="refreshNews" :loading="refreshing">
        <template #icon>
          <van-icon name="replay" />
        </template>
        刷新资讯
      </van-button>
      <span class="update-time">更新于: {{ updateTime }}</span>
    </div>

    <!-- 新闻列表 -->
    <div class="news-list">
      <van-pull-refresh v-model="refreshing" @refresh="refreshNews">
        <div v-if="loading" class="loading-area">
          <van-loading size="24px">加载中...</van-loading>
        </div>

        <div v-else-if="filteredNews.length === 0" class="empty-area">
          <van-empty description="暂无资讯" />
        </div>

        <div v-else>
          <div
            v-for="news in filteredNews"
            :key="news.id"
            class="news-card"
            @click="showDetail(news)"
          >
            <div class="news-header-bar">
              <span class="news-category" :class="news.category">
                {{ getCategoryName(news.category) }}
              </span>
              <span class="news-date">{{ news.date }}</span>
            </div>
            <div class="news-title">{{ news.title }}</div>
            <div class="news-summary">{{ news.summary }}</div>
            <div class="news-footer">
              <span class="news-source">📌 {{ news.source }}</span>
              <van-icon name="arrow" />
            </div>
          </div>
        </div>
      </van-pull-refresh>
    </div>

    <!-- 详情弹窗 -->
    <van-popup
      v-model:show="showDetailPopup"
      position="bottom"
      :style="{ height: '70%' }"
      round
    >
      <div class="detail-popup" v-if="selectedNews">
        <div class="detail-header">
          <span class="detail-category" :class="selectedNews.category">
            {{ getCategoryName(selectedNews.category) }}
          </span>
          <van-icon name="cross" size="20" @click="showDetailPopup = false" />
        </div>
        <div class="detail-title">{{ selectedNews.title }}</div>
        <div class="detail-meta">
          <span>{{ selectedNews.date }}</span>
          <span>·</span>
          <span>{{ selectedNews.source }}</span>
        </div>
        <div class="detail-content">{{ selectedNews.content }}</div>

        <div class="tips-section" v-if="selectedNews.tips">
          <div class="tips-header">
            <span class="tips-icon">💡</span>
            备考小贴士
          </div>
          <div class="tips-content">{{ selectedNews.tips }}</div>
        </div>

        <div class="action-bar">
          <van-button type="primary" block round @click="askAboutNews">
            了解更多
          </van-button>
        </div>
      </div>
    </van-popup>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import httpx from 'axios'

const router = useRouter()

const news = ref([])
const loading = ref(true)
const refreshing = ref(false)
const selectedCategory = ref('all')
const showDetailPopup = ref(false)
const selectedNews = ref(null)
const updateTime = ref('')

const todayDate = computed(() => {
  const now = new Date()
  return `${now.getFullYear()}年${now.getMonth() + 1}月${now.getDate()}日`
})

const categories = ref([
  { key: 'all', name: '全部', icon: '📋' },
  { key: 'kaoyan', name: '考研', icon: '📚' },
  { key: 'toefl', name: '托福', icon: '🌍' },
  { key: 'ielts', name: '雅思', icon: '✈️' },
])

const filteredNews = computed(() => {
  if (selectedCategory.value === 'all') {
    return news.value
  }
  return news.value.filter(n => n.category === selectedCategory.value)
})

const selectCategory = (key) => {
  selectedCategory.value = key
}

const getCategoryName = (category) => {
  const map = {
    kaoyan: '考研',
    toefl: '托福',
    ielts: '雅思',
  }
  return map[category] || category
}

const fetchNews = async () => {
  loading.value = true
  try {
    const response = await httpx.get('/api/v1/news/')
    news.value = response.data.news || []
    updateTime.value = new Date().toLocaleTimeString()
  } catch (error) {
    console.error('获取新闻失败:', error)
  } finally {
    loading.value = false
  }
}

const refreshNews = async () => {
  refreshing.value = true
  try {
    const response = await httpx.get('/api/v1/news/refresh')
    news.value = response.data.news || []
    updateTime.value = new Date().toLocaleTimeString()
  } catch (error) {
    console.error('刷新新闻失败:', error)
  } finally {
    refreshing.value = false
  }
}

const showDetail = (item) => {
  selectedNews.value = item
  showDetailPopup.value = true
}

const askAboutNews = () => {
  if (selectedNews.value) {
    showDetailPopup.value = false
    router.push({ path: '/chat', query: { q: selectedNews.value.title } })
  }
}

onMounted(() => {
  fetchNews()
})
</script>

<style scoped>
.news-page {
  min-height: 100vh;
  background: #f5f7fa;
  padding-bottom: 80px;
}

/* 头部 */
.news-header {
  background: linear-gradient(135deg, #11998e 0%, #38ef7d 100%);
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

/* 分类标签 */
.category-tabs {
  display: flex;
  padding: 12px 16px;
  gap: 10px;
  background: #fff;
  overflow-x: auto;
}

.category-tab {
  flex-shrink: 0;
  padding: 8px 16px;
  background: #f5f7fa;
  border-radius: 20px;
  font-size: 13px;
  color: #666;
  display: flex;
  align-items: center;
  gap: 4px;
}

.category-tab.active {
  background: linear-gradient(135deg, #11998e 0%, #38ef7d 100%);
  color: #fff;
}

.cat-icon {
  font-size: 14px;
}

/* 刷新栏 */
.refresh-bar {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 10px 16px;
  background: #fff;
  border-bottom: 1px solid #eee;
}

.update-time {
  font-size: 12px;
  color: #999;
}

/* 新闻列表 */
.news-list {
  padding: 16px;
}

.loading-area,
.empty-area {
  padding: 40px;
  text-align: center;
}

/* 新闻卡片 */
.news-card {
  background: #fff;
  border-radius: 12px;
  padding: 16px;
  margin-bottom: 12px;
  box-shadow: 0 2px 8px rgba(0,0,0,0.04);
}

.news-header-bar {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 10px;
}

.news-category {
  font-size: 11px;
  padding: 3px 8px;
  border-radius: 4px;
  font-weight: 500;
}

.news-category.kaoyan {
  background: #e8f4fd;
  color: #4facfe;
}

.news-category.toefl {
  background: #fff0e6;
  color: #ff9500;
}

.news-category.ielts {
  background: #f0e6ff;
  color: #9b59b6;
}

.news-date {
  font-size: 11px;
  color: #999;
}

.news-title {
  font-size: 16px;
  font-weight: 600;
  color: #333;
  line-height: 1.4;
  margin-bottom: 8px;
}

.news-summary {
  font-size: 13px;
  color: #666;
  line-height: 1.5;
}

.news-footer {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-top: 12px;
  padding-top: 12px;
  border-top: 1px solid #f5f5f5;
}

.news-source {
  font-size: 12px;
  color: #999;
}

/* 详情弹窗 */
.detail-popup {
  padding: 20px;
  height: 100%;
  overflow-y: auto;
}

.detail-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 16px;
}

.detail-category {
  font-size: 12px;
  padding: 4px 10px;
  border-radius: 6px;
  font-weight: 500;
}

.detail-category.kaoyan {
  background: #e8f4fd;
  color: #4facfe;
}

.detail-category.toefl {
  background: #fff0e6;
  color: #ff9500;
}

.detail-category.ielts {
  background: #f0e6ff;
  color: #9b59b6;
}

.detail-title {
  font-size: 20px;
  font-weight: 700;
  color: #333;
  line-height: 1.4;
  margin-bottom: 12px;
}

.detail-meta {
  font-size: 12px;
  color: #999;
  margin-bottom: 20px;
}

.detail-content {
  font-size: 15px;
  color: #333;
  line-height: 1.8;
  margin-bottom: 24px;
}

.tips-section {
  background: linear-gradient(135deg, #fff9e6 0%, #fff3cd 100%);
  border-radius: 12px;
  padding: 16px;
  border: 1px solid #ffe066;
  margin-bottom: 24px;
}

.tips-header {
  font-size: 14px;
  font-weight: 600;
  color: #d48806;
  display: flex;
  align-items: center;
  gap: 6px;
  margin-bottom: 10px;
}

.tips-icon {
  font-size: 16px;
}

.tips-content {
  font-size: 14px;
  color: #8c6e00;
  line-height: 1.6;
}

.action-bar {
  margin-top: 20px;
}
</style>
