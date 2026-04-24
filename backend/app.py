from flask import Flask, jsonify, request, send_from_directory
from flask_cors import CORS
import threading
import os
from dns_server import DNSServer
from config import FilterConfig

app = Flask(__name__, static_folder='../frontend/dist')
CORS(app)

config = FilterConfig()
dns_server = DNSServer(config=config)
dns_thread = None


def start_dns_server():
    """
    启动DNS服务器线程
    """
    global dns_thread
    if dns_thread is None or not dns_thread.is_alive():
        dns_thread = threading.Thread(target=dns_server.start, daemon=True)
        dns_thread.start()
        return True
    return False


def stop_dns_server():
    """
    停止DNS服务器
    """
    dns_server.stop()
    return True


@app.route('/api/status', methods=['GET'])
def get_status():
    """
    获取服务器状态
    """
    stats = dns_server.get_stats()
    config_data = config.get_config()
    return jsonify({
        'status': stats['status'],
        'port': stats['port'],
        'queries': stats['queries'],
        'blocked': stats['blocked'],
        'upstream_dns': stats['upstream_dns'],
        'blocked_domains_count': len(config_data['blocked_domains']),
        'blocked_keywords_count': len(config_data['blocked_keywords']),
        'blocked_ips_count': len(config_data['blocked_ips'])
    })


@app.route('/api/config', methods=['GET'])
def get_config():
    """
    获取配置信息
    """
    return jsonify(config.get_config())


@app.route('/api/domains', methods=['GET'])
def get_domains():
    """
    获取所有屏蔽的域名
    """
    return jsonify({
        'domains': config.blocked_domains
    })


@app.route('/api/domains', methods=['POST'])
def add_domain():
    """
    添加屏蔽的域名
    """
    data = request.get_json()
    domain = data.get('domain', '').strip()
    
    if not domain:
        return jsonify({'error': '域名不能为空'}), 400
    
    success, message = config.add_domain(domain)
    if success:
        return jsonify({'success': True, 'message': message})
    else:
        return jsonify({'error': message}), 400


@app.route('/api/domains/remove', methods=['POST'])
def remove_domain():
    """
    删除屏蔽的域名
    使用POST方法在请求体中传递域名，避免URL特殊字符问题
    """
    data = request.get_json()
    domain = data.get('domain', '').strip()
    
    if not domain:
        return jsonify({'error': '域名不能为空'}), 400
    
    if config.remove_domain(domain):
        return jsonify({'success': True, 'message': f'已删除域名: {domain}'})
    else:
        return jsonify({'error': f'域名不存在: {domain}'}), 404


@app.route('/api/keywords', methods=['GET'])
def get_keywords():
    """
    获取所有屏蔽的关键词
    """
    return jsonify({
        'keywords': config.blocked_keywords
    })


@app.route('/api/keywords', methods=['POST'])
def add_keyword():
    """
    添加屏蔽的关键词
    """
    data = request.get_json()
    keyword = data.get('keyword', '').strip()
    
    if not keyword:
        return jsonify({'error': '关键词不能为空'}), 400
    
    if config.add_keyword(keyword):
        return jsonify({'success': True, 'message': f'已添加关键词: {keyword}'})
    else:
        return jsonify({'error': '关键词已存在或无效'}), 400


@app.route('/api/keywords/remove', methods=['POST'])
def remove_keyword():
    """
    删除屏蔽的关键词
    使用POST方法在请求体中传递关键词，避免URL特殊字符问题
    """
    data = request.get_json()
    keyword = data.get('keyword', '').strip()
    
    if not keyword:
        return jsonify({'error': '关键词不能为空'}), 400
    
    if config.remove_keyword(keyword):
        return jsonify({'success': True, 'message': f'已删除关键词: {keyword}'})
    else:
        return jsonify({'error': f'关键词不存在: {keyword}'}), 404


@app.route('/api/ips', methods=['GET'])
def get_ips():
    """
    获取所有屏蔽的IP
    """
    return jsonify({
        'ips': config.blocked_ips
    })


@app.route('/api/ips', methods=['POST'])
def add_ip():
    """
    添加屏蔽的IP
    """
    data = request.get_json()
    ip = data.get('ip', '').strip()
    
    if not ip:
        return jsonify({'error': 'IP地址不能为空'}), 400
    
    if config.add_ip(ip):
        return jsonify({'success': True, 'message': f'已添加IP: {ip}'})
    else:
        return jsonify({'error': 'IP已存在或无效'}), 400


@app.route('/api/ips/remove', methods=['POST'])
def remove_ip():
    """
    删除屏蔽的IP
    使用POST方法在请求体中传递IP，避免URL特殊字符问题
    """
    data = request.get_json()
    ip = data.get('ip', '').strip()
    
    if not ip:
        return jsonify({'error': 'IP地址不能为空'}), 400
    
    if config.remove_ip(ip):
        return jsonify({'success': True, 'message': f'已删除IP: {ip}'})
    else:
        return jsonify({'error': f'IP不存在: {ip}'}), 404


@app.route('/api/server/start', methods=['POST'])
def start_server():
    """
    启动DNS服务器
    """
    if start_dns_server():
        return jsonify({'success': True, 'message': 'DNS服务器已启动'})
    else:
        return jsonify({'error': 'DNS服务器已经在运行'}), 400


@app.route('/api/server/stop', methods=['POST'])
def stop_server():
    """
    停止DNS服务器
    """
    if stop_dns_server():
        return jsonify({'success': True, 'message': 'DNS服务器已停止'})
    else:
        return jsonify({'error': 'DNS服务器未运行'}), 400


@app.route('/api/stats/time', methods=['GET'])
def get_time_stats():
    """
    获取按时间维度的统计信息
    """
    time_stats = dns_server.get_time_based_stats()
    return jsonify(time_stats)


@app.route('/api/stats/domains', methods=['GET'])
def get_domain_stats():
    """
    获取按域名维度的统计信息
    可选参数：seconds - 统计时间范围，默认为86400秒（1天）
    """
    seconds = request.args.get('seconds', default=86400, type=int)
    domain_stats = dns_server.get_domain_based_stats(seconds)
    return jsonify({
        'domains': domain_stats,
        'time_range_seconds': seconds
    })


@app.route('/api/reset', methods=['POST'])
def reset_config():
    """
    重置配置为默认值
    """
    global config
    config._create_default_config()
    return jsonify({'success': True, 'message': '配置已重置为默认值'})


@app.route('/')
def index():
    """
    提供前端页面
    """
    return send_from_directory(app.static_folder, 'index.html')


@app.route('/<path:path>')
def static_files(path):
    """
    提供静态文件
    """
    return send_from_directory(app.static_folder, path)


if __name__ == '__main__':
    print("正在启动DNS服务器...")
    start_dns_server()
    
    print("正在启动Web服务器...")
    print(f"Web管理界面: http://localhost:5000")
    app.run(host='0.0.0.0', port=5000, debug=False)
