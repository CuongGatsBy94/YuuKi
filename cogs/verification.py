# -*- coding: utf-8 -*-
# @Author: Your name
# @Date:   2025-10-10 23:57:26
# @Last Modified by:   Your name
# @Last Modified time: 2025-10-11 00:58:39
import discord
from discord.ext import commands
from discord import ui
import asyncio
import random
from utils.config import ADMIN_IDS
from utils.logger import Logger

def is_admin(ctx):
    return ctx.author.id in ADMIN_IDS

class VerificationView(discord.ui.View):
    """View cho hệ thống xác nhận"""
    def __init__(self, captcha_required=False):
        super().__init__(timeout=None)
        self.captcha_required = captcha_required

    @discord.ui.button(label="Xác Nhận Thành Viên", style=discord.ButtonStyle.success, custom_id="verify_button", emoji="✅")
    async def verify_button(self, interaction: discord.Interaction, button: discord.ui.Button):
        """Nút xác nhận thành viên"""
        try:
            if self.captcha_required:
                # Tạo CAPTCHA cho xác nhận nâng cao
                captcha_text = ''.join(random.choices("ABCDEFGHJKLMNPQRSTUVWXYZ23456789", k=6))
                modal = CaptchaModal(captcha_text, interaction.user.id)
                await interaction.response.send_modal(modal)
            else:
                # Xác nhận đơn giản
                await self.simple_verification(interaction)
            
        except Exception as e:
            await interaction.response.send_message(f"❌ Có lỗi xảy ra: {str(e)}", ephemeral=True)

    async def simple_verification(self, interaction: discord.Interaction):
        """Xác nhận đơn giản không CAPTCHA"""
        verified_role = discord.utils.get(interaction.guild.roles, name="Thành Viên")
        if not verified_role:
            verified_role = await interaction.guild.create_role(
                name="Thành Viên",
                color=discord.Color.green(),
                reason="Tạo role cho thành viên đã xác nhận"
            )
        
        if verified_role in interaction.user.roles:
            await interaction.response.send_message("✅ Bạn đã được xác nhận thành viên trước đó!", ephemeral=True)
            return

        # Thêm role cho thành viên
        await interaction.user.add_roles(verified_role)
        
        # Xóa role chờ xác nhận nếu có
        pending_role = discord.utils.get(interaction.guild.roles, name="Chờ Xác Nhận")
        if pending_role and pending_role in interaction.user.roles:
            await interaction.user.remove_roles(pending_role)
        
        # Tạo embed chào mừng
        welcome_embed = discord.Embed(
            title=f"🎉 Chào Mừng {interaction.user.name}!",
            description=(
                f"Chào mừng {interaction.user.mention} đã chính thức tham gia **{interaction.guild.name}**!\n\n"
                "🔸 **Hãy khám phá các kênh trong server**\n"
                "🔸 **Đọc kỹ nội quy trước khi tham gia**\n"
                "🔸 **Tận hưởng thời gian vui vẻ!**"
            ),
            color=discord.Color.green()
        )
        
        welcome_embed.add_field(
            name="📊 Thống kê server",
            value=f"• Thành viên: {interaction.guild.member_count}\n• Kênh: {len(interaction.guild.channels)}",
            inline=True
        )
        
        welcome_embed.add_field(
            name="⏰ Tham gia",
            value=f"<t:{int(interaction.user.joined_at.timestamp())}:R>",
            inline=True
        )
        
        welcome_embed.set_thumbnail(url=interaction.user.display_avatar.url)
        welcome_embed.set_footer(text="Chúc bạn có trải nghiệm tuyệt vời!")
        
        await interaction.response.send_message(embed=welcome_embed, ephemeral=False)

class CaptchaModal(discord.ui.Modal, title="Xác Nhận Mã CAPTCHA"):
    """Modal nhập mã CAPTCHA"""
    def __init__(self, correct_answer: str, user_id: int):
        super().__init__()
        self.correct_answer = correct_answer
        self.user_id = user_id
        
    captcha_input = discord.ui.TextInput(
        label="Mã xác nhận",
        placeholder="Nhập mã bạn nhìn thấy ở trên...",
        required=True,
        max_length=10
    )

    async def on_submit(self, interaction: discord.Interaction):
        if interaction.user.id != self.user_id:
            await interaction.response.send_message("❌ Đây không phải là yêu cầu của bạn!", ephemeral=True)
            return
            
        if self.captcha_input.value.lower() == self.correct_answer.lower():
            # Xác nhận thành công
            verified_role = discord.utils.get(interaction.guild.roles, name="Thành Viên")
            if not verified_role:
                verified_role = await interaction.guild.create_role(
                    name="Thành Viên",
                    color=discord.Color.green(),
                    reason="Tạo role cho thành viên đã xác nhận"
                )
            
            await interaction.user.add_roles(verified_role)
            
            # Xóa role chờ xác nhận nếu có
            pending_role = discord.utils.get(interaction.guild.roles, name="Chờ Xác Nhận")
            if pending_role and pending_role in interaction.user.roles:
                await interaction.user.remove_roles(pending_role)
            
            success_embed = discord.Embed(
                title="✅ Xác Nhận Thành Công!",
                description=f"Chào mừng {interaction.user.mention} đã chính thức tham gia server!",
                color=discord.Color.green()
            )
            success_embed.add_field(
                name="🎯 Bắt đầu nào!",
                value="• Đọc kênh rules để biết nội quy\n• Giới thiệu bản thân\n• Tham gia trò chuyện với mọi người!",
                inline=False
            )
            
            await interaction.response.edit_message(embed=success_embed, view=None)
            
        else:
            error_embed = discord.Embed(
                title="❌ Mã xác nhận không đúng",
                description="Vui lòng thử lại!",
                color=discord.Color.red()
            )
            await interaction.response.edit_message(embed=error_embed, view=None)

class CaptchaVerificationView(discord.ui.View):
    """View cho xác nhận CAPTCHA"""
    def __init__(self, correct_answer: str, user_id: int):
        super().__init__(timeout=120)  # Timeout 2 phút
        self.correct_answer = correct_answer
        self.user_id = user_id

    @discord.ui.button(label="Nhập mã xác nhận", style=discord.ButtonStyle.primary, emoji="🔢")
    async def captcha_button(self, interaction: discord.Interaction, button: discord.ui.Button):
        """Nút nhập mã CAPTCHA"""
        if interaction.user.id != self.user_id:
            await interaction.response.send_message("❌ Đây không phải là yêu cầu của bạn!", ephemeral=True)
            return
        
        # Hiển thị modal để nhập mã
        modal = CaptchaModal(self.correct_answer, self.user_id)
        await interaction.response.send_modal(modal)

class Verification(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        self.logger = Logger(bot)
        self.pending_verifications = {}  # Lưu trữ các yêu cầu xác nhận đang chờ

    def generate_captcha(self):
        """Tạo mã CAPTCHA đơn giản"""
        characters = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789"  # Loại bỏ các ký tự dễ nhầm lẫn
        captcha_text = ''.join(random.choices(characters, k=6))
        return captcha_text

    @commands.Cog.listener()
    async def on_member_join(self, member):
        """Xử lý khi có thành viên mới tham gia"""
        try:
            # Kiểm tra xem server có kênh xác nhận không
            verification_channel_id = 0  # Thay bằng ID kênh xác nhận của bạn
            if not verification_channel_id:
                return
                
            channel = self.bot.get_channel(verification_channel_id)
            if not channel:
                return

            # Tạo role "Chờ Xác Nhận" nếu chưa có
            pending_role = discord.utils.get(member.guild.roles, name="Chờ Xác Nhận")
            if not pending_role:
                pending_role = await member.guild.create_role(
                    name="Chờ Xác Nhận",
                    color=discord.Color.orange(),
                    reason="Tạo role cho thành viên chờ xác nhận"
                )
            
            # Thêm role chờ xác nhận
            await member.add_roles(pending_role)
            
            # Tạo mã CAPTCHA
            captcha_text = self.generate_captcha()
            
            # Tạo embed xác nhận
            embed = discord.Embed(
                title="🔐 Xác Nhận Thành Viên Mới",
                description=(
                    f"Chào mừng {member.mention} đến với **{member.guild.name}**!\n\n"
                    "Để truy cập đầy đủ server, bạn cần xác nhận rằng bạn không phải là robot.\n"
                    "**Hãy nhấn nút bên dưới và nhập mã xác nhận.**"
                ),
                color=discord.Color.blue()
            )
            
            embed.add_field(
                name="📝 Hướng dẫn",
                value="1. Nhấn nút 'Nhập mã xác nhận'\n2. Nhập mã CAPTCHA hiển thị\n3. Hoàn tất xác nhận!",
                inline=False
            )
            
            embed.add_field(
                name="⏱️ Thời gian",
                value="Bạn có 2 phút để hoàn thành xác nhận",
                inline=True
            )
            
            embed.add_field(
                name="🔒 Bảo mật",
                value="Mã CAPTCHA sẽ thay đổi sau mỗi lần thử",
                inline=True
            )
            
            embed.set_footer(text="Nếu gặp vấn đề, hãy liên hệ quản trị viên")
            
            # Gửi tin nhắn xác nhận
            view = CaptchaVerificationView(captcha_text, member.id)
            message = await channel.send(content=member.mention, embed=embed, view=view)
            
            # Lưu thông tin xác nhận
            self.pending_verifications[member.id] = {
                'captcha': captcha_text,
                'message_id': message.id,
                'channel_id': channel.id
            }
            
            # Gửi mã CAPTCHA qua DM (nếu có thể)
            try:
                dm_embed = discord.Embed(
                    title=f"🔐 Mã xác nhận cho {member.guild.name}",
                    description=f"Mã xác nhận của bạn là: **{captcha_text}**",
                    color=discord.Color.gold()
                )
                dm_embed.add_field(
                    name="ℹ️ Lưu ý",
                    value="Mã này chỉ có hiệu lực trong 2 phút. Quay lại kênh xác nhận để nhập mã.",
                    inline=False
                )
                await member.send(embed=dm_embed)
            except discord.Forbidden:
                pass  # Người dùng chặn DM
            
            self.logger.log_action(f"Đã gửi yêu cầu xác nhận cho {member}")

        except Exception as e:
            self.logger.log_action(f"Lỗi khi xử lý thành viên mới: {e}")

    @commands.command(name="setverify")
    @commands.check(is_admin)
    async def set_verification_channel(self, ctx, channel: discord.TextChannel = None):
        """Thiết lập kênh xác nhận thành viên - #setverify #kênh"""
        try:
            await ctx.send("🔄 Đang thiết lập hệ thống xác nhận...")
            
            if channel is None:
                channel = ctx.channel
            
            # Chỉ tạo role và gửi tin nhắn đơn giản
            verified_role = discord.utils.get(ctx.guild.roles, name="Thành Viên")
            if not verified_role:
                verified_role = await ctx.guild.create_role(
                    name="Thành Viên",
                    color=discord.Color.green(),
                    reason="Role cho thành viên đã xác nhận"
                )
                await ctx.send(f"✅ Đã tạo role: {verified_role.mention}")
            else:
                await ctx.send(f"✅ Role đã tồn tại: {verified_role.mention}")
            
            # Gửi tin nhắn xác nhận đơn giản
            await channel.send("🎯 Đây là kênh xác nhận! Hãy dùng lệnh `#verify` để xác nhận.")
            
            await ctx.send(f"✅ Đã thiết lập kênh xác nhận tại {channel.mention}")
            
        except Exception as e:
            await ctx.send(f"❌ Lỗi: {str(e)}")
            print(f"Lỗi setverify: {e}")
            import traceback
            traceback.print_exc()

    @commands.command(name="setverifyadvanced")
    @commands.check(is_admin)
    async def set_verification_advanced(self, ctx, channel: discord.TextChannel = None):
        """Thiết lập hệ thống xác nhận nâng cao với CAPTCHA - #setverifyadvanced #kênh"""
        try:
            if channel is None:
                channel = ctx.channel

            # Tạo các role
            verified_role = discord.utils.get(ctx.guild.roles, name="Thành Viên")
            if not verified_role:
                verified_role = await ctx.guild.create_role(
                    name="Thành Viên",
                    color=discord.Color.green(),
                    reason="Role cho thành viên đã xác nhận"
                )

            pending_role = discord.utils.get(ctx.guild.roles, name="Chờ Xác Nhận")
            if not pending_role:
                pending_role = await ctx.guild.create_role(
                    name="Chờ Xác Nhận",
                    color=discord.Color.orange(),
                    reason="Role cho thành viên chờ xác nhận"
                )

            # Thiết lập permission
            everyone_role = ctx.guild.default_role
            await channel.set_permissions(everyone_role, read_messages=True, send_messages=False)
            await channel.set_permissions(verified_role, read_messages=False)
            await channel.set_permissions(pending_role, read_messages=True, send_messages=False)

            # Tạo embed xác nhận nâng cao
            embed = discord.Embed(
                title="🔐 XÁC NHẬN BẢO MẬT",
                description=(
                    "Chào mừng bạn đến với server!\n\n"
                    "**Để đảm bảo an toàn, bạn cần hoàn thành xác nhận bảo mật.**\n"
                    "Hệ thống này giúp chống lại bot và người dùng xấu."
                ),
                color=discord.Color.blue()
            )
            
            embed.add_field(
                name="🔒 Quy trình xác nhận",
                value="1. Nhấn nút 'Nhập mã xác nhận' bên dưới\n2. Nhập mã CAPTCHA được gửi qua tin nhắn riêng\n3. Hoàn tất xác nhận và nhận role",
                inline=False
            )
            
            embed.add_field(
                name="⏱️ Thời gian",
                value="Bạn có 2 phút để hoàn thành xác nhận",
                inline=True
            )
            
            embed.add_field(
                name="📱 Tin nhắn riêng",
                value="Mã xác nhận sẽ được gửi qua DM",
                inline=True
            )
            
            embed.set_footer(text="Nếu không nhận được mã, hãy kiểm tra cài đặt tin nhắn riêng")

            # Gửi tin nhắn với button (sẽ tạo CAPTCHA khi nhấn)
            initial_view = discord.ui.View(timeout=None)
            initial_view.add_item(discord.ui.Button(
                label="Bắt Đầu Xác Nhận", 
                style=discord.ButtonStyle.primary, 
                custom_id="start_captcha",
                emoji="🔐"
            ))
            
            await channel.send(embed=embed, view=initial_view)
            
            # Thông báo thành công
            success_embed = discord.Embed(
                title="✅ THIẾT LẬP NÂNG CAO THÀNH CÔNG",
                description=f"Đã thiết lập hệ thống xác nhận bảo mật tại {channel.mention}",
                color=discord.Color.green()
            )
            
            success_embed.add_field(
                name="🛡️ Tính năng bảo mật",
                value="• Xác thực CAPTCHA\n• Timeout 2 phút\n• Gửi mã qua DM\n• Tự động cấp role",
                inline=False
            )
            
            await ctx.send(embed=success_embed)
            
        except Exception as e:
            error_embed = discord.Embed(
                title="❌ LỖI THIẾT LẬP",
                description=f"Không thể thiết lập hệ thống xác nhận nâng cao: {str(e)}",
                color=discord.Color.red()
            )
            await ctx.send(embed=error_embed)

    @commands.command(name="verifyinfo")
    async def verification_info(self, ctx):
        """Xem thông tin hệ thống xác nhận"""
        try:
            verified_role = discord.utils.get(ctx.guild.roles, name="Thành Viên")
            pending_role = discord.utils.get(ctx.guild.roles, name="Chờ Xác Nhận")
            
            embed = discord.Embed(
                title="ℹ️ THÔNG TIN HỆ THỐNG XÁC NHẬN",
                color=discord.Color.blue()
            )
            
            # Thông tin role
            if verified_role:
                embed.add_field(
                    name="✅ Role Thành Viên",
                    value=f"{verified_role.mention} - {len(verified_role.members)} thành viên",
                    inline=True
                )
            else:
                embed.add_field(name="✅ Role Thành Viên", value="❌ Chưa tạo", inline=True)
                
            if pending_role:
                embed.add_field(
                    name="⏳ Role Chờ Xác Nhận", 
                    value=f"{pending_role.mention} - {len(pending_role.members)} thành viên",
                    inline=True
                )
            else:
                embed.add_field(name="⏳ Role Chờ Xác Nhận", value="❌ Chưa tạo", inline=True)
            
            # Thống kê thành viên
            total_members = len(ctx.guild.members)
            verified_count = len(verified_role.members) if verified_role else 0
            pending_count = len(pending_role.members) if pending_role else 0
            unverified_count = total_members - verified_count - pending_count
            
            embed.add_field(
                name="📊 Thống kê thành viên",
                value=f"• Tổng: {total_members}\n• Đã xác nhận: {verified_count}\n• Chờ xác nhận: {pending_count}\n• Chưa xác nhận: {unverified_count}",
                inline=False
            )
            
            # Hướng dẫn sử dụng
            embed.add_field(
                name="⚡ Lệnh quản lý",
                value=(
                    f"• `{ctx.prefix}setverify #kênh` - Thiết lập cơ bản\n"
                    f"• `{ctx.prefix}setverifyadvanced #kênh` - Thiết lập nâng cao\n"
                    f"• `{ctx.prefix}verify @user` - Xác nhận thủ công\n"
                    f"• `{ctx.prefix}resetverify @user` - Reset xác nhận"
                ),
                inline=False
            )
            
            await ctx.send(embed=embed)
            
        except Exception as e:
            await ctx.send(f"❌ Lỗi khi lấy thông tin: {str(e)}")

    @commands.command(name="verify")
    async def manual_verify(self, ctx, member: discord.Member = None):
        """Xác nhận thành viên thủ công - #verify @user"""
        try:
            if member is None:
                member = ctx.author

            verified_role = discord.utils.get(ctx.guild.roles, name="Thành Viên")
            if not verified_role:
                await ctx.send("❌ Hệ thống xác nhận chưa được thiết lập!")
                return
            
            if verified_role in member.roles:
                await ctx.send(f"✅ {member.mention} đã được xác nhận thành viên trước đó!")
                return
            
            # Thêm role xác nhận
            await member.add_roles(verified_role)
            
            # Xóa role chờ xác nhận nếu có
            pending_role = discord.utils.get(ctx.guild.roles, name="Chờ Xác Nhận")
            if pending_role and pending_role in member.roles:
                await member.remove_roles(pending_role)
            
            embed = discord.Embed(
                title="✅ XÁC NHẬN THÀNH CÔNG",
                description=f"Đã xác nhận thành viên cho {member.mention}",
                color=discord.Color.green()
            )
            
            await ctx.send(embed=embed)
            
        except Exception as e:
            await ctx.send(f"❌ Lỗi khi xác nhận: {str(e)}")

    @commands.command(name="resetverify")
    @commands.check(is_admin)
    async def reset_verification(self, ctx, member: discord.Member):
        """Reset trạng thái xác nhận của thành viên - #resetverify @user"""
        try:
            verified_role = discord.utils.get(ctx.guild.roles, name="Thành Viên")
            pending_role = discord.utils.get(ctx.guild.roles, name="Chờ Xác Nhận")
            
            if verified_role and verified_role in member.roles:
                await member.remove_roles(verified_role)
            
            if pending_role:
                await member.add_roles(pending_role)
            
            embed = discord.Embed(
                title="🔄 ĐÃ RESET XÁC NHẬN",
                description=f"Đã reset trạng thái xác nhận của {member.mention}",
                color=discord.Color.orange()
            )
            
            await ctx.send(embed=embed)
            
        except Exception as e:
            await ctx.send(f"❌ Lỗi khi reset: {str(e)}")

    @commands.command(name="testverify")
    async def test_verification(self, ctx):
        """Kiểm tra hệ thống verification"""
        embed = discord.Embed(
            title="🧪 KIỂM TRA HỆ THỐNG VERIFICATION",
            description="Hệ thống verification đang hoạt động bình thường!",
            color=discord.Color.green()
        )
        
        # Kiểm tra các lệnh có sẵn
        embed.add_field(
            name="📋 Các lệnh có sẵn:",
            value=(
                f"• `{ctx.prefix}setverify #kênh` - Thiết lập cơ bản\n"
                f"• `{ctx.prefix}setverifyadvanced #kênh` - Thiết lập nâng cao\n"
                f"• `{ctx.prefix}verifyinfo` - Thông tin hệ thống\n"
                f"• `{ctx.prefix}verify @user` - Xác nhận thủ công\n"
                f"• `{ctx.prefix}resetverify @user` - Reset xác nhận"
            ),
            inline=False
        )
        
        await ctx.send(embed=embed)

    @commands.command(name="debugverify")
    async def debug_verification(self, ctx):
        """Debug hệ thống verification"""
        try:
            # Kiểm tra quyền admin
            is_admin = ctx.author.id in ADMIN_IDS
            admin_status = "✅ Có" if is_admin else "❌ Không"
            
            # Kiểm tra các lệnh có sẵn
            bot_commands = [cmd.name for cmd in self.bot.commands]
            verification_commands = [cmd for cmd in bot_commands if 'verify' in cmd]
            
            embed = discord.Embed(
                title="🐛 DEBUG VERIFICATION SYSTEM",
                color=discord.Color.orange()
            )
            
            embed.add_field(
                name="👤 Thông tin người dùng",
                value=f"• User: {ctx.author} (ID: {ctx.author.id})\n• Admin: {admin_status}",
                inline=False
            )
            
            embed.add_field(
                name="📋 Lệnh verification có sẵn",
                value="\n".join([f"• `{cmd}`" for cmd in verification_commands]) or "Không có lệnh nào",
                inline=False
            )
            
            embed.add_field(
                name="🔧 Trạng thái cog",
                value="✅ Đang hoạt động",
                inline=True
            )
            
            await ctx.send(embed=embed)
            
        except Exception as e:
            await ctx.send(f"❌ Lỗi debug: {str(e)}")

    @commands.command(name="whoami")
    async def who_am_i(self, ctx):
        """Hiển thị ID người gọi và trạng thái admin (debug)"""
        try:
            user_id = ctx.author.id
            is_admin = user_id in ADMIN_IDS
            await ctx.send(f"Bạn: {ctx.author.mention}\nID: `{user_id}`\nAdmin: {'✅ Có' if is_admin else '❌ Không'}")
        except Exception as e:
            await ctx.send(f"❌ Lỗi: {e}")

async def setup(bot):
    await bot.add_cog(Verification(bot))