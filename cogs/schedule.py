# -*- coding: utf-8 -*-
# @Author: Your name
# @Date:   2025-10-10 23:22:48
# @Last Modified by:   Your name
# @Last Modified time: 2025-10-10 23:30:35
import discord
from discord.ext import commands, tasks
from datetime import datetime
import time
import random
import pytz
from utils.config import SCHEDULE_CHANNEL_ID, TIMEZONE
from utils.logger import Logger

class Schedule(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        self.logger = Logger(bot)

    def get_current_time(self):
        """Lấy thời gian hiện tại theo múi giờ đã cấu hình"""
        return datetime.now(TIMEZONE)

    @tasks.loop(seconds=60)
    async def scheduled_messages(self):
        """Hệ thống gửi tin nhắn định kỳ theo múi giờ"""
        try:
            now = self.get_current_time()
            current_time = now.strftime("%H:%M")
            
            # Debug: in thời gian hiện tại (chỉ trong console)
            if now.second == 0:
                print(f"⏰ Kiểm tra thời gian: {current_time} (UTC+7)")
            
            # Kiểm tra và gửi tin nhắn theo giờ
            channel = self.bot.get_channel(SCHEDULE_CHANNEL_ID)
            if not channel:
                if now.minute == 0:
                    print(f"❌ Không tìm thấy kênh schedule với ID: {SCHEDULE_CHANNEL_ID}")
                return
                
            if current_time == "08:00":
                await self.send_morning_message()
            elif current_time == "12:00":
                await self.send_lunch_message()
            elif current_time == "17:30":
                await self.send_evening_message()
            elif current_time == "20:00":
                await self.send_night_activity_message()
            elif current_time == "22:00":
                await self.send_good_night_message()
                
        except Exception as e:
            self.logger.log_action(f"Lỗi trong scheduled_messages: {e}")

    async def send_morning_message(self):
        """Tin nhắn chào buổi sáng lúc 8:00"""
        try:
            morning_messages = [
                "🌅 **Chào buổi sáng cả nhà!** Một ngày mới tràn đầy năng lượng và may mắn! ☀️",
                "🌞 **Buổi sáng tốt lành!** Hy vọng mọi người có một ngày làm việc hiệu quả! 💪",
                "☀️ **Good morning!** Hãy bắt đầu ngày mới với tinh thần tích cực nào! ✨",
                "🌄 **Chúc cả nhà buổi sáng an lành!** Đừng quên ăn sáng đầy đủ nhé! 🍳",
                "🌤️ **Buổi sáng vui vẻ!** Hôm nay sẽ là một ngày tuyệt vời! 🎉"
            ]
            
            message = random.choice(morning_messages)
            
            embed = discord.Embed(
                title="🌅 CHÀO BUỔI SÁNG - 08:00",
                description=message,
                color=discord.Color.gold()
            )
            
            embed.add_field(
                name="📅 Hôm nay là",
                value=f"<t:{int(time.time())}:D>",
                inline=True
            )
            
            embed.add_field(
                name="⏰ Bây giờ là",
                value=f"<t:{int(time.time())}:t>",
                inline=True
            )
            
            tips = [
                "💡 **Mẹo:** Uống một ly nước ấm để khởi động ngày mới!",
                "💡 **Mẹo:** Lên kế hoạch công việc trong ngày để hiệu quả hơn!",
                "💡 **Mẹo:** Tập thể dục nhẹ nhàng để cơ thể tỉnh táo!",
                "💡 **Mẹo:** Nghe nhạc tích cực để có tâm trạng tốt!",
                "💡 **Mẹo:** Ăn sáng đầy đủ dinh dưỡng!"
            ]
            
            embed.add_field(
                name="🌟 Lời khuyên buổi sáng",
                value=random.choice(tips),
                inline=False
            )
            
            embed.set_footer(text="Chúc bạn một ngày tuyệt vời!")
            
            channel = self.bot.get_channel(SCHEDULE_CHANNEL_ID)
            if channel:
                await channel.send(embed=embed)
                self.logger.log_action("✅ Đã gửi tin nhắn chào buổi sáng lúc 08:00")
            else:
                print(f"❌ Không tìm thấy kênh với ID: {SCHEDULE_CHANNEL_ID}")
                
        except Exception as e:
            self.logger.log_action(f"❌ Lỗi khi gửi tin nhắn buổi sáng: {e}")

    async def send_lunch_message(self):
        """Nhắc ăn trưa lúc 12:00"""
        try:
            lunch_messages = [
                "🍱 **Đến giờ ăn trưa rồi cả nhà ơi!** Nhớ ăn uống đủ chất nhé!",
                "🥗 **Trưa nay ăn gì nhỉ?** Đừng bỏ bữa trưa quan trọng nhé!",
                "🍜 **Giờ ăn trưa!** Nghỉ ngơi một chút để nạp năng lượng!",
                "🥘 **Bon appétit!** Chúc mọi người có bữa trưa ngon miệng!",
                "🍽️ **Ăn trưa thôi nào!** Nhớ ăn chậm nhai kỹ nhé!"
            ]
            
            message = random.choice(lunch_messages)
            
            embed = discord.Embed(
                title="🍽️ GIỜ ĂN TRƯA - 12:00",
                description=message,
                color=discord.Color.orange()
            )
            
            embed.add_field(
                name="⏰ Thời gian nghỉ ngơi",
                value="Hãy dành ít nhất 30 phút để thư giãn!",
                inline=False
            )
            
            channel = self.bot.get_channel(SCHEDULE_CHANNEL_ID)
            if channel:
                await channel.send(embed=embed)
                self.logger.log_action("✅ Đã gửi tin nhắn nhắc ăn trưa lúc 12:00")
            else:
                print(f"❌ Không tìm thấy kênh với ID: {SCHEDULE_CHANNEL_ID}")
                
        except Exception as e:
            self.logger.log_action(f"❌ Lỗi khi gửi tin nhắn ăn trưa: {e}")

    async def send_evening_message(self):
        """Tin nhắn chiều tà lúc 17:30"""
        try:
            evening_messages = [
                "🌇 **Chiều muộn rồi đấy!** Sắp kết thúc một ngày làm việc rồi!",
                "🌆 **Buổi chiều tốt lành!** Cố gắng hoàn thành nốt công việc cuối ngày nhé!",
                "🏙️ **Xế chiều rồi!** Đừng quên nghỉ ngơi và thư giãn!",
                "🌃 **Chiều tà an lành!** Chuẩn bị kết thúc một ngày làm việc hiệu quả!",
                "🌄 **Hoàng hôn sắp xuống!** Nhìn lại những gì đã đạt được hôm nay nào!"
            ]
            
            message = random.choice(evening_messages)
            
            embed = discord.Embed(
                title="🌇 CHIỀU TÀ - 17:30",
                description=message,
                color=discord.Color.orange()
            )
            
            embed.add_field(
                name="📊 Hoàn thành ngày làm việc",
                value="Hãy tự hào về những gì bạn đã làm hôm nay!",
                inline=False
            )
            
            channel = self.bot.get_channel(SCHEDULE_CHANNEL_ID)
            if channel:
                await channel.send(embed=embed)
                self.logger.log_action("✅ Đã gửi tin nhắn buổi chiều lúc 17:30")
            else:
                print(f"❌ Không tìm thấy kênh với ID: {SCHEDULE_CHANNEL_ID}")
                
        except Exception as e:
            self.logger.log_action(f"❌ Lỗi khi gửi tin nhắn buổi chiều: {e}")

    async def send_night_activity_message(self):
        """Nhắc nhở hoạt động buổi tối lúc 20:00"""
        try:
            activities = [
                "🎮 **Tối rồi!** Có ai online game không nào?",
                "📺 **Buổi tối vui vẻ!** Xem phim gì hay tối nay?",
                "🎵 **Âm nhạc buổi tối!** Cùng nghe nhạc thư giãn nào!",
                "📚 **Tối nay đọc sách?** Hay học thêm điều gì mới?",
                "💬 **Trò chuyện tối!** Có ai muốn tâm sự không?"
            ]
            
            message = random.choice(activities)
            
            embed = discord.Embed(
                title="🌃 BUỔI TỐI - 20:00",
                description=message,
                color=discord.Color.blurple()
            )
            
            embed.add_field(
                name="⏳ Còn 2 tiếng nữa là đến giờ ngủ",
                value="Hãy tận hưởng buổi tối thật trọn vẹn!",
                inline=False
            )
            
            channel = self.bot.get_channel(SCHEDULE_CHANNEL_ID)
            if channel:
                await channel.send(embed=embed)
                self.logger.log_action("✅ Đã gửi tin nhắn nhắc buổi tối lúc 20:00")
            else:
                print(f"❌ Không tìm thấy kênh với ID: {SCHEDULE_CHANNEL_ID}")
                
        except Exception as e:
            self.logger.log_action(f"❌ Lỗi khi gửi tin nhắn buổi tối: {e}")

    async def send_good_night_message(self):
        """Tin nhắn chúc ngủ ngon lúc 22:00"""
        try:
            night_messages = [
                "🌙 **Chúc cả nhà ngủ ngon!** Đừng thức khuya quá nhé! 😴",
                "✨ **Good night!** Ngủ thật ngon và mơ những giấc mơ đẹp! 💫",
                "🌌 **Đêm đã khuya!** Hãy tắt máy và nghỉ ngơi thôi nào! 🛌",
                "🌠 **Chúc ngủ ngon!** Mai lại là một ngày mới tràn đầy hi vọng! 🌅",
                "💤 **Đến giờ đi ngủ rồi!** Nhớ thư giãn và tắt hết thiết bị điện tử! 📴"
            ]
            
            message = random.choice(night_messages)
            
            embed = discord.Embed(
                title="🌙 CHÚC NGỦ NGON - 22:00",
                description=message,
                color=discord.Color.dark_purple()
            )
            
            sleep_tips = [
                "💡 **Mẹo:** Tắt các thiết bị điện tử 30 phút trước khi ngủ",
                "💡 **Mẹo:** Đọc sách giúp thư giãn và dễ ngủ hơn",
                "💡 **Mẹo:** Nghe nhạc nhẹ hoặc âm thanh thiên nhiên",
                "💡 **Mẹo:** Giữ phòng ngủ mát mẻ và thoáng khí",
                "💡 **Mẹo:** Uống một ly sữa ấm trước khi ngủ"
            ]
            
            embed.add_field(
                name="🌟 Mẹo ngủ ngon",
                value=random.choice(sleep_tips),
                inline=False
            )
            
            embed.add_field(
                name="📅 Ngày mai",
                value="Hẹn gặp lại vào buổi sáng! 🌅",
                inline=True
            )
            
            embed.set_footer(text="Sweet dreams! 💫")
            
            channel = self.bot.get_channel(SCHEDULE_CHANNEL_ID)
            if channel:
                await channel.send(embed=embed)
                self.logger.log_action("✅ Đã gửi tin nhắn chúc ngủ ngon lúc 22:00")
            else:
                print(f"❌ Không tìm thấy kênh với ID: {SCHEDULE_CHANNEL_ID}")
                
        except Exception as e:
            self.logger.log_action(f"❌ Lỗi khi gửi tin nhắn chúc ngủ ngon: {e}")

    @commands.Cog.listener()
    async def on_ready(self):
        """Khởi động scheduled messages khi bot ready"""
        if not self.scheduled_messages.is_running():
            self.scheduled_messages.start()
            print("✅ Đã khởi động hệ thống tin nhắn định kỳ")

    @commands.command(name="toggleschedule")
    @commands.is_owner()
    async def toggle_schedule(self, ctx):
        """Bật/tắt lịch trình tin nhắn định kỳ"""
        if self.scheduled_messages.is_running():
            self.scheduled_messages.stop()
            status = "❌ Đã dừng"
        else:
            self.scheduled_messages.start()
            status = "✅ Đã bật"
        
        embed = discord.Embed(
            title="🔧 THAY ĐỔI LỊCH TRÌNH",
            description=f"{status} lịch trình tin nhắn định kỳ",
            color=discord.Color.green() if self.scheduled_messages.is_running() else discord.Color.red()
        )
        
        embed.add_field(
            name="📌 Kênh đích",
            value=f"<#{SCHEDULE_CHANNEL_ID}>",
            inline=True
        )
        
        await ctx.send(embed=embed)

    @commands.command(name="scheduleinfo")
    async def schedule_info(self, ctx):
        """Hiển thị thông tin lịch trình tin nhắn định kỳ"""
        embed = discord.Embed(
            title="⏰ LỊCH TRÌNH TIN NHẮN ĐỊNH KỲ",
            description=f"Tin nhắn sẽ được gửi vào kênh <#{SCHEDULE_CHANNEL_ID}>",
            color=discord.Color.blue()
        )
        
        schedules = [
            ("🌅 Chào buổi sáng", "8:00 AM", self.scheduled_messages.is_running()),
            ("🍽️ Nhắc ăn trưa", "12:00 PM", self.scheduled_messages.is_running()),
            ("🌇 Buổi chiều", "5:30 PM", self.scheduled_messages.is_running()),
            ("🌃 Hoạt động tối", "8:00 PM", self.scheduled_messages.is_running()),
            ("🌙 Chúc ngủ ngon", "10:00 PM", self.scheduled_messages.is_running())
        ]
        
        for name, time_str, status in schedules:
            status_text = "✅ Đang chạy" if status else "❌ Dừng"
            embed.add_field(
                name=f"{name} - {time_str}",
                value=status_text,
                inline=False
            )
        
        await ctx.send(embed=embed)

async def setup(bot):
    await bot.add_cog(Schedule(bot))