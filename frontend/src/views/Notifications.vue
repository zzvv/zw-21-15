<template>
  <div>
    <div class="stats-row">
      <el-card shadow="hover" class="stat-card">
        <div class="stat-content">
          <div class="stat-num">{{ stats.total }}</div>
          <div class="stat-label">总通知数</div>
        </div>
      </el-card>
      <el-card shadow="hover" class="stat-card success">
        <div class="stat-content">
          <div class="stat-num">{{ stats.sent }}</div>
          <div class="stat-label">已发送</div>
        </div>
      </el-card>
      <el-card shadow="hover" class="stat-card warning">
        <div class="stat-content">
          <div class="stat-num">{{ stats.pending }}</div>
          <div class="stat-label">待发送</div>
        </div>
      </el-card>
      <el-card shadow="hover" class="stat-card danger">
        <div class="stat-content">
          <div class="stat-num">{{ stats.failed }}</div>
          <div class="stat-label">发送失败</div>
        </div>
      </el-card>
      <el-card shadow="hover" class="stat-card info">
        <div class="stat-content">
          <div class="stat-num">{{ stats.success_rate }}%</div>
          <div class="stat-label">成功率</div>
        </div>
      </el-card>
    </div>

    <div class="toolbar">
      <el-select v-model="filters.recipient_role" placeholder="接收角色" clearable style="width: 120px;">
        <el-option label="教师" value="teacher" />
        <el-option label="学员" value="student" />
        <el-option label="家长" value="parent" />
      </el-select>
      <el-select v-model="filters.status" placeholder="发送状态" clearable style="width: 120px; margin-left: 12px;">
        <el-option label="待发送" value="pending" />
        <el-option label="已发送" value="sent" />
        <el-option label="发送失败" value="failed" />
      </el-select>
      <el-select v-model="filters.notification_type" placeholder="通知类型" clearable style="width: 120px; margin-left: 12px;">
        <el-option label="变更通知" value="update" />
        <el-option label="停课通知" value="cancel" />
      </el-select>
      <el-input v-model="filters.schedule_id" type="number" placeholder="排课ID" style="width: 120px; margin-left: 12px;" />
      <el-button type="primary" size="small" @click="load" style="margin-left: 12px;">查询</el-button>
    </div>

    <el-table :data="list" size="small" border>
      <el-table-column prop="id" label="ID" width="60" />
      <el-table-column prop="notification_type" label="类型" width="90">
        <template #default="{ row }">
          <el-tag :type="row.notification_type === 'update' ? 'primary' : 'danger'" size="small">
            {{ row.notification_type === 'update' ? '变更' : '停课' }}
          </el-tag>
        </template>
      </el-table-column>
      <el-table-column prop="recipient_role" label="角色" width="80">
        <template #default="{ row }">
          <el-tag :type="roleTagType(row.recipient_role)" size="small">
            {{ roleText(row.recipient_role) }}
          </el-tag>
        </template>
      </el-table-column>
      <el-table-column prop="recipient_name" label="接收人" width="100" />
      <el-table-column prop="recipient_phone" label="手机号" width="130" />
      <el-table-column prop="original_time" label="原时间" width="130" />
      <el-table-column prop="new_time" label="新时间" width="130" />
      <el-table-column prop="change_reason" label="变更原因" width="150" show-overflow-tooltip />
      <el-table-column prop="status" label="状态" width="90">
        <template #default="{ row }">
          <el-tag :type="statusTagType(row.status)" size="small">
            {{ statusText(row.status) }}
          </el-tag>
        </template>
      </el-table-column>
      <el-table-column prop="send_attempts" label="尝试次数" width="90" />
      <el-table-column prop="last_send_time" label="发送时间" width="160">
        <template #default="{ row }">{{ fmtDateTime(row.last_send_time) }}</template>
      </el-table-column>
      <el-table-column prop="created_at" label="创建时间" width="160">
        <template #default="{ row }">{{ fmtDateTime(row.created_at) }}</template>
      </el-table-column>
      <el-table-column label="操作" width="80">
        <template #default="{ row }">
          <el-button size="small" text @click="showDetail(row)">详情</el-button>
        </template>
      </el-table-column>
    </el-table>

    <el-dialog v-model="detailVisible" title="通知详情" width="560px">
      <el-descriptions :column="1" border>
        <el-descriptions-item label="通知类型">
          <el-tag :type="detail.notification_type === 'update' ? 'primary' : 'danger'">
            {{ detail.notification_type === 'update' ? '变更通知' : '停课通知' }}
          </el-tag>
        </el-descriptions-item>
        <el-descriptions-item label="接收角色">{{ roleText(detail.recipient_role) }}</el-descriptions-item>
        <el-descriptions-item label="接收人">{{ detail.recipient_name }}</el-descriptions-item>
        <el-descriptions-item label="手机号">{{ detail.recipient_phone || '-' }}</el-descriptions-item>
        <el-descriptions-item label="原时间">{{ detail.original_time }}</el-descriptions-item>
        <el-descriptions-item label="新时间">{{ detail.new_time }}</el-descriptions-item>
        <el-descriptions-item label="变更原因">{{ detail.change_reason || '无' }}</el-descriptions-item>
        <el-descriptions-item label="发送状态">
          <el-tag :type="statusTagType(detail.status)">{{ statusText(detail.status) }}</el-tag>
        </el-descriptions-item>
        <el-descriptions-item label="尝试次数">{{ detail.send_attempts }}</el-descriptions-item>
        <el-descriptions-item label="最后发送时间">{{ fmtDateTime(detail.last_send_time) || '-' }}</el-descriptions-item>
        <el-descriptions-item label="错误信息">{{ detail.error_message || '-' }}</el-descriptions-item>
        <el-descriptions-item label="创建时间">{{ fmtDateTime(detail.created_at) }}</el-descriptions-item>
      </el-descriptions>
      <div style="margin-top: 16px;">
        <div class="label">通知内容：</div>
        <el-card shadow="never" style="white-space: pre-wrap;">{{ detail.content }}</el-card>
      </div>
      <template #footer>
        <el-button @click="detailVisible = false">关闭</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { listNotifications, getNotificationStats } from '../api/notification.js'

const list = ref([])
const stats = ref({ total: 0, sent: 0, pending: 0, failed: 0, success_rate: 0 })
const filters = reactive({ recipient_role: '', status: '', notification_type: '', schedule_id: '' })
const detailVisible = ref(false)
const detail = ref({})

function roleText(role) {
  const map = { teacher: '教师', student: '学员', parent: '家长' }
  return map[role] || role
}

function roleTagType(role) {
  const map = { teacher: 'primary', student: 'success', parent: 'warning' }
  return map[role] || 'info'
}

function statusText(status) {
  const map = { pending: '待发送', sent: '已发送', failed: '发送失败' }
  return map[status] || status
}

function statusTagType(status) {
  const map = { pending: 'warning', sent: 'success', failed: 'danger' }
  return map[status] || 'info'
}

function fmtDateTime(dt) {
  if (!dt) return ''
  const d = new Date(dt)
  return `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')} ${String(d.getHours()).padStart(2, '0')}:${String(d.getMinutes()).padStart(2, '0')}`
}

async function load() {
  const params = {}
  if (filters.recipient_role) params.recipient_role = filters.recipient_role
  if (filters.status) params.status = filters.status
  if (filters.notification_type) params.notification_type = filters.notification_type
  if (filters.schedule_id) params.schedule_id = filters.schedule_id
  list.value = await listNotifications(params)
}

async function loadStats() {
  stats.value = await getNotificationStats()
}

function showDetail(row) {
  detail.value = { ...row }
  detailVisible.value = true
}

onMounted(async () => {
  await load()
  await loadStats()
})
</script>

<style scoped>
.stats-row { display: flex; gap: 16px; margin-bottom: 20px; }
.stat-card { flex: 1; }
.stat-card.success .stat-num { color: #67c23a; }
.stat-card.warning .stat-num { color: #e6a23c; }
.stat-card.danger .stat-num { color: #f56c6c; }
.stat-card.info .stat-num { color: #909399; }
.stat-content { text-align: center; }
.stat-num { font-size: 28px; font-weight: 600; color: #303133; }
.stat-label { font-size: 13px; color: #909399; margin-top: 4px; }
.toolbar { margin-bottom: 12px; display: flex; align-items: center; }
.label { font-size: 13px; color: #606266; margin-bottom: 8px; }
</style>