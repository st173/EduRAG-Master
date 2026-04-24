<template>
  <van-popup
    :show="show"
    position="bottom"
    :style="{ height: '80%' }"
    round
    @update:show="$emit('update:show', $event)"
  >
    <div class="knowledge-popup">
      <div class="popup-header">
        <h3>知识点掌握</h3>
        <van-icon name="cross" size="20" @click="$emit('update:show', false)" />
      </div>

      <!-- 筛选 -->
      <div class="filter-row">
        <van-dropdown-menu>
          <van-dropdown-item v-model="filterCategory" :options="categoryOptions" />
          <van-dropdown-item v-model="filterMastery" :options="masteryOptions" />
        </van-dropdown-menu>
      </div>

      <!-- 掌握度概览 -->
      <div class="mastery-overview">
        <div class="overview-item">
          <div class="overview-dot mastered"></div>
          <span>已掌握 {{ masteryCount.mastered }}</span>
        </div>
        <div class="overview-item">
          <div class="overview-dot familiar"></div>
          <span>熟悉 {{ masteryCount.familiar }}</span>
        </div>
        <div class="overview-item">
          <div class="overview-dot unknown"></div>
          <span>未掌握 {{ masteryCount.unknown }}</span>
        </div>
      </div>

      <!-- 知识点列表 -->
      <div class="knowledge-list" v-if="!loading">
        <div
          v-for="point in filteredPoints"
          :key="point.id"
          class="knowledge-card"
          @click="showPointDetail(point)"
        >
          <div class="card-header">
            <span class="point-name">{{ point.name }}</span>
            <span class="mastery-badge" :class="point.mastery">
              {{ getMasteryLabel(point.mastery) }}
            </span>
          </div>
          <div class="card-body">
            <span class="category-tag">{{ point.category }}</span>
            <div class="stats-row">
              <span>练习 {{ point.practice_count }} 次</span>
              <span class="rate" :class="getRateClass(point.correct_rate)">
                正确率 {{ point.correct_rate }}%
              </span>
            </div>
          </div>
          <div class="progress-bar">
            <div
              class="progress-fill"
              :class="point.mastery"
              :style="{ width: point.correct_rate + '%' }"
            ></div>
          </div>
        </div>

        <van-empty v-if="filteredPoints.length === 0" description="暂无知识点" />
      </div>

      <div class="loading-area" v-else>
        <van-loading size="24px">加载中...</van-loading>
      </div>

      <!-- 详情弹窗 -->
      <van-popup
        v-model:show="showDetail"
        position="bottom"
        :style="{ height: '60%' }"
        round
      >
        <div class="detail-content" v-if="selectedPoint">
          <div class="detail-header">
            <div class="point-title">{{ selectedPoint.name }}</div>
            <span class="mastery-badge large" :class="selectedPoint.mastery">
              {{ getMasteryLabel(selectedPoint.mastery) }}
            </span>
          </div>

          <div class="detail-stats">
            <div class="stat-item">
              <div class="stat-value">{{ selectedPoint.practice_count }}</div>
              <div class="stat-label">练习次数</div>
            </div>
            <div class="stat-item">
              <div class="stat-value">{{ selectedPoint.correct_count }}</div>
              <div class="stat-label">正确次数</div>
            </div>
            <div class="stat-item">
              <div class="stat-value">{{ selectedPoint.correct_rate }}%</div>
              <div class="stat-label">正确率</div>
            </div>
          </div>

          <div class="detail-section" v-if="selectedPoint.recent_mistakes?.length">
            <div class="section-title">最近错误</div>
            <div class="mistake-list">
              <div
                v-for="(mistake, index) in selectedPoint.recent_mistakes"
                :key="index"
                class="mistake-item"
              >
                <van-icon name="warning-o" color="#ff6b6b" />
                <span>{{ mistake }}</span>
              </div>
            </div>
          </div>

          <div class="detail-section" v-if="selectedPoint.related_points?.length">
            <div class="section-title">相关知识点</div>
            <div class="related-tags">
              <span
                v-for="(point, index) in selectedPoint.related_points"
                :key="index"
                class="related-tag"
              >
                {{ point }}
              </span>
            </div>
          </div>

          <div class="action-buttons">
            <van-button type="primary" block round @click="startPractice">
              开始练习
            </van-button>
          </div>
        </div>
      </van-popup>
    </div>
  </van-popup>
</template>

<script setup>
import { ref, computed, watch } from 'vue'
import httpx from 'axios'
import { showToast } from 'vant'
import { useRouter } from 'vue-router'

const props = defineProps({
  show: Boolean
})

const emit = defineEmits(['update:show'])
const router = useRouter()

const knowledgePoints = ref([])
const loading = ref(false)
const filterCategory = ref(0)
const filterMastery = ref(0)
const showDetail = ref(false)
const selectedPoint = ref(null)

const categoryOptions = [
  { text: '全部类别', value: 0 },
  { text: '语法', value: 1 },
  { text: '技巧', value: 2 },
]

const masteryOptions = [
  { text: '全部状态', value: 0 },
  { text: '已掌握', value: 1 },
  { text: '熟悉', value: 2 },
  { text: '未掌握', value: 3 },
]

const filteredPoints = computed(() => {
  let points = knowledgePoints.value

  if (filterCategory.value !== 0) {
    const categories = ['', '语法', '技巧']
    points = points.filter(p => p.category === categories[filterCategory.value])
  }

  if (filterMastery.value !== 0) {
    const masteries = ['', 'mastered', 'familiar', 'unknown']
    points = points.filter(p => p.mastery === masteries[filterMastery.value])
  }

  return points
})

const masteryCount = computed(() => {
  return {
    mastered: knowledgePoints.value.filter(p => p.mastery === 'mastered').length,
    familiar: knowledgePoints.value.filter(p => p.mastery === 'familiar').length,
    unknown: knowledgePoints.value.filter(p => p.mastery === 'unknown').length,
  }
})

const fetchKnowledgePoints = async () => {
  loading.value = true
  try {
    const response = await httpx.get('/api/v1/learning/knowledge-points')
    knowledgePoints.value = response.data.items || []
  } catch (error) {
    console.error('获取知识点失败:', error)
  } finally {
    loading.value = false
  }
}

const showPointDetail = async (point) => {
  try {
    const response = await httpx.get(`/api/v1/learning/knowledge-points/${point.id}`)
    selectedPoint.value = response.data
    showDetail.value = true
  } catch (error) {
    console.error('获取详情失败:', error)
  }
}

const getMasteryLabel = (mastery) => {
  const labels = {
    mastered: '已掌握',
    familiar: '熟悉',
    unknown: '未掌握'
  }
  return labels[mastery] || mastery
}

const getRateClass = (rate) => {
  if (rate >= 80) return 'high'
  if (rate >= 60) return 'medium'
  return 'low'
}

const startPractice = () => {
  showDetail.value = false
  emit('update:show', false)
  router.push('/chat')
  showToast('请在问答中练习该知识点')
}

watch(() => props.show, (val) => {
  if (val) fetchKnowledgePoints()
})
</script>

<style scoped>
.knowledge-popup {
  height: 100%;
  display: flex;
  flex-direction: column;
  background: #f7f8fa;
}

.popup-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 16px 20px;
  background: #fff;
  border-bottom: 1px solid #eee;
}

.popup-header h3 {
  margin: 0;
  font-size: 18px;
  color: #333;
}

.filter-row {
  background: #fff;
}

.mastery-overview {
  display: flex;
  justify-content: center;
  gap: 24px;
  padding: 16px;
  background: #fff;
  margin-bottom: 12px;
}

.overview-item {
  display: flex;
  align-items: center;
  gap: 6px;
  font-size: 13px;
  color: #666;
}

.overview-dot {
  width: 10px;
  height: 10px;
  border-radius: 50%;
}

.overview-dot.mastered {
  background: #43e97b;
}

.overview-dot.familiar {
  background: #4facfe;
}

.overview-dot.unknown {
  background: #ff6b6b;
}

.knowledge-list {
  flex: 1;
  overflow-y: auto;
  padding: 0 16px 16px;
}

.knowledge-card {
  background: #fff;
  border-radius: 12px;
  padding: 16px;
  margin-bottom: 12px;
  box-shadow: 0 2px 8px rgba(0,0,0,0.04);
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 10px;
}

.point-name {
  font-size: 15px;
  font-weight: 600;
  color: #333;
}

.mastery-badge {
  font-size: 11px;
  padding: 3px 8px;
  border-radius: 4px;
}

.mastery-badge.mastered {
  background: #e8f9f0;
  color: #43e97b;
}

.mastery-badge.familiar {
  background: #e8f4fd;
  color: #4facfe;
}

.mastery-badge.unknown {
  background: #fff0f0;
  color: #ff6b6b;
}

.mastery-badge.large {
  font-size: 13px;
  padding: 5px 12px;
}

.card-body {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.category-tag {
  font-size: 12px;
  padding: 2px 8px;
  background: #f5f5f5;
  border-radius: 4px;
  color: #666;
}

.stats-row {
  display: flex;
  gap: 12px;
  font-size: 12px;
  color: #999;
}

.stats-row .rate {
  font-weight: 600;
}

.stats-row .rate.high {
  color: #43e97b;
}

.stats-row .rate.medium {
  color: #4facfe;
}

.stats-row .rate.low {
  color: #ff6b6b;
}

.progress-bar {
  height: 4px;
  background: #f0f0f0;
  border-radius: 2px;
  margin-top: 12px;
  overflow: hidden;
}

.progress-fill {
  height: 100%;
  border-radius: 2px;
  transition: width 0.3s;
}

.progress-fill.mastered {
  background: linear-gradient(90deg, #43e97b 0%, #38f9d7 100%);
}

.progress-fill.familiar {
  background: linear-gradient(90deg, #4facfe 0%, #00f2fe 100%);
}

.progress-fill.unknown {
  background: linear-gradient(90deg, #ff6b6b 0%, #ee5a5a 100%);
}

.loading-area {
  flex: 1;
  display: flex;
  align-items: center;
  justify-content: center;
}

/* 详情弹窗 */
.detail-content {
  padding: 20px;
  height: 100%;
  overflow-y: auto;
}

.detail-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
}

.point-title {
  font-size: 20px;
  font-weight: 700;
  color: #333;
}

.detail-stats {
  display: flex;
  background: #f7f8fa;
  border-radius: 12px;
  padding: 16px;
  margin-bottom: 20px;
}

.stat-item {
  flex: 1;
  text-align: center;
}

.stat-value {
  font-size: 24px;
  font-weight: 700;
  color: #4facfe;
}

.stat-label {
  font-size: 12px;
  color: #999;
  margin-top: 4px;
}

.detail-section {
  margin-bottom: 20px;
}

.section-title {
  font-size: 14px;
  font-weight: 600;
  color: #333;
  margin-bottom: 12px;
}

.mistake-list {
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.mistake-item {
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 13px;
  color: #666;
  padding: 10px;
  background: #fff5f5;
  border-radius: 8px;
}

.related-tags {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
}

.related-tag {
  padding: 6px 12px;
  background: #f0f0f0;
  border-radius: 20px;
  font-size: 13px;
  color: #666;
}

.action-buttons {
  margin-top: 20px;
}
</style>
