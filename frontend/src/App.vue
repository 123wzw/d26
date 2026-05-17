<template>
  <div id="app">
    <el-container style="height: 100vh">
      <el-header style="background: #1a1a2e; color: white; display: flex; align-items: center; padding: 0 20px;">
        <h1 style="margin: 0; font-size: 24px;">🔭 天文观测数据平台</h1>
        <div style="margin-left: auto; display: flex; gap: 15px; align-items: center;">
          <el-tag :type="wsConnected ? 'success' : 'danger'">
            {{ wsConnected ? '实时连接' : '连接断开' }}
          </el-tag>
          <el-button type="primary" @click="generateMock">
            生成模拟数据
          </el-button>
          <el-button type="success" @click="generateMockBatch">
            批量生成对比数据
          </el-button>
        </div>
      </el-header>
      
      <el-main style="background: #f5f5f5; padding: 20px; overflow: auto;">
        <el-row :gutter="20">
          <el-col :span="24">
            <el-card style="margin-bottom: 20px;">
              <template #header>
                <div style="display: flex; justify-content: space-between; align-items: center;">
                  <span>数据查询 & 天文台对比</span>
                  <el-switch
                    v-model="compareMode"
                    active-text="对比模式"
                    inactive-text="普通模式"
                    style="color: #333;"
                  />
                </div>
              </template>
              <el-form :inline="true" :model="queryForm" class="demo-form-inline">
                <el-form-item label="星体名称">
                  <el-select v-model="queryForm.star_name" placeholder="选择星体" clearable style="width: 200px;">
                    <el-option
                      v-for="star in stars"
                      :key="star.star_name"
                      :label="star.star_name"
                      :value="star.star_name"
                    />
                  </el-select>
                </el-form-item>
                <el-form-item label="开始时间">
                  <el-date-picker
                    v-model="queryForm.start_time"
                    type="datetime"
                    placeholder="选择开始时间"
                    value-format="YYYY-MM-DDTHH:mm:ss"
                  />
                </el-form-item>
                <el-form-item label="结束时间">
                  <el-date-picker
                    v-model="queryForm.end_time"
                    type="datetime"
                    placeholder="选择结束时间"
                    value-format="YYYY-MM-DDTHH:mm:ss"
                  />
                </el-form-item>
                <el-form-item v-if="!compareMode" label="天文台">
                  <el-select v-model="queryForm.observatory" placeholder="选择天文台" clearable style="width: 200px;">
                    <el-option
                      v-for="obs in observatories"
                      :key="obs.name"
                      :label="obs.name"
                      :value="obs.name"
                    />
                  </el-select>
                </el-form-item>
                <el-form-item v-if="compareMode" label="选择对比天文台 (2-3个)">
                  <el-select v-model="selectedObservatories" multiple placeholder="选择天文台" style="width: 400px;">
                    <el-option
                      v-for="obs in observatories"
                      :key="obs.name"
                      :label="obs.name"
                      :value="obs.name"
                    />
                  </el-select>
                </el-form-item>
                <el-form-item>
                  <el-button type="primary" @click="fetchObservations">查询</el-button>
                  <el-button @click="resetQuery">重置</el-button>
                </el-form-item>
              </el-form>
            </el-card>
          </el-col>
        </el-row>

        <el-row :gutter="20">
          <el-col :span="12">
            <el-card style="height: 400px; margin-bottom: 20px;">
              <template #header>
                <span>星体轨迹图 - {{ compareMode ? '天文台对比模式' : '单天文台模式' }}</span>
              </template>
              <StarTrajectoryChart :observations="recentObservations" :groupByObservatory="compareMode" />
            </el-card>
          </el-col>
          <el-col :span="12">
            <el-card style="height: 400px; margin-bottom: 20px;">
              <template #header>
                <span>光谱强度热力图 - 天文台对比</span>
              </template>
              <SpectralHeatmap :observations="recentObservations" />
            </el-card>
          </el-col>
        </el-row>

        <el-row :gutter="20">
          <el-col :span="24">
            <el-card style="height: 350px;">
              <template #header>
                <span>光谱强度趋势对比 - 按天文台分组</span>
              </template>
              <SpectralLineChart :observations="recentObservations" />
            </el-card>
          </el-col>
        </el-row>

        <el-row :gutter="20" style="margin-top: 20px;">
          <el-col :span="24">
            <el-card>
              <template #header>
                <span>最近观测数据列表</span>
              </template>
              <el-table :data="recentObservations" style="width: 100%" max-height="300">
                <el-table-column prop="star_name" label="星体名称" width="150" />
                <el-table-column prop="observatory" label="天文台" min-width="180">
                  <template #default="{ row }">
                    <el-tag :type="getObservatoryTagType(row.observatory)" size="small">
                      {{ row.observatory }}
                    </el-tag>
                  </template>
                </el-table-column>
                <el-table-column prop="ra" label="赤经" width="120">
                  <template #default="{ row }">
                    {{ row.ra.toFixed(4) }}°
                  </template>
                </el-table-column>
                <el-table-column prop="dec" label="赤纬" width="120">
                  <template #default="{ row }">
                    {{ row.dec.toFixed(4) }}°
                  </template>
                </el-table-column>
                <el-table-column prop="observation_time" label="观测时间" min-width="180" />
                <el-table-column prop="file_size" label="文件大小" width="120">
                  <template #default="{ row }">
                    {{ (row.file_size / 1024).toFixed(2) }} KB
                  </template>
                </el-table-column>
              </el-table>
            </el-card>
          </el-col>
        </el-row>
      </el-main>
    </el-container>
  </div>
</template>

<script setup>
import { ref, onMounted, onUnmounted } from 'vue'
import { ElMessage } from 'element-plus'
import { observationApi } from './utils/api'
import websocket from './utils/websocket'
import StarTrajectoryChart from './components/StarTrajectoryChart.vue'
import SpectralHeatmap from './components/SpectralHeatmap.vue'
import SpectralLineChart from './components/SpectralLineChart.vue'

const wsConnected = ref(false)
const recentObservations = ref([])
const stars = ref([])
const observatories = ref([])
const compareMode = ref(true)
const selectedObservatories = ref([])

const queryForm = ref({
  start_time: '',
  end_time: '',
  star_name: '',
  observatory: ''
})

const OBSERVATORY_TAGS = {
  'Keck Observatory': 'danger',
  'Hubble Space Telescope': 'success',
  'Very Large Telescope': 'primary',
  'Arecibo Observatory': 'warning',
  'ALMA Observatory': 'info'
}

const getObservatoryTagType = (obsName) => {
  return OBSERVATORY_TAGS[obsName] || 'info'
}

const handleNewObservation = (data) => {
  recentObservations.value = [data, ...recentObservations.value].slice(0, 100)
  ElMessage.success(`收到新观测数据: ${data.star_name} (${data.observatory})`)
}

const fetchStars = async () => {
  try {
    const res = await observationApi.getStars()
    stars.value = res.data
  } catch (e) {
    console.error('获取星体列表失败:', e)
  }
}

const fetchObservatories = async () => {
  try {
    const res = await observationApi.getObservatories()
    observatories.value = res.data
  } catch (e) {
    console.error('获取天文台列表失败:', e)
  }
}

const fetchObservations = async () => {
  try {
    let params = { ...queryForm.value }
    
    if (compareMode && selectedObservatories.value.length > 0) {
      params.observatories = selectedObservatories.value
    }
    
    const res = await observationApi.getObservations(params)
    recentObservations.value = res.data.observations
    ElMessage.success(`查询到 ${res.data.total} 条记录`)
  } catch (e) {
    ElMessage.error('查询失败: ' + e.message)
  }
}

const resetQuery = () => {
  queryForm.value = {
    start_time: '',
    end_time: '',
    star_name: '',
    observatory: ''
  }
  selectedObservatories.value = []
  fetchObservations()
}

const generateMock = async () => {
  try {
    await observationApi.generateMock({ star_name: queryForm.value.star_name || 'Alpha Centauri' })
    ElMessage.success('已生成模拟观测数据')
  } catch (e) {
    ElMessage.error('生成失败: ' + e.message)
  }
}

const generateMockBatch = async () => {
  try {
    await observationApi.generateMockBatch({
      star_name: queryForm.value.star_name || 'Alpha Centauri',
      count: 5
    })
    ElMessage.success('已批量生成多天文台对比数据')
    fetchObservations()
  } catch (e) {
    ElMessage.error('生成失败: ' + e.message)
  }
}

onMounted(() => {
  websocket.connect()
  websocket.on('new_observation', handleNewObservation)
  fetchStars()
  fetchObservatories()
  fetchObservations()
  
  const checkConnection = setInterval(() => {
    wsConnected.value = websocket.socket?.connected || false
  }, 1000)
  
  onUnmounted(() => clearInterval(checkConnection))
})

onUnmounted(() => {
  websocket.off('new_observation', handleNewObservation)
  websocket.disconnect()
})
</script>

<style>
#app {
  font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
}
.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}
</style>
