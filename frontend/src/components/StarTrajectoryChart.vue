<template>
  <div ref="chartRef" style="width: 100%; height: 320px;"></div>
</template>

<script setup>
import { ref, watch, onMounted, onUnmounted } from 'vue'
import * as echarts from 'echarts'

const props = defineProps({
  observations: {
    type: Array,
    default: () => []
  },
  groupByObservatory: {
    type: Boolean,
    default: true
  }
})

const chartRef = ref(null)
let chart = null

const OBSERVATORY_COLORS = {
  'Keck Observatory': '#FF6B6B',
  'Hubble Space Telescope': '#4ECDC4',
  'Very Large Telescope': '#45B7D1',
  'Arecibo Observatory': '#96CEB4',
  'ALMA Observatory': '#FFEAA7',
  'Unknown': '#999999'
}

const initChart = () => {
  if (!chartRef.value) return
  
  chart = echarts.init(chartRef.value)
  
  const option = {
    tooltip: {
      trigger: 'item',
      formatter: (params) => {
        const data = props.observations[params.dataIndex]
        if (!data) return params.name
        return `
          <div style="padding: 8px;">
            <strong>${data.star_name}</strong><br/>
            天文台: ${data.observatory || 'Unknown'}<br/>
            赤经: ${data.ra.toFixed(4)}°<br/>
            赤纬: ${data.dec.toFixed(4)}°<br/>
            时间: ${data.observation_time}
          </div>
        `
      }
    },
    legend: {
      data: [],
      bottom: 0
    },
    grid: {
      left: '10%',
      right: '10%',
      top: '10%',
      bottom: '20%'
    },
    xAxis: {
      name: '赤经 (°)',
      type: 'value',
      min: 0,
      max: 360,
      splitLine: {
        lineStyle: {
          type: 'dashed'
        }
      }
    },
    yAxis: {
      name: '赤纬 (°)',
      type: 'value',
      min: -90,
      max: 90,
      splitLine: {
        lineStyle: {
          type: 'dashed'
        }
      }
    },
    series: []
  }
  
  chart.setOption(option)
}

const updateChart = () => {
  if (!chart) return
  
  if (props.groupByObservatory) {
    const groupedData = {}
    props.observations.forEach(obs => {
      const obsName = obs.observatory || 'Unknown'
      if (!groupedData[obsName]) {
        groupedData[obsName] = []
      }
      groupedData[obsName].push(obs)
    })
    
    const series = []
    const legends = []
    
    Object.keys(groupedData).forEach(obsName => {
      legends.push(obsName)
      series.push({
        name: obsName,
        type: 'scatter',
        symbolSize: 15,
        data: groupedData[obsName].map(obs => [obs.ra, obs.dec]),
        itemStyle: {
          color: OBSERVATORY_COLORS[obsName] || '#999999'
        },
        emphasis: {
          itemStyle: {
            shadowBlur: 20,
            shadowColor: 'rgba(0, 0, 0, 0.5)'
          }
        }
      })
    })
    
    chart.setOption({
      legend: { data: legends },
      series: series
    })
  } else {
    const scatterData = props.observations.map(obs => [obs.ra, obs.dec])
    
    chart.setOption({
      series: [{
        type: 'scatter',
        symbolSize: 15,
        data: scatterData,
        itemStyle: {
          color: (params) => {
            const obs = props.observations[params.dataIndex]
            return OBSERVATORY_COLORS[obs?.observatory] || '#999999'
          }
        }
      }]
    })
  }
}

const handleResize = () => {
  chart?.resize()
}

watch(() => props.observations, () => {
  updateChart()
}, { deep: true })

watch(() => props.groupByObservatory, () => {
  updateChart()
})

onMounted(() => {
  initChart()
  window.addEventListener('resize', handleResize)
})

onUnmounted(() => {
  window.removeEventListener('resize', handleResize)
  chart?.dispose()
})
</script>
