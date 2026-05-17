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
  }
})

const chartRef = ref(null)
let chart = null

const initChart = () => {
  if (!chartRef.value) return
  
  chart = echarts.init(chartRef.value)
  
  const option = {
    tooltip: {
      position: 'top',
      formatter: (params) => {
        return `
          <div style="padding: 8px;">
            天文台: ${params.value[1]}<br/>
            光谱通道: ${params.value[0]}<br/>
            强度: ${params.value[2].toFixed(2)}
          </div>
        `
      }
    },
    grid: {
      left: '15%',
      right: '10%',
      top: '10%',
      bottom: '20%'
    },
    xAxis: {
      name: '光谱通道',
      type: 'category',
      splitArea: {
        show: true
      }
    },
    yAxis: {
      name: '天文台',
      type: 'category',
      splitArea: {
        show: true
      }
    },
    visualMap: {
      min: 0,
      max: 1500,
      calculable: true,
      orient: 'horizontal',
      left: 'center',
      bottom: '0%',
      inRange: {
        color: ['#313695', '#4575b4', '#74add1', '#abd9e9', '#e0f3f8', '#ffffbf', '#fee090', '#fdae61', '#f46d43', '#d73027', '#a50026']
      }
    },
    series: [
      {
        type: 'heatmap',
        label: {
          show: false
        },
        emphasis: {
          itemStyle: {
            shadowBlur: 10,
            shadowColor: 'rgba(0, 0, 0, 0.5)'
          }
        },
        data: []
      }
    ]
  }
  
  chart.setOption(option)
}

const updateChart = () => {
  if (!chart) return
  
  const groupedData = {}
  props.observations.forEach(obs => {
    const obsName = obs.observatory || 'Unknown'
    if (!groupedData[obsName]) {
      groupedData[obsName] = []
    }
    groupedData[obsName].push(obs.spectral_intensity)
  })
  
  const observatoryNames = Object.keys(groupedData)
  const heatmapData = []
  
  observatoryNames.forEach((obsName, yIndex) => {
    const spectra = groupedData[obsName]
    if (spectra.length > 0) {
      const avgSpectrum = spectra[0].map((_, i) => {
        const values = spectra.map(s => s[i] || 0)
        return values.reduce((a, b) => a + b, 0) / values.length
      })
      
      avgSpectrum.slice(0, 20).forEach((value, xIndex) => {
        heatmapData.push([`C${xIndex + 1}`, obsName, value])
      })
    }
  })
  
  const xLabels = Array.from({ length: Math.min(20, 20) }, (_, i) => `C${i + 1}`)
  
  chart.setOption({
    xAxis: { data: xLabels },
    yAxis: { data: observatoryNames },
    series: [{ data: heatmapData }]
  })
}

const handleResize = () => {
  chart?.resize()
}

watch(() => props.observations, () => {
  updateChart()
}, { deep: true })

onMounted(() => {
  initChart()
  window.addEventListener('resize', handleResize)
})

onUnmounted(() => {
  window.removeEventListener('resize', handleResize)
  chart?.dispose()
})
</script>
