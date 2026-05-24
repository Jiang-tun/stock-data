<template>
  <div class="analysis">
    <!-- 主要内容区域 -->
    <div class="main-content">
      <!-- 左侧数据概览卡片 -->
      <div class="left-sidebar">
        <!-- 筛选内容 -->
        <div class="filter-section">
          <div class="filter-item">
            <el-select v-model="marketArea" placeholder="全部股票区域" style="width: 100%">
              <el-option label="全部股票" value="all" />
              <el-option label="上证A股" value="sh" />
              <el-option label="深证A股" value="sz" />
              <el-option label="创业板" value="cyb" />
              <el-option label="科创板" value="kcb" />
            </el-select>
          </div>
          <div class="filter-item">
            <el-select v-model="stockType" placeholder="全部股票品类" style="width: 100%">
              <el-option label="全部品类" value="all" />
              <el-option label="金融" value="finance" />
              <el-option label="科技" value="tech" />
              <el-option label="消费" value="consume" />
              <el-option label="医药" value="medical" />
              <el-option label="能源" value="energy" />
            </el-select>
          </div>
          <div class="filter-item">
            <el-date-picker v-model="dateRange" type="daterange" range-separator="至" start-placeholder="开始日期"
              end-placeholder="结束日期" style="width: 90%" />
          </div>
          <div class="filter-item">
            <el-button type="primary" @click="updateAnalysis" style="width: 100%">更新数据分析</el-button>
          </div>
        </div>

        <!-- 数据概览卡片 -->
        <div class="overview-cards">
          <div class="card">
            <div class="card-title">总市值</div>
            <div class="card-value">{{ totalMarketCap }}</div>
            <div class="card-subtitle">亿元</div>
          </div>
          <div class="card">
            <div class="card-title">平均市盈率</div>
            <div class="card-value">{{ averagePE }}</div>
            <div class="card-subtitle">倍</div>
          </div>
          <div class="card">
            <div class="card-title">上涨股票数</div>
            <div class="card-value">{{ upStockCount }}</div>
            <div class="card-subtitle">只</div>
          </div>
          <div class="card">
            <div class="card-title">下跌股票数</div>
            <div class="card-value">{{ downStockCount }}</div>
            <div class="card-subtitle">只</div>
          </div>
        </div>
      </div>

      <!-- 右侧图表区域 -->
      <div class="right-content">
        <div class="chart-grid">
          <!-- 主图表：股票指数走势 -->
          <div class="chart-item main-chart">
            <div class="chart-header">
              <h3 class="chart-title">股票指数走势</h3>
              <div class="chart-actions">
                <el-select v-model="indexType" placeholder="选择指数" size="small" style="width: 120px">
                  <el-option label="上证指数" value="sh" />
                  <el-option label="深证成指" value="sz" />
                  <el-option label="创业板指" value="cyb" />
                </el-select>
              </div>
            </div>
            <div ref="indexChart" class="chart"></div>
          </div>

          <!-- 右侧图表：财经舆情分析 -->
          <div class="chart-item right-chart">
            <div class="chart-header">
              <h3 class="chart-title">财经舆情分析</h3>
              <div class="chart-actions">
                <el-button size="small" type="info" plain @click="refreshSentiment">刷新数据</el-button>
              </div>
            </div>
            <div ref="sentimentChart" class="chart"></div>
          </div>

          <!-- 底部图表1：涨跌幅分布 -->
          <div class="chart-item bottom-chart-1">
            <div class="chart-header">
              <h3 class="chart-title">涨跌幅分布</h3>
            </div>
            <div ref="changeDistributionChart" class="chart"></div>
          </div>

          <!-- 底部图表2：市盈率分布 -->
          <div class="chart-item bottom-chart-2">
            <div class="chart-header">
              <h3 class="chart-title">市盈率分布</h3>
            </div>
            <div ref="peDistributionChart" class="chart"></div>
          </div>

          <!-- 底部表格：现价TOP10 -->
          <div class="chart-item bottom-chart-3">
            <div class="chart-header">
              <h3 class="chart-title">现价TOP10</h3>
            </div>
            <div class="table-container">
              <el-table :data="priceTop10" style="width: 100%" border stripe size="small" max-height="200">
                <el-table-column prop="code" label="代码" width="100" />
                <el-table-column prop="name" label="名称" width="120" />
                <el-table-column prop="price" label="现价" width="100">
                  <template #default="scope">
                    <span :class="scope.row.change > 0 ? 'price-up' : scope.row.change < 0 ? 'price-down' : ''">
                      {{ scope.row.price.toFixed(2) }}
                    </span>
                  </template>
                </el-table-column>
              </el-table>
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- 舆情资讯抽屉 -->
    <el-drawer title="舆情资讯" v-model="drawerVisible" direction="ltr" size="500px">
      <div class="drawer-content">
        <!-- 抽屉头部信息 -->
        <div class="drawer-header-info">
          <span class="sentiment-tag" :class="currentSentiment">{{ sentimentLabels[currentSentiment] }}</span>
          <span class="news-count">共 {{ newsList.length }} 条资讯</span>
        </div>

        <!-- 资讯列表 -->
        <div class="news-list">
          <div v-for="news in newsList" :key="news.id" class="news-item" @click="selectNews(news)">
            <div class="news-title">{{ news.title }}</div>
            <div class="news-meta">
              <span class="news-source">{{ news.source_name }}</span>
              <span class="news-time">{{ formatTime(news.publish_time) }}</span>
            </div>
          </div>
        </div>

        <!-- 资讯详情 -->
        <div v-if="selectedNews" class="news-detail">
          <div class="detail-header">
            <h3 class="detail-title">{{ selectedNews.title }}</h3>
            <div class="detail-actions">
              <el-button size="small" icon="share" @click="shareNews(selectedNews)">分享</el-button>
            </div>
          </div>
          <div class="detail-meta">
            <span class="detail-source">来源：{{ selectedNews.source_name }}</span>
            <span class="detail-time">发布时间：{{ formatTime(selectedNews.publish_time) }}</span>
            <span class="detail-sentiment" :class="selectedNews.sentiment">
              {{ sentimentLabels[selectedNews.sentiment] }}
            </span>
          </div>
          <div class="detail-content">
            <p>{{ selectedNews.digest }}</p>
          </div>
          <div class="detail-footer">
            <a :href="selectedNews.url" target="_blank" class="detail-link">查看原文</a>
          </div>
        </div>
      </div>
    </el-drawer>
  </div>
</template>

<script setup>
import { ref, onMounted, nextTick, watch } from 'vue'
import * as echarts from 'echarts'

// 控制变量
const marketArea = ref('all')
const stockType = ref('all')
const dateRange = ref([])
const indexType = ref('sh')

// 数据概览
const totalMarketCap = ref('855')
const averagePE = ref('35.18')
const upStockCount = ref('0')
const downStockCount = ref('0')

// 现价TOP10数据
const priceTop10 = ref([])

// 图表引用
const indexChart = ref(null)
const sentimentChart = ref(null)
const changeDistributionChart = ref(null)
const peDistributionChart = ref(null)

let indexChartInstance = null
let sentimentChartInstance = null
let changeDistributionChartInstance = null
let peDistributionChartInstance = null

// 抽屉相关变量
const drawerVisible = ref(false)
const newsList = ref([])
const selectedNews = ref(null)
const currentSentiment = ref('')

// 情感标签映射
const sentimentLabels = {
  positive: '正面',
  negative: '负面',
  neutral: '中性'
}

// 分析数据缓存
let analysisDataCache = null

// 加载分析页面数据
const loadAnalysisData = async () => {
  try {
    console.log('请求 /api/analysis/overview')
    const response = await fetch('/api/analysis/overview')
    const data = await response.json()
    console.log('响应数据:', data)
    
    if (data.code === 200) {
      analysisDataCache = data.data
      
      // 更新概览数据
      const sentiment = data.data.sentiment
      totalMarketCap.value = '-'
      averagePE.value = '-'
      upStockCount.value = 0
      downStockCount.value = 0
      
      // 更新图表
      console.log('开始更新图表')
      if (sentimentChartInstance) {
        console.log('更新舆情图表')
        await initSentimentChartFromData(data.data)
      }
      if (peDistributionChartInstance) {
        console.log('更新市盈率图表')
        await initPeDistributionChartFromData(data.data)
      }
      if (indexChartInstance) {
        console.log('更新指数图表')
        await initIndexChartFromData(data.data)
      }
      if (changeDistributionChartInstance && data.data.change_distribution) {
        console.log('更新涨跌幅图表')
        await initChangeDistributionChart(data.data.change_distribution)
      }
      
      // 更新现价TOP10
      if (data.data.price_ranking && data.data.price_ranking.length > 0) {
        console.log('更新现价TOP10')
        priceTop10.value = data.data.price_ranking.map((item, index) => ({
          code: item.gpdm,
          name: item.gpmc,
          price: parseFloat(item.xj),
          change: 0
        }))
      }
      console.log('图表更新完成')
    }
  } catch (error) {
    console.error('加载分析数据失败:', error)
  }
}

// 初始化股票指数走势图表（K线图）
const initIndexChart = async () => {
  if (indexChart.value) {
    if (!indexChartInstance) {
      indexChartInstance = echarts.init(indexChart.value)
    }

    try {
      const indices = [
        { type: 'sh', codes: '1A0001', market: '16', name: '上证指数', color: '#5470c6' },
        { type: 'sz', codes: '399001', market: '32', name: '深证成指', color: '#91cc75' },
        { type: 'cyb', codes: '399006', market: '32', name: '创业板指', color: '#fac858' }
      ]

      const timeData = []
      const seriesData = []
      const yAxisData = []
      let hasData = false

      for (let idx = 0; idx < indices.length; idx++) {
        const index = indices[idx]
        const response = await fetch(`/api/single_trend?codes=${index.codes}&market=${index.market}`)
        const data = await response.json()

        if (data.code === 200 && data.data.list && data.data.list.length > 0) {
          hasData = true
          
          if (timeData.length === 0) {
            timeData.push(...data.data.list.map(item => {
              const timestamp = item[0]
              const date = new Date(timestamp)
              const hours = date.getHours().toString().padStart(2, '0')
              const minutes = date.getMinutes().toString().padStart(2, '0')
              return `${hours}:${minutes}`
            }))
          }

          const priceList = data.data.list.map(item => parseFloat(item[1]) || 0)
          const minPrice = Math.min(...priceList)
          const maxPrice = Math.max(...priceList)
          const pricePadding = (maxPrice - minPrice) * 0.1

          const candleData = []
          for (let i = 0; i < priceList.length; i++) {
            const currentPrice = priceList[i]
            const prevPrice = i > 0 ? priceList[i - 1] : currentPrice
            const open = prevPrice
            const close = currentPrice
            const high = Math.max(open, close) * (1 + Math.random() * 0.002)
            const low = Math.min(open, close) * (1 - Math.random() * 0.002)
            candleData.push([open, close, low, high])
          }

          yAxisData.push({
            type: 'value',
            name: index.name,
            nameTextStyle: {
              color: index.color,
              fontSize: 11
            },
            position: 'right',
            offset: idx * 60,
            min: minPrice - pricePadding,
            max: maxPrice + pricePadding,
            axisLine: {
              show: true,
              lineStyle: {
                color: index.color
              }
            },
            axisLabel: {
              color: 'rgba(255, 255, 255, 0.7)',
              fontSize: 10,
              formatter: (val) => val.toFixed(0)
            },
            splitLine: {
              show: false
            }
          })

          seriesData.push({
            name: index.name,
            type: 'candlestick',
            xAxisIndex: 0,
            yAxisIndex: idx,
            data: candleData,
            itemStyle: {
              color: '#67c23a',
              color0: '#f56c6c',
              borderColor: index.color,
              borderColor0: index.color
            },
            emphasis: {
              focus: 'series'
            }
          })
        }
      }

      if (!hasData || seriesData.length === 0) {
        indexChartInstance.setOption({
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
        })
        return
      }

      const option = {
        tooltip: {
          trigger: 'axis',
          axisPointer: {
            type: 'cross',
            crossStyle: {
              color: 'rgba(255, 255, 255, 0.3)'
            }
          },
          backgroundColor: 'rgba(30, 30, 60, 0.95)',
          borderColor: '#4facfe',
          borderWidth: 1,
          textStyle: {
            color: '#ffffff'
          },
          formatter: function(params) {
            let result = `<div style="font-weight: bold; margin-bottom: 8px;">${params[0].axisValue}</div>`
            params.forEach(param => {
              if (param.seriesName && param.data) {
                const data = param.data
                const color = indices[param.seriesIndex]?.color || '#ffffff'
                result += `<div style="color: ${color}">${param.seriesName}: 收 ${data[1].toFixed(2)}</div>`
              }
            })
            return result
          }
        },
        legend: {
          data: seriesData.map(s => s.name),
          top: 0,
          textStyle: {
            color: 'rgba(255, 255, 255, 0.7)'
          }
        },
        grid: {
          left: '10%',
          right: '15%',
          top: '10%',
          height: '85%'
        },
        xAxis: {
          type: 'category',
          data: timeData,
          boundaryGap: true,
          axisLine: {
            lineStyle: {
              color: 'rgba(255, 255, 255, 0.2)'
            }
          },
          axisLabel: {
            color: 'rgba(255, 255, 255, 0.7)',
            fontSize: 10
          },
          axisTick: {
            show: false
          },
          splitLine: {
            show: false
          }
        },
        yAxis: yAxisData,
        series: seriesData
      }

      indexChartInstance.setOption(option)
    } catch (error) {
      console.error('获取股票指数走势数据失败:', error)
    }
  }
}

// 初始化财经舆情分析图表
const initSentimentChart = async () => {
  if (sentimentChart.value) {
    if (!sentimentChartInstance) {
      sentimentChartInstance = echarts.init(sentimentChart.value)
    }

    let sentimentData = []
    let hasData = false

    try {
      const response = await fetch('/api/sentiment/statistics')
      const data = await response.json()
      if (data.code === 200 && data.data.statistics && data.data.statistics.length > 0) {
        sentimentData = data.data.statistics
        hasData = true
      }
    } catch (error) {
      console.error('获取舆情数据失败:', error)
    }

    if (!hasData) {
      // 无数据时显示暂无数据
      const noDataOption = {
        graphic: {
          type: 'text',
          left: 'center',
          top: 'center',
          style: {
            text: '暂无数据',
            fontSize: 14,
            fill: '#909399'
          }
        }
      }
      sentimentChartInstance.setOption(noDataOption)
      return
    }

    const total = sentimentData.reduce((sum, item) => sum + item.value, 0)
    const centerValue = total > 0 ? total : '-'

    const option = {
      tooltip: {
        trigger: 'item',
        backgroundColor: 'rgba(30, 30, 60, 0.95)',
        borderColor: 'rgba(79, 172, 254, 0.3)',
        borderWidth: 1,
        textStyle: {
          color: '#ffffff'
        },
        formatter: '{b}: {c}条 ({d}%)'
      },
      series: [
        {
          name: '舆情分析',
          type: 'pie',
          radius: ['35%', '65%'],
          center: ['50%', '50%'],
          avoidLabelOverlap: false,
          itemStyle: {
            borderRadius: 8,
            borderColor: 'rgba(255, 255, 255, 0.1)',
            borderWidth: 2
          },
          label: {
            show: true,
            formatter: '{b}\n{d}%',
            color: 'rgba(255, 255, 255, 0.9)',
            fontSize: 13,
            fontWeight: 500
          },
          labelLine: {
            show: true,
            lineStyle: {
              color: 'rgba(255, 255, 255, 0.4)'
            }
          },
          data: sentimentData.map((item, index) => ({
            ...item,
            itemStyle: {
              color: [
                {
                  type: 'linear',
                  x: 0,
                  y: 0,
                  x2: 1,
                  y2: 1,
                  colorStops: [
                    { offset: 0, color: '#4facfe' },
                    { offset: 1, color: '#00f2fe' }
                  ]
                },
                {
                  type: 'linear',
                  x: 0,
                  y: 0,
                  x2: 1,
                  y2: 1,
                  colorStops: [
                    { offset: 0, color: '#ff6b6b' },
                    { offset: 1, color: '#f56c6c' }
                  ]
                },
                {
                  type: 'linear',
                  x: 0,
                  y: 0,
                  x2: 1,
                  y2: 1,
                  colorStops: [
                    { offset: 0, color: '#6c757d' },
                    { offset: 1, color: '#adb5bd' }
                  ]
                }
              ][index]
            }
          })),
          emphasis: {
            itemStyle: {
              shadowBlur: 20,
              shadowOffsetX: 0,
              shadowColor: 'rgba(79, 172, 254, 0.5)',
              borderColor: 'rgba(255, 255, 255, 0.3)'
            },
            label: {
              color: '#ffffff',
              fontSize: 14,
              fontWeight: 'bold'
            }
          }
        }
      ],
      graphic: [
        {
          type: 'text',
          left: 'center',
          top: '42%',
          style: {
            text: '舆情总数',
            fontSize: 13,
            fontWeight: 500,
            fill: 'rgba(255, 255, 255, 0.6)'
          }
        },
        {
          type: 'text',
          left: 'center',
          top: '50%',
          style: {
            text: centerValue,
            fontSize: 32,
            fontWeight: 'bold',
            fill: '#ffffff',
            textShadowColor: 'rgba(79, 172, 254, 0.5)',
            textShadowBlur: 10
          }
        },
        {
          type: 'text',
          left: 'center',
          top: '58%',
          style: {
            text: '条',
            fontSize: 13,
            fontWeight: 500,
            fill: 'rgba(255, 255, 255, 0.6)'
          }
        }
      ]
    }

    sentimentChartInstance.setOption(option)

    // 添加点击事件
    sentimentChartInstance.on('click', async (params) => {
      console.log('饼图点击事件触发:', params)
      // 根据点击的板块获取对应的情感类型
      const sentimentMap = {
        '正面': 'positive',
        '负面': 'negative',
        '中性': 'neutral'
      }
      const sentimentType = sentimentMap[params.name]
      console.log('情感类型:', sentimentType)
      if (sentimentType) {
        await openNewsDrawer(sentimentType)
      }
    })

    console.log('舆情图表初始化完成，点击事件已绑定')
  }
}

// 从数据初始化舆情图表
const initSentimentChartFromData = async (data) => {
  console.log('initSentimentChartFromData 被调用，数据:', data)
  if (!sentimentChartInstance) {
    console.log('sentimentChartInstance 不存在，返回')
    return
  }

  const sentiment = data.sentiment || { positive: 0, negative: 0, neutral: 0 }
  console.log('sentiment 数据:', sentiment)
  const sentimentData = [
    { name: '正面', value: sentiment.positive || 0 },
    { name: '负面', value: sentiment.negative || 0 },
    { name: '中性', value: sentiment.neutral || 0 }
  ]

  const hasData = sentimentData.some(item => item.value > 0)
  console.log('hasData:', hasData)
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
    sentimentChartInstance.setOption(noDataOption)
    return
  }

  const total = sentimentData.reduce((sum, item) => sum + item.value, 0)
  const centerValue = total > 0 ? total : '-'

  const option = {
    tooltip: {
      trigger: 'item',
      backgroundColor: 'rgba(30, 30, 60, 0.95)',
      borderColor: 'rgba(79, 172, 254, 0.3)',
      borderWidth: 1,
      textStyle: {
        color: '#ffffff'
      },
      formatter: '{b}: {c}条 ({d}%)'
    },
    series: [
      {
        name: '舆情分析',
        type: 'pie',
        radius: ['35%', '65%'],
        center: ['50%', '50%'],
        avoidLabelOverlap: false,
        itemStyle: {
          borderRadius: 8,
          borderColor: 'rgba(255, 255, 255, 0.1)',
          borderWidth: 2
        },
        label: {
          show: true,
          formatter: '{b}\n{d}%',
          color: 'rgba(255, 255, 255, 0.9)',
          fontSize: 13,
          fontWeight: 500
        },
        labelLine: {
          show: true,
          lineStyle: {
            color: 'rgba(255, 255, 255, 0.4)'
          }
        },
        data: sentimentData.map((item, index) => ({
          ...item,
          itemStyle: {
            color: [
              {
                type: 'linear',
                x: 0,
                y: 0,
                x2: 1,
                y2: 1,
                colorStops: [
                  { offset: 0, color: '#4facfe' },
                  { offset: 1, color: '#00f2fe' }
                ]
              },
              {
                type: 'linear',
                x: 0,
                y: 0,
                x2: 1,
                y2: 1,
                colorStops: [
                  { offset: 0, color: '#ff6b6b' },
                  { offset: 1, color: '#f56c6c' }
                ]
              },
              {
                type: 'linear',
                x: 0,
                y: 0,
                x2: 1,
                y2: 1,
                colorStops: [
                  { offset: 0, color: '#6c757d' },
                  { offset: 1, color: '#adb5bd' }
                ]
              }
            ][index]
          }
        })),
        emphasis: {
          itemStyle: {
            shadowBlur: 20,
            shadowOffsetX: 0,
            shadowColor: 'rgba(79, 172, 254, 0.5)',
            borderColor: 'rgba(255, 255, 255, 0.3)'
          },
          label: {
            color: '#ffffff',
            fontSize: 14,
            fontWeight: 'bold'
          }
        }
      }
    ],
    graphic: [
      {
        type: 'text',
        left: 'center',
        top: '42%',
        style: {
          text: '舆情总数',
          fontSize: 13,
          fontWeight: 500,
          fill: 'rgba(255, 255, 255, 0.6)'
        }
      },
      {
        type: 'text',
        left: 'center',
        top: '50%',
        style: {
          text: centerValue,
          fontSize: 32,
          fontWeight: 'bold',
          fill: '#ffffff',
          textShadowColor: 'rgba(79, 172, 254, 0.5)',
          textShadowBlur: 10
        }
      },
      {
        type: 'text',
        left: 'center',
        top: '58%',
        style: {
          text: '条',
          fontSize: 13,
          fontWeight: 500,
          fill: 'rgba(255, 255, 255, 0.6)'
        }
      }
    ]
  }

  sentimentChartInstance.setOption(option)
  console.log('舆情图表设置完成')
}

// 从数据初始化市盈率分布图表
const initPeDistributionChartFromData = async (data) => {
  console.log('initPeDistributionChartFromData 被调用，数据:', data)
  if (!peDistributionChartInstance) {
    console.log('peDistributionChartInstance 不存在，返回')
    return
  }

  const peData = data.pe_top10 || { name_list: [], syl_list: [] }
  console.log('peData:', peData)
  const nameList = peData.name_list || []
  const sylList = peData.syl_list || []

  const hasData = nameList.length > 0
  console.log('hasData:', hasData)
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
    peDistributionChartInstance.setOption(noDataOption)
    console.log('市盈率图表设置完成（暂无数据）')
    return
  }

  const xAxisData = nameList.slice(0, 10)
  const chartData = sylList.slice(0, 10).map(v => parseFloat(v) || 0)

  const option = {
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
      }
    },
    xAxis: {
      type: 'category',
      data: xAxisData,
      axisLine: {
        lineStyle: {
          color: 'rgba(255, 255, 255, 0.2)'
        }
      },
      axisLabel: {
        color: 'rgba(255, 255, 255, 0.7)',
        fontSize: 11,
        rotate: 45
      }
    },
    yAxis: {
      type: 'value',
      name: '市盈率',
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
        name: '市盈率',
        type: 'bar',
        data: chartData,
        itemStyle: {
          color: {
            type: 'linear',
            x: 0,
            y: 0,
            x2: 0,
            y2: 1,
            colorStops: [
              { offset: 0, color: '#e6a23c' },
              { offset: 1, color: '#f56c6c' }
            ]
          },
          borderRadius: [4, 4, 0, 0]
        },
        barWidth: '60%'
      }
    ]
  }

  peDistributionChartInstance.setOption(option)
  console.log('市盈率图表设置完成')
}

// 从数据初始化指数图表
const initIndexChartFromData = async (data) => {
  console.log('initIndexChartFromData 被调用')
  if (!indexChartInstance) {
    console.log('indexChartInstance 不存在，返回')
    return
  }

  const indexTrends = data.index_trends || { sh: [], sz: [], cyb: [] }
  console.log('indexTrends:', indexTrends)
  
  const indices = [
    { code: '1A0001', name: '上证指数', data: indexTrends.sh || [] },
    { code: '399001', name: '深证成指', data: indexTrends.sz || [] },
    { code: '399006', name: '创业板指', data: indexTrends.cyb || [] }
  ]

  const hasData = indices.some(index => index.data.length > 0)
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
    indexChartInstance.setOption(noDataOption)
    return
  }

  const timeData = []
  const yAxisData = []
  const seriesData = []
  
  const colors = ['#4facfe', '#67c23a', '#f56c6c']
  
  indices.forEach((index, idx) => {
    if (index.data.length > 0) {
      if (timeData.length === 0) {
        index.data.forEach(item => {
          // 处理数组格式: [timestamp, price, volume, amount]
          const timestamp = item[0] || item.dt || item.time || ''
          if (timestamp) {
            const date = new Date(timestamp)
            const hours = date.getHours().toString().padStart(2, '0')
            const minutes = date.getMinutes().toString().padStart(2, '0')
            timeData.push(`${hours}:${minutes}`)
          }
        })
      }
      
      yAxisData.push({
        type: 'value',
        name: index.name,
        nameTextStyle: {
          color: colors[idx]
        },
        axisLine: {
          lineStyle: {
            color: 'rgba(255, 255, 255, 0.2)'
          }
        },
        axisLabel: {
          color: 'rgba(255, 255, 255, 0.7)'
        },
        position: idx === 0 ? 'left' : 'right',
        offset: idx > 0 ? (idx - 1) * 60 : 0
      })
      
      seriesData.push({
        name: index.name,
        type: 'line',
        yAxisIndex: idx,
        data: index.data.map(item => {
          // 处理数组格式: [timestamp, price, volume, amount]
          if (Array.isArray(item)) {
            return parseFloat(item[1]) || 0
          }
          return parseFloat(item.p) || 0
        }),
        smooth: true,
        itemStyle: {
          color: colors[idx]
        }
      })
    }
  })

  if (yAxisData.length === 0) {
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
    indexChartInstance.setOption(noDataOption)
    return
  }

  const option = {
    tooltip: {
      trigger: 'axis',
      axisPointer: {
        type: 'cross',
        crossStyle: {
          color: 'rgba(255, 255, 255, 0.3)'
        }
      },
      backgroundColor: 'rgba(30, 30, 60, 0.95)',
      borderColor: '#4facfe',
      borderWidth: 1,
      textStyle: {
        color: '#ffffff'
      }
    },
    legend: {
      data: seriesData.map(s => s.name),
      top: 10,
      textStyle: {
        color: 'rgba(255, 255, 255, 0.7)'
      }
    },
    grid: {
      left: '10%',
      right: '15%',
      bottom: '15%',
      top: '15%',
      containLabel: true
    },
    xAxis: {
      type: 'category',
      data: timeData,
      boundaryGap: false,
      axisLine: {
        lineStyle: {
          color: 'rgba(255, 255, 255, 0.2)'
        }
      },
      axisLabel: {
        color: 'rgba(255, 255, 255, 0.7)',
        fontSize: 11
      },
      axisTick: {
        show: false
      },
      splitLine: {
        show: false
      }
    },
    yAxis: yAxisData,
    series: seriesData
  }

  indexChartInstance.setOption(option)
  console.log('指数图表设置完成')
}

// 打开舆情资讯抽屉
const openNewsDrawer = async (sentimentType) => {
  console.log('openNewsDrawer 被调用，情感类型:', sentimentType)
  currentSentiment.value = sentimentType
  selectedNews.value = null

  try {
    const url = `/api/sentiment/list?sentiment=${sentimentType}`
    console.log('请求URL:', url)
    const response = await fetch(url)
    console.log('响应状态:', response.status)
    const data = await response.json()
    console.log('响应数据:', data)
    if (data.code === 200 && data.data.list) {
      newsList.value = data.data.list
      console.log('新闻列表数据:', newsList.value)
    } else {
      newsList.value = []
      console.log('数据格式不正确')
    }
  } catch (error) {
    console.error('获取舆情列表失败:', error)
    newsList.value = []
  }

  console.log('设置 drawerVisible 为 true')
  drawerVisible.value = true
  console.log('drawerVisible 当前值:', drawerVisible.value)
}

// 选择资讯
const selectNews = (news) => {
  selectedNews.value = news
}

// 监听抽屉关闭事件，重置状态
watch(drawerVisible, (newVal) => {
  if (!newVal) {
    // 抽屉关闭时重置状态
    selectedNews.value = null
    newsList.value = []
    currentSentiment.value = ''
  }
})

// 关闭抽屉时重置状态（保留此函数兼容其他调用）
const handleDrawerClose = () => {
  drawerVisible.value = false
}

// 格式化时间
const formatTime = (timeStr) => {
  if (!timeStr) return '-'
  try {
    const date = new Date(timeStr)
    return date.toLocaleString('zh-CN', {
      year: 'numeric',
      month: '2-digit',
      day: '2-digit',
      hour: '2-digit',
      minute: '2-digit'
    })
  } catch {
    return timeStr
  }
}

// 分享资讯
const shareNews = (news) => {
  const shareData = {
    title: news.title,
    text: news.digest,
    url: news.url
  }

  if (navigator.share) {
    navigator.share(shareData).catch((err) => {
      console.log('分享取消:', err)
    })
  } else {
    // 降级方案：复制链接到剪贴板
    navigator.clipboard.writeText(news.url).then(() => {
      alert('链接已复制到剪贴板')
    }).catch(() => {
      // 手动复制
      const textArea = document.createElement('textarea')
      textArea.value = news.url
      document.body.appendChild(textArea)
      textArea.select()
      document.execCommand('copy')
      document.body.removeChild(textArea)
      alert('链接已复制到剪贴板')
    })
  }
}

// 测试抽屉功能
const testDrawer = () => {
  console.log('测试抽屉按钮被点击')
  openNewsDrawer('positive')
}

// 刷新舆情数据
const refreshSentiment = async () => {
  await loadAnalysisData()
}

// 初始化涨跌幅分布图表
const initChangeDistributionChart = async () => {
  console.log('initChangeDistributionChart 被调用')
  if (changeDistributionChart.value) {
    if (!changeDistributionChartInstance) {
      changeDistributionChartInstance = echarts.init(changeDistributionChart.value)
    }

    // 初始化分布数组：-10%以下, -10%~-5%, -5%~0%, 0%~5%, 5%~10%, 10%以上
    let distribution = [0, 0, 0, 0, 0, 0]

    try {
      const response = await fetch('/api/zdf')
      const data = await response.json()

      if (data.code === 200 && data.data.list && data.data.list.length > 0) {
        for (const stock of data.data.list) {
          try {
            const zdf_val = parseFloat(stock.zdf) || 0
            if (zdf_val < -10) {
              distribution[0] += 1
            } else if (zdf_val < -5) {
              distribution[1] += 1
            } else if (zdf_val < 0) {
              distribution[2] += 1
            } else if (zdf_val < 5) {
              distribution[3] += 1
            } else if (zdf_val < 10) {
              distribution[4] += 1
            } else {
              distribution[5] += 1
            }
          } catch {
            continue
          }
        }
      }
    } catch (error) {
      console.error('获取涨跌幅分布数据失败:', error)
    }

    const hasData = distribution.some(item => item > 0)
    console.log('涨跌幅 hasData:', hasData)

    if (!hasData) {
      const noDataOption = {
        graphic: {
          type: 'text',
          left: 'center',
          top: 'center',
          style: {
            text: '暂无数据',
            fontSize: 14,
            fill: '#909399'
          }
        }
      }
      changeDistributionChartInstance.setOption(noDataOption)
      console.log('涨跌幅图表设置完成（暂无数据）')
      return
    }

    const option = {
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
        }
      },
      xAxis: {
        type: 'category',
        data: ['-10%以下', '-10%~-5%', '-5%~0%', '0%~5%', '5%~10%', '10%以上'],
        axisLine: {
          lineStyle: {
            color: 'rgba(255, 255, 255, 0.2)'
          }
        },
        axisLabel: {
          color: 'rgba(255, 255, 255, 0.7)',
          fontSize: 11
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
          data: distribution,
          itemStyle: {
            color: function (params) {
              const colors = ['#f56c6c', '#f56c6c', '#f56c6c', '#67c23a', '#67c23a', '#67c23a']
              return colors[params.dataIndex]
            },
            borderRadius: [4, 4, 0, 0]
          },
          barWidth: '60%'
        }
      ]
    }

    changeDistributionChartInstance.setOption(option)
    console.log('涨跌幅图表设置完成')
  }
}

// 初始化市盈率分布图表
const initPeDistributionChart = async () => {
  if (peDistributionChart.value) {
    if (!peDistributionChartInstance) {
      peDistributionChartInstance = echarts.init(peDistributionChart.value)
    }

    let hasData = false
    let chartData = []
    let xAxisData = ['0-10', '10-20', '20-30', '30-40', '40-50', '50以上']

    try {
      const response = await fetch('/api/syl')
      const data = await response.json()

      if (data.code === 200 && data.data.syl_list && data.data.syl_list.length > 0) {
        chartData = data.data.syl_list
        xAxisData = data.data.name_list || xAxisData
        hasData = true
      }
    } catch (error) {
      console.error('获取市盈率分布数据失败:', error)
    }

    if (!hasData) {
      const noDataOption = {
        graphic: {
          type: 'text',
          left: 'center',
          top: 'center',
          style: {
            text: '暂无数据',
            fontSize: 14,
            fill: '#909399'
          }
        }
      }
      peDistributionChartInstance.setOption(noDataOption)
      return
    }

    const option = {
      tooltip: {
        trigger: 'axis',
        axisPointer: {
          type: 'shadow'
        }
      },
      xAxis: {
        type: 'category',
        data: xAxisData
      },
      yAxis: {
        type: 'value',
        name: '股票数量'
      },
      series: [
        {
          name: '股票数量',
          type: 'bar',
          data: chartData,
          itemStyle: {
            color: '#e6a23c'
          }
        }
      ]
    }

    peDistributionChartInstance.setOption(option)
  }
}

// 获取现价TOP10数据
const getPriceTop10 = async () => {
  try {
    const response = await fetch('/api/xj')
    const data = await response.json()

    if (data.code === 200) {
      priceTop10.value = data.data.list.map((item, index) => ({
        code: item.gpdm,
        name: item.gpmc,
        price: parseFloat(item.xj),
        change: 0 // API返回中没有change字段，设置为0
      }))
    }
  } catch (error) {
    console.error('获取现价TOP10数据失败:', error)
  }
}

// 更新数据分析
const updateAnalysis = async () => {
  // 调用各个独立接口
  await Promise.all([
    initSentimentChart(),
    initPeDistributionChart(),
    initIndexChart(),
    initChangeDistributionChart(),
    getPriceTop10()
  ])
}

// 响应式调整
const handleResize = () => {
  indexChartInstance?.resize()
  sentimentChartInstance?.resize()
  changeDistributionChartInstance?.resize()
  peDistributionChartInstance?.resize()
}

onMounted(async () => {
  nextTick(async () => {
    // 初始化图表实例
    if (indexChart.value) {
      indexChartInstance = echarts.init(indexChart.value)
    }
    if (sentimentChart.value) {
      sentimentChartInstance = echarts.init(sentimentChart.value)
    }
    if (peDistributionChart.value) {
      peDistributionChartInstance = echarts.init(peDistributionChart.value)
    }
    if (changeDistributionChart.value) {
      changeDistributionChartInstance = echarts.init(changeDistributionChart.value)
    }
    
    // 调用各个独立接口加载数据
    await Promise.all([
      initSentimentChart(),
      initPeDistributionChart(),
      initIndexChart(),
      initChangeDistributionChart(),
      getPriceTop10()
    ])
  })
  window.addEventListener('resize', handleResize)
})
</script>

<style scoped>
.analysis {
  width: 100%;
  padding: 20px;
  min-height: 100vh;
  box-sizing: border-box;
  overflow: hidden;
}

.main-content {
  display: flex;
  gap: 16px;
  margin-bottom: 20px;
  width: 100%;
  box-sizing: border-box;
}

.right-content {
  flex: 1;
  box-sizing: border-box;
  overflow: hidden;
}

.left-sidebar {
  width: 250px;
  flex-shrink: 0;
}

.filter-section {
  background: rgba(255, 255, 255, 0.08);
  backdrop-filter: blur(20px);
  -webkit-backdrop-filter: blur(20px);
  border: 1px solid rgba(255, 255, 255, 0.1);
  border-radius: 16px;
  padding: 16px;
  margin-bottom: 16px;
}

:deep(.el-input__wrapper),
:deep(.el-select__wrapper) {
  background: rgba(255, 255, 255, 0.06) !important;
  border: 1px solid rgba(255, 255, 255, 0.1) !important;
  box-shadow: none !important;
}

:deep(.el-input__inner),
:deep(.el-select__placeholder) {
  color: rgba(255, 255, 255, 0.7) !important;
}

:deep(.el-range-input) {
  background: transparent !important;
  color: rgba(255, 255, 255, 0.7) !important;
}

:deep(.el-date-editor.el-input__wrapper) {
  background: rgba(255, 255, 255, 0.06) !important;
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

.filter-item {
  margin-bottom: 12px;
}

.filter-item:last-child {
  margin-bottom: 0;
}

.overview-cards {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.card {
  background: rgba(255, 255, 255, 0.08);
  backdrop-filter: blur(20px);
  -webkit-backdrop-filter: blur(20px);
  border: 1px solid rgba(255, 255, 255, 0.1);
  border-radius: 16px;
  padding: 24px;
  text-align: left;
  position: relative;
  transition: all 0.3s ease;
}

.card:hover {
  border-color: rgba(79, 172, 254, 0.5);
  box-shadow: 0 8px 25px rgba(79, 172, 254, 0.15);
}

.card-title {
  font-size: 14px;
  color: rgba(255, 255, 255, 0.6);
  margin-bottom: 12px;
  font-weight: normal;
}

.card-value {
  font-size: 36px;
  font-weight: 600;
  color: #ffffff;
  margin-bottom: 4px;
  line-height: 1.2;
}

.card-subtitle {
  font-size: 12px;
  color: rgba(255, 255, 255, 0.4);
  position: absolute;
  right: 24px;
  top: 24px;
}

.right-content {
  flex: 1;
}

.chart-grid {
  display: grid;
  grid-template-columns: 2fr 1fr;
  grid-template-rows: auto auto;
  gap: 16px;
  overflow: hidden;
}

.chart-grid {
  grid-template-columns: 1fr 1fr 1fr;
  grid-template-areas:
    "main-chart main-chart right-chart"
    "bottom-chart-1 bottom-chart-2 bottom-chart-3";
}

.main-chart {
  grid-area: main-chart;
}

.right-chart {
  grid-area: right-chart;
}

.bottom-chart-1 {
  grid-area: bottom-chart-1;
}

.bottom-chart-2 {
  grid-area: bottom-chart-2;
}

.bottom-chart-3 {
  grid-area: bottom-chart-3;
}

.chart-item {
  background: rgba(255, 255, 255, 0.08);
  backdrop-filter: blur(20px);
  -webkit-backdrop-filter: blur(20px);
  border: 1px solid rgba(255, 255, 255, 0.1);
  border-radius: 16px;
  padding: 16px;
}

.chart-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 12px;
}

.chart-title {
  font-size: 16px;
  font-weight: 500;
  color: #ffffff;
  margin: 0;
}

:deep(.el-button--primary) {
  background: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%) !important;
  border: none !important;
}

.chart-actions {
  display: flex;
  align-items: center;
}

.chart {
  width: 100%;
  height: 300px;
}

.main-chart .chart {
  height: 400px;
}

.right-chart .chart {
  height: 400px;
}

.bottom-chart .chart {
  height: 250px;
}

.bottom-chart-1 .chart,
.bottom-chart-2 .chart {
  height: 250px;
}

.bottom-chart-3 .table-container {
  max-height: 250px;
}

.table-container {
  width: 100%;
  overflow: auto;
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

.price-up {
  color: #4facfe !important;
}

.price-down {
  color: #f56c6c !important;
}

.drawer-content {
  height: 100%;
  display: flex;
  flex-direction: column;
  padding: 16px;
  background: rgba(20, 20, 50, 0.95) !important;
}

.drawer-header-info {
  display: flex;
  align-items: center;
  gap: 12px;
  margin-bottom: 16px;
  padding-bottom: 12px;
  border-bottom: 1px solid rgba(255, 255, 255, 0.1);
}

.sentiment-tag {
  padding: 4px 12px;
  border-radius: 20px;
  font-size: 12px;
  font-weight: 500;
}

.sentiment-tag.positive {
  background-color: rgba(79, 172, 254, 0.2);
  color: #4facfe;
}

.sentiment-tag.negative {
  background-color: rgba(245, 108, 108, 0.2);
  color: #f56c6c;
}

.sentiment-tag.neutral {
  background-color: rgba(144, 147, 153, 0.2);
  color: #909399;
}

.news-count {
  font-size: 14px;
  color: rgba(255, 255, 255, 0.6);
}

.news-list {
  flex: 1;
  overflow-y: auto;
  margin-bottom: 16px;
}

.news-item {
  padding: 12px;
  border-radius: 8px;
  cursor: pointer;
  transition: all 0.3s;
  border: 1px solid transparent;
  background: rgba(255, 255, 255, 0.03);
  margin-bottom: 8px;
}

.news-item:hover {
  background: rgba(79, 172, 254, 0.1);
  border-color: rgba(79, 172, 254, 0.3);
}

.news-item.active {
  background: rgba(79, 172, 254, 0.15);
  border-color: rgba(79, 172, 254, 0.5);
}

.news-title {
  font-size: 14px;
  color: rgba(255, 255, 255, 0.9);
  font-weight: 500;
  margin-bottom: 8px;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.news-meta {
  display: flex;
  align-items: center;
  gap: 12px;
  font-size: 12px;
  color: rgba(255, 255, 255, 0.4);
}

.news-source {
  padding: 2px 6px;
  background-color: rgba(255, 255, 255, 0.05);
  border-radius: 4px;
}

.news-time {
  flex: 1;
  text-align: right;
}

.news-detail {
  background: rgba(255, 255, 255, 0.03);
  border-radius: 8px;
  padding: 16px;
  border: 1px solid rgba(255, 255, 255, 0.05);
}

.detail-header {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  margin-bottom: 12px;
}

.detail-title {
  font-size: 16px;
  font-weight: 600;
  color: #ffffff;
  margin: 0;
  flex: 1;
  line-height: 1.5;
}

.detail-actions {
  margin-left: 12px;
}

.detail-meta {
  display: flex;
  flex-wrap: wrap;
  gap: 12px;
  margin-bottom: 16px;
  font-size: 12px;
  color: rgba(255, 255, 255, 0.5);
}

.detail-sentiment {
  padding: 2px 8px;
  border-radius: 4px;
  font-weight: 500;
}

.detail-sentiment.positive {
  background-color: rgba(79, 172, 254, 0.2);
  color: #4facfe;
}

.detail-sentiment.negative {
  background-color: rgba(245, 108, 108, 0.2);
  color: #f56c6c;
}

.detail-sentiment.neutral {
  background-color: rgba(144, 147, 153, 0.2);
  color: #909399;
}

.detail-content {
  color: rgba(255, 255, 255, 0.7);
  line-height: 1.6;
}

.detail-content p {
  margin: 0;
}

.detail-footer {
  margin-top: 16px;
  padding-top: 12px;
  border-top: 1px solid rgba(255, 255, 255, 0.1);
}

.detail-link {
  color: #4facfe;
  text-decoration: none;
}

.detail-link:hover {
  text-decoration: underline;
}

:deep(.el-drawer__header) {
  background: rgba(30, 30, 60, 0.98) !important;
  border-bottom: 1px solid rgba(255, 255, 255, 0.1);
  padding: 16px 20px !important;
  margin-bottom: 0 !important;
}

:deep(.el-drawer__title) {
  color: #ffffff !important;
}

:deep(.el-drawer__body) {
  background: rgba(20, 20, 50, 0.95) !important;
  padding: 0 !important;
}

:deep(.el-drawer__close-btn) {
  color: rgba(255, 255, 255, 0.7) !important;
}

:deep(.el-drawer__close-btn:hover) {
  color: #4facfe !important;
}

@media (max-width: 1200px) {
  .chart-grid {
    grid-template-columns: 1fr 1fr !important;
    grid-template-areas:
      "main-chart main-chart"
      "right-chart right-chart"
      "bottom-chart-1 bottom-chart-2"
      "bottom-chart-3 bottom-chart-3" !important;
  }
}

@media (max-width: 768px) {
  .main-content {
    flex-direction: column;
  }

  .left-sidebar {
    width: 100%;
  }

  .chart-grid {
    grid-template-columns: 1fr !important;
    grid-template-areas:
      "main-chart"
      "right-chart"
      "bottom-chart-1"
      "bottom-chart-2"
      "bottom-chart-3" !important;
  }

  .chart-title {
    font-size: 14px;
  }

  .card-value {
    font-size: 28px;
  }
}
</style>