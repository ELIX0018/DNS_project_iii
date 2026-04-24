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

    <!-- Toast提示 -->
    <div v-if="toast.show" class="toast" :class="toast.type">
      {{ toast.message }}
    </div>
  </div>
</template>

<script>
import { ref, onMounted, onUnmounted } from 'vue'
import axios from 'axios'

export default {
  name: 'App',
  setup() {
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

    const toast = ref({
      show: false,
      message: '',
      type: 'success'
    })

    let toastTimer = null

    const showToast = (message, type = 'success') => {
      toast.value = {
        show: true,
        message,
        type
      }
      
      if (toastTimer) {
        clearTimeout(toastTimer)
      }
      
      toastTimer = setTimeout(() => {
        toast.value.show = false
      }, 3000)
    }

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
      
      // 每5秒刷新一次状态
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
      toast,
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
