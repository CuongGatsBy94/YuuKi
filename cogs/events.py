# -*- coding: utf-8 -*-
# @Author: Your name
# @Date:   2025-10-10 23:12:51
# @Last Modified by:   Your name
# @Last Modified time: 2025-10-11 19:27:34
import discord
from discord.ext import commands
from utils.config import WELCOME_CHANNEL_ID, GOODBYE_CHANNEL_ID, LOG_CHANNEL_ID, ADMIN_IDS
from utils.logger import Logger
import psutil
import platform
from datetime import datetime

class Events(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        self.logger = Logger(bot)
        self.start_time = datetime.now()

    @commands.Cog.listener()
    async def on_ready(self):
        """Sự kiện khi bot ready"""
        self.logger.rotate_logs()
        self.logger.log_action(f"Bot đã sẵn sàng với tên: {self.bot.user.name}")
        
        # Gửi thông báo online
        await self.send_online_notification()

    def get_system_resources(self):
        """Lấy thông tin tài nguyên hệ thống"""
        try:
            # CPU usage
            cpu_percent = psutil.cpu_percent(interval=1)
            
            # RAM usage
            memory = psutil.virtual_memory()
            ram_percent = memory.percent
            ram_used = memory.used / (1024 ** 3)  # GB
            ram_total = memory.total / (1024 ** 3)  # GB
            
            # Disk usage
            disk = psutil.disk_usage('/')
            disk_percent = disk.percent
            disk_used = disk.used / (1024 ** 3)  # GB
            disk_total = disk.total / (1024 ** 3)  # GB
            
            return {
                'cpu': cpu_percent,
                'ram_percent': ram_percent,
                'ram_used': ram_used,
                'ram_total': ram_total,
                'disk_percent': disk_percent,
                'disk_used': disk_used,
                'disk_total': disk_total
            }
        except Exception as e:
            self.logger.log_action(f"Lỗi khi lấy thông tin hệ thống: {e}")
            return None

    def get_uptime(self):
        """Tính thời gian bot đã chạy"""
        now = datetime.now()
        delta = now - self.start_time
        
        hours, remainder = divmod(int(delta.total_seconds()), 3600)
        minutes, seconds = divmod(remainder, 60)
        
        if hours > 0:
            return f"{hours} giờ {minutes} phút"
        elif minutes > 0:
            return f"{minutes} phút {seconds} giây"
        else:
            return f"{seconds} giây"

    async def send_online_notification(self):
        """Gửi thông báo khi bot online"""
        if not LOG_CHANNEL_ID:
            return
            
        try:
            channel = self.bot.get_channel(LOG_CHANNEL_ID)
            if not channel:
                return

            # Lấy thông tin hệ thống
            system_info = self.get_system_resources()
            uptime = self.get_uptime()
            
            # Lấy thông tin admin để ping
            admin_mentions = []
            for admin_id in ADMIN_IDS:
                admin = self.bot.get_user(admin_id)
                if admin:
                    admin_mentions.append(admin.mention)
            
            # Ping các role cụ thể (thay YOUR_ROLE_ID bằng ID role thực tế)
            # Ví dụ: role_id_1 = 1234567890, role_id_2 = 0987654321
            role_pings = []
            # Thêm các role ID bạn muốn ping ở đây
            role_ids_to_ping = []  # Ví dụ: [1234567890, 0987654321]
            
            for role_id in role_ids_to_ping:
                role = channel.guild.get_role(role_id)
                if role:
                    role_pings.append(role.mention)
            
            # Đếm số voice rooms đang hoạt động (nếu có cog VoiceRooms)
            active_voice_rooms = 0
            voice_cog = self.bot.get_cog('VoiceRooms')
            if voice_cog:
                active_voice_rooms = len(voice_cog.voice_rooms)

            # Tạo nội dung ping
            ping_content = "🎉 BOT ĐÃ ONLINE! "
            
            # Thêm ping admin nếu có
            if admin_mentions:
                ping_content += " ".join(admin_mentions)
            
            # Thêm ping role nếu có
            if role_pings:
                if admin_mentions:
                    ping_content += " | "
                ping_content += " ".join(role_pings)

            # Tạo embed chính
            embed = discord.Embed(
                title="🤖 BOT ĐÃ ONLINE - HỆ THỐNG SẴN SÀNG",
                description="Bot đã khởi động thành công và sẵn sàng hoạt động!",
                color=discord.Color.green()
            )
            
            # Thông tin kết nối server
            embed.add_field(
                name="🌐 KẾT NỐI SERVER",
                value=f"• **Số server:** {len(self.bot.guilds)}\n• **Ping:** {round(self.bot.latency*1000)}ms\n• **Uptime:** {uptime}",
                inline=True
            )
            
            # Thông tin tài nguyên hệ thống
            if system_info:
                embed.add_field(
                    name="💻 TÀI NGUYÊN HỆ THỐNG",
                    value=f"• **CPU:** {system_info['cpu']:.1f}%\n• **RAM:** {system_info['ram_percent']:.1f}%\n• **Disk:** {system_info['disk_percent']:.1f}%",
                    inline=True
                )
            
            # Tính năng chính
            embed.add_field(
                name="⚡ TÍNH NĂNG CHÍNH",
                value="✅ Âm nhạc & Giải trí\n✅ Quản lý server\n✅ Voice rooms tự động\n✅ Hệ thống role\n✅ Giveaway\n✅ Tool admin",
                inline=False
            )
            
            # Voice rooms status
            embed.add_field(
                name="🎤 VOICE ROOMS",
                value=f"• **Trạng thái:** ✅ Đã kích hoạt\n• **Phòng đang hoạt động:** {active_voice_rooms}",
                inline=True
            )
            
            # Admin system
            if admin_mentions:
                embed.add_field(
                    name="👑 ADMIN SYSTEM",
                    value="\n".join(admin_mentions),
                    inline=True
                )
            
            # Footer với thông tin prefix
            embed.set_footer(text="Prefix: # | Sử dụng #menu để xem lệnh")
            
            # Gửi tin nhắn với ping
            await channel.send(content=ping_content, embed=embed)
            self.logger.log_action("Đã gửi thông báo online thành công")
            
        except Exception as e:
            self.logger.log_action(f"Lỗi thông báo online: {e}")

    @commands.Cog.listener()
    async def on_member_join(self, member):
        """Chào mừng thành viên mới"""
        try:
            if WELCOME_CHANNEL_ID:
                embed = discord.Embed(
                    title=f"✨ Chào mừng {member.name}!",
                    description=f"{member.mention} đã tham gia server. Hiện có {len(member.guild.members)} thành viên!",
                    color=discord.Color.green()
                )
                try:
                    embed.set_thumbnail(url=member.avatar.url)
                except Exception:
                    pass
                await self.bot.get_channel(WELCOME_CHANNEL_ID).send(embed=embed)

            entry = f"{member} (ID: {member.id}) đã tham gia server {member.guild.name}"
            self.logger.log_action(entry)
            await self.logger.send_log_to_channel(entry)
        except Exception as e:
            self.logger.log_action(f"Lỗi chào mừng: {e}")

    @commands.Cog.listener()
    async def on_member_remove(self, member):
        """Thông báo thành viên rời server"""
        try:
            if GOODBYE_CHANNEL_ID:
                embed = discord.Embed(
                    title=f"👋 Tạm biệt {member.name}!",
                    description="Cảm ơn bạn đã tham gia server!",
                    color=discord.Color.orange()
                )
                try:
                    embed.set_thumbnail(url=member.avatar.url)
                except Exception:
                    pass
                await self.bot.get_channel(GOODBYE_CHANNEL_ID).send(embed=embed)

            entry = f"{member} (ID: {member.id}) đã rời server {member.guild.name}"
            self.logger.log_action(entry)
            await self.logger.send_log_to_channel(entry)
        except Exception as e:
            self.logger.log_action(f"Lỗi thông báo rời server: {e}")

async def setup(bot):
    await bot.add_cog(Events(bot))