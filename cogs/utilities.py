# -*- coding: utf-8 -*-
# @Author: Your name
# @Date:   2025-10-10 23:13:05
# @Last Modified by:   Your name
# @Last Modified time: 2025-10-16 21:45:09

import discord
from discord.ext import commands
from utils.config import ADMIN_IDS
from utils.logger import Logger

class Utilities(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        self.logger = Logger(bot)

    def is_admin(self, ctx):
        return ctx.author.id in ADMIN_IDS

    @commands.command(name="menu")
    async def show_menu(self, ctx):
        """Hiển thị menu lệnh"""
        # Danh sách lệnh đã được cập nhật với tất cả lệnh mới
        commands_list_1 = [
            "🔻 #shutdown ➡️ Tắt máy (Chỉ admin)",
            "🔻 #restart ➡️ Khởi động lại máy (Chỉ admin)",
            "🔻 #sleep ➡️ Đưa máy vào chế độ ngủ (Chỉ admin)",
            "🔻 #screenshot ➡️ Chụp ảnh màn hình (Chỉ admin)",
            "🔻 #systeminfo ➡️ Thông tin hệ thống (Chỉ admin)",
            "🔻 #openapp <tên_ứng_dụng> ➡️ Mở ứng dụng (Chỉ admin)",
            "🔻 #applist ➡️ Danh sách ứng dụng có thể mở (Chỉ admin)",
            "🔻 #addmoney @user <số_tiền> ➡️ Thêm tiền cho thành viên (Chỉ admin)",
            "🔻 #resetstats ➡️ Reset toàn bộ thống kê (Chỉ admin)",
            "🔻 #play <tên bài hát hoặc link> ➡️ Phát nhạc từ YouTube",
            "🔻 #queue ➡️ Hiển thị danh sách phát",
            "🔻 #nowplaying ➡️ Bài hát đang phát",
            "🔻 #pause ➡️ Tạm dừng nhạc",
            "🔻 #resume ➡️ Tiếp tục phát nhạc",
            "🔻 #skip ➡️ Bỏ qua bài hiện tại",
            "🔻 #stop ➡️ Dừng phát nhạc",
            "🔻 #volume <0-100> ➡️ Điều chỉnh âm lượng",
            "🔻 #clearqueue ➡️ Xóa toàn bộ hàng chờ",
            "🔻 #shuffle ➡️ Xáo trộn hàng chờ",
            "🔻 #addshopitem <mã> <giá> <loại> <tên|mô_tả> ➡️ Thêm vật phẩm vào shop (Chỉ admin)",
            "🔻 #editshopitem <mã> <tên|giá|mô_tả|loại> <giá_trị> ➡️ Chỉnh sửa vật phẩm (Chỉ admin)",
            "🔻 #removeshopitem <mã> ➡️ Xóa vật phẩm khỏi shop (Chỉ admin)",
            "🔻 #shopinfo ➡️ Thông tin quản lý cửa hàng (Chỉ admin)",
        ]

        commands_list_2 = [
            "🔻 #setupvoicerooms ➡️ Thiết lập voice rooms (Chỉ admin)",
            "🔻 #renamevoice <tên> ➡️ Đổi tên voice room",
            "🔻 #voicelimit <số> ➡️ Giới hạn voice room",
            "🔻 #voiceinvite @user ➡️ Mời user vào voice room",
            "🔻 #lock ➡️ Khóa voice room",
            "🔻 #unlock ➡️ Mở khóa voice room",
            "🔻 #kickfromroom @user ➡️ Kick user khỏi phòng",
            "🔻 #announce [everyone/here] <tin_nhắn> ➡️ Gửi thông báo (Chỉ admin)",
        ]

        commands_list_3 = [
            "🔻 #setverify #kênh ➡️ Thiết lập xác nhận thành viên (Chỉ admin)",
            "🔻 #setverifyadvanced #kênh ➡️ Xác nhận nâng cao với CAPTCHA (Chỉ admin)",
            "🔻 #verify @user ➡️ Xác nhận thành viên thủ công",
            "🔻 #verifyinfo ➡️ Thông tin hệ thống xác nhận",
            "🔻 #resetverify @user ➡️ Reset xác nhận thành viên (Chỉ admin)",
            "🔻 #testverify ➡️ Kiểm tra hệ thống verification",
            "🔻 #debugverify ➡️ Debug hệ thống verification",
            "🔻 #warn @user [lý do] ➡️ Cảnh cáo thành viên (Chỉ admin)",
            "🔻 #warnings [@user] ➡️ Xem lịch sử cảnh cáo (Chỉ admin)",
            "🔻 #clearwarns @user ➡️ Xóa cảnh cáo của thành viên (Chỉ admin)",
            "🔻 #mute @user [thời gian] [lý do] ➡️ Tắt tiếng thành viên (Chỉ admin)",
            "🔻 #unmute @user ➡️ Bỏ tắt tiếng thành viên (Chỉ admin)",
            "🔻 #kick @user [lý do] ➡️ Đuổi thành viên (Chỉ admin)",
            "🔻 #ban @user [lý do] ➡️ Cấm thành viên (Chỉ admin)",
            "🔻 #purge [số lượng] ➡️ Xóa tin nhắn hàng loạt (Chỉ admin)",
        ]

        commands_list_4 = [
            "🔻 #reactionrole [message_id] [emoji] @role ➡️ Thiết lập reaction role (Chỉ admin)",
            "🔻 #reactionrole list ➡️ Danh sách reaction roles (Chỉ admin)",
            "🔻 #reactionrole remove [message_id] [emoji] ➡️ Xóa reaction role (Chỉ admin)",
            "🔻 #reactionrole clear [message_id] ➡️ Xóa tất cả reaction roles (Chỉ admin)",
            "🔻 #quickrole [tiêu đề] ➡️ Tạo nhanh reaction role menu (Chỉ admin)",
            "🔻 #rank [@user] ➡️ Hiển thị rank và thông tin level",
            "🔻 #leaderboard ➡️ Hiển thị bảng xếp hạng",
            "🔻 #serverstats ➡️ Thống kê chi tiết server",
            "🔻 #balance [@user] ➡️ Kiểm tra số dư",
            "🔻 #daily ➡️ Nhận thưởng hàng ngày",
            "🔻 #work ➡️ Làm việc kiếm tiền",
            "🔻 #crime ➡️ Thực hiện hành vi phạm tội (may rủi)",
            "🔻 #shop ➡️ Hiển thị cửa hàng",
            "🔻 #buy [mã_số] ➡️ Mua vật phẩm từ cửa hàng",
            "🔻 #inventory [@user] ➡️ Xem kho đồ",
            "🔻 #transfer @user [số_tiền] ➡️ Chuyển tiền cho người khác",
            "🔻 #scheduleinfo ➡️ Thông tin lịch trình",
            "🔻 #toggleschedule ➡️ Bật/tắt lịch trình (Chỉ admin)",
            "🔻 #botstatus ➡️ Trạng thái bot",
            "🔻 #info ➡️ Thông tin bot",
            "🔻 #menu ➡️ Hiển thị menu lệnh này",
        ]

        # Embed 1 - Lệnh hệ thống & âm nhạc
        embed1 = discord.Embed(
            title="📜 DANH SÁCH LỆNH (1/4)",
            description="**LỆNH HỆ THỐNG & ÂM NHẠC**\nDưới đây là các lệnh bạn có thể sử dụng:",
            color=discord.Color.green()
        )

        chunk_size = 6
        for i in range(0, len(commands_list_1), chunk_size):
            chunk = commands_list_1[i:i + chunk_size]
            field_name = "🎵 Lệnh âm nhạc & hệ thống"
            if i > 0:
                field_name = f"🎵 Lệnh âm nhạc & hệ thống (tiếp {i//chunk_size + 1})"
            
            embed1.add_field(
                name=field_name, 
                value="\n".join(chunk), 
                inline=False
            )

        await ctx.send(embed=embed1)

        # Embed 2 - Lệnh điều khiển & voice
        embed2 = discord.Embed(
            title="📜 DANH SÁCH LỆNH (2/4)",
            description="**LỆNH ĐIỀU KHIỂN & VOICE ROOMS**",
            color=discord.Color.blue()
        )

        for i in range(0, len(commands_list_2), chunk_size):
            chunk = commands_list_2[i:i + chunk_size]
            field_name = "🔊 Lệnh voice rooms & ứng dụng"
            if i > 0:
                field_name = f"🔊 Lệnh voice rooms & ứng dụng (tiếp {i//chunk_size + 1})"
            
            embed2.add_field(
                name=field_name, 
                value="\n".join(chunk), 
                inline=False
            )

        await ctx.send(embed=embed2)

        # Embed 3 - Lệnh xác nhận & moderation
        embed3 = discord.Embed(
            title="📜 DANH SÁCH LỆNH (3/4)",
            description="**LỆNH XÁC NHẬN & MODERATION**",
            color=discord.Color.purple()
        )

        for i in range(0, len(commands_list_3), chunk_size):
            chunk = commands_list_3[i:i + chunk_size]
            field_name = "🛡️ Lệnh xác nhận & quản lý"
            if i > 0:
                field_name = f"🛡️ Lệnh xác nhận & quản lý (tiếp {i//chunk_size + 1})"
            
            embed3.add_field(
                name=field_name, 
                value="\n".join(chunk), 
                inline=False
            )

        await ctx.send(embed=embed3)

        # Embed 4 - Lệnh mới & tiện ích
        embed4 = discord.Embed(
            title="📜 DANH SÁCH LỆNH (4/4)",
            description="**LỆNH MỚI & TIỆN ÍCH**",
            color=discord.Color.gold()
        )

        for i in range(0, len(commands_list_4), chunk_size):
            chunk = commands_list_4[i:i + chunk_size]
            field_name = "🎯 Lệnh mới & tiện ích"
            if i > 0:
                field_name = f"🎯 Lệnh mới & tiện ích (tiếp {i//chunk_size + 1})"
            
            embed4.add_field(
                name=field_name, 
                value="\n".join(chunk), 
                inline=False
            )

        # Thêm hướng dẫn sử dụng
        embed4.add_field(
            name="💡 HƯỚNG DẪN SỬ DỤNG",
            value=f"• Sử dụng `{ctx.prefix}menu` để xem lại danh sách này\n• (Chỉ admin) - Chỉ quản trị viên được sử dụng\n• <> - Tham số bắt buộc, [] - Tham số tùy chọn",
            inline=False
        )

        await ctx.send(embed=embed4)

    @commands.command(name="info")
    async def show_info(self, ctx):
        """Hiển thị thông tin chi tiết về bot"""
        embed = discord.Embed(
            title="🤖 BOT DISCORD ĐA NĂNG - TRỢ THỦ TOÀN DIỆN",
            description=(
                "Xin chào! Tôi là **Bot Discord đa năng** - giải pháp quản lý và giải trí toàn diện cho server của bạn!\n"
                "Được phát triển bởi **Đức**, tôi mang đến nhiều tính năng hữu ích giúp server của bạn hoạt động chuyên nghiệp hơn."
            ),
            color=discord.Color.blue()
        )
        
        # Phần tính năng chính - ĐÃ CẬP NHẬT
        features = [
            ("🎵 GIẢI TRÍ ÂM NHẠC", "Phát nhạc từ YouTube, quản lý playlist, điều chỉnh âm lượng và tạo không khí sôi động cho server"),
            ("🔊 VOICE ROOMS TỰ ĐỘNG", "Tự động tạo phòng voice + text channel, quản lý thành viên, đổi tên và giới hạn phòng"),
            ("🛡️ XÁC NHẬN THÀNH VIÊN", "Hệ thống xác nhận CAPTCHA, tự động cấp role, bảo vệ server khỏi bot và spam"),
            ("⏰ LỊCH TRÌNH THÔNG MINH", "Tin nhắn tự động theo giờ: chào buổi sáng, nhắc ăn trưa, chúc ngủ ngon"),
            ("🖥️ CÔNG CỤ QUẢN TRỊ", "Quản lý hệ thống, chụp màn hình, mở ứng dụng, thông tin hệ thống (dành cho admin)"),
            ("🏆 HỆ THỐNG LEVEL & STATS", "Level, EXP, xếp hạng, thống kê server và thành viên"),
            ("🛡️ CÔNG CỤ MODERATION", "Cảnh cáo, mute, kick, ban, xóa tin nhắn và quản lý thành viên"),
            ("🎭 REACTION ROLES", "Tự động cấp role qua reaction, quản lý role dễ dàng"),
            ("💰 ECONOMY SYSTEM", "Hệ thống tiền tệ, daily, work, shop, chuyển tiền và kho đồ")
        ]
        
        for name, value in features:
            embed.add_field(name=name, value=value, inline=False)
        
        # Thông số kỹ thuật - ĐÃ CẬP NHẬT
        import sys, platform
        tech_specs = (
            f"- Python {sys.version.split()[0]}\n"
            f"- Discord.py {discord.__version__}\n"
            f"- Hệ điều hành: {platform.platform()}\n"
            f"- Phiên bản bot: 3.0\n"
            f"- Tổng lệnh: {len([cmd for cmd in self.bot.commands])}\n"
            f"- Tính năng: Âm nhạc, Voice, Verification, Schedule, Admin Tools, Stats, Moderation, Economy, Reaction Roles"
        )
        embed.add_field(name="⚙️ THÔNG SỐ KỸ THUẬT", value=tech_specs, inline=False)
        
        # Thông tin liên hệ
        contact_info = (
            "🔹 Prefix hiện tại: `#`\n"
            "🔹 Sử dụng `#menu` để xem danh sách lệnh đầy đủ\n"
            "🔹 Hỗ trợ kỹ thuật: liên hệ quản trị viên server\n"
            "🔹 Cập nhật mới nhất: 10/2025"
        )
        embed.add_field(name="📞 LIÊN HỆ & HỖ TRỢ", value=contact_info, inline=False)
        
        # Footer với slogan
        embed.set_footer(text="Từ âm nhạc đến quản lý server - Tất cả trong một bot duy nhất!")
        
        await ctx.send(embed=embed)

    @commands.command(name="announce")
    @commands.check(lambda ctx: ctx.author.id in ADMIN_IDS)
    async def make_announcement(self, ctx, ping_type: str = "everyone", *, message: str):
        """Gửi thông báo đến toàn bộ server - #announce [everyone/here] <tin_nhắn>"""
        try:
            # Kiểm tra độ dài tin nhắn
            if len(message) > 1500:
                await ctx.send("❌ Tin nhắn thông báo quá dài! Tối đa 1500 ký tự.")
                return

            # Xác định loại ping
            ping_content = ""
            if ping_type.lower() == "everyone":
                ping_content = "@everyone 📢 **CÓ THÔNG BÁO QUAN TRỌNG!**"
            elif ping_type.lower() == "here":
                ping_content = "@here 📢 **CÓ THÔNG BÁO!**"
            else:
                # Nếu không chỉ định ping type, mặc định là everyone
                ping_content = "@everyone 📢 **CÓ THÔNG BÁO QUAN TRỌNG!**"
                message = f"{ping_type} {message}"  # Gộp lại nếu người dùng quên chỉ định

            # Tạo embed thông báo chuyên nghiệp
            embed = discord.Embed(
                title="📢 THÔNG BÁO CHÍNH THỨC",
                description=message,
                color=discord.Color.gold(),
                timestamp=ctx.message.created_at
            )
            
            # Thêm thông tin người gửi
            embed.set_author(
                name=f"Thông báo từ {ctx.author.display_name}", 
                icon_url=ctx.author.display_avatar.url
            )
            
            # Thêm các trường thông tin
            embed.add_field(
                name="⏰ Thời gian",
                value=f"<t:{int(ctx.message.created_at.timestamp())}:F>",
                inline=True
            )
            
            embed.add_field(
                name="👤 Người gửi", 
                value=ctx.author.mention,
                inline=True
            )
            
            embed.add_field(
                name="🔔 Mức độ",
                value="📍 Quan trọng" if ping_type.lower() == "everyone" else "📌 Thông báo",
                inline=True
            )
            
            embed.set_footer(
                text=f"{ctx.guild.name} • Hãy chú ý đọc kỹ thông báo!",
                icon_url=ctx.guild.icon.url if ctx.guild.icon else None
            )

            # Gửi thông báo
            try:
                announcement_message = await ctx.send(content=ping_content, embed=embed)
                
                # Thêm các reaction
                reactions = ["✅", "👀", "📌"]
                for reaction in reactions:
                    try:
                        await announcement_message.add_reaction(reaction)
                    except:
                        pass
                
                # Xóa tin nhắn lệnh gốc
                try:
                    await ctx.message.delete()
                except discord.Forbidden:
                    await ctx.send("⚠️ Không thể xóa tin nhắn lệnh (thiếu quyền)")
                
                # Log hành động
                self.logger.log_action(f"Admin {ctx.author} đã gửi thông báo {ping_type}: {message[:100]}...")
                
            except discord.Forbidden:
                await ctx.send("❌ Bot không có quyền gửi tin nhắn hoặc ping!")
            except Exception as e:
                await ctx.send(f"❌ Lỗi khi gửi thông báo: {str(e)}")
                
        except Exception as e:
            await ctx.send(f"❌ Lỗi hệ thống: {str(e)}")

    @commands.command(name="botstatus")
    async def show_bot_status(self, ctx):
        """Kiểm tra trạng thái bot"""
        try:
            embed = discord.Embed(
                title="🤖 Trạng thái Bot", 
                description="Thông tin về bot hiện tại", 
                color=discord.Color.blue()
            )
            
            # Thông tin cơ bản
            embed.add_field(name="📊 Ping", value=f"{round(self.bot.latency*1000)}ms", inline=True)
            embed.add_field(name="🕒 Uptime", value="Đang hoạt động", inline=True)
            embed.add_field(name="🔧 Prefix", value=f"`{ctx.prefix}`", inline=True)
            
            # Thông tin server
            embed.add_field(name="🌐 Server", value=f"{len(self.bot.guilds)} server", inline=True)
            embed.add_field(name="📝 Lệnh", value=f"{len([cmd for cmd in self.bot.commands])} lệnh", inline=True)
            
            # Thông tin voice
            if ctx.voice_client:
                embed.add_field(name="🔊 Voice", value=f"✅ {ctx.voice_client.channel.name}", inline=True)
                if ctx.voice_client.is_playing():
                    embed.add_field(name="🎵 Đang phát", value="✅ Có", inline=True)
                else:
                    embed.add_field(name="🎵 Đang phát", value="❌ Không", inline=True)
            else:
                embed.add_field(name="🔊 Voice", value="❌ Không kết nối", inline=True)
            
            await ctx.send(embed=embed)
            
        except Exception as e:
            await ctx.send(f"❌ Lỗi khi kiểm tra trạng thái: {str(e)}")

async def setup(bot):
    await bot.add_cog(Utilities(bot))