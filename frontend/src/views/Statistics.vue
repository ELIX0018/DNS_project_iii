<template>
  <div class="container">
    <div class="header">
      <h1>📊 访问统计</h1>
      <p>DNS服务器请求数据统计分析</p>
    </div>

    <div class="nav-section">
      <router-link to="/" class="btn btn-secondary">
        ← 返回主页
      </router-link>
      <div class="refresh-indicator" :class="{ 'refreshing': isRefreshing }">
        <span class="status-dot running"></span>
        <span>每5秒自动刷新</span>
      </div>
    </div>

    <!-- 时间维度统计 -->
    <div class="card">
      <div class="card-header">
        <h2 class="card-title">⏱️ 请求数量统计</h2>
        <div class="last-update">
          最后更新: {{ lastUpdateTime }}
        </div>
      </div>
      
      <div class="stats-grid time-stats">
        <div class="stat-card minute">
          <div class="stat-icon">⏰</div>
          <div class="stat-content">
            <div class="stat-value">{{ timeStats.last_minute?.count || 0 }}</div>
            <div class="stat-label">最近1分钟请求</div>
          </div>
        </div>
        
        <div class="stat-card hour">
          <div class="stat-icon">🕐</div>
          <div class="stat-content">
            <div class="stat-value">{{ timeStats.last_hour?.count || 0 }}</div>
            <div class="stat-label">最近1小时请求</div>
          </div>
        </div>
        
        <div class="stat-card day">
          <div class="stat-icon">📅</div>
          <div class="stat-content">
            <div class="stat-value">{{ timeStats.last_day?.count || 0 }}</div>
            <div class="stat-label">最近24小时请求</div>
          </div>
        </div>
      </div>
    </div>

    <!-- 域名统计柱状图 -->
    <div class="card">
      <div class="card-header">
        <h2 class="card-title">🌐 主域名访问统计</h2>
        <div class="time-range-selector">
          <button 
            class="time-btn" 
            :class="{ active: selectedTimeRange === 3600 }"
            @click="selectedTimeRange = 3600"
          >
            1小时
          </button>
          <button 
            class="time-btn" 
            :class="{ active: selectedTimeRange === 21600 }"
            @click="selectedTimeRange = 21600"
          >
            6小时
          </button>
          <button 
            class="time-btn" 
            :class="{ active: selectedTimeRange === 86400 }"
            @click="selectedTimeRange = 86400"
          >
            24小时
          </button>
        </div>
      </div>
      
      <div v-if="domainStats.length > 0" class="chart-container">
        <div class="chart-summary">
          <div class="summary-item">
            <span class="summary-label">总访问域名数:</span>
            <span class="summary-value">{{ domainStats.length }}</span>
          </div>
          <div class="summary-item">
            <span class="summary-label">总请求数:</span>
            <span class="summary-value">{{ totalRequests }}</span>
          </div>
        </div>
        
        <div class="bar-chart">
          <div 
            v-for="(item, index) in displayDomains" 
            :key="item.domain"
            class="bar-item"
          >
            <div class="bar-label">
              <span class="rank">{{ index + 1 }}</span>
              <span class="domain-name">{{ item.domain }}</span>
              <span class="count-badge">{{ item.count }}</span>
            </div>
            <div class="bar-wrapper">
              <div 
                class="bar" 
                :style="{ 
                  width: getBarWidth(item.count) + '%', 
                  background: getBarColor(index) 
                }"
              ></div>
            </div>
          </div>
        </div>
        
        <div v-if="domainStats.length > displayLimit" class="more-info">
          还有 {{ domainStats.length - displayLimit }} 个域名未显示
        </div>
      </div>
      
      <div v-else class="empty-state">
        <svg xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24" stroke="currentColor">
          <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 19v-6a2 2 0 00-2-2H5a2 2 0 00-2 2v6a2 2 0 002 2h2a2 2 0 002-2zm0 0V9a2 2 0 012-2h2a2 2 0 012 2v10m-6 0a2 2 0 002 2h2a2 2 0 002-2m0 0V5a2 2 0 012-2h2a2 2 0 012 2v14a2 2 0 01-2 2h-2a2 2 0 01-2-2z" />
        </svg>
        <p>暂无域名访问数据</p>
        <p class="hint">DNS服务器处理请求后将显示统计数据</p>
      </div>
    </div>
  </div>
</template>

<script>
import { ref, computed, onMounted, onUnmounted, watch } from 'vue'
import { useRouter } from 'vue-router'
import axios from 'axios'

export default {
  name: 'Statistics',
  setup() {
    const router = useRouter()
    
    const timeStats = ref({
      last_minute: { count: 0 },
      last_hour: { count: 0 },
      last_day: { count: 0 }
    })
    
    const domainStats = ref([])
    const selectedTimeRange = ref(86400)
    const lastUpdateTime = ref('--:--:--')
    const isRefreshing = ref(false)
    const displayLimit = ref(10)
    
    const displayDomains = computed(() => {
      return domainStats.value.slice(0, displayLimit.value)
    })
    
    const totalRequests = computed(() => {
      return domainStats.value.reduce((sum, item) => sum + item.count, 0)
    })
    
    const maxCount = computed(() => {
      if (displayDomains.value.length === 0) return 0
      return Math.max(...displayDomains.value.map(item => item.count))
    })
    
    const getBarWidth = (count) => {
      if (maxCount.value === 0) return 0
      const percentage = (count / maxCount.value) * 100
      return Math.max(percentage, 5)
    }
    
    const colors = [
      'linear-gradient(90deg, #667eea 0%, #764ba2 100%)',
      'linear-gradient(90deg, #10b981 0%, #059669 100%)',
      'linear-gradient(90deg, #3b82f6 0%, #1d4ed8 100%)',
      'linear-gradient(90deg, #f59e0b 0%, #d97706 100%)',
      'linear-gradient(90deg, #ef4444 0%, #dc2626 100%)',
      'linear-gradient(90deg, #8b5cf6 0%, #6d28d9 100%)',
      'linear-gradient(90deg, #ec4899 0%, #db2777 100%)',
      'linear-gradient(90deg, #14b8a6 0%, #0d9488 100%)',
      'linear-gradient(90deg, #6366f1 0%, #4f46e5 100%)',
      'linear-gradient(90deg, #84cc16 0%, #65a30d 100%)'
    ]
    
    const getBarColor = (index) => {
      return colors[index % colors.length]
    }
    
    const formatTime = () => {
      const now = new Date()
      return now.toLocaleTimeString('zh-CN', { hour12: false })
    }
    
    const fetchTimeStats = async () => {
      try {
        const response = await axios.get('/api/stats/time')
        timeStats.value = response.data
      } catch (error) {
        console.error('获取时间统计失败:', error)
      }
    }
    
    const fetchDomainStats = async () => {
      try {
        const response = await axios.get(`/api/stats/domains?seconds=${selectedTimeRange.value}`)
        domainStats.value = response.data.domains
      } catch (error) {
        console.error('获取域名统计失败:', error)
      }
    }
    
    const refreshAll = async () => {
      isRefreshing.value = true
      await Promise.all([
        fetchTimeStats(),
        fetchDomainStats()
      ])
      lastUpdateTime.value = formatTime()
      isRefreshing.value = false
    }
    
    let refreshInterval = null
    
    onMounted(() => {
      refreshAll()
      refreshInterval = setInterval(() => {
        refreshAll()
      }, 5000)
    })
    
    onUnmounted(() => {
      if (refreshInterval) {
        clearInterval(refreshInterval)
      }
    })
    
    watch(selectedTimeRange, () => {
      fetchDomainStats()
    })
    
    return {
      timeStats,
      domainStats,
      selectedTimeRange,
      lastUpdateTime,
      isRefreshing,
      displayDomains,
      totalRequests,
      getBarWidth,
      getBarColor,
      refreshAll,
      displayLimit
    }
  }
}
</script>

<style scoped>
.container {
  max-width: 1200px;
  margin: 0 auto;
}

.header {
  text-align: center;
  color: white;
  margin-bottom: 30px;
}

.header h1 {
  font-size: 2.5rem;
  margin-bottom: 10px;
  text-shadow: 2px 2px 4px rgba(0, 0, 0, 0.2);
}

.header p {
  font-size: 1.1rem;
  opacity: 0.9;
}

.nav-section {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 24px;
  flex-wrap: wrap;
  gap: 16px;
}

.refresh-indicator {
  display: flex;
  align-items: center;
  gap: 8px;
  color: white;
  font-size: 0.9rem;
}

.refresh-indicator.refreshing {
  animation: pulse 1s ease-in-out;
}

.status-dot {
  width: 8px;
  height: 8px;
  border-radius: 50%;
}

.status-dot.running {
  background: #10b981;
  animation: pulse 2s infinite;
}

@keyframes pulse {
  0%, 100% {
    opacity: 1;
  }
  50% {
    opacity: 0.5;
  }
}

.card {
  background: white;
  border-radius: 12px;
  box-shadow: 0 8px 32px rgba(0, 0, 0, 0.1);
  padding: 24px;
  margin-bottom: 24px;
}

.card-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 20px;
  padding-bottom: 12px;
  border-bottom: 1px solid #eee;
  flex-wrap: wrap;
  gap: 12px;
}

.card-title {
  font-size: 1.3rem;
  font-weight: 600;
  color: #333;
  display: flex;
  align-items: center;
  gap: 10px;
}

.last-update {
  font-size: 0.85rem;
  color: #64748b;
  background: #f1f5f9;
  padding: 6px 12px;
  border-radius: 6px;
}

.time-range-selector {
  display: flex;
  gap: 8px;
}

.time-btn {
  padding: 8px 16px;
  border: 2px solid #e2e8f0;
  background: transparent;
  border-radius: 6px;
  font-size: 0.9rem;
  cursor: pointer;
  transition: all 0.3s ease;
  color: #64748b;
}

.time-btn:hover {
  border-color: #667eea;
  color: #667eea;
}

.time-btn.active {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  border-color: transparent;
  color: white;
}

.btn {
  padding: 12px 24px;
  border: none;
  border-radius: 8px;
  font-size: 1rem;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.3s ease;
  display: inline-flex;
  align-items: center;
  gap: 8px;
  text-decoration: none;
}

.btn-secondary {
  background: white;
  color: #667eea;
  border: 2px solid #e2e8f0;
}

.btn-secondary:hover {
  border-color: #667eea;
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(102, 126, 234, 0.2);
}

.stats-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
  gap: 20px;
  margin-top: 20px;
}

.time-stats {
  gap: 24px;
}

.stat-card {
  display: flex;
  align-items: center;
  gap: 20px;
  padding: 24px;
  border-radius: 12px;
  background: linear-gradient(135deg, #f8fafc 0%, #f1f5f9 100%);
  border-left: 4px solid #667eea;
  transition: transform 0.3s ease, box-shadow 0.3s ease;
}

.stat-card:hover {
  transform: translateY(-4px);
  box-shadow: 0 8px 24px rgba(0, 0, 0, 0.1);
}

.stat-card.minute {
  border-left-color: #10b981;
}

.stat-card.hour {
  border-left-color: #3b82f6;
}

.stat-card.day {
  border-left-color: #8b5cf6;
}

.stat-icon {
  font-size: 2.5rem;
  opacity: 0.8;
}

.stat-content {
  flex: 1;
}

.stat-value {
  font-size: 2.5rem;
  font-weight: 700;
  color: #667eea;
  margin-bottom: 4px;
}

.stat-card.minute .stat-value {
  color: #10b981;
}

.stat-card.hour .stat-value {
  color: #3b82f6;
}

.stat-card.day .stat-value {
  color: #8b5cf6;
}

.stat-label {
  font-size: 0.95rem;
  color: #64748b;
  font-weight: 500;
}

.chart-container {
  margin-top: 20px;
}

.chart-summary {
  display: flex;
  gap: 24px;
  margin-bottom: 20px;
  padding: 16px;
  background: #f8fafc;
  border-radius: 8px;
}

.summary-item {
  display: flex;
  align-items: center;
  gap: 8px;
}

.summary-label {
  color: #64748b;
  font-size: 0.9rem;
}

.summary-value {
  font-weight: 700;
  color: #667eea;
  font-size: 1.2rem;
}

.bar-chart {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.bar-item {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.bar-label {
  display: flex;
  align-items: center;
  gap: 12px;
  font-size: 0.95rem;
}

.rank {
  display: flex;
  align-items: center;
  justify-content: center;
  width: 28px;
  height: 28px;
  background: #667eea;
  color: white;
  border-radius: 50%;
  font-weight: 700;
  font-size: 0.85rem;
}

.domain-name {
  flex: 1;
  font-family: 'Courier New', monospace;
  color: #333;
  font-weight: 500;
}

.count-badge {
  background: #e2e8f0;
  color: #475569;
  padding: 4px 12px;
  border-radius: 20px;
  font-weight: 600;
  font-size: 0.85rem;
}

.bar-wrapper {
  height: 32px;
  background: #f1f5f9;
  border-radius: 8px;
  overflow: hidden;
}

.bar {
  height: 100%;
  border-radius: 8px;
  transition: width 0.5s ease;
  min-width: 5%;
}

.more-info {
  margin-top: 16px;
  padding: 12px;
  text-align: center;
  color: #64748b;
  font-size: 0.9rem;
  background: #f8fafc;
  border-radius: 8px;
}

.empty-state {
  text-align: center;
  padding: 60px 20px;
  color: #94a3b8;
}

.empty-state svg {
  width: 80px;
  height: 80px;
  margin-bottom: 20px;
  opacity: 0.5;
}

.empty-state p {
  margin-bottom: 8px;
}

.empty-state .hint {
  font-size: 0.9rem;
  color: #94a3b8;
  opacity: 0.8;
}

@media (max-width: 768px) {
  .header h1 {
    font-size: 1.8rem;
  }

  .stats-grid {
    grid-template-columns: 1fr;
  }

  .nav-section {
    flex-direction: column;
    align-items: stretch;
  }

  .card-header {
    flex-direction: column;
    align-items: flex-start;
  }

  .time-range-selector {
    width: 100%;
    justify-content: space-between;
  }

  .time-btn {
    flex: 1;
    text-align: center;
  }

  .chart-summary {
    flex-direction: column;
    gap: 12px;
  }
}
</style>
