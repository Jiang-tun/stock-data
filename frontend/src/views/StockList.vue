<template>
  <div class="stock-list">
    <!-- 页面标题 -->
    <h1 class="page-title">股票列表</h1>

    <!-- 搜索和筛选 -->
    <div class="search-filter">
      <el-input v-model="searchQuery" placeholder="搜索股票代码或名称" prefix-icon="el-icon-search" style="width: 300px" />
      <el-select v-model="changeFilter" placeholder="涨跌幅" style="margin-left: 10px">
        <el-option label="全部" value="all" />
        <el-option label="上涨" value="up" />
        <el-option label="下跌" value="down" />
        <el-option label="平盘" value="flat" />
      </el-select>
      <el-button type="primary" style="margin-left: 10px" @click="refreshData" :loading="loading">刷新数据</el-button>
    </div>

    <!-- 股票数据表格 -->
    <div class="table-container">
      <el-table :data="paginatedStocks" style="width: 100%" stripe :cell-style="{ padding: '10px 8px' }"
        :header-cell-style="{ padding: '8px 8px' }">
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
              {{ scope.row.change > 0 ? '+' : '' }}{{ typeof scope.row.change === 'number' ? scope.row.change.toFixed(2)
                : scope.row.change }}%
            </span>
          </template>
        </el-table-column>
        <el-table-column prop="changeAmount" label="涨跌" width="100">
          <template #default="scope">
            <span :class="scope.row.change > 0 ? 'change-up' : scope.row.change < 0 ? 'change-down' : ''">
              {{ scope.row.change > 0 ? '+' : '' }}{{ typeof scope.row.changeAmount === 'number' ?
                scope.row.changeAmount.toFixed(2) : scope.row.changeAmount }}
            </span>
          </template>
        </el-table-column>
        <el-table-column prop="changeSpeed" label="涨速(%)" width="100">
          <template #default="scope">
            <span :class="scope.row.changeSpeed > 0 ? 'change-up' : scope.row.changeSpeed < 0 ? 'change-down' : ''">
              {{ scope.row.changeSpeed > 0 ? '+' : '' }}{{ typeof scope.row.changeSpeed === 'number' ?
                scope.row.changeSpeed.toFixed(2) : scope.row.changeSpeed }}%
            </span>
          </template>
        </el-table-column>
        <el-table-column prop="turnover" label="换手(%)" width="100">
          <template #default="scope">
            {{ typeof scope.row.turnover === 'number' ? scope.row.turnover.toFixed(2) : scope.row.turnover }}
          </template>
        </el-table-column>
        <el-table-column prop="volumeRatio" label="量比" width="80">
          <template #default="scope">
            {{ typeof scope.row.volumeRatio === 'number' ? scope.row.volumeRatio.toFixed(2) : scope.row.volumeRatio }}
          </template>
        </el-table-column>
        <el-table-column prop="amplitude" label="振幅(%)" width="100">
          <template #default="scope">
            {{ typeof scope.row.amplitude === 'number' ? scope.row.amplitude.toFixed(2) : scope.row.amplitude }}
          </template>
        </el-table-column>
        <el-table-column prop="amount" label="成交额" width="100" />
        <el-table-column prop="floatShares" label="流通股" width="100" />
        <el-table-column prop="floatMarketCap" label="流通市值" width="120" />
        <el-table-column prop="pe" label="市盈率" width="100">
          <template #default="scope">
            {{ scope.row.pe }}
          </template>
        </el-table-column>
      </el-table>
    </div>

    <!-- 分页 -->
    <div class="pagination">
      <el-pagination v-model:current-page="currentPage" v-model:page-size="pageSize" :page-sizes="[10, 20, 50, 100]"
        layout="total, sizes, prev, pager, next, jumper" :total="totalCount" @size-change="handleSizeChange"
        @current-change="handleCurrentChange" />
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'

// 股票数据
const stocks = ref([])

// 搜索和筛选
const searchQuery = ref('')
const changeFilter = ref('all')

// 分页
const currentPage = ref(1)
const pageSize = ref(10)

// 加载状态
const loading = ref(false)

// 总数据条数（用于分页）
const totalCount = computed(() => filteredStocks.value.length)

// 刷新数据
const refreshData = async () => {
  loading.value = true
  try {
    // 调用API获取数据
    const response = await fetch('/api/stock?type=all&page=1')
    const data = await response.json()

    if (data.code === 200) {
      // 更新股票数据
      stocks.value = data.data.list.map((item, index) => ({
        id: index + 1,
        code: item.gpdm,
        name: item.gpmc,
        price: parseFloat(item.xj),
        change: parseFloat(item.zdf),
        changeAmount: parseFloat(item.zd),
        changeSpeed: parseFloat(item.zs),
        volume: item.ltg,
        turnover: parseFloat(item.hs),
        volumeRatio: parseFloat(item.lb),
        amplitude: parseFloat(item.zf),
        amount: item.cje,
        floatShares: item.ltg,
        floatMarketCap: item.ltsz,
        pe: item.syl
      }))
      // 重置到第一页
      currentPage.value = 1
    }
  } catch (error) {
    console.error('获取数据失败:', error)
  } finally {
    loading.value = false
  }
}

// 过滤后的股票数据
const filteredStocks = computed(() => {
  let result = stocks.value

  // 搜索过滤
  if (searchQuery.value) {
    const query = searchQuery.value.toLowerCase()
    result = result.filter(stock =>
      stock.code.toLowerCase().includes(query) ||
      stock.name.toLowerCase().includes(query)
    )
  }

  // 涨跌幅过滤
  if (changeFilter.value !== 'all') {
    switch (changeFilter.value) {
      case 'up':
        result = result.filter(stock => stock.change > 0)
        break
      case 'down':
        result = result.filter(stock => stock.change < 0)
        break
      case 'flat':
        result = result.filter(stock => stock.change === 0)
        break
    }
  }

  return result
})

// 分页后的股票数据
const paginatedStocks = computed(() => {
  const start = (currentPage.value - 1) * pageSize.value
  const end = start + pageSize.value
  return filteredStocks.value.slice(start, end)
})

// 处理分页大小变化
const handleSizeChange = (size) => {
  pageSize.value = size
  currentPage.value = 1
}

// 处理页码变化
const handleCurrentChange = (current) => {
  currentPage.value = current
}

// 查看详情
const viewDetails = (stock) => {
  console.log('查看详情:', stock)
}

// 页面加载时获取数据
onMounted(() => {
  refreshData()
})

</script>

<style scoped>
.stock-list {
  width: 100%;
}

.page-title {
  font-size: 24px;
  font-weight: 600;
  margin-bottom: 20px;
  color: #ffffff;
}

.search-filter {
  display: flex;
  align-items: center;
  margin-bottom: 16px;
  padding: 16px;
  background: rgba(255, 255, 255, 0.08);
  backdrop-filter: blur(20px);
  -webkit-backdrop-filter: blur(20px);
  border: 1px solid rgba(255, 255, 255, 0.1);
  border-radius: 16px;
}

:deep(.el-input__wrapper) {
  background: rgba(255, 255, 255, 0.06) !important;
  border: 1px solid rgba(255, 255, 255, 0.1) !important;
  box-shadow: none !important;
}

:deep(.el-input__inner) {
  color: #ffffff !important;
}

:deep(.el-select__wrapper) {
  background: rgba(255, 255, 255, 0.06) !important;
  border: 1px solid rgba(255, 255, 255, 0.1) !important;
  box-shadow: none !important;
}

:deep(.el-select__placeholder) {
  color: rgba(255, 255, 255, 0.7) !important;
}

:deep(.el-select-dropdown) {
  background: rgba(30, 30, 60, 0.98) !important;
  border: 1px solid rgba(255, 255, 255, 0.1) !important;
}

:deep(.el-select-dropdown__item) {
  color: rgba(255, 255, 255, 0.8) !important;
}

:deep(.el-button--primary) {
  background: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%) !important;
  border: none !important;
}

.table-container {
  background: rgba(255, 255, 255, 0.08);
  backdrop-filter: blur(20px);
  -webkit-backdrop-filter: blur(20px);
  border: 1px solid rgba(255, 255, 255, 0.1);
  border-radius: 16px;
  padding: 16px;
  margin-bottom: 16px;
}

:deep(.el-table) {
  background: transparent !important;
  --el-table-bg-color: transparent;
  --el-table-tr-bg-color: transparent;
  --el-table-header-bg-color: rgba(79, 172, 254, 0.1);
  --el-table-row-hover-bg-color: rgba(79, 172, 254, 0.15);
  --el-table-border-color: rgba(255, 255, 255, 0.1);
  --el-table-row-bg-color: transparent;
  --el-table-text-color: rgba(255, 255, 255, 0.9);
}

:deep(.el-table__header-wrapper th) {
  color: rgba(255, 255, 255, 0.9) !important;
  font-weight: 600;
  background: rgba(79, 172, 254, 0.1) !important;
}

:deep(.el-table__body-wrapper td) {
  color: rgba(255, 255, 255, 0.7) !important;
}

:deep(.el-table__body tr) {
  background: rgba(255, 255, 255, 0.03) !important;
}

:deep(.el-table__body tr.el-table__row--striped) {
  background: rgba(255, 255, 255, 0.06) !important;
}

:deep(.el-table__body tr:hover > td) {
  background: rgba(79, 172, 254, 0.15) !important;
}

:deep(.el-pagination) {
  --el-pagination-bg-color: transparent;
  --el-pagination-text-color: rgba(255, 255, 255, 0.7);
  --el-pagination-button-bg-color: rgba(255, 255, 255, 0.1);
  --el-pagination-hover-color: #4facfe;
}

.pagination {
  display: flex;
  justify-content: flex-end;
  margin-top: 16px;
}

.price-up,
.change-up {
  color: #4facfe !important;
}

.price-down,
.change-down {
  color: #f56c6c !important;
}

@media (max-width: 768px) {
  .search-filter {
    flex-direction: column;
    align-items: flex-start;
    gap: 8px;
  }

  .el-input {
    width: 100% !important;
  }

  .el-select {
    width: 100% !important;
    margin-left: 0 !important;
  }

  .el-button {
    width: 100% !important;
    margin-left: 0 !important;
  }
}
</style>
