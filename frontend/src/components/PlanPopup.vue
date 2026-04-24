<template>
  <van-popup
    :show="show"
    position="bottom"
    :style="{ height: '80%' }"
    round
    @update:show="$emit('update:show', $event)"
  >
    <div class="plan-popup">
      <div class="popup-header">
        <h3>学习计划</h3>
        <van-icon name="cross" size="20" @click="$emit('update:show', false)" />
      </div>

      <!-- 计划概览 -->
      <div class="plan-overview" v-if="plan">
        <div class="plan-title">{{ plan.title }}</div>
        <div class="plan-progress">
          <div class="progress-info">
            <span>第 {{ plan.current_day }} 天 / 共 {{ plan.duration_days }} 天</span>
            <span class="progress-percent">{{ Math.round(plan.current_day / plan.duration_days * 100) }}%</span>
          </div>
          <van-progress
            :percentage="Math.round(plan.current_day / plan.duration_days * 100)"
            stroke-width="8"
            color="linear-gradient(90deg, #43e97b 0%, #38f9d7 100%)"
          />
        </div>
      </div>

      <!-- 里程碑 -->
      <div class="milestone-section" v-if="plan">
        <div class="section-title">里程碑</div>
        <div class="milestone-list">
          <div
            v-for="(milestone, index) in plan.milestones"
            :key="index"
            class="milestone-item"
            :class="milestone.status"
          >
            <div class="milestone-icon">
              <van-icon v-if="milestone.status === 'completed'" name="success" />
              <van-icon v-else-if="milestone.status === 'in_progress'" name="play-circle-o" />
              <van-icon v-else name="circle" />
            </div>
            <div class="milestone-content">
              <div class="milestone-goal">{{ milestone.goal }}</div>
              <div class="milestone-day">第 {{ milestone.day }} 天</div>
            </div>
          </div>
        </div>
      </div>

      <!-- 今日任务 -->
      <div class="today-section" v-if="todayTasks">
        <div class="section-title">今日任务</div>
        <div class="task-list">
          <div
            v-for="task in todayTasks.tasks"
            :key="task.id"
            class="task-item"
            :class="{ completed: task.done }"
            @click="toggleTask(task)"
          >
            <van-checkbox v-model="task.done" shape="square" />
            <div class="task-content">
              <div class="task-title">{{ task.title }}</div>
              <div class="task-desc">{{ task.desc }}</div>
            </div>
            <div class="task-points">+{{ task.points }}</div>
          </div>
        </div>
        <div class="task-summary">
          已完成 {{ todayTasks.completed }}/{{ todayTasks.total }} 任务
        </div>
      </div>

      <!-- 专注领域 -->
      <div class="focus-section" v-if="plan">
        <div class="section-title">重点领域</div>
        <div class="focus-tags">
          <span
            v-for="(area, index) in plan.focus_areas"
            :key="index"
            class="focus-tag"
          >
            {{ area }}
          </span>
        </div>
      </div>

      <!-- 创建计划按钮 -->
      <div class="create-plan">
        <van-button type="primary" block round @click="showCreatePlan = true">
          创建新计划
        </van-button>
      </div>

      <!-- 创建计划弹窗 -->
      <van-popup
        v-model:show="showCreatePlan"
        position="bottom"
        :style="{ height: '60%' }"
        round
      >
        <div class="create-plan-form">
          <div class="form-header">
            <h3>创建学习计划</h3>
          </div>

          <van-cell-group inset>
            <van-field
              v-model="newPlan.goal"
              label="学习目标"
              placeholder="例如：考研英语80分"
            />
            <van-field
              v-model="newPlan.examType"
              label="考试类型"
              placeholder="考研/托福/雅思"
            />
            <van-field
              v-model="newPlan.examDate"
              label="考试日期"
              placeholder="2024-12-21"
              type="date"
            />
            <van-field
              v-model.number="newPlan.dailyHours"
              label="每日学习时长"
              placeholder="2"
              type="number"
            >
              <template #button>小时</template>
            </van-field>
          </van-cell-group>

          <div class="form-actions">
            <van-button type="primary" block round @click="createPlan">
              创建计划
            </van-button>
          </div>
        </div>
      </van-popup>
    </div>
  </van-popup>
</template>

<script setup>
import { ref, watch } from 'vue'
import httpx from 'axios'
import { showToast } from 'vant'

const props = defineProps({
  show: Boolean
})

const emit = defineEmits(['update:show'])

const plan = ref(null)
const todayTasks = ref(null)
const showCreatePlan = ref(false)

const newPlan = ref({
  goal: '',
  examType: '考研',
  examDate: '',
  dailyHours: 2
})

const fetchPlan = async () => {
  try {
    const [planRes, tasksRes] = await Promise.all([
      httpx.get('/api/v1/learning/plan'),
      httpx.get('/api/v1/learning/plan/today')
    ])
    plan.value = planRes.data
    todayTasks.value = tasksRes.data
  } catch (error) {
    console.error('获取计划失败:', error)
  }
}

const toggleTask = async (task) => {
  if (task.done) return

  try {
    await httpx.post(`/api/v1/learning/plan/task/${task.id}/complete`)
    task.done = true
    todayTasks.value.completed++
    showToast(`完成任务，获得 ${task.points} 积分！`)
  } catch (error) {
    console.error('完成任务失败:', error)
  }
}

const createPlan = async () => {
  if (!newPlan.value.goal || !newPlan.value.examDate) {
    showToast('请填写完整信息')
    return
  }

  try {
    const params = new URLSearchParams({
      goal: newPlan.value.goal,
      exam_type: newPlan.value.examType,
      exam_date: newPlan.value.examDate,
      daily_hours: newPlan.value.dailyHours
    })
    await httpx.post(`/api/v1/learning/plan?${params}`)
    showToast('计划创建成功')
    showCreatePlan.value = false
    fetchPlan()
  } catch (error) {
    console.error('创建计划失败:', error)
    showToast('创建失败')
  }
}

watch(() => props.show, (val) => {
  if (val) fetchPlan()
})
</script>

<style scoped>
.plan-popup {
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

.plan-overview {
  background: linear-gradient(135deg, #43e97b 0%, #38f9d7 100%);
  margin: 16px;
  border-radius: 12px;
  padding: 20px;
  color: #fff;
}

.plan-title {
  font-size: 18px;
  font-weight: 600;
  margin-bottom: 12px;
}

.plan-progress {
  margin-top: 10px;
}

.progress-info {
  display: flex;
  justify-content: space-between;
  font-size: 13px;
  margin-bottom: 8px;
}

.progress-percent {
  font-weight: 600;
}

.section-title {
  font-size: 14px;
  font-weight: 600;
  color: #333;
  margin-bottom: 12px;
}

.milestone-section {
  background: #fff;
  margin: 0 16px 16px;
  border-radius: 12px;
  padding: 16px;
}

.milestone-list {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.milestone-item {
  display: flex;
  align-items: center;
  gap: 12px;
}

.milestone-icon {
  width: 32px;
  height: 32px;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 16px;
}

.milestone-item.completed .milestone-icon {
  background: #43e97b;
  color: #fff;
}

.milestone-item.in_progress .milestone-icon {
  background: #4facfe;
  color: #fff;
}

.milestone-item.pending .milestone-icon {
  background: #eee;
  color: #999;
}

.milestone-content {
  flex: 1;
}

.milestone-goal {
  font-size: 14px;
  font-weight: 500;
  color: #333;
}

.milestone-day {
  font-size: 12px;
  color: #999;
  margin-top: 2px;
}

.today-section {
  background: #fff;
  margin: 0 16px 16px;
  border-radius: 12px;
  padding: 16px;
}

.task-list {
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.task-item {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 12px;
  background: #f7f8fa;
  border-radius: 8px;
}

.task-item.completed {
  opacity: 0.6;
}

.task-item.completed .task-title {
  text-decoration: line-through;
}

.task-content {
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
  color: #43e97b;
  font-weight: 600;
}

.task-summary {
  text-align: center;
  font-size: 13px;
  color: #666;
  margin-top: 12px;
}

.focus-section {
  background: #fff;
  margin: 0 16px 16px;
  border-radius: 12px;
  padding: 16px;
}

.focus-tags {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
}

.focus-tag {
  padding: 6px 14px;
  background: linear-gradient(135deg, #43e97b 0%, #38f9d7 100%);
  color: #fff;
  border-radius: 20px;
  font-size: 13px;
}

.create-plan {
  padding: 16px;
  background: #fff;
  margin-top: auto;
}

.create-plan-form {
  padding: 20px;
}

.form-header {
  text-align: center;
  margin-bottom: 20px;
}

.form-header h3 {
  margin: 0;
  font-size: 18px;
  color: #333;
}

.form-actions {
  margin-top: 20px;
}
</style>
