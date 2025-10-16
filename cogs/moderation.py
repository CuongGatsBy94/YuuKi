# -*- coding: utf-8 -*-
# @Author: Your name
# @Date:   2025-10-15 21:40:20
# @Last Modified by:   Your name
# @Last Modified time: 2025-10-15 21:40:47
# -*- coding: utf-8 -*-
import discord
from discord.ext import commands
import json
import os
import asyncio
from datetime import datetime, timedelta
from utils.config import ADMIN_IDS
from utils.logger import Logger

class Moderation(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        self.logger = Logger(bot)
        self.warnings = {}
        self.muted_users = {}
        self.load_data()
        
        # File paths
        self.warnings_file = "data/warnings.json"
        self.mutes_file = "data/mutes.json"
        
        # Ensure data directory exists
        os.makedirs("data", exist_ok=True)

    def load_data(self):
        """Load moderation data"""
        try:
            if os.path.exists("data/warnings.json"):
                with open("data/warnings.json", "r", encoding="utf-8") as f:
                    self.warnings = json.load(f)
            
            if os.path.exists("data/mutes.json"):
                with open("data/mutes.json", "r", encoding="utf-8") as f:
                    self.muted_users = json.load(f)
                    
            print("✅ Đã tải dữ liệu moderation")
        except Exception as e:
            print(f"❌ Lỗi khi tải dữ liệu moderation: {e}")
            self.warnings = {}
            self.muted_users = {}

    def save_warnings(self):
        """Save warnings data"""
        try:
            with open("data/warnings.json", "w", encoding="utf-8") as f:
                json.dump(self.warnings, f, ensure_ascii=False, indent=2)
        except Exception as e:
            print(f"❌ Lỗi khi lưu warnings: {e}")

    def save_mutes(self):
        """Save mutes data"""
        try:
            with open("data/mutes.json", "w", encoding="utf-8") as f:
                json.dump(self.muted_users, f, ensure_ascii=False, indent=2)
        except Exception as e:
            print(f"❌ Lỗi khi lưu mutes: {e}")

    async def create_mute_role(self, guild):
        """Tạo mute role nếu chưa có"""
        mute_role = discord.utils.get(guild.roles, name="Muted")
        if not mute_role:
            try:
                mute_role = await guild.create_role(name="Muted", color=discord.Color.dark_gray())
                
                # Set permissions for all channels
                for channel in guild.channels:
                    try:
                        await channel.set_permissions(mute_role,
                            send_messages=False,
                            speak=False,
                            add_reactions=False,
                            create_public_threads=False,
                            create_private_threads=False,
                            send_messages_in_threads=False
                        )
                    except:
                        continue
                
                self.logger.log_action(f"Đã tạo mute role trong {guild.name}")
            except Exception as e:
                print(f"Lỗi khi tạo mute role: {e}")
                return None
        
        return mute_role

    @commands.command(name="warn")
    @commands.has_permissions(manage_messages=True)
    async def warn_user(self, ctx, member: discord.Member, *, reason="Không có lý do"):
        """Cảnh cáo thành viên - #warn @user [lý do]"""
        try:
            user_id = str(member.id)
            guild_id = str(ctx.guild.id)
            
            if guild_id not in self.warnings:
                self.warnings[guild_id] = {}
            
            if user_id not in self.warnings[guild_id]:
                self.warnings[guild_id][user_id] = []
            
            warning_data = {
                'moderator': ctx.author.id,
                'reason': reason,
                'timestamp': datetime.now().timestamp(),
                'warning_id': len(self.warnings[guild_id][user_id]) + 1
            }
            
            self.warnings[guild_id][user_id].append(warning_data)
            self.save_warnings()
            
            total_warnings = len(self.warnings[guild_id][user_id])
            
            # Embed thông báo
            embed = discord.Embed(
                title="⚠️ CẢNH CÁO THÀNH VIÊN",
                color=discord.Color.orange(),
                timestamp=ctx.message.created_at
            )
            
            embed.add_field(name="👤 Thành viên", value=member.mention, inline=True)
            embed.add_field(name="🔨 Moderator", value=ctx.author.mention, inline=True)
            embed.add_field(name="📊 Tổng cảnh cáo", value=f"**{total_warnings}**", inline=True)
            embed.add_field(name="📝 Lý do", value=reason, inline=False)
            
            await ctx.send(embed=embed)
            
            # Gửi DM cho user bị warn
            try:
                dm_embed = discord.Embed(
                    title=f"⚠️ BẠN ĐÃ BỊ CẢNH CÁO TRONG {ctx.guild.name}",
                    color=discord.Color.orange()
                )
                dm_embed.add_field(name="Lý do", value=reason, inline=False)
                dm_embed.add_field(name="Tổng cảnh cáo", value=total_warnings, inline=True)
                dm_embed.add_field(name="Moderator", value=ctx.author.display_name, inline=True)
                dm_embed.set_footer(text="Hãy tuân thủ nội quy server!")
                
                await member.send(embed=dm_embed)
            except:
                pass  # User chặn DM
            
            self.logger.log_action(f"{ctx.author} đã cảnh cáo {member}: {reason}")
            
        except Exception as e:
            await ctx.send(f"❌ Lỗi khi cảnh cáo: {str(e)}")

    @commands.command(name="warnings")
    @commands.has_permissions(manage_messages=True)
    async def show_warnings(self, ctx, member: discord.Member = None):
        """Xem lịch sử cảnh cáo - #warnings [@user]"""
        try:
            guild_id = str(ctx.guild.id)
            
            if not member:
                # Hiển thị tất cả warnings trong server
                if guild_id not in self.warnings or not self.warnings[guild_id]:
                    await ctx.send("📭 Không có cảnh cáo nào trong server!")
                    return
                
                embed = discord.Embed(
                    title="📋 DANH SÁCH CẢNH CÁO SERVER",
                    color=discord.Color.orange()
                )
                
                for user_id, warnings in self.warnings[guild_id].items():
                    try:
                        user = ctx.guild.get_member(int(user_id))
                        if user:
                            embed.add_field(
                                name=f"👤 {user.display_name}",
                                value=f"**{len(warnings)}** cảnh cáo",
                                inline=True
                            )
                    except:
                        continue
                
                await ctx.send(embed=embed)
                return
            
            # Hiển thị warnings của specific user
            user_id = str(member.id)
            
            if (guild_id not in self.warnings or 
                user_id not in self.warnings[guild_id] or 
                not self.warnings[guild_id][user_id]):
                await ctx.send(f"✅ {member.mention} không có cảnh cáo nào!")
                return
            
            warnings = self.warnings[guild_id][user_id]
            
            embed = discord.Embed(
                title=f"⚠️ LỊCH SỬ CẢNH CÁO - {member.display_name}",
                color=discord.Color.orange()
            )
            
            for warn in warnings[-10:]:  # Hiển thị 10 cảnh cáo gần nhất
                moderator = ctx.guild.get_member(warn['moderator'])
                mod_name = moderator.display_name if moderator else "Đã rời server"
                timestamp = f"<t:{int(warn['timestamp'])}:R>"
                
                embed.add_field(
                    name=f"#{warn['warning_id']} - {timestamp}",
                    value=f"**Lý do:** {warn['reason']}\n**Mod:** {mod_name}",
                    inline=False
                )
            
            embed.set_footer(text=f"Tổng cộng: {len(warnings)} cảnh cáo")
            
            await ctx.send(embed=embed)
            
        except Exception as e:
            await ctx.send(f"❌ Lỗi khi xem cảnh cáo: {str(e)}")

    @commands.command(name="clearwarns")
    @commands.has_permissions(manage_messages=True)
    async def clear_warnings(self, ctx, member: discord.Member):
        """Xóa tất cả cảnh cáo của thành viên - #clearwarns @user"""
        try:
            guild_id = str(ctx.guild.id)
            user_id = str(member.id)
            
            if (guild_id not in self.warnings or 
                user_id not in self.warnings[guild_id]):
                await ctx.send(f"❌ {member.mention} không có cảnh cáo nào để xóa!")
                return
            
            warnings_count = len(self.warnings[guild_id][user_id])
            del self.warnings[guild_id][user_id]
            self.save_warnings()
            
            embed = discord.Embed(
                title="🧹 ĐÃ XÓA CẢNH CÁO",
                description=f"Đã xóa **{warnings_count}** cảnh cáo của {member.mention}",
                color=discord.Color.green()
            )
            
            await ctx.send(embed=embed)
            self.logger.log_action(f"{ctx.author} đã xóa {warnings_count} cảnh cáo của {member}")
            
        except Exception as e:
            await ctx.send(f"❌ Lỗi khi xóa cảnh cáo: {str(e)}")

    @commands.command(name="mute")
    @commands.has_permissions(manage_messages=True)
    async def mute_user(self, ctx, member: discord.Member, duration: str = "30m", *, reason="Không có lý do"):
        """Tắt tiếng thành viên - #mute @user [thời gian] [lý do]"""
        try:
            # Parse duration
            duration_seconds = self.parse_duration(duration)
            if duration_seconds is None:
                await ctx.send("❌ Thời gian không hợp lệ! Ví dụ: 30m, 2h, 1d")
                return
            
            mute_role = await self.create_mute_role(ctx.guild)
            if not mute_role:
                await ctx.send("❌ Không thể tạo hoặc tìm thấy mute role!")
                return
            
            # Add mute role
            await member.add_roles(mute_role, reason=reason)
            
            # Save mute data
            guild_id = str(ctx.guild.id)
            user_id = str(member.id)
            
            if guild_id not in self.muted_users:
                self.muted_users[guild_id] = {}
            
            unmute_time = datetime.now().timestamp() + duration_seconds
            self.muted_users[guild_id][user_id] = {
                'unmute_time': unmute_time,
                'moderator': ctx.author.id,
                'reason': reason
            }
            self.save_mutes()
            
            # Schedule unmute
            await asyncio.sleep(duration_seconds)
            if (guild_id in self.muted_users and 
                user_id in self.muted_users[guild_id]):
                try:
                    await member.remove_roles(mute_role)
                    del self.muted_users[guild_id][user_id]
                    self.save_mutes()
                except:
                    pass
            
            # Send confirmation
            embed = discord.Embed(
                title="🔇 ĐÃ TẮT TIẾNG THÀNH VIÊN",
                color=discord.Color.red()
            )
            
            duration_text = self.format_duration(duration_seconds)
            embed.add_field(name="👤 Thành viên", value=member.mention, inline=True)
            embed.add_field(name="⏱️ Thời gian", value=duration_text, inline=True)
            embed.add_field(name="🔨 Moderator", value=ctx.author.mention, inline=True)
            embed.add_field(name="📝 Lý do", value=reason, inline=False)
            embed.add_field(name="⏰ Hết hạn", value=f"<t:{int(unmute_time)}:R>", inline=False)
            
            await ctx.send(embed=embed)
            self.logger.log_action(f"{ctx.author} đã mute {member} trong {duration_text}: {reason}")
            
        except Exception as e:
            await ctx.send(f"❌ Lỗi khi mute: {str(e)}")

    @commands.command(name="unmute")
    @commands.has_permissions(manage_messages=True)
    async def unmute_user(self, ctx, member: discord.Member):
        """Bỏ tắt tiếng thành viên - #unmute @user"""
        try:
            mute_role = discord.utils.get(ctx.guild.roles, name="Muted")
            if not mute_role:
                await ctx.send("❌ Không tìm thấy mute role!")
                return
            
            if mute_role not in member.roles:
                await ctx.send(f"❌ {member.mention} không bị mute!")
                return
            
            await member.remove_roles(mute_role)
            
            # Remove from mute data
            guild_id = str(ctx.guild.id)
            user_id = str(member.id)
            
            if (guild_id in self.muted_users and 
                user_id in self.muted_users[guild_id]):
                del self.muted_users[guild_id][user_id]
                self.save_mutes()
            
            embed = discord.Embed(
                title="🔊 ĐÃ BỎ TẮT TIẾNG",
                description=f"Đã bỏ mute cho {member.mention}",
                color=discord.Color.green()
            )
            
            await ctx.send(embed=embed)
            self.logger.log_action(f"{ctx.author} đã unmute {member}")
            
        except Exception as e:
            await ctx.send(f"❌ Lỗi khi unmute: {str(e)}")

    @commands.command(name="kick")
    @commands.has_permissions(kick_members=True)
    async def kick_user(self, ctx, member: discord.Member, *, reason="Không có lý do"):
        """Đuổi thành viên - #kick @user [lý do]"""
        try:
            embed = discord.Embed(
                title="👢 ĐÃ ĐUỔI THÀNH VIÊN",
                color=discord.Color.orange()
            )
            
            embed.add_field(name="👤 Thành viên", value=member.mention, inline=True)
            embed.add_field(name="🔨 Moderator", value=ctx.author.mention, inline=True)
            embed.add_field(name="📝 Lý do", value=reason, inline=False)
            
            await member.kick(reason=reason)
            await ctx.send(embed=embed)
            
            self.logger.log_action(f"{ctx.author} đã kick {member}: {reason}")
            
        except Exception as e:
            await ctx.send(f"❌ Lỗi khi kick: {str(e)}")

    @commands.command(name="ban")
    @commands.has_permissions(ban_members=True)
    async def ban_user(self, ctx, member: discord.Member, *, reason="Không có lý do"):
        """Cấm thành viên - #ban @user [lý do]"""
        try:
            embed = discord.Embed(
                title="🔨 ĐÃ CẤM THÀNH VIÊN",
                color=discord.Color.red()
            )
            
            embed.add_field(name="👤 Thành viên", value=member.mention, inline=True)
            embed.add_field(name="🔨 Moderator", value=ctx.author.mention, inline=True)
            embed.add_field(name="📝 Lý do", value=reason, inline=False)
            
            await member.ban(reason=reason)
            await ctx.send(embed=embed)
            
            self.logger.log_action(f"{ctx.author} đã ban {member}: {reason}")
            
        except Exception as e:
            await ctx.send(f"❌ Lỗi khi ban: {str(e)}")

    @commands.command(name="purge")
    @commands.has_permissions(manage_messages=True)
    async def purge_messages(self, ctx, amount: int = 10):
        """Xóa tin nhắn hàng loạt - #purge [số lượng]"""
        try:
            if amount > 100:
                await ctx.send("❌ Chỉ có thể xóa tối đa 100 tin nhắn!", delete_after=5)
                return
            
            deleted = await ctx.channel.purge(limit=amount + 1)  # +1 để tính cả lệnh
            
            embed = discord.Embed(
                title="🧹 ĐÃ XÓA TIN NHẮN",
                description=f"Đã xóa **{len(deleted) - 1}** tin nhắn",
                color=discord.Color.green()
            )
            
            message = await ctx.send(embed=embed, delete_after=5)
            self.logger.log_action(f"{ctx.author} đã xóa {len(deleted)-1} tin nhắn trong #{ctx.channel.name}")
            
        except Exception as e:
            await ctx.send(f"❌ Lỗi khi xóa tin nhắn: {str(e)}")

    def parse_duration(self, duration_str):
        """Parse duration string to seconds"""
        try:
            units = {
                's': 1,
                'm': 60,
                'h': 3600,
                'd': 86400
            }
            
            unit = duration_str[-1].lower()
            if unit not in units:
                return None
            
            value = int(duration_str[:-1])
            return value * units[unit]
        except:
            return None

    def format_duration(self, seconds):
        """Format seconds to human readable"""
        if seconds < 60:
            return f"{seconds}s"
        elif seconds < 3600:
            return f"{seconds // 60}m"
        elif seconds < 86400:
            return f"{seconds // 3600}h"
        else:
            return f"{seconds // 86400}d"

async def setup(bot):
    await bot.add_cog(Moderation(bot))
# [file content end]