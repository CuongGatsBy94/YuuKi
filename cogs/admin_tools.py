# -*- coding: utf-8 -*-
# @Author: Your name
# @Date:   2025-10-10 22:52:01
# @Last Modified by:   Your name
# @Last Modified time: 2025-10-14 00:28:09
import os
import time
import platform
import psutil
import subprocess
import webbrowser
import discord
from discord.ext import commands
from utils.config import ADMIN_IDS
from utils.logger import Logger
import asyncio


def is_admin(ctx):
    return ctx.author.id in ADMIN_IDS


class AdminTools(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        self.logger = Logger(bot)
        # Log that the cog was loaded
        try:
            self.logger.log_action("AdminTools cog loaded")
        except Exception:
            print("AdminTools cog loaded")

    @commands.command(name="openapp")
    @commands.check(is_admin)
    async def open_app(self, ctx, *, app_info: str):
        """Mở ứng dụng - #openapp <tên_ứng_dụng>"""
        try:
            processing_msg = await ctx.send("🔄 Đang xử lý yêu cầu mở ứng dụng...")

            APPS = {
                "chrome": {"windows": r"C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe", "linux": "google-chrome", "mac": "open -a 'Google Chrome'"},
                "firefox": {"windows": r"C:\\Program Files\\Mozilla Firefox\\firefox.exe", "linux": "firefox", "mac": "open -a Firefox"},
                "pubg": {"windows": "steam://rungameid/578080", "linux": "steam steam://rungameid/578080", "mac": "open steam://rungameid/578080"},
                "steam": {"windows": r"C:\\Program Files (x86)\\Steam\\steam.exe", "linux": "steam", "mac": "open -a Steam"},
                "valorant": {"windows": r"C:\\Riot Games\\Riot Client\\RiotClientServices.exe", "linux": "not_supported", "mac": "not_supported"},
                "lol": {"windows": r"C:\\Riot Games\\League of Legends\\LeagueClient.exe", "linux": "not_supported", "mac": "not_supported"},
                "minecraft": {"windows": os.path.expanduser(r"~\\AppData\\Roaming\\.minecraft\\TLauncher.exe"), "linux": "minecraft-launcher", "mac": "open -a 'Minecraft'"},
                "notepad": {"windows": "notepad.exe", "linux": "gedit", "mac": "open -a TextEdit"},
                "word": {"windows": "winword.exe", "linux": "libreoffice --writer", "mac": "open -a 'Microsoft Word'"},
                "excel": {"windows": "excel.exe", "linux": "libreoffice --calc", "mac": "open -a 'Microsoft Excel'"},
                "calculator": {"windows": "calc.exe", "linux": "gnome-calculator", "mac": "open -a Calculator"},
                "paint": {"windows": "mspaint.exe", "linux": "kolourpaint", "mac": "open -a Paint"},
                "fileexplorer": {"windows": "explorer.exe", "linux": "nautilus", "mac": "open -a Finder"},
                "taskmanager": {"windows": "taskmgr.exe", "linux": "gnome-system-monitor", "mac": "open -a 'Activity Monitor'"},
                "cmd": {"windows": "cmd.exe", "linux": "gnome-terminal", "mac": "open -a Terminal"},
                "discord": {"windows": "discord.exe", "linux": "discord", "mac": "open -a Discord"},
                "spotify": {"windows": "spotify.exe", "linux": "spotify", "mac": "open -a Spotify"},
                "teams": {"windows": "teams.exe", "linux": "teams", "mac": "open -a 'Microsoft Teams'"}
            }

            system = platform.system().lower()
            app_key = app_info.lower().strip()
            await processing_msg.edit(content=f"🔍 Đang tìm ứng dụng: **{app_info}**...")

            # Direct path
            if os.path.exists(app_info):
                await processing_msg.edit(content="🔄 Đang mở ứng dụng từ đường dẫn trực tiếp...")
                try:
                    if system == "windows":
                        os.startfile(app_info)
                    else:
                        subprocess.Popen([app_info], shell=True)
                    embed = discord.Embed(title="✅ ĐÃ MỞ ỨNG DỤNG", description="Đã mở ứng dụng từ đường dẫn trực tiếp", color=discord.Color.green())
                    embed.add_field(name="📁 Đường dẫn", value=f"`{app_info}`", inline=False)
                    await processing_msg.edit(content=None, embed=embed)
                    self.logger.log_action(f"Admin {ctx.author} đã mở ứng dụng từ đường dẫn: {app_info}")
                    return
                except Exception as e:
                    await processing_msg.edit(content=f"❌ Không thể mở từ đường dẫn: {str(e)}")
                    return

            # Known apps
            if app_key in APPS:
                app_config = APPS[app_key]
                if system in app_config:
                    command = app_config[system]
                    if command == "not_supported":
                        await processing_msg.edit(content=f"❌ **{app_key.capitalize()}** không được hỗ trợ trên hệ điều hành **{system}**")
                        return
                    await processing_msg.edit(content=f"🔄 Đang mở **{app_key.capitalize()}**...")
                    try:
                        if command.startswith("steam://"):
                            if system == "windows":
                                os.system(f'start "" "{command}"')
                            elif system == "linux":
                                subprocess.Popen(["xdg-open", command])
                            elif system == "darwin":
                                subprocess.Popen(["open", command])
                        else:
                            if system == "windows":
                                if " " in command and not command.startswith('"'):
                                    command = f'"{command}"'
                                subprocess.Popen(command, shell=True)
                            else:
                                subprocess.Popen(command.split() if " " in command else [command], shell=True)

                        await asyncio.sleep(2)
                        app_running = False
                        for proc in psutil.process_iter(['name']):
                            try:
                                if proc.info.get('name') and app_key in proc.info['name'].lower():
                                    app_running = True
                                    break
                            except (psutil.NoSuchProcess, psutil.AccessDenied):
                                pass

                        embed = discord.Embed(title="✅ ĐÃ MỞ ỨNG DỤNG", description=f"Đã gửi lệnh mở **{app_key.capitalize()}**", color=discord.Color.green())
                        embed.add_field(name="🎮 Ứng dụng", value=app_key.capitalize(), inline=True)
                        embed.add_field(name="💻 Hệ điều hành", value=system.capitalize(), inline=True)
                        embed.add_field(name="⚙️ Phương thức", value="Steam URI" if command.startswith("steam://") else "Trực tiếp", inline=True)
                        if not app_running and not command.startswith("steam://"):
                            embed.add_field(name="⚠️ Lưu ý", value="Ứng dụng có thể chưa khởi chạy. Kiểm tra task manager.", inline=False)
                        await processing_msg.edit(content=None, embed=embed)
                        self.logger.log_action(f"Admin {ctx.author} đã mở ứng dụng: {app_key}")
                    except Exception as e:
                        error_embed = discord.Embed(title="❌ LỖI KHI MỞ ỨNG DỤNG", description=f"Không thể mở **{app_key}**", color=discord.Color.red())
                        error_embed.add_field(name="Chi tiết lỗi", value=str(e), inline=False)
                        await processing_msg.edit(content=None, embed=error_embed)
                else:
                    await processing_msg.edit(content=f"❌ Ứng dụng **{app_key}** không khả dụng trên hệ điều hành **{system}**")
            else:
                # Try as command
                await processing_msg.edit(content=f"🔄 Đang thử mở **{app_info}**...")
                try:
                    if system == "windows":
                        subprocess.Popen(f'start "" "{app_info}"', shell=True)
                    else:
                        subprocess.Popen(app_info.split() if " " in app_info else [app_info], shell=True)
                    await asyncio.sleep(2)
                    embed = discord.Embed(title="⚠️ ĐÃ THỬ MỞ ỨNG DỤNG", description=f"Đã thử mở **{app_info}**", color=discord.Color.orange())
                    embed.add_field(name="💡 Lưu ý", value="Ứng dụng có thể không tồn tại hoặc cần được cài đặt", inline=False)
                    await processing_msg.edit(content=None, embed=embed)
                    self.logger.log_action(f"Admin {ctx.author} đã thử mở ứng dụng: {app_info}")
                except Exception as e:
                    await processing_msg.edit(content=f"❌ Không thể mở **{app_info}**: {str(e)}")

        except Exception as e:
            await ctx.send(f"❌ Lỗi khi mở ứng dụng: {str(e)}")

    @commands.command(name="screenshot")
    @commands.check(is_admin)
    async def take_screenshot(self, ctx):
        """Chụp ảnh màn hình - #screenshot"""
        try:
            processing_msg = await ctx.send("📸 Đang chụp màn hình...")
            try:
                import pyautogui
            except ImportError:
                await processing_msg.edit(content="❌ Thư viện pyautogui chưa được cài đặt!\nChạy: `pip install pyautogui`")
                return

            screenshots_folder = "screenshots"
            if not os.path.exists(screenshots_folder):
                os.makedirs(screenshots_folder)

            timestamp = int(time.time())
            filename = f"screenshot_{timestamp}.png"
            filepath = os.path.join(screenshots_folder, filename)

            try:
                screenshot = pyautogui.screenshot()
                screenshot.save(filepath)
                file_size = os.path.getsize(filepath) / 1024  # KB
                if file_size > 8000:
                    from PIL import Image
                    img = Image.open(filepath)
                    img.save(filepath, optimize=True, quality=85)

                with open(filepath, 'rb') as f:
                    file = discord.File(f, filename=filename)
                    embed = discord.Embed(title="📸 ẢNH CHỤP MÀN HÌNH", description=f"Chụp lúc <t:{timestamp}:F>", color=discord.Color.blue())
                    embed.add_field(name="📊 Thông tin", value=f"• Kích thước: {os.path.getsize(filepath) / 1024:.1f} KB\n• Độ phân giải: {screenshot.width}×{screenshot.height}", inline=True)
                    embed.add_field(name="💻 Màn hình", value=f"• Độ phân giải màn: {pyautogui.size().width}×{pyautogui.size().height}", inline=True)
                    embed.set_footer(text=f"Yêu cầu bởi {ctx.author.display_name}")
                    await ctx.send(file=file, embed=embed)

                try:
                    os.remove(filepath)
                except Exception:
                    pass

                await processing_msg.delete()
                self.logger.log_action(f"Admin {ctx.author} đã chụp màn hình")
            except Exception as e:
                await processing_msg.edit(content=f"❌ Lỗi khi chụp màn hình: {str(e)}")
        except Exception as e:
            await ctx.send(f"❌ Lỗi hệ thống: {str(e)}")

    @commands.command(name="applist")
    @commands.check(is_admin)
    async def show_app_list(self, ctx):
        """Hiển thị danh sách ứng dụng có thể mở"""
        try:
            categories = {
                "🎮 GAME": ["pubg", "steam", "valorant", "lol", "minecraft"],
                "🌐 TRÌNH DUYỆT": ["chrome", "firefox"],
                "📝 VĂN PHÒNG": ["notepad", "word", "excel"],
                "🛠️ HỆ THỐNG": ["calculator", "paint", "fileexplorer", "taskmanager", "cmd"],
                "💬 ỨNG DỤNG KHÁC": ["discord", "spotify", "teams"]
            }
            embed = discord.Embed(title="📱 DANH SÁCH ỨNG DỤNG CÓ THỂ MỞ", description="Sử dụng `#openapp <tên_ứng_dụng>` để mở ứng dụng\n\n**Ví dụ:** `#openapp pubg`", color=discord.Color.blue())
            for category, apps in categories.items():
                app_list = ", ".join([f"`{app}`" for app in apps])
                embed.add_field(name=category, value=app_list, inline=False)

            embed.add_field(name="💡 MẸO SỬ DỤNG", value="""• **PUBG:** Mở thông qua Steam\n• **Game:** Cần cài đặt Steam/Epic Games\n• **Ứng dụng:** Cần được cài đặt trên máy\n• **Đường dẫn:** Có thể dùng đường dẫn trực tiếp""", inline=False)
            await ctx.send(embed=embed)
        except Exception as e:
            await ctx.send(f"❌ Lỗi khi hiển thị danh sách: {str(e)}")

    @commands.command(name="shutdown")
    @commands.check(is_admin)
    async def shutdown(self, ctx, action: str = None):
        """Tắt máy tính

        Dùng: `#shutdown` để tắt máy (chỉ khi ADMIN_SHUTDOWN_ENABLED=1),
        hoặc `#shutdown enable` / `#shutdown disable` để bật/tắt chế độ an toàn (admin only).
        """
        try:
            # allow admin to enable/disable safe shutdown via command
            if action:
                arg = action.lower().strip()
                if arg in ("enable", "on", "1", "true"):
                    os.environ['ADMIN_SHUTDOWN_ENABLED'] = '1'
                    await ctx.send("✅ Đã bật chế độ shutdown. Lệnh `#shutdown` sẽ thực hiện tắt máy.")
                    self.logger.log_action(f"Admin {ctx.author} bật chế độ shutdown via command")
                    return
                elif arg in ("disable", "off", "0", "false"):
                    os.environ['ADMIN_SHUTDOWN_ENABLED'] = '0'
                    await ctx.send("⛔ Đã tắt chế độ shutdown. Lệnh `#shutdown` sẽ ở chế độ an toàn.")
                    self.logger.log_action(f"Admin {ctx.author} tắt chế độ shutdown via command")
                    return
                else:
                    await ctx.send("❌ Tham số không hợp lệ. Dùng `#shutdown enable` hoặc `#shutdown disable`.")
                    return

            system = platform.system().lower()
            embed = discord.Embed(title="🔄 ĐANG TẮT MÁY", description="Máy tính sẽ tắt sau 5 giây...", color=discord.Color.orange())
            embed.add_field(name="⚠️ CẢNH BÁO QUAN TRỌNG", value="""• LƯU TẤT CẢ CÔNG VIỆC ĐANG LÀM\n• ĐÓNG TẤT CẢ ỨNG DỤNG\n• QUÁ TRÌNH NÀY KHÔNG THỂ HOÀN TÁC""", inline=False)
            embed.add_field(name="💻 THÔNG TIN HỆ THỐNG", value=f"Hệ điều hành: {system.upper()}", inline=True)
            embed.set_footer(text="Lệnh được thực hiện bởi quản trị viên")
            warning_msg = await ctx.send(embed=embed)
            for i in range(5, 0, -1):
                embed.set_field_at(0, name="⚠️ CẢNH BÁO QUAN TRỌNG", value=f"**MÁY TÍNH SẼ TẮT SAU {i} GIÂY**\n• Lưu tất cả công việc\n• Đóng ứng dụng\n• Không thể hoàn tác")
                await warning_msg.edit(embed=embed)
                await asyncio.sleep(1)
            # Safe shutdown: only perform real shutdown if ADMIN_SHUTDOWN_ENABLED env var is truthy
            safe_flag = os.getenv('ADMIN_SHUTDOWN_ENABLED', '0').lower() in ('1', 'true', 'yes', 'on')
            if not safe_flag:
                await ctx.send("⚠️ Safe mode: Shutdown disabled by environment. Set ADMIN_SHUTDOWN_ENABLED=1 to enable real shutdown.")
                self.logger.log_action(f"Admin {ctx.author} attempted shutdown but safe mode is enabled")
                return

            if system == "windows":
                os.system("shutdown /s /t 0")
            elif system == "linux":
                os.system("shutdown -h now")
            elif system == "darwin":
                os.system("sudo shutdown -h now")
            else:
                await ctx.send("❌ Hệ điều hành không được hỗ trợ!")
                return

            self.logger.log_action(f"Admin {ctx.author} đã tắt máy tính")
        except Exception as e:
            await ctx.send(f"❌ Lỗi khi tắt máy: {str(e)}")

    @commands.command(name="systeminfo")
    @commands.check(is_admin)
    async def system_info(self, ctx):
        """Hiển thị thông tin hệ thống - #systeminfo"""
        try:
            processing_msg = await ctx.send("🔍 Đang thu thập thông tin hệ thống...")
            # collect system info
            system = platform.system()
            release = platform.release()
            version = platform.version()
            architecture = platform.architecture()[0]
            processor = platform.processor() or "Không xác định"
            machine = platform.machine()

            cpu_percent = psutil.cpu_percent(interval=1)
            cpu_cores = psutil.cpu_count(logical=False)
            cpu_threads = psutil.cpu_count(logical=True)
            cpu_freq = psutil.cpu_freq()
            cpu_freq_current = cpu_freq.current if cpu_freq else None

            memory = psutil.virtual_memory()
            ram_total = memory.total / (1024 ** 3)
            ram_used = memory.used / (1024 ** 3)
            ram_available = memory.available / (1024 ** 3)
            ram_percent = memory.percent

            try:
                disk = psutil.disk_usage(os.path.abspath(os.sep))
            except Exception:
                disk = psutil.disk_usage('.')
            disk_total = disk.total / (1024 ** 3)
            disk_used = disk.used / (1024 ** 3)
            disk_free = disk.free / (1024 ** 3)
            disk_percent = disk.percent

            boot_time = psutil.boot_time()
            boot_time_str = f"<t:{int(boot_time)}:F> (<t:{int(boot_time)}:R>)"

            net_io = psutil.net_io_counters()
            bytes_sent = net_io.bytes_sent / (1024 ** 2)
            bytes_recv = net_io.bytes_recv / (1024 ** 2)

            embed = discord.Embed(title="💻 THÔNG TIN HỆ THỐNG", color=discord.Color.blue(), timestamp=ctx.message.created_at)
            embed.add_field(name="🖥️ HỆ ĐIỀU HÀNH", value=f"**HĐH:** {system} {release}\n**Phiên bản:** {version}\n**Kiến trúc:** {architecture}\n**Máy:** {machine}", inline=False)

            cpu_info = f"**Sử dụng:** {cpu_percent}%\n"
            if cpu_cores:
                cpu_info += f"**Nhân vật lý:** {cpu_cores}\n"
            if cpu_threads:
                cpu_info += f"**Luồng:** {cpu_threads}\n"
            if cpu_freq_current:
                cpu_info += f"**Tần số:** {cpu_freq_current:.0f} MHz\n"
            cpu_info += f"**Bộ xử lý:** {processor}"
            embed.add_field(name="⚡ CPU", value=cpu_info, inline=True)

            ram_info = f"**Sử dụng:** {ram_percent}%\n**Đã dùng:** {ram_used:.1f} GB\n**Khả dụng:** {ram_available:.1f} GB\n**Tổng:** {ram_total:.1f} GB"
            embed.add_field(name="💾 RAM", value=ram_info, inline=True)

            disk_info = f"**Sử dụng:** {disk_percent}%\n**Đã dùng:** {disk_used:.1f} GB\n**Trống:** {disk_free:.1f} GB\n**Tổng:** {disk_total:.1f} GB"
            embed.add_field(name="💿 DISK", value=disk_info, inline=True)

            other_info = f"**Boot time:** {boot_time_str}\n**Network gửi:** {bytes_sent:.1f} MB\n**Network nhận:** {bytes_recv:.1f} MB"
            embed.add_field(name="📊 KHÁC", value=other_info, inline=False)

            def create_progress_bar(percentage, length=10):
                filled = int(length * percentage / 100)
                return "█" * filled + "░" * (length - filled)

            embed.add_field(name="📈 BIỂU ĐỒ SỬ DỤNG", value=f"**CPU:** {create_progress_bar(cpu_percent)} {cpu_percent}%\n**RAM:** {create_progress_bar(ram_percent)} {ram_percent}%\n**DISK:** {create_progress_bar(disk_percent)} {disk_percent}%", inline=False)
            embed.set_footer(text=f"Yêu cầu bởi {ctx.author.display_name}")

            await processing_msg.edit(content=None, embed=embed)
            self.logger.log_action(f"Admin {ctx.author} đã xem thông tin hệ thống")
        except ImportError as e:
            await ctx.send(f"❌ Thiếu thư viện: {str(e)}\nChạy: `pip install psutil`")
        except Exception as e:
            await ctx.send(f"❌ Lỗi khi lấy thông tin hệ thống: {str(e)}")


async def setup(bot):
    await bot.add_cog(AdminTools(bot))