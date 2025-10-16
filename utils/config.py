# -*- coding: utf-8 -*-
# @Author: Your name
# @Date:   2025-10-10 23:13:35
# @Last Modified by:   Your name
# @Last Modified time: 2025-10-10 23:14:22
import os
import pytz
from dotenv import load_dotenv

load_dotenv()

# Cấu hình chung
TOKEN = os.getenv('DISCORD_TOKEN')
PREFIX = "#"
TIMEZONE = pytz.timezone('Asia/Ho_Chi_Minh')

# Xử lý ID kênh
def parse_env_int(key: str, default: int = 0):
    try:
        return int(os.getenv(key, default))
    except (ValueError, TypeError):
        print(f"Cảnh báo: {key} không hợp lệ. Đặt giá trị mặc định là {default}.")
        return default

# Channel IDs
ANNOUNCEMENT_CHANNEL_ID = parse_env_int('ANNOUNCEMENT_CHANNEL_ID', 0)
GOODNIGHT_CHANNEL_ID = parse_env_int('GOODNIGHT_CHANNEL_ID', 0)
LOG_CHANNEL_ID = parse_env_int('LOG_CHANNEL_ID', 0)
WELCOME_CHANNEL_ID = parse_env_int('WELCOME_CHANNEL_ID', 0)
GOODBYE_CHANNEL_ID = parse_env_int('GOODBYE_CHANNEL_ID', 0)
VOICE_CREATOR_CHANNEL_ID = parse_env_int('VOICE_CREATOR_CHANNEL_ID', 0)
GIVEAWAY_CHANNEL_ID = parse_env_int('GIVEAWAY_CHANNEL_ID', 0)
GETROLE_CHANNEL_ID = parse_env_int('GETROLE_CHANNEL_ID', 0)
SCHEDULE_CHANNEL_ID = parse_env_int('SCHEDULE_CHANNEL_ID', 1045746639303876638)
STATUS_CHANNEL_ID = parse_env_int('STATUS_CHANNEL_ID', 0)

# Admin IDs
ADMIN_IDS = []
admin_ids_str = os.getenv('ADMIN_IDS', '')
if admin_ids_str:
    try:
        ADMIN_IDS = [int(id_str.strip()) for id_str in admin_ids_str.split(',')]
        print(f"✅ Đã tải {len(ADMIN_IDS)} admin IDs")
    except ValueError as e:
        print(f"❌ Lỗi khi phân tích ADMIN_IDS: {e}")
else:
    print("⚠️ Cảnh báo: Không tìm thấy ADMIN_IDS")

# Đường dẫn
UPLOAD_FOLDER = "G:/" if os.path.exists("G:/") else "."