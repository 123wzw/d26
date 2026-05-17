<template>
  <div ref="chartRef" style="width: 100%; height: 280px;"></div>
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
      trigger: 'axis',
      axisPointer: {
        type: 'cross'
      }
    },
    legend: {
      data: [],
      type: 'scroll',
      bottom: 0
    },
    grid: {
      left: '5%',
      right: '5%',
      top: '10%',
      bottom: '15%'
    },
    xAxis: {
      name: '光谱通道',
      type: 'category',
      boundaryGap: false
    },
    yAxis: {
      name: '强度',
      type: 'value'
    },
    dataZoom: [
      {
        type: 'inside',
        start: 0,
        end: 100
      },
      {
        start: 0,
        end: 100
      }
    ],
    series: []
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
  const series = []
  const legends = []
  const xLabels = props.observations[0]?.spectral_intensity.map((_, i) => `C${i + 1}`).slice(0, 50) || []
  
  observatoryNames.forEach(obsName => {
    legends.push(obsName)
    const spectra = groupedData[obsName]
    
    if (spectra.length > 0) {
      const avgSpectrum = spectra[0].map((_, i) => {
        const values = spectra.map(s => s[i] || 0)
        return Math.round(values.reduce((a, b) => a + b, 0) / values.length)
      })
      
      series.push({
        name: obsName,
        type: 'line',
        smooth: true,
        data: avgSpectrum.slice(0, 50),
        lineStyle: {
          width: 2,
          color: OBSERVATORY_COLORS[obsName] || '#999999'
        },
        itemStyle: {
          color: OBSERVATORY_COLORS[obsName] || '#999999'
        },
        areaStyle: {
          color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
            { offset: 0, color: (OBSERVATORY_COLORS[obsName] || '#999999') + '80' },
            { offset: 1, color: (OBSERVATORY_COLORS[obsName] || '#999999') + '10' }
          ])
        }
      })
    }
  })
  
  chart.setOption({
    legend: { data: legends },
    xAxis: { data: xLabels },
    series: series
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
