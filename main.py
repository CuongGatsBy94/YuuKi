# -*- coding: utf-8 -*-
# @Author: Your name
# @Date:   2025-10-10 22:51:16
# @Last Modified by:   Your name
# @Last Modified time: 2025-10-15 21:43:26

import os
import discord
from discord.ext import commands
from dotenv import load_dotenv
import sys
import logging

# Thêm dòng này trước khi khởi tạo bot

# Load biến môi trường
load_dotenv()

# Khởi tạo bot
intents = discord.Intents.default()
intents.message_content = True
intents.members = True
intents.voice_states = True

bot = commands.Bot(command_prefix="#", intents=intents)

sys.dont_write_bytecode = True

# Load cogs
COGS = [
    'cogs.music',
    'cogs.voice_rooms', 
    'cogs.admin_tools',
    'cogs.schedule',
    'cogs.events',
    'cogs.utilities',
    'cogs.verification',
    'cogs.stats_level',      # Thêm mới
    'cogs.moderation',       # Thêm mới  
    'cogs.reaction_roles',   # Thêm mới
    'cogs.economy'          # Thêm mới
]

async def load_cogs():
    """Load tất cả cogs"""
    for cog in COGS:
        try:
            await bot.load_extension(cog)
            print(f"✅ Đã load: {cog}")
        except Exception as e:
            print(f"❌ Lỗi khi load {cog}: {e}")

@bot.event
async def on_ready():
    """Sự kiện khi bot ready"""
    print(f"🤖 Bot đã sẵn sàng: {bot.user.name}")
    print(f"🌐 Kết nối {len(bot.guilds)} server")
    
    # In tất cả lệnh có sẵn
    all_commands = [cmd.name for cmd in bot.commands]
    verify_commands = [cmd for cmd in all_commands if 'verify' in cmd]
    print(f"📋 Tất cả lệnh: {len(all_commands)} lệnh")
    print(f"🎯 Lệnh verification: {verify_commands}")
@bot.event
async def on_command_error(ctx, error):
    """Xử lý lỗi command"""
    if isinstance(error, commands.CommandNotFound):
        await ctx.send("❌ Lệnh không tồn tại. Gõ `#menu` để xem danh sách lệnh.")
    elif isinstance(error, commands.MissingRequiredArgument):
        await ctx.send("❌ Thiếu tham số. Vui lòng kiểm tra lại lệnh.")
    elif isinstance(error, commands.CheckFailure):
        await ctx.send("❌ Bạn không có quyền sử dụng lệnh này.")
    else:
        await ctx.send(f"❌ Có lỗi xảy ra: {error}")
        print(f"Lỗi command: {error}")

async def main():
    """Hàm chính khởi chạy bot"""
    await load_cogs()
    await bot.start(os.getenv('DISCORD_TOKEN'))

if __name__ == "__main__":
    import asyncio
    asyncio.run(main())