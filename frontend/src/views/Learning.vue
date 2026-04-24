<template>
  <div class="learning-page">
    <!-- 头部 -->
    <div class="learning-header">
      <div class="header-title">
        <span class="header-icon">📊</span>
        学习中心
      </div>
      <div class="header-subtitle">记录你的每一次进步</div>
    </div>

    <!-- 学习统计卡片 -->
    <div class="stats-card">
      <div class="stats-row">
        <div class="stat-item">
          <div class="stat-value">{{ stats.total_study_time }}</div>
          <div class="stat-label">学习时长(分)</div>
        </div>
        <div class="stat-divider"></div>
        <div class="stat-item">
          <div class="stat-value">{{ stats.total_questions }}</div>
          <div class="stat-label">答题数量</div>
        </div>
        <div class="stat-divider"></div>
        <div class="stat-item">
          <div class="stat-value">{{ stats.correct_rate }}%</div>
          <div class="stat-label">正确率</div>
        </div>
      </div>
      <div class="stats-progress">
        <div class="progress-bar">
          <div class="progress-fill" :style="{ width: stats.correct_rate + '%' }"></div>
        </div>
        <div class="progress-label">已掌握 {{ stats.mastered_points }} 个知识点</div>
      </div>
    </div>

    <!-- 功能入口 -->
    <div class="feature-section">
      <div class="section-title">
        <span class="icon">🎯</span>
        学习功能
      </div>
      <div class="feature-grid">
        <div class="feature-item" @click="showMistakes = true">
          <div class="feature-icon" style="background: linear-gradient(135deg, #ff6b6b 0%, #ee5a5a 100%);">
            ❌
          </div>
          <div class="feature-name">错题本</div>
          <div class="feature-count">{{ stats.total_mistakes }}题</div>
        </div>
        <div class="feature-item" @click="showProgress = true">
          <div class="feature-icon" style="background: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%);">
            📈
          </div>
          <div class="feature-name">学习进度</div>
          <div class="feature-count">查看详情</div>
        </div>
        <div class="feature-item" @click="showPlan = true">
          <div class="feature-icon" style="background: linear-gradient(135deg, #43e97b 0%, #38f9d7 100%);">
            📅
          </div>
          <div class="feature-name">学习计划</div>
          <div class="feature-count">今日{{ todayTaskCount }}项</div>
        </div>
        <div class="feature-item" @click="showKnowledge = true">
          <div class="feature-icon" style="background: linear-gradient(135deg, #fa709a 0%, #fee140 100%);">
            📚
          </div>
          <div class="feature-name">知识点</div>
          <div class="feature-count">{{ stats.mastered_points }}个已掌握</div>
        </div>
      </div>
    </div>

    <!-- 薄弱知识点 -->
    <div class="weak-section" v-if="stats.weak_points?.length">
      <div class="section-title">
        <span class="icon">⚠️</span>
        薄弱知识点
      </div>
      <div class="weak-tags">
        <span
          v-for="(point, index) in stats.weak_points"
          :key="index"
          class="weak-tag"
          @click="askAboutWeak(point)"
        >
          {{ point }}
        </span>
      </div>
    </div>

    <!-- 今日任务 -->
    <div class="task-section">
      <div class="section-title">
        <span class="icon">✅</span>
        今日任务
      </div>
      <div class="task-list" v-if="!taskLoading">
        <div
          v-for="task in tasks"
          :key="task.id"
          class="task-item"
          :class="{ done: task.done }"
          @click="completeTask(task)"
        >
          <van-checkbox v-model="task.done" shape="square" />
          <div class="task-info">
            <div class="task-title">{{ task.title }}</div>
            <div class="task-desc">{{ task.desc }}</div>
          </div>
          <div class="task-points">+{{ task.points }}分</div>
        </div>
      </div>
      <div class="loading-area" v-else>
        <van-loading size="24px">加载中...</van-loading>
      </div>
    </div>

    <!-- 学习建议 -->
    <div class="tips-section">
      <div class="section-title">
        <span class="icon">💡</span>
        学习建议
      </div>
      <div class="tips-list">
        <div v-for="(tip, i) in tips" :key="i" class="tip-item">
          <span class="tip-icon">💡</span>
          <span class="tip-text">{{ tip }}</span>
        </div>
      </div>
    </div>

    <!-- 连续学习天数 -->
    <div class="streak-card">
      <div class="streak-content">
        <div class="streak-icon">🔥</div>
        <div class="streak-info">
          <div class="streak-value">连续学习 {{ streakDays }} 天</div>
          <div class="streak-label">继续保持，你很棒！</div>
        </div>
      </div>
    </div>

    <!-- 弹窗组件 -->
    <MistakesPopup v-model:show="showMistakes" />
    <ProgressPopup v-model:show="showProgress" />
    <PlanPopup v-model:show="showPlan" />
    <KnowledgePopup v-model:show="showKnowledge" />
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { showToast } from 'vant'
import httpx from 'axios'
import MistakesPopup from '@/components/MistakesPopup.vue'
import ProgressPopup from '@/components/ProgressPopup.vue'
import PlanPopup from '@/components/PlanPopup.vue'
import KnowledgePopup from '@/components/KnowledgePopup.vue'

const router = useRouter()

const stats = ref({
  total_questions: 0,
  correct_rate: 0,
  total_study_time: 0,
  total_mistakes: 0,
  mastered_points: 0,
  weak_points: []
})

const tasks = ref([])
const taskLoading = ref(false)
const todayTaskCount = ref(0)
const streakDays = ref(7)

const tips = ref([
  '建议每天坚持阅读练习，提升语感',
  '注意复习错题，避免重复错误',
  '可以尝试做笔记加深记忆',
])

const showMistakes = ref(false)
const showProgress = ref(false)
const showPlan = ref(false)
const showKnowledge = ref(false)

const fetchStats = async () => {
  try {
    const response = await httpx.get('/api/v1/learning/stats')
    stats.value = response.data
  } catch (error) {
    console.error('获取统计失败:', error)
  }
}

const fetchTodayTasks = async () => {
  taskLoading.value = true
  try {
    const response = await httpx.get('/api/v1/learning/plan/today')
    tasks.value = response.data.tasks || []
    todayTaskCount.value = response.data.total || 0
  } catch (error) {
    console.error('获取任务失败:', error)
  } finally {
    taskLoading.value = false
  }
}

const completeTask = async (task) => {
  if (task.done) return

  try {
    await httpx.post(`/api/v1/learning/plan/task/${task.id}/complete`)
    task.done = true
    showToast(`完成任务，获得 ${task.points} 积分！`)
  } catch (error) {
    console.error('完成任务失败:', error)
  }
}

const askAboutWeak = (point) => {
  router.push({ path: '/chat', query: { q: `请帮我讲解${point}的知识点` } })
}

onMounted(() => {
  fetchStats()
  fetchTodayTasks()
})
</script>

<style scoped>
.learning-page {
  min-height: 100vh;
  background: linear-gradient(180deg, #e8f4fd 0%, #fff 30%);
  padding-bottom: 80px;
}

/* 头部 */
.learning-header {
  background: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%);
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

/* 统计卡片 */
.stats-card {
  background: #fff;
  margin: -20px 16px 16px;
  border-radius: 16px;
  padding: 20px;
  box-shadow: 0 4px 20px rgba(0,0,0,0.1);
}

.stats-row {
  display: flex;
  align-items: center;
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

.stat-divider {
  width: 1px;
  height: 40px;
  background: #eee;
}

.stats-progress {
  margin-top: 16px;
}

.progress-bar {
  height: 8px;
  background: #eee;
  border-radius: 4px;
  overflow: hidden;
}

.progress-fill {
  height: 100%;
  background: linear-gradient(90deg, #4facfe 0%, #00f2fe 100%);
  border-radius: 4px;
  transition: width 0.3s;
}

.progress-label {
  font-size: 12px;
  color: #999;
  margin-top: 8px;
  text-align: center;
}

/* 区块标题 */
.section-title {
  font-size: 16px;
  font-weight: 600;
  color: #333;
  margin-bottom: 12px;
  display: flex;
  align-items: center;
  gap: 8px;
}

.section-title .icon {
  font-size: 18px;
}

/* 功能入口 */
.feature-section {
  padding: 16px;
}

.feature-grid {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 12px;
}

.feature-item {
  background: #fff;
  border-radius: 16px;
  padding: 16px;
  text-align: center;
  box-shadow: 0 2px 12px rgba(0,0,0,0.06);
  cursor: pointer;
  transition: transform 0.2s;
}

.feature-item:active {
  transform: scale(0.98);
}

.feature-icon {
  width: 48px;
  height: 48px;
  border-radius: 14px;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 22px;
  margin: 0 auto 10px;
}

.feature-name {
  font-size: 14px;
  font-weight: 600;
  color: #333;
}

.feature-count {
  font-size: 12px;
  color: #999;
  margin-top: 4px;
}

/* 薄弱知识点 */
.weak-section {
  padding: 0 16px 16px;
}

.weak-tags {
  display: flex;
  flex-wrap: wrap;
  gap: 10px;
}

.weak-tag {
  padding: 8px 16px;
  background: #fff0f0;
  color: #ff6b6b;
  border-radius: 20px;
  font-size: 13px;
  cursor: pointer;
  transition: all 0.2s;
}

.weak-tag:active {
  background: #ffe0e0;
}

/* 任务列表 */
.task-section {
  padding: 16px;
}

.task-list {
  background: #fff;
  border-radius: 16px;
  overflow: hidden;
  box-shadow: 0 2px 12px rgba(0,0,0,0.06);
}

.task-item {
  display: flex;
  align-items: center;
  padding: 14px 16px;
  border-bottom: 1px solid #f5f5f5;
  gap: 12px;
  cursor: pointer;
}

.task-item:last-child {
  border-bottom: none;
}

.task-item.done .task-title {
  text-decoration: line-through;
  color: #999;
}

.task-info {
  flex: 1;
}

.task-title {
  font-size: 14px;
  font-weight: 500;
  color: #333;
}

.task-desc {
  font-size: 12px;
  color: #999;
  margin-top: 2px;
}

.task-points {
  font-size: 12px;
  color: #4facfe;
  font-weight: 600;
}

.loading-area {
  padding: 40px;
  text-align: center;
}

/* 学习建议 */
.tips-section {
  padding: 16px;
}

.tips-list {
  background: #fff;
  border-radius: 16px;
  padding: 16px;
  box-shadow: 0 2px 12px rgba(0,0,0,0.06);
}

.tip-item {
  display: flex;
  align-items: flex-start;
  gap: 10px;
  padding: 10px 0;
  border-bottom: 1px solid #f5f5f5;
}

.tip-item:last-child {
  border-bottom: none;
}

.tip-icon {
  font-size: 16px;
}

.tip-text {
  font-size: 13px;
  color: #666;
  line-height: 1.5;
}

/* 连续学习 */
.streak-card {
  margin: 16px;
  background: linear-gradient(135deg, #ff9a9e 0%, #fecfef 100%);
  border-radius: 16px;
  padding: 20px;
}

.streak-content {
  display: flex;
  align-items: center;
  gap: 16px;
}

.streak-icon {
  font-size: 40px;
}

.streak-value {
  font-size: 18px;
  font-weight: 700;
  color: #fff;
}

.streak-label {
  font-size: 13px;
  color: rgba(255,255,255,0.8);
  margin-top: 4px;
}
</style>
