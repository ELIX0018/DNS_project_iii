import json
import os
import re
from typing import List, Dict, Tuple


def extract_domain_from_url(url: str) -> str:
    """
    从URL或类似格式的字符串中提取纯域名
    支持格式：
    - https://www.example.com/path -> example.com
    - http://example.com:8080 -> example.com
    - www.example.com -> example.com
    - example.com/path -> example.com
    """
    url = url.strip().lower()
    
    # 移除协议头 (http://, https://, ftp:// 等)
    url = re.sub(r'^[a-zA-Z]+://', '', url)
    
    # 移除用户名密码部分 (user:pass@)
    url = re.sub(r'^[^@]+@', '', url)
    
    # 移除端口号 (:8080)
    url = re.sub(r':\d+.*$', '', url)
    
    # 移除路径和查询参数 (/path?query)
    url = re.sub(r'[/?#].*$', '', url)
    
    # 移除末尾的点
    url = url.rstrip('.')
    
    # 如果以 www. 开头，尝试去掉（可选，保留完整域名）
    # 这里我们保留完整域名，但也可以选择提取二级域名
    
    return url


def is_valid_domain(domain: str) -> bool:
    """
    验证域名格式是否有效
    """
    if not domain or len(domain) > 253:
        return False
    
    # 域名正则表达式
    pattern = r'^[a-zA-Z0-9]([a-zA-Z0-9-]{0,61}[a-zA-Z0-9])?(\.[a-zA-Z0-9]([a-zA-Z0-9-]{0,61}[a-zA-Z0-9])?)*$'
    
    if not re.match(pattern, domain):
        return False
    
    # 检查每个标签长度不超过63
    labels = domain.split('.')
    for label in labels:
        if len(label) > 63 or len(label) == 0:
            return False
    
    return True


class FilterConfig:
    def __init__(self, config_file: str = None):
        self.config_file = config_file or os.path.join(os.path.dirname(__file__), 'config.json')
        self.blocked_domains: List[str] = []
        self.blocked_keywords: List[str] = []
        self.blocked_ips: List[str] = []
        self.upstream_dns: str = '8.8.8.8'
        self.timeout: float = 5.0
        self.port: int = 53
        
        self._load_config()

    def _load_config(self):
        """
        从配置文件加载配置
        """
        if os.path.exists(self.config_file):
            try:
                with open(self.config_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    self.blocked_domains = data.get('blocked_domains', [])
                    self.blocked_keywords = data.get('blocked_keywords', [])
                    self.blocked_ips = data.get('blocked_ips', [])
                    self.upstream_dns = data.get('upstream_dns', '8.8.8.8')
                    self.timeout = data.get('timeout', 5.0)
                    self.port = data.get('port', 53)
            except Exception as e:
                print(f"加载配置文件失败: {e}")
                self._create_default_config()
        else:
            self._create_default_config()

    def _create_default_config(self):
        """
        创建默认配置
        """
        self.blocked_domains = [
            'doubleclick.net',
            'googlesyndication.com',
            'google-analytics.com',
            'ads.google.com',
            'facebook.com',
            'twitter.com'
        ]
        self.blocked_keywords = [
            'ads',
            'ad.',
            'banner',
            'track',
            'analytics',
            'pixel'
        ]
        self.blocked_ips = []
        self.save_config()

    def save_config(self):
        """
        保存配置到文件
        """
        try:
            data = {
                'blocked_domains': self.blocked_domains,
                'blocked_keywords': self.blocked_keywords,
                'blocked_ips': self.blocked_ips,
                'upstream_dns': self.upstream_dns,
                'timeout': self.timeout,
                'port': self.port
            }
            
            with open(self.config_file, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=4, ensure_ascii=False)
        except Exception as e:
            print(f"保存配置文件失败: {e}")

    def add_domain(self, domain: str) -> Tuple[bool, str]:
        """
        添加要屏蔽的域名
        返回: (成功与否, 消息)
        """
        # 从URL中提取域名
        cleaned_domain = extract_domain_from_url(domain)
        
        # 验证域名格式
        if not cleaned_domain:
            return False, "域名不能为空"
        
        if not is_valid_domain(cleaned_domain):
            return False, f"无效的域名格式: {domain}"
        
        # 检查是否已存在
        if cleaned_domain in self.blocked_domains:
            return False, f"域名已存在: {cleaned_domain}"
        
        # 添加到列表
        self.blocked_domains.append(cleaned_domain)
        self.save_config()
        return True, f"已添加域名: {cleaned_domain}"

    def remove_domain(self, domain: str) -> bool:
        """
        移除屏蔽的域名
        使用与 add_domain 相同的清理逻辑，确保匹配一致
        """
        # 清理输入的域名
        cleaned_input = extract_domain_from_url(domain)
        
        # 遍历列表，尝试多种匹配方式
        for blocked in list(self.blocked_domains):
            # 方式1：清理后精确匹配（最常用）
            # 例如：输入 "https://www.baidu.com/"，列表中有 "baidu.com"
            blocked_cleaned = extract_domain_from_url(blocked)
            
            # 精确匹配
            if blocked_cleaned == cleaned_input:
                self.blocked_domains.remove(blocked)
                self.save_config()
                return True
            
            # 子域名匹配（类似 should_block 逻辑）
            # 例如：输入 "www.baidu.com"，列表中有 "baidu.com"
            if cleaned_input.endswith('.' + blocked_cleaned):
                self.blocked_domains.remove(blocked)
                self.save_config()
                return True
            
            # 反向子域名匹配
            # 例如：输入 "baidu.com"，列表中有 "www.baidu.com"
            if blocked_cleaned.endswith('.' + cleaned_input):
                self.blocked_domains.remove(blocked)
                self.save_config()
                return True
            
            # 方式2：原始字符串精确匹配（大小写不敏感）
            # 处理列表中可能存在的旧格式数据
            if blocked.lower().strip() == domain.lower().strip():
                self.blocked_domains.remove(blocked)
                self.save_config()
                return True
        
        return False

    def add_keyword(self, keyword: str) -> bool:
        """
        添加要屏蔽的关键词
        """
        keyword = keyword.lower().strip()
        if keyword and keyword not in self.blocked_keywords:
            self.blocked_keywords.append(keyword)
            self.save_config()
            return True
        return False

    def remove_keyword(self, keyword: str) -> bool:
        """
        移除屏蔽的关键词
        使用与 add_keyword 相同的清理逻辑，确保匹配一致
        """
        keyword = keyword.lower().strip()
        
        # 遍历列表，大小写不敏感匹配
        for blocked in list(self.blocked_keywords):
            if blocked.lower().strip() == keyword:
                self.blocked_keywords.remove(blocked)
                self.save_config()
                return True
        
        return False

    def add_ip(self, ip: str) -> bool:
        """
        添加要屏蔽的IP地址
        """
        ip = ip.strip()
        if ip and ip not in self.blocked_ips:
            self.blocked_ips.append(ip)
            self.save_config()
            return True
        return False

    def remove_ip(self, ip: str) -> bool:
        """
        移除屏蔽的IP地址
        使用与 add_ip 相同的清理逻辑，确保匹配一致
        """
        ip = ip.strip()
        
        # 遍历列表，精确匹配
        for blocked in list(self.blocked_ips):
            if blocked.strip() == ip:
                self.blocked_ips.remove(blocked)
                self.save_config()
                return True
        
        return False

    def get_config(self) -> Dict:
        """
        获取当前配置
        """
        return {
            'blocked_domains': self.blocked_domains,
            'blocked_keywords': self.blocked_keywords,
            'blocked_ips': self.blocked_ips,
            'upstream_dns': self.upstream_dns,
            'timeout': self.timeout,
            'port': self.port
        }
