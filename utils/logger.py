# -*- coding: utf-8 -*-
# @Author: Your name
# @Date:   2025-10-10 23:13:42
# @Last Modified by:   Your name
# @Last Modified time: 2025-10-10 23:14:30
import os
from datetime import datetime
from colorama import Fore, Style, init as colorama_init
from discord import Embed

colorama_init(autoreset=True)

LOG_FILE = "bot_activity.log"
LOG_ROTATE_SIZE_MB = 10

class Logger:
    def __init__(self, bot=None):
        self.bot = bot
    
    def log_to_file(self, action: str):
        timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        log_entry = f"[{timestamp}] {action}\n"
        try:
            with open(LOG_FILE, 'a', encoding='utf-8') as f:
                f.write(log_entry)
        except Exception as e:
            print(f"Lỗi khi ghi log vào file: {e}")

    def rotate_logs(self, max_size_mb: int = LOG_ROTATE_SIZE_MB):
        try:
            max_size_bytes = max_size_mb * 1024 * 1024
            if os.path.exists(LOG_FILE) and os.path.getsize(LOG_FILE) > max_size_bytes:
                timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
                backup_file = f"bot_activity_{timestamp}.log"
                os.rename(LOG_FILE, backup_file)
                self.log_action(f"Đã xoay log file. Backup lưu tại: {backup_file}")
        except Exception as e:
            print(f"Lỗi khi xoay log file: {e}")

    def log_action(self, action: str):
        timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        log_message = f"[{timestamp}] {action}"
        print(log_message)
        try:
            self.log_to_file(action)
        except Exception as e:
            print(f"Lỗi khi gọi log_to_file: {e}")

    async def send_log_to_channel(self, message: str):
        """Gửi log lệnh đến LOG_CHANNEL_ID"""
        from utils.config import LOG_CHANNEL_ID
        if not LOG_CHANNEL_ID or not self.bot:
            return
        try:
            channel = self.bot.get_channel(LOG_CHANNEL_ID)
            if channel:
                try:
                    await channel.send(f"`{message}`")
                except Exception:
                    embed = Embed(title="📝 Command Log", description=message[:1900], color=discord.Color.blue())
                    await channel.send(embed=embed)
        except Exception as e:
            print(f"Lỗi khi gửi log lên kênh: {e}")

    async def send_status_to_channel(self, message: str, embed: Embed = None):
        """Gửi thông báo trạng thái đến STATUS_CHANNEL_ID"""
        from utils.config import STATUS_CHANNEL_ID
        if not STATUS_CHANNEL_ID or not self.bot:
            return
        try:
            channel = self.bot.get_channel(STATUS_CHANNEL_ID)
            if channel:
                if embed:
                    await channel.send(message, embed=embed)
                else:
                    await channel.send(message)
        except Exception as e:
            print(f"Lỗi khi gửi status lên kênh: {e}")