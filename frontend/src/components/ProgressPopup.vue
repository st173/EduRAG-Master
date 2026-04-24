<template>
  <van-popup
    :show="show"
    position="bottom"
    :style="{ height: '80%' }"
    round
    @update:show="$emit('update:show', $event)"
  >
    <div class="progress-popup">
      <div class="popup-header">
        <h3>学习进度</h3>
        <van-icon name="cross" size="20" @click="$emit('update:show', false)" />
      </div>

      <!-- 周期选择 -->
      <div class="period-tabs">
        <span
          v-for="p in periods"
          :key="p.value"
          class="period-tab"
          :class="{ active: selectedPeriod === p.value }"
          @click="selectedPeriod = p.value"
        >
          {{ p.label }}
        </span>
      </div>

      <!-- 统计概览 -->
      <div class="stats-overview">
        <div class="overview-item">
          <div class="overview-value">{{ totalStudyTime }}</div>
          <div class="overview-label">总学习时长(分)</div>
        </div>
        <div class="overview-item">
          <div class="overview-value">{{ totalQuestions }}</div>
          <div class="overview-label">总答题数</div>
        </div>
        <div class="overview-item">
          <div class="overview-value">{{ avgCorrectRate }}%</div>
          <div class="overview-label">平均正确率</div>
        </div>
      </div>

      <!-- 进度图表 -->
      <div class="chart-section">
        <div class="section-title">学习趋势</div>
        <div class="chart-container">
          <div class="chart-bars">
            <div
              v-for="(item, index) in progressData"
              :key="index"
              class="chart-bar-wrapper"
            >
              <div class="chart-bar">
                <div
                  class="bar-fill"
                  :style="{ height: (item.correct_rate || 0) + '%' }"
                ></div>
              </div>
              <div class="chart-label">{{ formatDay(item.date) }}</div>
            </div>
          </div>
          <div class="chart-legend">
            <span class="legend-item">
              <span class="legend-color"></span>
              正确率
            </span>
          </div>
        </div>
      </div>

      <!-- 详细数据 -->
      <div class="detail-section">
        <div class="section-title">详细数据</div>
        <div class="detail-list">
          <div
            v-for="(item, index) in progressData"
            :key="index"
            class="detail-item"
          >
            <div class="detail-date">{{ item.date }}</div>
            <div class="detail-stats">
              <span>学习 {{ item.study_duration }}分钟</span>
              <span>答题 {{ item.questions_answered }}题</span>
              <span class="rate" :class="getRateClass(item.correct_rate)">
                正确率 {{ item.correct_rate }}%
              </span>
            </div>
          </div>
        </div>
      </div>
    </div>
  </van-popup>
</template>

<script setup>
import { ref, computed, watch } from 'vue'
import httpx from 'axios'

const props = defineProps({
  show: Boolean
})

const emit = defineEmits(['update:show'])

const progressData = ref([])
const selectedPeriod = ref('week')

const periods = [
  { label: '本周', value: 'week' },
  { label: '本月', value: 'month' },
]

const totalStudyTime = computed(() => {
  return progressData.value.reduce((sum, item) => sum + (item.study_duration || 0), 0)
})

const totalQuestions = computed(() => {
  return progressData.value.reduce((sum, item) => sum + (item.questions_answered || 0), 0)
})

const avgCorrectRate = computed(() => {
  if (progressData.value.length === 0) return 0
  const total = progressData.value.reduce((sum, item) => sum + (item.correct_rate || 0), 0)
  return Math.round(total / progressData.value.length)
})

const fetchProgress = async () => {
  try {
    const response = await httpx.get('/api/v1/learning/progress')
    progressData.value = response.data || []
  } catch (error) {
    console.error('获取进度失败:', error)
  }
}

const formatDay = (dateStr) => {
  if (!dateStr) return ''
  const date = new Date(dateStr)
  return `${date.getMonth() + 1}/${date.getDate()}`
}

const getRateClass = (rate) => {
  if (rate >= 80) return 'high'
  if (rate >= 60) return 'medium'
  return 'low'
}

watch(() => props.show, (val) => {
  if (val) fetchProgress()
})
</script>

<style scoped>
.progress-popup {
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

.period-tabs {
  display: flex;
  padding: 12px 16px;
  gap: 10px;
  background: #fff;
}

.period-tab {
  padding: 8px 20px;
  border-radius: 20px;
  font-size: 13px;
  color: #666;
  background: #f5f5f5;
}

.period-tab.active {
  background: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%);
  color: #fff;
}

.stats-overview {
  display: flex;
  background: #fff;
  padding: 20px;
  margin: 16px;
  border-radius: 12px;
  box-shadow: 0 2px 8px rgba(0,0,0,0.04);
}

.overview-item {
  flex: 1;
  text-align: center;
}

.overview-value {
  font-size: 24px;
  font-weight: 700;
  color: #4facfe;
}

.overview-label {
  font-size: 12px;
  color: #999;
  margin-top: 4px;
}

.chart-section {
  background: #fff;
  margin: 0 16px 16px;
  border-radius: 12px;
  padding: 16px;
  box-shadow: 0 2px 8px rgba(0,0,0,0.04);
}

.section-title {
  font-size: 14px;
  font-weight: 600;
  color: #333;
  margin-bottom: 12px;
}

.chart-container {
  height: 150px;
}

.chart-bars {
  display: flex;
  align-items: flex-end;
  justify-content: space-around;
  height: 120px;
  padding: 0 10px;
}

.chart-bar-wrapper {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 8px;
}

.chart-bar {
  width: 24px;
  height: 80px;
  background: #f0f0f0;
  border-radius: 4px;
  display: flex;
  align-items: flex-end;
  overflow: hidden;
}

.bar-fill {
  width: 100%;
  background: linear-gradient(180deg, #4facfe 0%, #00f2fe 100%);
  border-radius: 4px;
  transition: height 0.3s;
}

.chart-label {
  font-size: 10px;
  color: #999;
}

.chart-legend {
  display: flex;
  justify-content: center;
  margin-top: 10px;
}

.legend-item {
  display: flex;
  align-items: center;
  gap: 6px;
  font-size: 12px;
  color: #666;
}

.legend-color {
  width: 12px;
  height: 12px;
  background: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%);
  border-radius: 2px;
}

.detail-section {
  flex: 1;
  background: #fff;
  margin: 0 16px 16px;
  border-radius: 12px;
  padding: 16px;
  overflow-y: auto;
}

.detail-list {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.detail-item {
  padding: 12px;
  background: #f7f8fa;
  border-radius: 8px;
}

.detail-date {
  font-size: 13px;
  font-weight: 600;
  color: #333;
  margin-bottom: 6px;
}

.detail-stats {
  display: flex;
  gap: 12px;
  font-size: 12px;
  color: #666;
}

.detail-stats .rate {
  font-weight: 600;
}

.detail-stats .rate.high {
  color: #43e97b;
}

.detail-stats .rate.medium {
  color: #fa709a;
}

.detail-stats .rate.low {
  color: #ff6b6b;
}
</style>
