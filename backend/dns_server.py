import socket
import struct
import threading
import time
from collections import defaultdict, deque
from typing import List, Dict, Tuple
from config import FilterConfig


class RequestLog:
    def __init__(self, max_age_seconds: int = 86400):
        self.max_age_seconds = max_age_seconds
        self.requests = []
        self._lock = threading.RLock()
    
    def add_request(self, domain: str, timestamp: float = None):
        if timestamp is None:
            timestamp = time.time()
        try:
            with self._lock:
                self.requests.append({
                    'domain': domain,
                    'timestamp': timestamp
                })
                if len(self.requests) > 100000:
                    self.requests = self.requests[-50000:]
        except Exception as e:
            print(f"添加请求日志失败: {e}")
    
    def _cleanup_old_records(self):
        try:
            current_time = time.time()
            cutoff_time = current_time - self.max_age_seconds
            self.requests = [
                req for req in self.requests 
                if req['timestamp'] >= cutoff_time
            ]
        except Exception as e:
            print(f"清理旧记录失败: {e}")
    
    def get_stats_by_time(self, seconds: int) -> Dict:
        try:
            current_time = time.time()
            cutoff_time = current_time - seconds
            count = 0
            
            with self._lock:
                self._cleanup_old_records()
                for req in self.requests:
                    if req['timestamp'] >= cutoff_time:
                        count += 1
            
            return {
                'time_range_seconds': seconds,
                'count': count
            }
        except Exception as e:
            print(f"获取时间统计失败: {e}")
            return {
                'time_range_seconds': seconds,
                'count': 0
            }
    
    def get_domain_stats(self, seconds: int = 86400) -> List[Dict]:
        try:
            current_time = time.time()
            cutoff_time = current_time - seconds
            domain_counts = defaultdict(int)
            
            with self._lock:
                self._cleanup_old_records()
                for req in self.requests:
                    if req['timestamp'] >= cutoff_time:
                        main_domain = self._extract_main_domain(req['domain'])
                        domain_counts[main_domain] += 1
            
            result = [
                {'domain': domain, 'count': count}
                for domain, count in domain_counts.items()
            ]
            result.sort(key=lambda x: x['count'], reverse=True)
            return result
        except Exception as e:
            print(f"获取域名统计失败: {e}")
            return []
    
    def _extract_main_domain(self, domain: str) -> str:
        try:
            if not domain or domain == 'unknown_domain' or domain == 'unknown':
                return 'other'
            parts = domain.lower().split('.')
            if len(parts) >= 2:
                return '.'.join(parts[-2:])
            return domain.lower()
        except Exception as e:
            print(f"提取主域名失败: {e}")
            return 'other'


class DNSServer:
    def __init__(self, port: int = 53, config: FilterConfig = None):
        self.port = port
        self.config = config or FilterConfig()
        self.running = False
        self.server_socket = None
        self.stats = {'queries': 0, 'blocked': 0}
        self.request_log = RequestLog(max_age_seconds=86400)

    def parse_dns_query(self, data: bytes) -> Tuple[str, int]:
        """
        解析DNS查询报文，返回查询的域名和类型
        """
        try:
            transaction_id = data[0:2]
            flags = data[2:4]
            
            pos = 12
            qname = b''
            while True:
                if pos >= len(data):
                    break
                length = data[pos]
                if length == 0:
                    pos += 1
                    break
                pos += 1
                if pos + length > len(data):
                    break
                qname += data[pos:pos+length] + b'.'
                pos += length
            
            qtype = 1
            try:
                if pos + 2 <= len(data):
                    qtype = struct.unpack('!H', data[pos:pos+2])[0]
            except:
                pass
            
            domain = qname.decode('utf-8', errors='replace').rstrip('.')
            if not domain:
                domain = 'unknown'
            return domain, qtype
        except Exception as e:
            print(f"解析DNS查询失败: {e}")
            return 'unknown', 1

    def should_block(self, domain: str) -> bool:
        """
        检查域名是否应该被屏蔽
        域名匹配规则：
        1. 精确匹配或子域名匹配（大小写不敏感）
        2. 关键词匹配（大小写不敏感）
        """
        # 统一转换为小写进行比较
        domain_lower = domain.lower()
        
        # 检查域名列表
        for blocked_domain in self.config.blocked_domains:
            blocked_lower = blocked_domain.lower()
            
            # 精确匹配：domain == blocked_domain
            if domain_lower == blocked_lower:
                print(f"[屏蔽: 精确匹配 {domain} -> {blocked_domain}")
                return True
            
            # 子域名匹配：domain 是 blocked_domain 的子域名
            # 例如：www.baidu.com 匹配 baidu.com
            if domain_lower.endswith('.' + blocked_lower):
                print(f"[屏蔽]: 子域名匹配 {domain} -> {blocked_domain}")
                return True
            
            # 反向检查：blocked_domain 是 domain 的子域名（不太常见，但也支持）
            # 例如：baidu.com 匹配 www.baidu.com（上面的反向情况）
            # 这种情况已经被 endswith 处理了
        
        # 检查关键词列表
        for keyword in self.config.blocked_keywords:
            keyword_lower = keyword.lower()
            if keyword_lower in domain_lower:
                print(f"[屏蔽]: 关键词匹配 {domain} 包含 {keyword}")
                return True
        
        return False

    def create_dns_response(self, request_data: bytes, is_blocked: bool = False) -> bytes:
        """
        创建DNS响应报文
        """
        transaction_id = request_data[0:2]
        
        if is_blocked:
            flags = struct.pack('!H', 0x8183)
            qdcount = struct.unpack('!H', request_data[4:6])[0]
            ancount = struct.pack('!H', 0)
            nscount = struct.pack('!H', 0)
            arcount = struct.pack('!H', 0)
            
            question = request_data[12:]
            
            return transaction_id + flags + struct.pack('!H', qdcount) + ancount + nscount + arcount + question
        else:
            return self.forward_dns_request(request_data)

    def forward_dns_request(self, data: bytes) -> bytes:
        """
        将DNS请求转发到上游DNS服务器
        """
        upstream_dns = self.config.upstream_dns
        upstream_port = 53
        
        try:
            sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            sock.settimeout(self.config.timeout)
            
            sock.sendto(data, (upstream_dns, upstream_port))
            response, _ = sock.recvfrom(512)
            sock.close()
            
            return response
        except Exception as e:
            return self.create_error_response(data)

    def create_error_response(self, request_data: bytes) -> bytes:
        """
        创建错误响应
        """
        transaction_id = request_data[0:2]
        flags = struct.pack('!H', 0x8182)
        qdcount = struct.unpack('!H', request_data[4:6])[0]
        ancount = struct.pack('!H', 0)
        nscount = struct.pack('!H', 0)
        arcount = struct.pack('!H', 0)
        
        question = request_data[12:]
        
        return transaction_id + flags + struct.pack('!H', qdcount) + ancount + nscount + arcount + question

    def handle_request(self, data: bytes, addr: tuple) -> bytes:
        """
        处理DNS请求
        """
        self.stats['queries'] += 1
        
        try:
            domain, qtype = self.parse_dns_query(data)
            
            try:
                self.request_log.add_request(domain)
            except Exception as log_error:
                print(f"记录请求日志失败: {log_error}")
            
            if self.should_block(domain):
                self.stats['blocked'] += 1
                return self.create_dns_response(data, is_blocked=True)
            else:
                return self.create_dns_response(data, is_blocked=False)
        except Exception as e:
            try:
                self.request_log.add_request("unknown_domain")
            except Exception as log_error:
                pass
            return self.create_error_response(data)

    def start(self):
        """
        启动DNS服务器
        """
        if self.running:
            return
        
        self.running = True
        self.server_socket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        self.server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        self.server_socket.bind(('0.0.0.0', self.port))
        self.server_socket.settimeout(1.0)
        
        print(f"DNS服务器已启动，监听端口 {self.port}")
        
        while self.running:
            try:
                data, addr = self.server_socket.recvfrom(512)
                response = self.handle_request(data, addr)
                self.server_socket.sendto(response, addr)
            except socket.timeout:
                continue
            except Exception as e:
                if self.running:
                    print(f"DNS服务器错误: {e}")
        
        self.server_socket.close()
        print("DNS服务器已停止")

    def stop(self):
        """
        停止DNS服务器
        """
        self.running = False

    def get_stats(self) -> Dict:
        """
        获取服务器统计信息
        """
        return {
            'status': 'running' if self.running else 'stopped',
            'port': self.port,
            'queries': self.stats['queries'],
            'blocked': self.stats['blocked'],
            'upstream_dns': self.config.upstream_dns
        }
    
    def get_time_based_stats(self) -> Dict:
        """
        获取按时间维度的统计信息
        """
        one_minute = 60
        one_hour = 60 * 60
        one_day = 24 * 60 * 60
        
        return {
            'last_minute': self.request_log.get_stats_by_time(one_minute),
            'last_hour': self.request_log.get_stats_by_time(one_hour),
            'last_day': self.request_log.get_stats_by_time(one_day)
        }
    
    def get_domain_based_stats(self, seconds: int = 86400) -> List[Dict]:
        """
        获取按域名维度的统计信息
        """
        return self.request_log.get_domain_stats(seconds)
