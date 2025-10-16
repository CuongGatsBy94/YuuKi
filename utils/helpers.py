# -*- coding: utf-8 -*-
# @Author: Your name
# @Date:   2025-10-10 23:13:49
# @Last Modified by:   Your name
# @Last Modified time: 2025-10-10 23:30:02
import os
import platform
import psutil
import socket
from datetime import datetime

def get_system_info():
    """Lấy thông tin hệ thống"""
    cpu_count = psutil.cpu_count(logical=True)
    cpu_freq = psutil.cpu_freq().current if hasattr(psutil, "cpu_freq") else "Không hỗ trợ"
    cpu_usage = psutil.cpu_percent(interval=1)

    memory_info = psutil.virtual_memory()
    total_ram = memory_info.total / (1024 ** 3)
    used_ram = memory_info.used / (1024 ** 3)
    ram_usage = memory_info.percent

    disk_info = psutil.disk_usage('/')
    total_disk = disk_info.total / (1024 ** 3)
    used_disk = disk_info.used / (1024 ** 3)
    disk_usage = disk_info.percent

    hostname = socket.gethostname()
    try:
        ip_address = socket.gethostbyname(hostname)
    except Exception:
        ip_address = "Không xác định"

    os_name = platform.system()
    os_version = platform.version()

    return {
        'cpu': {
            'count': cpu_count,
            'freq': cpu_freq,
            'usage': cpu_usage
        },
        'memory': {
            'total': total_ram,
            'used': used_ram,
            'usage': ram_usage
        },
        'disk': {
            'total': total_disk,
            'used': used_disk,
            'usage': disk_usage
        },
        'network': {
            'hostname': hostname,
            'ip': ip_address
        },
        'os': {
            'name': os_name,
            'version': os_version
        }
    }

def format_duration(seconds):
    """Định dạng thời lượng từ giây sang phút:giây"""
    if not seconds:
        return "Không rõ"
    
    minutes = seconds // 60
    seconds = seconds % 60
    return f"{minutes}:{seconds:02d}"

def is_valid_url(url):
    """Kiểm tra URL hợp lệ"""
    import re
    regex = re.compile(
        r'^(?:http|ftp)s?://'  # http:// or https://
        r'(?:(?:[A-Z0-9](?:[A-Z0-9-]{0,61}[A-Z0-9])?\.)+(?:[A-Z]{2,6}\.?|[A-Z0-9-]{2,}\.?)|'  # domain...
        r'localhost|'  # localhost...
        r'\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3})'  # ...or ip
        r'(?::\d+)?'  # optional port
        r'(?:/?|[/?]\S+)$', re.IGNORECASE)
    return re.match(regex, url) is not None

def get_file_size(file_path):
    """Lấy kích thước file"""
    try:
        size = os.path.getsize(file_path)
        # Convert to human readable format
        for unit in ['B', 'KB', 'MB', 'GB']:
            if size < 1024.0:
                return f"{size:.2f} {unit}"
            size /= 1024.0
        return f"{size:.2f} TB"
    except OSError:
        return "Không xác định"