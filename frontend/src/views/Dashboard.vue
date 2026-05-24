<template>
  <div class="dashboard">
    <div class="page-header">
      <h1 class="page-title">数据仪表盘</h1>
      <p class="page-subtitle">实时监控股票数据采集与分析情况</p>
    </div>

    <div class="overview-cards">
      <div class="card card-1">
        <div class="card-header">
          <span class="card-title">总股票数</span>
          <span class="card-icon">📊</span>
        </div>
        <div class="card-body">
          <div class="card-value">{{ totalStocks }}</div>
          <div class="card-desc">支股票</div>
        </div>
      </div>
      <div class="card card-2">
        <div class="card-header">
          <span class="card-title">上涨</span>
          <span class="card-icon">📈</span>
        </div>
        <div class="card-body">
          <div class="card-value up">{{ upStocks }}</div>
          <div class="card-desc">支股票</div>
        </div>
      </div>
      <div class="card card-3">
        <div class="card-header">
          <span class="card-title">下跌</span>
          <span class="card-icon">📉</span>
        </div>
        <div class="card-body">
          <div class="card-value down">{{ downStocks }}</div>
          <div class="card-desc">支股票</div>
        </div>
      </div>
      <div class="card card-4">
        <div class="card-header">
          <span class="card-title">上涨占比</span>
          <span class="card-icon">📊</span>
        </div>
        <div class="card-body">
          <div class="card-value">{{ upRatio }}%</div>
          <div class="card-desc">占比</div>
        </div>
      </div>
    </div>

    <div class="overview-charts">
      <div class="chart-card">
        <div class="chart-header">
          <h3 class="chart-title">涨跌幅分布直方图</h3>
        </div>
        <div ref="changeDistributionChart" class="chart-container"></div>
      </div>
      <div class="chart-card">
        <div class="chart-header">
          <h3 class="chart-title">成交额TOP10</h3>
        </div>
        <div ref="turnoverChart" class="chart-container"></div>
      </div>
    </div>

    <div class="collection-section">
      <div class="section-header">
        <h2 class="section-title">爬虫控制面板</h2>
        <p class="section-subtitle">快速采集股票相关数据</p>
      </div>

      <div class="collection-form">
        <el-form :model="collectionForm" label-width="120px" class="form-wrapper">
          <el-row :gutter="24">
            <el-col :span="8">
              <el-form-item label="股票市场">
                <el-select v-model="collectionForm.market" placeholder="选择股票市场" class="custom-select">
                  <el-option label="全部股票" value="all" />
                  <el-option label="上证A股" value="sh" />
                  <el-option label="深证A股" value="sz" />
                  <el-option label="创业板" value="cyb" />
                  <el-option label="科创板" value="kcb" />
                </el-select>
              </el-form-item>
            </el-col>
            <el-col :span="8">
              <el-form-item label="采集页数">
                <el-input-number v-model="collectionForm.pageCount" :min="1" :max="100" :step="1" placeholder="请输入采集页数"
                  class="custom-input" />
              </el-form-item>
            </el-col>
            <el-col :span="8">
              <el-form-item label="估计数据条数">
                <el-input v-model="estimatedDataCount" placeholder="估计数据条数" readonly class="custom-input" />
              </el-form-item>
            </el-col>
          </el-row>
          <el-row :gutter="24">
            <el-col :span="12">
              <el-form-item label="采集速度">
                <el-select v-model="collectionForm.speed" placeholder="选择采集速度" class="custom-select">
                  <el-option label="快速" value="fast" />
                  <el-option label="中速" value="medium" />
                  <el-option label="慢速" value="slow" />
                </el-select>
              </el-form-item>
            </el-col>
          </el-row>
          <el-form-item class="form-actions">
            <el-button type="primary" @click="startCollection" class="btn-primary">开始采集</el-button>
            <el-button type="success" @click="collectSentiment" :loading="collecting"
              class="btn-primary">采集舆情数据</el-button>
            <el-button @click="resetForm" class="btn-secondary">重置</el-button>
          </el-form-item>
        </el-form>
      </div>

      <div class="preview-data">
        <h3 class="preview-title">数据预览</h3>
        <el-table :data="previewData" style="width: 100%" stripe :cell-style="{ padding: '8px' }"
          :header-cell-style="{ padding: '10px 8px' }">
          <el-table-column prop="index" label="序号" width="60" />
          <el-table-column prop="code" label="代码" width="100" />
          <el-table-column prop="name" label="名称" width="120" />
          <el-table-column prop="price" label="现价" width="100">
            <template #default="scope">
              <span :class="scope.row.change > 0 ? 'price-up' : scope.row.change < 0 ? 'price-down' : ''">
                {{ scope.row.price.toFixed(2) }}
              </span>
            </template>
          </el-table-column>
          <el-table-column prop="change" label="涨跌幅(%)" width="120">
            <template #default="scope">
              <span :class="scope.row.change > 0 ? 'change-up' : scope.row.change < 0 ? 'change-down' : ''">
                {{ scope.row.change > 0 ? '+' : '' }}{{ scope.row.change.toFixed(2) }}%
              </span>
            </template>
          </el-table-column>
          <el-table-column prop="changeAmount" label="涨跌" width="100">
            <template #default="scope">
              <span :class="scope.row.change > 0 ? 'change-up' : scope.row.change < 0 ? 'change-down' : ''">
                {{ scope.row.change > 0 ? '+' : '' }}{{ scope.row.changeAmount.toFixed(2) }}
              </span>
            </template>
          </el-table-column>
          <el-table-column prop="turnover" label="换手(%)" width="100">
            <template #default="scope">
              {{ scope.row.turnover.toFixed(2) }}
            </template>
          </el-table-column>
          <el-table-column prop="volumeRatio" label="量比" width="80">
            <template #default="scope">
              {{ scope.row.volumeRatio.toFixed(2) }}
            </template>
          </el-table-column>
        </el-table>
      </div>

      <div class="collection-status" v-if="collectionStatus.show">
        <el-alert :title="collectionStatus.message" :type="collectionStatus.type" show-icon :closable="false"
          class="status-alert" />
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, nextTick, watch } from 'vue'
import * as echarts from 'echarts'
import { ElMessage } from 'element-plus'

const totalStocks = ref(0)
const upStocks = ref(0)
const downStocks = ref(0)
const upRatio = ref(0)
const totalMarketCap = ref(0)
const avgPe = ref(0)

const timeRange = ref('1d')

const collectionForm = ref({
  market: 'all',
  pageCount: 1,
  speed: 'medium'
})

const estimatedDataCount = ref(20)

const collectionStatus = ref({
  show: false,
  message: '',
  type: 'info'
})

const previewData = ref([])

const changeDistributionChart = ref(null)
const turnoverChart = ref(null)
let changeDistributionChartInstance = null
let turnoverChartInstance = null

const collecting = ref(false)

const collectSentiment = async () => {
  collecting.value = true
  try {
    const response = await fetch('/api/sentiment/collect', {
      method: 'POST'
    })
    const data = await response.json()
    if (data.code === 200) {
      ElMessage.success(`采集完成！共采集 ${data.data.total_collected} 条，新增 ${data.data.saved} 条`)
    } else {
      ElMessage.error(data.msg || '采集失败')
    }
  } catch (error) {
    console.error('采集舆情数据失败:', error)
    ElMessage.error('采集失败，请检查网络连接')
  } finally {
    collecting.value = false
  }
}

const playSound = () => {
  try {
    const audio = new Audio('/audio.MP3')
    audio.play().catch(error => {
      console.log('播放音效失败:', error.message)
    })
  } catch (error) {
    console.log('创建音频对象失败:', error.message)
  }
}

const startCollection = async () => {
  if (!collectionForm.value.market) {
    collectionStatus.value = {
      show: true,
      message: '请选择股票市场',
      type: 'warning'
    }
    return
  }

  if (!collectionForm.value.pageCount) {
    collectionStatus.value = {
      show: true,
      message: '请输入采集页数',
      type: 'warning'
    }
    return
  }

  collectionStatus.value = {
    show: true,
    message: `正在采集${collectionForm.value.pageCount}页数据...`,
    type: 'info'
  }

  try {
    const typeMap = {
      'all': 'all',
      'sh': 'hs',
      'sz': 'ss',
      'cyb': 'cyb',
      'kcb': 'kcb'
    }

    const type = typeMap[collectionForm.value.market]
    const page = collectionForm.value.pageCount

    const response = await fetch(`/api/stock?type=${type}&page=${page}`)
    const data = await response.json()

    if (data.code === 200) {
      previewData.value = data.data.list.slice(0, 10).map((item, index) => ({
        index: index + 1,
        code: item.gpdm,
        name: item.gpmc,
        price: parseFloat(item.xj),
        change: parseFloat(item.zdf),
        changeAmount: parseFloat(item.zd),
        turnover: parseFloat(item.hs),
        volumeRatio: parseFloat(item.lb),
        amplitude: parseFloat(item.zf),
        amount: item.cje,
        volume: item.ltg,
        marketCap: item.ltsz,
        pe: parseFloat(item.syl)
      }))

      collectionStatus.value = {
        show: true,
        message: `采集完成！共采集${data.data.length}条数据`,
        type: 'success'
      }

      playSound()
    } else {
      collectionStatus.value = {
        show: true,
        message: `采集失败：${data.msg}`,
        type: 'error'
      }
    }
  } catch (error) {
    collectionStatus.value = {
      show: true,
      message: `采集失败：${error.message}`,
      type: 'error'
    }
  }

  setTimeout(() => {
    collectionStatus.value.show = false
  }, 2000)
}

const resetForm = () => {
  collectionForm.value = {
    market: 'all',
    pageCount: 1,
    speed: 'medium'
  }
  estimatedDataCount.value = 20
  collectionStatus.value.show = false
}

watch(() => collectionForm.value.pageCount, (newPageCount) => {
  estimatedDataCount.value = newPageCount * 20
})

const loadDashboardData = async () => {
  try {
    const response = await fetch('/api/dashboard/overview')
    const data = await response.json()
    console.log('Dashboard API response:', data)
    if (data.code === 200) {
      const overview = data.data.overview
      totalStocks.value = overview.total_stocks
      upStocks.value = overview.up_stocks
      downStocks.value = overview.down_stocks
      upRatio.value = overview.up_ratio
      totalMarketCap.value = overview.total_market_cap
      avgPe.value = overview.avg_pe
      
      // 保存数据到全局变量供图表使用
      if (data.data.change_distribution) {
        window.changeDistributionData = data.data.change_distribution
      }
      if (data.data.turnover_top10) {
        window.turnoverData = data.data.turnover_top10
      }
      
      // 如果图表实例已初始化，更新图表
      if (changeDistributionChartInstance && data.data.change_distribution) {
        initChangeDistributionChart(data.data.change_distribution)
      }
      
      if (turnoverChartInstance && data.data.turnover_top10) {
        initTurnoverChart(data.data.turnover_top10)
      }
    }
  } catch (error) {
    console.error('加载仪表盘数据失败:', error)
  }
}

const initChangeDistributionChart = (chartData) => {
  const hasData = chartData && chartData.some(item => item > 0)
  if (!hasData) {
    const noDataOption = {
      graphic: {
        type: 'text',
        left: 'center',
        top: 'center',
        style: {
          text: '暂无数据',
          fontSize: 14,
          fill: 'rgba(255,255,255,0.5)'
        }
      }
    }
    changeDistributionChartInstance.setOption(noDataOption)
    return
  }
  
  const changeDistributionOption = {
    tooltip: {
      trigger: 'axis',
      backgroundColor: 'rgba(30, 30, 60, 0.95)',
      borderColor: '#4facfe',
      borderWidth: 1,
      textStyle: {
        color: '#ffffff'
      }
    },
    grid: {
      left: '3%',
      right: '4%',
      bottom: '3%',
      containLabel: true
    },
    xAxis: {
      type: 'category',
      data: ['-5%以下', '-5%~-3%', '-3%~-1%', '-1%~0%', '0%~1%', '1%~3%', '3%~5%', '5%以上'],
      axisLine: {
        lineStyle: {
          color: 'rgba(255, 255, 255, 0.2)'
        }
      },
      axisLabel: {
        color: 'rgba(255, 255, 255, 0.7)',
        rotate: 45
      }
    },
    yAxis: {
      type: 'value',
      name: '股票数量',
      axisLine: {
        lineStyle: {
          color: 'rgba(255, 255, 255, 0.2)'
        }
      },
      axisLabel: {
        color: 'rgba(255, 255, 255, 0.7)'
      },
      splitLine: {
        lineStyle: {
          color: 'rgba(255, 255, 255, 0.1)'
        }
      }
    },
    series: [
      {
        name: '股票数量',
        type: 'bar',
        data: chartData,
        itemStyle: {
          color: function (params) {
            const colors = ['#f56c6c', '#f56c6c', '#f56c6c', '#f56c6c', '#4facfe', '#4facfe', '#4facfe', '#4facfe']
            return colors[params.dataIndex]
          }
        },
        barWidth: '60%'
      }
    ]
  }
  changeDistributionChartInstance.setOption(changeDistributionOption)
}

const initTurnoverChart = (turnoverData) => {
  const hasData = turnoverData && turnoverData.name_list && turnoverData.name_list.length > 0
  if (!hasData) {
    const noDataOption = {
      graphic: {
        type: 'text',
        left: 'center',
        top: 'center',
        style: {
          text: '暂无数据',
          fontSize: 14,
          fill: 'rgba(255,255,255,0.5)'
        }
      }
    }
    turnoverChartInstance.setOption(noDataOption)
    return
  }
  
  const cjeData = turnoverData.cje_list.map(item => {
    const str = String(item).replace('亿', '').replace(',', '').trim()
    const value = parseFloat(str)
    return isNaN(value) ? 0 : value * 10000
  })
  
  const turnoverOption = {
    tooltip: {
      trigger: 'axis',
      axisPointer: {
        type: 'shadow'
      },
      backgroundColor: 'rgba(30, 30, 60, 0.95)',
      borderColor: '#4facfe',
      borderWidth: 1,
      textStyle: {
        color: '#ffffff'
      },
      formatter: function(params) {
        const value = params[0].value / 10000
        return `${params[0].axisValue}<br/>成交额: ${value.toFixed(2)}亿`
      }
    },
    grid: {
      left: '3%',
      right: '4%',
      bottom: '3%',
      containLabel: true
    },
    xAxis: {
      type: 'category',
      data: turnoverData.name_list,
      axisLine: {
        lineStyle: {
          color: 'rgba(255, 255, 255, 0.2)'
        }
      },
      axisLabel: {
        color: 'rgba(255, 255, 255, 0.7)',
        rotate: 45,
        fontSize: 11
      }
    },
    yAxis: {
      type: 'value',
      name: '成交额(万)',
      axisLine: {
        lineStyle: {
          color: 'rgba(255, 255, 255, 0.2)'
        }
      },
      axisLabel: {
        color: 'rgba(255, 255, 255, 0.7)'
      },
      splitLine: {
        lineStyle: {
          color: 'rgba(255, 255, 255, 0.1)'
        }
      }
    },
    series: [
      {
        name: '成交额',
        type: 'bar',
        data: cjeData,
        itemStyle: {
          color: {
            type: 'linear',
            x: 0,
            y: 0,
            x2: 0,
            y2: 1,
            colorStops: [
              { offset: 0, color: '#4facfe' },
              { offset: 1, color: '#00f2fe' }
            ]
          },
          borderRadius: [4, 4, 0, 0]
        },
        barWidth: '50%'
      }
    ]
  }
  turnoverChartInstance.setOption(turnoverOption)
}

const initCharts = () => {
  if (changeDistributionChart.value) {
    changeDistributionChartInstance = echarts.init(changeDistributionChart.value)
  }
  if (turnoverChart.value) {
    turnoverChartInstance = echarts.init(turnoverChart.value)
  }
}

const handleResize = () => {
  changeDistributionChartInstance?.resize()
  turnoverChartInstance?.resize()
}

onMounted(async () => {
  await loadDashboardData()
  nextTick(() => {
    initCharts()
    // 数据已经加载，现在更新图表
    if (changeDistributionChartInstance && window.changeDistributionData) {
      initChangeDistributionChart(window.changeDistributionData)
    }
    if (turnoverChartInstance && window.turnoverData) {
      initTurnoverChart(window.turnoverData)
    }
  })
  window.addEventListener('resize', handleResize)
})
</script>

<style scoped>
.dashboard {
  width: 100%;
}

.page-header {
  margin-bottom: 24px;
}

.page-title {
  font-size: 24px;
  font-weight: 600;
  margin-bottom: 8px;
  color: #ffffff;
}

.page-subtitle {
  font-size: 14px;
  color: rgba(255, 255, 255, 0.5);
  margin: 0;
}

.overview-cards {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(240px, 1fr));
  gap: 16px;
  margin-bottom: 24px;
}

.card {
  background: rgba(255, 255, 255, 0.08);
  backdrop-filter: blur(20px);
  -webkit-backdrop-filter: blur(20px);
  border: 1px solid rgba(255, 255, 255, 0.1);
  border-radius: 16px;
  padding: 20px;
  transition: all 0.3s ease;
}

.card:hover {
  border-color: rgba(79, 172, 254, 0.5);
  box-shadow: 0 8px 25px rgba(79, 172, 254, 0.15);
  transform: translateY(-2px);
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 16px;
}

.card-title {
  font-size: 14px;
  color: rgba(255, 255, 255, 0.6);
  font-weight: 500;
}

.card-icon {
  font-size: 20px;
  opacity: 0.8;
}

.card-body {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.card-value {
  font-size: 28px;
  font-weight: 600;
  color: #ffffff;
  line-height: 1;
}

.card-value.up {
  color: #4facfe;
}

.card-value.down {
  color: #f56c6c;
}

.card-desc {
  font-size: 14px;
  color: rgba(255, 255, 255, 0.4);
  margin-bottom: 12px;
}

.overview-charts {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(500px, 1fr));
  gap: 16px;
}

.chart-card {
  background: rgba(255, 255, 255, 0.08);
  backdrop-filter: blur(20px);
  -webkit-backdrop-filter: blur(20px);
  border: 1px solid rgba(255, 255, 255, 0.1);
  border-radius: 16px;
  padding: 20px;
}

.chart-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 16px;
}

.chart-title {
  font-size: 16px;
  font-weight: 600;
  color: #ffffff;
  margin: 0;
}

.chart-container {
  width: 100%;
  height: 300px;
}

.collection-section {
  background: rgba(30, 30, 60, 0.8);
  backdrop-filter: blur(20px);
  -webkit-backdrop-filter: blur(20px);
  border: 1px solid rgba(255, 255, 255, 0.1);
  border-radius: 16px;
  padding: 24px;
  margin-top: 25px;
  margin-bottom: 24px;
}

.collection-form {
  background: transparent;
}

:deep(.el-form) {
  background: rgba(255, 255, 255, 0.03);
  border-radius: 12px;
  padding: 20px;
  border: 1px solid rgba(255, 255, 255, 0.05);
}

:deep(.el-input-number) {
  --el-input-bg-color: rgba(255, 255, 255, 0.06);
  --el-input-border-color: rgba(255, 255, 255, 0.1);
  --el-input-text-color: #ffffff;
}

:deep(.el-input-number .el-input__wrapper) {
  background: rgba(255, 255, 255, 0.06) !important;
  border: 1px solid rgba(255, 255, 255, 0.1) !important;
  box-shadow: none !important;
}

:deep(.el-input-number .el-input__inner) {
  color: #ffffff !important;
}

:deep(.el-input-number__decrease),
:deep(.el-input-number__increase) {
  background: rgba(255, 255, 255, 0.1) !important;
  color: rgba(255, 255, 255, 0.8) !important;
  border-color: rgba(255, 255, 255, 0.1) !important;
}

:deep(.el-input-number__decrease:hover),
:deep(.el-input-number__increase:hover) {
  color: #4facfe !important;
}

.section-header {
  margin-bottom: 20px;
}

.section-title {
  font-size: 18px;
  font-weight: 600;
  margin-bottom: 4px;
  color: #ffffff;
}

.section-subtitle {
  font-size: 14px;
  color: rgba(255, 255, 255, 0.5);
  margin: 0;
}

.form-wrapper {
  background: rgba(255, 255, 255, 0.03);
  border-radius: 12px;
  padding: 20px;
  border: 1px solid rgba(255, 255, 255, 0.05);
}

:deep(.el-form-item__label) {
  color: rgba(255, 255, 255, 0.7) !important;
}

:deep(.custom-select .el-input__wrapper),
:deep(.custom-input .el-input__wrapper) {
  background: rgba(255, 255, 255, 0.06) !important;
  border: 1px solid rgba(255, 255, 255, 0.1) !important;
  box-shadow: none !important;
}

:deep(.custom-select .el-input__wrapper:hover),
:deep(.custom-input .el-input__wrapper:hover) {
  border-color: rgba(79, 172, 254, 0.5) !important;
}

:deep(.custom-select .el-input.is-focus .el-input__wrapper),
:deep(.custom-input .el-input.is-focus .el-input__wrapper) {
  border-color: #4facfe !important;
}

:deep(.custom-select .el-input__inner),
:deep(.custom-input .el-input__inner) {
  color: #ffffff !important;
}

:deep(.custom-select .el-input__inner::placeholder),
:deep(.custom-input .el-input__inner::placeholder) {
  color: rgba(255, 255, 255, 0.3) !important;
}

:deep(.el-select-dropdown) {
  background: rgba(30, 30, 60, 0.98) !important;
  border: 1px solid rgba(255, 255, 255, 0.1) !important;
}

:deep(.el-select-dropdown__item) {
  color: rgba(255, 255, 255, 0.8) !important;
}

:deep(.el-select-dropdown__item.hover),
:deep(.el-select-dropdown__item:hover) {
  background: rgba(79, 172, 254, 0.2) !important;
}

.form-actions {
  display: flex;
  justify-content: flex-end;
  gap: 12px;
  margin-top: 20px;
}

.btn-primary {
  background: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%) !important;
  border: none !important;
  color: #ffffff !important;
  font-weight: 600;
  padding: 12px 24px;
  border-radius: 8px;
  transition: all 0.3s ease;
}

.btn-primary:hover {
  transform: translateY(-2px);
  box-shadow: 0 8px 25px rgba(79, 172, 254, 0.4);
}

.btn-secondary {
  background: rgba(255, 255, 255, 0.08) !important;
  border: 1px solid rgba(255, 255, 255, 0.2) !important;
  color: rgba(255, 255, 255, 0.8) !important;
  padding: 12px 24px;
  border-radius: 8px;
  transition: all 0.3s ease;
}

.btn-secondary:hover {
  background: rgba(255, 255, 255, 0.12) !important;
  border-color: rgba(255, 255, 255, 0.3) !important;
}

.status-alert {
  margin-top: 16px;
  border-radius: 8px;
}

.preview-data {
  margin-top: 40px;
  padding: 20px;
  background: rgba(255, 255, 255, 0.03);
  border-radius: 12px;
  border: 1px solid rgba(255, 255, 255, 0.05);
}

.preview-title {
  font-size: 18px;
  font-weight: 600;
  margin-bottom: 15px;
  color: #ffffff;
}

:deep(.el-table) {
  background: transparent !important;
  --el-table-bg-color: transparent;
  --el-table-tr-bg-color: transparent;
  --el-table-header-bg-color: rgba(79, 172, 254, 0.1);
  --el-table-row-hover-bg-color: rgba(79, 172, 254, 0.05);
  --el-table-border-color: rgba(255, 255, 255, 0.1);
}

:deep(.el-table__header-wrapper th) {
  color: rgba(255, 255, 255, 0.9) !important;
  font-weight: 600;
}

:deep(.el-table__body-wrapper td) {
  color: rgba(255, 255, 255, 0.7) !important;
}

:deep(.el-table__body tr:hover > td) {
  background: rgba(79, 172, 254, 0.1) !important;
}

.price-up,
.change-up {
  color: #4facfe !important;
}

.price-down,
.change-down {
  color: #f56c6c !important;
}

:deep(.el-alert) {
  border-radius: 8px;
}

:deep(.el-alert--success) {
  background: rgba(103, 194, 58, 0.15) !important;
  border: 1px solid rgba(103, 194, 58, 0.3) !important;
}

:deep(.el-alert--success .el-alert__title) {
  color: #67c23a !important;
}

:deep(.el-alert--warning) {
  background: rgba(230, 162, 60, 0.15) !important;
  border: 1px solid rgba(230, 162, 60, 0.3) !important;
}

:deep(.el-alert--warning .el-alert__title) {
  color: #e6a23c !important;
}

:deep(.el-alert--error) {
  background: rgba(245, 108, 108, 0.15) !important;
  border: 1px solid rgba(245, 108, 108, 0.3) !important;
}

:deep(.el-alert--error .el-alert__title) {
  color: #f56c6c !important;
}

:deep(.el-alert--info) {
  background: rgba(79, 172, 254, 0.15) !important;
  border: 1px solid rgba(79, 172, 254, 0.3) !important;
}

:deep(.el-alert--info .el-alert__title) {
  color: #4facfe !important;
}

@media (max-width: 768px) {
  .page-title {
    font-size: 20px;
  }

  .overview-cards {
    grid-template-columns: 1fr;
    gap: 12px;
  }

  .card {
    padding: 16px;
  }

  .card-value {
    font-size: 24px;
  }

  .collection-section {
    padding: 16px;
  }

  .form-wrapper {
    padding: 16px;
  }

  .form-actions {
    flex-direction: column;
  }

  .overview-charts {
    grid-template-columns: 1fr;
  }

  .chart-container {
    height: 250px;
  }

  .chart-header {
    flex-direction: column;
    align-items: flex-start;
    gap: 8px;
  }
}
</style>
