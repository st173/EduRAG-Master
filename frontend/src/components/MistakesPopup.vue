<template>
  <van-popup
    :show="show"
    position="bottom"
    :style="{ height: '80%' }"
    round
    @update:show="$emit('update:show', $event)"
  >
    <div class="mistakes-popup">
      <div class="popup-header">
        <h3>错题本</h3>
        <van-icon name="cross" size="20" @click="$emit('update:show', false)" />
      </div>

      <!-- 筛选 -->
      <div class="filter-bar">
        <van-dropdown-menu>
          <van-dropdown-item v-model="filterType" :options="filterOptions" />
        </van-dropdown-menu>
      </div>

      <!-- 错题列表 -->
      <div class="mistakes-list" v-if="!loading">
        <div
          v-for="mistake in filteredMistakes"
          :key="mistake.id"
          class="mistake-card"
          @click="showMistakeDetail(mistake)"
        >
          <div class="mistake-header">
            <span class="knowledge-tag">{{ mistake.knowledge_point }}</span>
            <span class="review-date">复习: {{ formatDate(mistake.next_review) }}</span>
          </div>
          <div class="question-text">{{ mistake.question_content }}</div>
          <div class="answer-row">
            <span class="wrong-answer">你的答案: {{ mistake.user_answer }}</span>
            <span class="correct-answer">正确答案: {{ mistake.correct_answer }}</span>
          </div>
        </div>

        <van-empty v-if="filteredMistakes.length === 0" description="暂无错题" />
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
        <div class="detail-content" v-if="selectedMistake">
          <div class="detail-header">
            <span class="knowledge-tag large">{{ selectedMistake.knowledge_point }}</span>
          </div>
          <div class="detail-question">{{ selectedMistake.question_content }}</div>

          <div class="answer-section">
            <div class="answer-item wrong">
              <div class="answer-label">你的答案</div>
              <div class="answer-value">{{ selectedMistake.user_answer }}</div>
            </div>
            <div class="answer-item correct">
              <div class="answer-label">正确答案</div>
              <div class="answer-value">{{ selectedMistake.correct_answer }}</div>
            </div>
          </div>

          <div class="explanation-section">
            <div class="section-title">解析</div>
            <div class="explanation-text">{{ selectedMistake.explanation }}</div>
          </div>

          <div class="action-buttons">
            <van-button type="primary" block round @click="reviewMistake(true)">
              我已掌握
            </van-button>
            <van-button plain block round @click="reviewMistake(false)" style="margin-top: 10px;">
              需要复习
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

const props = defineProps({
  show: Boolean
})

const emit = defineEmits(['update:show'])

const mistakes = ref([])
const loading = ref(false)
const filterType = ref(0)
const showDetail = ref(false)
const selectedMistake = ref(null)

const filterOptions = [
  { text: '全部', value: 0 },
  { text: '语法', value: 1 },
  { text: '阅读理解', value: 2 },
  { text: '翻译技巧', value: 3 },
]

const filteredMistakes = computed(() => {
  if (filterType.value === 0) return mistakes.value
  const types = ['', '语法', '阅读理解', '翻译技巧']
  return mistakes.value.filter(m => m.knowledge_point === types[filterType.value])
})

const fetchMistakes = async () => {
  loading.value = true
  try {
    const response = await httpx.get('/api/v1/learning/mistakes')
    mistakes.value = response.data || []
  } catch (error) {
    console.error('获取错题失败:', error)
  } finally {
    loading.value = false
  }
}

const showMistakeDetail = (mistake) => {
  selectedMistake.value = mistake
  showDetail.value = true
}

const reviewMistake = async (correct) => {
  if (!selectedMistake.value) return

  try {
    await httpx.post(`/api/v1/learning/mistakes/${selectedMistake.value.id}/review?correct=${correct}`)
    showToast(correct ? '已标记为掌握' : '已安排复习')
    showDetail.value = false
    fetchMistakes()
  } catch (error) {
    console.error('复习记录失败:', error)
  }
}

const formatDate = (dateStr) => {
  if (!dateStr) return ''
  const date = new Date(dateStr)
  return `${date.getMonth() + 1}/${date.getDate()}`
}

watch(() => props.show, (val) => {
  if (val) fetchMistakes()
})
</script>

<style scoped>
.mistakes-popup {
  height: 100%;
  display: flex;
  flex-direction: column;
}

.popup-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 16px 20px;
  border-bottom: 1px solid #eee;
}

.popup-header h3 {
  margin: 0;
  font-size: 18px;
  color: #333;
}

.filter-bar {
  padding: 10px 16px;
  background: #f7f8fa;
}

.mistakes-list {
  flex: 1;
  overflow-y: auto;
  padding: 16px;
}

.mistake-card {
  background: #fff;
  border-radius: 12px;
  padding: 16px;
  margin-bottom: 12px;
  box-shadow: 0 2px 8px rgba(0,0,0,0.04);
}

.mistake-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 10px;
}

.knowledge-tag {
  font-size: 11px;
  padding: 3px 8px;
  background: linear-gradient(135deg, #ff6b6b 0%, #ee5a5a 100%);
  color: #fff;
  border-radius: 4px;
}

.knowledge-tag.large {
  font-size: 13px;
  padding: 5px 12px;
}

.review-date {
  font-size: 11px;
  color: #999;
}

.question-text {
  font-size: 14px;
  color: #333;
  line-height: 1.6;
  margin-bottom: 10px;
}

.answer-row {
  display: flex;
  gap: 12px;
  font-size: 12px;
}

.wrong-answer {
  color: #ff6b6b;
}

.correct-answer {
  color: #43e97b;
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
  margin-bottom: 16px;
}

.detail-question {
  font-size: 16px;
  font-weight: 600;
  color: #333;
  line-height: 1.6;
  margin-bottom: 20px;
}

.answer-section {
  display: flex;
  gap: 12px;
  margin-bottom: 20px;
}

.answer-item {
  flex: 1;
  padding: 12px;
  border-radius: 8px;
}

.answer-item.wrong {
  background: #fff0f0;
  border: 1px solid #ffcccc;
}

.answer-item.correct {
  background: #f0fff0;
  border: 1px solid #ccffcc;
}

.answer-label {
  font-size: 12px;
  color: #999;
  margin-bottom: 4px;
}

.answer-value {
  font-size: 14px;
  font-weight: 600;
}

.answer-item.wrong .answer-value {
  color: #ff6b6b;
}

.answer-item.correct .answer-value {
  color: #43e97b;
}

.explanation-section {
  background: #f7f8fa;
  border-radius: 8px;
  padding: 16px;
  margin-bottom: 20px;
}

.section-title {
  font-size: 14px;
  font-weight: 600;
  color: #333;
  margin-bottom: 8px;
}

.explanation-text {
  font-size: 14px;
  color: #666;
  line-height: 1.7;
}

.action-buttons {
  margin-top: 20px;
}
</style>
