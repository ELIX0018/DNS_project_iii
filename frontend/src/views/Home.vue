<template>
  <div class="container">
    <div class="header">
      <h1>🔒 DNS过滤服务器</h1>
      <p>私人DNS网站过滤服务器 - 广告屏蔽与内容过滤</p>
    </div>

    <!-- 状态卡片 -->
    <div class="card">
      <div class="card-header">
        <h2 class="card-title">
          📊 服务器状态
        </h2>
        <div class="status-badge" :class="status.status === 'running' ? 'status-running' : 'status-stopped'">
          <span class="status-dot" :class="status.status === 'running' ? 'running' : 'stopped'"></span>
          {{ status.status === 'running' ? '运行中' : '已停止' }}
        </div>
      </div>

      <div v-if="loading" class="loading">
        <div class="spinner"></div>
      </div>

      <div v-else class="stats-grid">
        <div class="stat-item">
          <div class="stat-value">{{ status.port }}</div>
          <div class="stat-label">监听端口</div>
        </div>
        <div class="stat-item">
          <div class="stat-value">{{ status.queries }}</div>
          <div class="stat-label">DNS查询次数</div>
        </div>
        <div class="stat-item">
          <div class="stat-value">{{ status.blocked }}</div>
          <div class="stat-label">已屏蔽请求</div>
        </div>
        <div class="stat-item">
          <div class="stat-value">{{ status.blocked_domains_count }}</div>
          <div class="stat-label">屏蔽域名数</div>
        </div>
      </div>

      <div class="stats-grid" style="margin-top: 16px;">
        <div class="stat-item">
          <div class="stat-value">{{ status.upstream_dns }}</div>
          <div class="stat-label">上游DNS服务器</div>
        </div>
        <div class="stat-item">
          <div class="stat-value">{{ status.blocked_keywords_count }}</div>
          <div class="stat-label">屏蔽关键词数</div>
        </div>
        <div class="stat-item">
          <div class="stat-value">{{ status.blocked_ips_count }}</div>
          <div class="stat-label">屏蔽IP数</div>
        </div>
        <div class="stat-item">
          <div style="display: flex; gap: 8px; justify-content: center;">
            <button 
              class="btn btn-success btn-sm" 
              @click="startServer"
              :disabled="status.status === 'running'"
            >
              ▶ 启动
            </button>
            <button 
              class="btn btn-danger btn-sm" 
              @click="stopServer"
              :disabled="status.status !== 'running'"
            >
              ⏹ 停止
            </button>
          </div>
          <div class="stat-label">服务器控制</div>
        </div>
      </div>
    </div>

    <!-- 配置卡片 -->
    <div class="card">
      <div class="card-header">
        <h2 class="card-title">⚙️ 屏蔽策略配置</h2>
      </div>

      <div class="tabs">
        <button 
          class="tab" 
          :class="{ active: activeTab === 'domains' }"
          @click="activeTab = 'domains'"
        >
          🏠 域名屏蔽
        </button>
        <button 
          class="tab" 
          :class="{ active: activeTab === 'keywords' }"
          @click="activeTab = 'keywords'"
        >
          🔑 关键词屏蔽
        </button>
        <button 
          class="tab" 
          :class="{ active: activeTab === 'ips' }"
          @click="activeTab = 'ips'"
        >
          🌐 IP屏蔽
        </button>
      </div>

      <!-- 域名屏蔽 -->
      <div v-if="activeTab === 'domains'">
        <div class="form-group">
          <div class="form-row">
            <input 
              type="text" 
              class="form-input" 
              placeholder="输入要屏蔽的域名（如：example.com）"
              v-model="newDomain"
              @keyup.enter="addDomain"
            >
            <button class="btn btn-primary" @click="addDomain" :disabled="!newDomain.trim()">
              ➕ 添加域名
            </button>
          </div>
        </div>

        <div class="list-container">
          <div v-if="domains.length === 0" class="empty-state">
            <svg xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24" stroke="currentColor">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z" />
            </svg>
            <p>暂无屏蔽的域名</p>
          </div>
          <div v-else>
            <div v-for="domain in domains" :key="domain" class="list-item">
              <span class="item-name">{{ domain }}</span>
              <button class="btn btn-danger btn-sm" @click="removeDomain(domain)">
                🗑️ 删除
              </button>
            </div>
          </div>
        </div>
      </div>

      <!-- 关键词屏蔽 -->
      <div v-if="activeTab === 'keywords'">
        <div class="form-group">
          <div class="form-row">
            <input 
              type="text" 
              class="form-input" 
              placeholder="输入要屏蔽的关键词（如：ads）"
              v-model="newKeyword"
              @keyup.enter="addKeyword"
            >
            <button class="btn btn-primary" @click="addKeyword" :disabled="!newKeyword.trim()">
              ➕ 添加关键词
            </button>
          </div>
        </div>

        <div class="list-container">
          <div v-if="keywords.length === 0" class="empty-state">
            <svg xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24" stroke="currentColor">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z" />
            </svg>
            <p>暂无屏蔽的关键词</p>
          </div>
          <div v-else>
            <div v-for="keyword in keywords" :key="keyword" class="list-item">
              <span class="item-name">{{ keyword }}</span>
              <button class="btn btn-danger btn-sm" @click="removeKeyword(keyword)">
                🗑️ 删除
              </button>
            </div>
          </div>
        </div>
      </div>

      <!-- IP屏蔽 -->
      <div v-if="activeTab === 'ips'">
        <div class="form-group">
          <div class="form-row">
            <input 
              type="text" 
              class="form-input" 
              placeholder="输入要屏蔽的IP地址（如：192.168.1.1）"
              v-model="newIp"
              @keyup.enter="addIp"
            >
            <button class="btn btn-primary" @click="addIp" :disabled="!newIp.trim()">
              ➕ 添加IP
            </button>
          </div>
        </div>

        <div class="list-container">
          <div v-if="ips.length === 0" class="empty-state">
            <svg xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24" stroke="currentColor">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z" />
            </svg>
            <p>暂无屏蔽的IP地址</p>
          </div>
          <div v-else>
            <div v-for="ip in ips" :key="ip" class="list-item">
              <span class="item-name">{{ ip }}</span>
              <button class="btn btn-danger btn-sm" @click="removeIp(ip)">
                🗑️ 删除
              </button>
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- 使用指导 -->
    <div class="card">
      <div class="card-header">
        <h2 class="card-title">📖 使用指导</h2>
      </div>

      <div class="accordion">
        <div class="accordion-header" @click="toggleAccordion('windows')">
          <span class="accordion-title">🪟 Windows系统配置DNS</span>
          <span class="accordion-icon" :class="{ open: accordions.windows }">
            ▼
          </span>
        </div>
        <div class="accordion-content" :class="{ open: accordions.windows }">
          <div class="accordion-body">
            <div class="instruction-section">
              <h3 class="instruction-title">
                🖥️ 图形界面配置
              </h3>
              <ol class="instruction-steps">
                <li>右键点击任务栏右下角的网络图标，选择"网络和Internet设置"</li>
                <li>点击"更改适配器选项"</li>
                <li>右键点击当前使用的网络连接，选择"属性"</li>
                <li>找到并双击"Internet协议版本4 (TCP/IPv4)"</li>
                <li>选择"使用下面的DNS服务器地址"</li>
                <li>在"首选DNS服务器"中输入：<strong>127.0.0.1</strong>（本机部署）或服务器的IP地址</li>
                <li>点击"确定"保存设置</li>
                <li>重启网络连接或电脑使设置生效</li>
              </ol>
            </div>

            <div class="instruction-section">
              <h3 class="instruction-title">
                ⌨️ 命令行配置（管理员权限）
              </h3>
              <div class="code-block"># 查看网络连接名称
netsh interface show interface

# 设置DNS（将"以太网"替换为你的网络连接名称）
netsh interface ip set dns "以太网" static 127.0.0.1

# 验证DNS设置
ipconfig /all | findstr "DNS Servers"

# 清除DNS缓存
ipconfig /flushdns
</div>
            </div>
          </div>
        </div>
      </div>

      <div style="margin-top: 16px;"></div>

      <div class="accordion">
        <div class="accordion-header" @click="toggleAccordion('linux')">
          <span class="accordion-title">🐧 Linux系统配置DNS</span>
          <span class="accordion-icon" :class="{ open: accordions.linux }">
            ▼
          </span>
        </div>
        <div class="accordion-content" :class="{ open: accordions.linux }">
          <div class="accordion-body">
            <div class="instruction-section">
              <h3 class="instruction-title">
                📄 临时配置（立即生效，重启后失效）
              </h3>
              <div class="code-block"># 编辑resolv.conf文件
sudo nano /etc/resolv.conf

# 添加以下内容（替换为你的DNS服务器地址）
nameserver 127.0.0.1

# 保存退出（Ctrl+O, Enter, Ctrl+X）
</div>
            </div>

            <div class="instruction-section">
              <h3 class="instruction-title">
                🔧 永久配置（Systemd系统）
              </h3>
              <div class="code-block"># 方法1：使用systemd-resolved
sudo nano /etc/systemd/resolved.conf

# 修改或添加以下内容
[Resolve]
DNS=127.0.0.1
#FallbackDNS=8.8.8.8
#Domains=
#LLMNR=no
#MulticastDNS=no
#DNSSEC=no
#DNSOverTLS=no
#Cache=no-negative
#DNSStubListener=yes

# 重启服务
sudo systemctl restart systemd-resolved
sudo systemctl enable systemd-resolved

# 验证
resolvectl status
</div>
            </div>

            <div class="instruction-section">
              <h3 class="instruction-title">
                🛠️ 永久配置（NetworkManager）
              </h3>
              <div class="code-block"># 查看连接名称
nmcli connection show

# 修改连接的DNS设置（将"有线连接 1"替换为你的连接名）
nmcli connection modify "有线连接 1" ipv4.dns "127.0.0.1"
nmcli connection modify "有线连接 1" ipv4.ignore-auto-dns yes

# 重启连接
nmcli connection up "有线连接 1"

# 验证
nmcli connection show "有线连接 1" | grep dns
</div>
            </div>

            <div class="instruction-section">
              <h3 class="instruction-title">
                📝 永久配置（传统方法）
              </h3>
              <div class="code-block"># 防止resolv.conf被覆盖
sudo chattr +i /etc/resolv.conf

# 或安装resolvconf
sudo apt install resolvconf  # Debian/Ubuntu
sudo dnf install resolvconf  # Fedora/RHEL

# 编辑base文件
sudo nano /etc/resolvconf/resolv.conf.d/base

# 添加
nameserver 127.0.0.1

# 更新
sudo resolvconf -u
</div>
            </div>
          </div>
        </div>
      </div>

      <div style="margin-top: 16px;"></div>

      <div class="accordion">
        <div class="accordion-header" @click="toggleAccordion('tips')">
          <span class="accordion-title">💡 使用技巧与常见问题</span>
          <span class="accordion-icon" :class="{ open: accordions.tips }">
            ▼
          </span>
        </div>
        <div class="accordion-content" :class="{ open: accordions.tips }">
          <div class="accordion-body">
            <div class="instruction-section">
              <h3 class="instruction-title">
                🎯 测试DNS服务器是否正常工作
              </h3>
              <div class="code-block"># Windows
nslookup example.com 127.0.0.1

# Linux/Mac
dig @127.0.0.1 example.com
nslookup example.com 127.0.0.1
</div>
            </div>

            <div class="instruction-section">
              <h3 class="instruction-title">
                🔍 测试广告屏蔽是否生效
              </h3>
              <ol class="instruction-steps">
                <li>访问一个包含广告的测试网站，如：<strong>ads.example.com</strong></li>
                <li>或者使用命令行测试：
                  <div class="code-block"># 测试被屏蔽的域名（应该返回错误）
nslookup doubleclick.net 127.0.0.1

# 测试正常域名（应该正常解析）
nslookup google.com 127.0.0.1
</div>
                </li>
                <li>查看管理界面的"已屏蔽请求"计数是否增加</li>
              </ol>
            </div>

            <div class="instruction-section">
              <h3 class="instruction-title">
                ⚠️ 常见问题解决
              </h3>
              <ol class="instruction-steps">
                <li><strong>DNS服务器无法启动：</strong>
                  <ul style="margin-top: 8px;">
                    <li>检查端口53是否被占用</li>
                    <li>Windows：可能需要管理员权限</li>
                    <li>Linux：使用sudo运行</li>
                  </ul>
                </li>
                <li><strong>无法访问某些网站：</strong>
                  <ul style="margin-top: 8px;">
                    <li>检查是否被错误屏蔽</li>
                    <li>查看屏蔽的关键词列表</li>
                    <li>临时将相关域名从屏蔽列表中移除</li>
                  </ul>
                </li>
                <li><strong>配置后无法上网：</strong>
                  <ul style="margin-top: 8px;">
                    <li>检查DNS服务器是否正常运行</li>
                    <li>临时恢复为自动获取DNS</li>
                    <li>检查上游DNS服务器设置</li>
                  </ul>
                </li>
              </ol>
            </div>

            <div class="instruction-section">
              <h3 class="instruction-title">
                🔒 安全提示
              </h3>
              <ol class="instruction-steps">
                <li>定期更新屏蔽列表以应对新的广告域名</li>
                <li>仅在信任的网络环境中部署</li>
                <li>考虑使用防火墙限制DNS端口访问</li>
                <li>定期检查DNS查询日志（如需启用日志功能）</li>
              </ol>
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- 访问统计按钮 -->
    <div class="card">
      <div class="card-header">
        <h2 class="card-title">📈 数据统计</h2>
      </div>
      <div style="text-align: center; padding: 20px;">
        <p style="margin-bottom: 16px; color: #64748b;">查看DNS服务器的详细访问统计数据</p>
        <router-link to="/statistics" class="btn btn-primary">
          📊 查看访问统计
        </router-link>
      </div>
    </div>
  </div>
</template>

<script>
import { ref, onMounted, onUnmounted, inject } from 'vue'
import { useRouter } from 'vue-router'
import axios from 'axios'

export default {
  name: 'Home',
  setup() {
    const router = useRouter()
    const showToast = inject('showToast', () => {})
    
    const loading = ref(true)
    const activeTab = ref('domains')
    
    const status = ref({
      status: 'stopped',
      port: 53,
      queries: 0,
      blocked: 0,
      upstream_dns: '8.8.8.8',
      blocked_domains_count: 0,
      blocked_keywords_count: 0,
      blocked_ips_count: 0
    })

    const domains = ref([])
    const keywords = ref([])
    const ips = ref([])
    
    const newDomain = ref('')
    const newKeyword = ref('')
    const newIp = ref('')

    const accordions = ref({
      windows: false,
      linux: false,
      tips: false
    })

    const toggleAccordion = (key) => {
      accordions.value[key] = !accordions.value[key]
    }

    const fetchStatus = async () => {
      try {
        const response = await axios.get('/api/status')
        status.value = response.data
        loading.value = false
      } catch (error) {
        console.error('获取状态失败:', error)
        loading.value = false
      }
    }

    const fetchDomains = async () => {
      try {
        const response = await axios.get('/api/domains')
        domains.value = response.data.domains
      } catch (error) {
        console.error('获取域名列表失败:', error)
      }
    }

    const fetchKeywords = async () => {
      try {
        const response = await axios.get('/api/keywords')
        keywords.value = response.data.keywords
      } catch (error) {
        console.error('获取关键词列表失败:', error)
      }
    }

    const fetchIps = async () => {
      try {
        const response = await axios.get('/api/ips')
        ips.value = response.data.ips
      } catch (error) {
        console.error('获取IP列表失败:', error)
      }
    }

    const addDomain = async () => {
      if (!newDomain.value.trim()) return
      
      try {
        await axios.post('/api/domains', {
          domain: newDomain.value.trim()
        })
        showToast(`已添加域名: ${newDomain.value.trim()}`)
        newDomain.value = ''
        fetchDomains()
        fetchStatus()
      } catch (error) {
        showToast(error.response?.data?.error || '添加失败', 'error')
      }
    }

    const removeDomain = async (domain) => {
      try {
        await axios.post('/api/domains/remove', {
          domain: domain
        })
        showToast(`已删除域名: ${domain}`)
        fetchDomains()
        fetchStatus()
      } catch (error) {
        showToast(error.response?.data?.error || '删除失败', 'error')
      }
    }

    const addKeyword = async () => {
      if (!newKeyword.value.trim()) return
      
      try {
        await axios.post('/api/keywords', {
          keyword: newKeyword.value.trim()
        })
        showToast(`已添加关键词: ${newKeyword.value.trim()}`)
        newKeyword.value = ''
        fetchKeywords()
        fetchStatus()
      } catch (error) {
        showToast(error.response?.data?.error || '添加失败', 'error')
      }
    }

    const removeKeyword = async (keyword) => {
      try {
        await axios.post('/api/keywords/remove', {
          keyword: keyword
        })
        showToast(`已删除关键词: ${keyword}`)
        fetchKeywords()
        fetchStatus()
      } catch (error) {
        showToast(error.response?.data?.error || '删除失败', 'error')
      }
    }

    const addIp = async () => {
      if (!newIp.value.trim()) return
      
      try {
        await axios.post('/api/ips', {
          ip: newIp.value.trim()
        })
        showToast(`已添加IP: ${newIp.value.trim()}`)
        newIp.value = ''
        fetchIps()
        fetchStatus()
      } catch (error) {
        showToast(error.response?.data?.error || '添加失败', 'error')
      }
    }

    const removeIp = async (ip) => {
      try {
        await axios.post('/api/ips/remove', {
          ip: ip
        })
        showToast(`已删除IP: ${ip}`)
        fetchIps()
        fetchStatus()
      } catch (error) {
        showToast(error.response?.data?.error || '删除失败', 'error')
      }
    }

    const startServer = async () => {
      try {
        await axios.post('/api/server/start')
        showToast('DNS服务器已启动')
        fetchStatus()
      } catch (error) {
        showToast(error.response?.data?.error || '启动失败', 'error')
      }
    }

    const stopServer = async () => {
      try {
        await axios.post('/api/server/stop')
        showToast('DNS服务器已停止')
        fetchStatus()
      } catch (error) {
        showToast(error.response?.data?.error || '停止失败', 'error')
      }
    }

    let refreshInterval = null

    onMounted(() => {
      fetchStatus()
      fetchDomains()
      fetchKeywords()
      fetchIps()
      
      refreshInterval = setInterval(() => {
        fetchStatus()
      }, 5000)
    })

    onUnmounted(() => {
      if (refreshInterval) {
        clearInterval(refreshInterval)
      }
    })

    return {
      loading,
      activeTab,
      status,
      domains,
      keywords,
      ips,
      newDomain,
      newKeyword,
      newIp,
      accordions,
      toggleAccordion,
      addDomain,
      removeDomain,
      addKeyword,
      removeKeyword,
      addIp,
      removeIp,
      startServer,
      stopServer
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
}

.card-title {
  font-size: 1.3rem;
  font-weight: 600;
  color: #333;
  display: flex;
  align-items: center;
  gap: 10px;
}

.status-badge {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  padding: 6px 16px;
  border-radius: 20px;
  font-size: 0.9rem;
  font-weight: 500;
}

.status-running {
  background: #d1fae5;
  color: #065f46;
}

.status-stopped {
  background: #fee2e2;
  color: #991b1b;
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

.status-dot.stopped {
  background: #ef4444;
}

@keyframes pulse {
  0%, 100% {
    opacity: 1;
  }
  50% {
    opacity: 0.5;
  }
}

.stats-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
  gap: 16px;
  margin-top: 20px;
}

.stat-item {
  background: #f8fafc;
  padding: 20px;
  border-radius: 8px;
  text-align: center;
}

.stat-value {
  font-size: 2rem;
  font-weight: 700;
  color: #667eea;
  margin-bottom: 8px;
}

.stat-label {
  font-size: 0.9rem;
  color: #64748b;
}

.form-group {
  margin-bottom: 20px;
}

.form-row {
  display: flex;
  gap: 12px;
  flex-wrap: wrap;
}

.form-input {
  flex: 1;
  min-width: 200px;
  padding: 12px 16px;
  border: 2px solid #e2e8f0;
  border-radius: 8px;
  font-size: 1rem;
  transition: all 0.3s ease;
}

.form-input:focus {
  outline: none;
  border-color: #667eea;
  box-shadow: 0 0 0 3px rgba(102, 126, 234, 0.1);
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

.btn-primary {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
}

.btn-primary:hover {
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(102, 126, 234, 0.4);
}

.btn-danger {
  background: #ef4444;
  color: white;
}

.btn-danger:hover {
  background: #dc2626;
  transform: translateY(-2px);
}

.btn-success {
  background: #10b981;
  color: white;
}

.btn-success:hover {
  background: #059669;
  transform: translateY(-2px);
}

.btn-sm {
  padding: 8px 16px;
  font-size: 0.875rem;
}

.btn:disabled {
  opacity: 0.6;
  cursor: not-allowed;
  transform: none !important;
}

.list-container {
  max-height: 300px;
  overflow-y: auto;
  border: 1px solid #e2e8f0;
  border-radius: 8px;
}

.list-item {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 12px 16px;
  border-bottom: 1px solid #f1f5f9;
  transition: background 0.2s ease;
}

.list-item:last-child {
  border-bottom: none;
}

.list-item:hover {
  background: #f8fafc;
}

.item-name {
  font-family: 'Courier New', monospace;
  font-size: 0.95rem;
  color: #333;
  word-break: break-all;
}

.empty-state {
  text-align: center;
  padding: 40px;
  color: #94a3b8;
}

.empty-state svg {
  width: 64px;
  height: 64px;
  margin-bottom: 16px;
  opacity: 0.5;
}

.accordion {
  border: 1px solid #e2e8f0;
  border-radius: 8px;
  overflow: hidden;
}

.accordion-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 16px 20px;
  background: #f8fafc;
  cursor: pointer;
  transition: background 0.2s ease;
}

.accordion-header:hover {
  background: #f1f5f9;
}

.accordion-title {
  font-weight: 600;
  color: #333;
}

.accordion-icon {
  transition: transform 0.3s ease;
}

.accordion-icon.open {
  transform: rotate(180deg);
}

.accordion-content {
  max-height: 0;
  overflow: hidden;
  transition: max-height 0.3s ease;
}

.accordion-content.open {
  max-height: 1000px;
}

.accordion-body {
  padding: 20px;
}

.instruction-section {
  margin-bottom: 24px;
}

.instruction-section:last-child {
  margin-bottom: 0;
}

.instruction-title {
  font-weight: 600;
  color: #667eea;
  margin-bottom: 12px;
  display: flex;
  align-items: center;
  gap: 8px;
}

.instruction-steps {
  list-style: decimal;
  padding-left: 24px;
  color: #475569;
  line-height: 1.8;
}

.instruction-steps li {
  margin-bottom: 8px;
}

.code-block {
  background: #1e293b;
  color: #e2e8f0;
  padding: 12px 16px;
  border-radius: 6px;
  font-family: 'Courier New', monospace;
  font-size: 0.9rem;
  margin: 8px 0;
  overflow-x: auto;
}

.tabs {
  display: flex;
  gap: 8px;
  margin-bottom: 20px;
  border-bottom: 2px solid #e2e8f0;
  padding-bottom: 12px;
}

.tab {
  padding: 10px 20px;
  border: none;
  background: transparent;
  font-size: 1rem;
  font-weight: 600;
  color: #64748b;
  cursor: pointer;
  transition: all 0.3s ease;
  border-radius: 8px 8px 0 0;
  position: relative;
}

.tab:hover {
  color: #667eea;
  background: #f1f5f9;
}

.tab.active {
  color: #667eea;
}

.tab.active::after {
  content: '';
  position: absolute;
  bottom: -14px;
  left: 0;
  right: 0;
  height: 2px;
  background: #667eea;
}

.loading {
  display: flex;
  justify-content: center;
  align-items: center;
  padding: 40px;
}

.spinner {
  width: 40px;
  height: 40px;
  border: 4px solid #e2e8f0;
  border-top-color: #667eea;
  border-radius: 50%;
  animation: spin 1s linear infinite;
}

@keyframes spin {
  to {
    transform: rotate(360deg);
  }
}

@media (max-width: 768px) {
  .header h1 {
    font-size: 1.8rem;
  }

  .stats-grid {
    grid-template-columns: 1fr;
  }

  .form-row {
    flex-direction: column;
  }

  .form-input {
    min-width: 100%;
  }

  .tabs {
    flex-wrap: wrap;
  }
}
</style>
