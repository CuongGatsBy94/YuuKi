# -*- coding: utf-8 -*-
# @Author: Your name
# @Date:   2025-10-15 21:39:30
# @Last Modified by:   Your name
# @Last Modified time: 2025-10-15 21:40:58
import discord
from discord.ext import commands
import json
import os
import asyncio
from datetime import datetime, timedelta
import matplotlib.pyplot as plt
import io
from utils.config import ADMIN_IDS
from utils.logger import Logger

class StatsLevel(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        self.logger = Logger(bot)
        self.user_data = {}
        self.load_data()
        
        # File paths
        self.data_file = "data/user_stats.json"
        self.server_stats_file = "data/server_stats.json"
        
        # Ensure data directory exists
        os.makedirs("data", exist_ok=True)

    def load_data(self):
        """Load user data from JSON file"""
        try:
            if os.path.exists("data/user_stats.json"):
                with open("data/user_stats.json", "r", encoding="utf-8") as f:
                    self.user_data = json.load(f)
            print("✅ Đã tải dữ liệu level system")
        except Exception as e:
            print(f"❌ Lỗi khi tải dữ liệu: {e}")
            self.user_data = {}

    def save_data(self):
        """Save user data to JSON file"""
        try:
            with open("data/user_stats.json", "w", encoding="utf-8") as f:
                json.dump(self.user_data, f, ensure_ascii=False, indent=2)
        except Exception as e:
            print(f"❌ Lỗi khi lưu dữ liệu: {e}")

    def get_user_data(self, user_id):
        """Get or create user data"""
        user_id = str(user_id)
        if user_id not in self.user_data:
            self.user_data[user_id] = {
                'exp': 0,
                'level': 1,
                'messages': 0,
                'voice_time': 0,
                'last_message': None,
                'daily_streak': 0,
                'last_daily': None
            }
        return self.user_data[user_id]

    def calculate_level(self, exp):
        """Calculate level based on EXP"""
        return max(1, int((exp / 100) ** 0.5))

    def get_exp_for_level(self, level):
        """Get EXP required for level"""
        return (level ** 2) * 100

    @commands.Cog.listener()
    async def on_message(self, message):
        """Xử lý EXP khi có tin nhắn mới"""
        if message.author.bot:
            return
        
        user_data = self.get_user_data(message.author.id)
        
        # Cooldown: 1 EXP mỗi 60 giây
        now = datetime.now().timestamp()
        if (user_data['last_message'] and 
            now - user_data['last_message'] < 60):
            return
        
        # Thêm EXP
        exp_gain = 5  # EXP cơ bản mỗi tin nhắn
        user_data['exp'] += exp_gain
        user_data['messages'] += 1
        user_data['last_message'] = now
        
        # Kiểm tra level up
        old_level = user_data['level']
        new_level = self.calculate_level(user_data['exp'])
        
        if new_level > old_level:
            user_data['level'] = new_level
            self.save_data()
            
            # Thông báo level up
            embed = discord.Embed(
                title="🎉 LEVEL UP!",
                description=f"Chúc mừng {message.author.mention} đã lên **Level {new_level}**!",
                color=discord.Color.gold()
            )
            embed.add_field(name="📊 EXP", value=f"{user_data['exp']} EXP", inline=True)
            embed.add_field(name="🎯 Level tiếp theo", value=f"{self.get_exp_for_level(new_level + 1)} EXP", inline=True)
            embed.set_thumbnail(url=message.author.display_avatar.url)
            
            await message.channel.send(embed=embed, delete_after=10)
        
        self.save_data()

    @commands.Cog.listener()
    async def on_voice_state_update(self, member, before, after):
        """Xử lý EXP khi tham gia voice"""
        if member.bot:
            return
        
        user_data = self.get_user_data(member.id)
        
        # Khi tham gia voice
        if not before.channel and after.channel:
            user_data['voice_start'] = datetime.now().timestamp()
        
        # Khi rời voice
        elif before.channel and not after.channel:
            if 'voice_start' in user_data:
                voice_time = datetime.now().timestamp() - user_data['voice_start']
                # 1 EXP mỗi 5 phút
                exp_gain = int(voice_time / 300)
                if exp_gain > 0:
                    user_data['exp'] += exp_gain
                    user_data['voice_time'] += int(voice_time)
                del user_data['voice_start']
                self.save_data()

    @commands.command(name="rank")
    async def show_rank(self, ctx, member: discord.Member = None):
        """Hiển thị rank và thông tin level - #rank [@user]"""
        try:
            if not member:
                member = ctx.author
            
            user_data = self.get_user_data(member.id)
            level = user_data['level']
            exp = user_data['exp']
            exp_needed = self.get_exp_for_level(level + 1)
            exp_current_level = self.get_exp_for_level(level)
            progress = (exp - exp_current_level) / (exp_needed - exp_current_level) * 100
            
            # Tạo progress bar
            progress_bar = self.create_progress_bar(progress)
            
            # Xếp hạng trong server
            sorted_users = sorted(
                [(uid, data['exp']) for uid, data in self.user_data.items()],
                key=lambda x: x[1],
                reverse=True
            )
            rank = next(i for i, (uid, _) in enumerate(sorted_users) if uid == str(member.id)) + 1
            
            embed = discord.Embed(
                title=f"🏆 HẠNG CỦA {member.display_name}",
                color=discord.Color.blue()
            )
            
            embed.add_field(name="📊 Level", value=f"**{level}**", inline=True)
            embed.add_field(name="⭐ EXP", value=f"**{exp}**", inline=True)
            embed.add_field(name="🏅 Xếp hạng", value=f"**#{rank}**", inline=True)
            
            embed.add_field(
                name="📈 Tiến trình Level",
                value=f"{progress_bar} {progress:.1f}%",
                inline=False
            )
            
            embed.add_field(
                name="💬 Tin nhắn",
                value=f"**{user_data['messages']}** tin nhắn",
                inline=True
            )
            
            embed.add_field(
                name="🎤 Thời gian voice",
                value=f"**{user_data['voice_time'] // 3600}** giờ",
                inline=True
            )
            
            embed.add_field(
                name="🎯 EXP cần cho Level tiếp",
                value=f"**{exp_needed - exp}** EXP",
                inline=True
            )
            
            embed.set_thumbnail(url=member.display_avatar.url)
            embed.set_footer(text=f"Tổng thành viên: {len(sorted_users)}")
            
            await ctx.send(embed=embed)
            
        except Exception as e:
            await ctx.send(f"❌ Lỗi khi hiển thị rank: {str(e)}")

    @commands.command(name="leaderboard")
    async def show_leaderboard(self, ctx):
        """Hiển thị bảng xếp hạng - #leaderboard"""
        try:
            # Sắp xếp user theo EXP
            sorted_users = sorted(
                [(uid, data) for uid, data in self.user_data.items()],
                key=lambda x: x[1]['exp'],
                reverse=True
            )[:10]  # Top 10
            
            embed = discord.Embed(
                title="🏆 BẢNG XẾP HẠNG SERVER",
                description="Top 10 thành viên có EXP cao nhất",
                color=discord.Color.gold()
            )
            
            for i, (user_id, data) in enumerate(sorted_users, 1):
                try:
                    member = ctx.guild.get_member(int(user_id))
                    if member:
                        level = data['level']
                        exp = data['exp']
                        
                        medals = ["🥇", "🥈", "🥉"]
                        medal = medals[i-1] if i <= 3 else f"**#{i}**"
                        
                        embed.add_field(
                            name=f"{medal} {member.display_name}",
                            value=f"Level {level} | {exp} EXP",
                            inline=False
                        )
                except:
                    continue
            
            # Thống kê server
            total_members = len(self.user_data)
            total_exp = sum(data['exp'] for data in self.user_data.values())
            avg_level = sum(data['level'] for data in self.user_data.values()) / total_members if total_members > 0 else 0
            
            embed.add_field(
                name="📊 Thống kê server",
                value=f"• Tổng thành viên: **{total_members}**\n• Tổng EXP: **{total_exp}**\n• Level trung bình: **{avg_level:.1f}**",
                inline=False
            )
            
            await ctx.send(embed=embed)
            
        except Exception as e:
            await ctx.send(f"❌ Lỗi khi hiển thị leaderboard: {str(e)}")

    @commands.command(name="serverstats")
    async def server_statistics(self, ctx):
        """Hiển thị thống kê chi tiết server - #serverstats"""
        try:
            guild = ctx.guild
            
            # Thống kê thành viên
            total_members = guild.member_count
            online_members = len([m for m in guild.members if m.status != discord.Status.offline])
            bot_count = len([m for m in guild.members if m.bot])
            
            # Thống kê kênh
            text_channels = len(guild.text_channels)
            voice_channels = len(guild.voice_channels)
            categories = len(guild.categories)
            
            # Thống kê level system
            active_users = len(self.user_data)
            top_user_id = max(self.user_data.items(), key=lambda x: x[1]['exp'])[0] if self.user_data else None
            top_user = guild.get_member(int(top_user_id)) if top_user_id else None
            
            embed = discord.Embed(
                title=f"📊 THỐNG KÊ {guild.name}",
                color=discord.Color.blue(),
                timestamp=ctx.message.created_at
            )
            
            # Thành viên
            embed.add_field(
                name="👥 THÀNH VIÊN",
                value=(
                    f"• Tổng: **{total_members}**\n"
                    f"• Online: **{online_members}**\n"
                    f"• Bot: **{bot_count}**\n"
                    f"• Tỷ lệ online: **{(online_members/total_members)*100:.1f}%**"
                ),
                inline=True
            )
            
            # Kênh
            embed.add_field(
                name="🔊 KÊNH",
                value=(
                    f"• Text: **{text_channels}**\n"
                    f"• Voice: **{voice_channels}**\n"
                    f"• Category: **{categories}**\n"
                    f"• Tổng: **{text_channels + voice_channels + categories}**"
                ),
                inline=True
            )
            
            # Level System
            level_stats = (
                f"• Active users: **{active_users}**\n"
                f"• Top user: {top_user.mention if top_user else 'N/A'}\n"
            )
            if self.user_data:
                avg_level = sum(data['level'] for data in self.user_data.values()) / len(self.user_data)
                level_stats += f"• Level TB: **{avg_level:.1f}**"
            
            embed.add_field(
                name="🏆 LEVEL SYSTEM",
                value=level_stats,
                inline=True
            )
            
            # Server info
            embed.add_field(
                name="ℹ️ SERVER",
                value=(
                    f"• Owner: {guild.owner.mention}\n"
                    f"• Tạo: <t:{int(guild.created_at.timestamp())}:R>\n"
                    f"• Roles: **{len(guild.roles)}**\n"
                    f"• Emojis: **{len(guild.emojis)}**"
                ),
                inline=True
            )
            
            # Boost
            if guild.premium_tier > 0:
                embed.add_field(
                    name="🚀 BOOST",
                    value=(
                        f"• Tier: **{guild.premium_tier}**\n"
                        f"• Boost: **{guild.premium_subscription_count}**\n"
                        f"• Boosters: **{len(guild.premium_subscribers)}**"
                    ),
                    inline=True
                )
            
            embed.set_thumbnail(url=guild.icon.url if guild.icon else None)
            embed.set_footer(text=f"ID: {guild.id}")
            
            await ctx.send(embed=embed)
            
        except Exception as e:
            await ctx.send(f"❌ Lỗi khi hiển thị thống kê: {str(e)}")

    def create_progress_bar(self, percentage, length=15):
        """Tạo progress bar"""
        filled = int(length * percentage / 100)
        bar = "█" * filled + "░" * (length - filled)
        return f"`{bar}`"

    @commands.command(name="resetstats")
    @commands.check(lambda ctx: ctx.author.id in ADMIN_IDS)
    async def reset_statistics(self, ctx):
        """Reset toàn bộ thống kê (Admin only) - #resetstats"""
        try:
            self.user_data = {}
            self.save_data()
            
            embed = discord.Embed(
                title="🔄 ĐÃ RESET THỐNG KÊ",
                description="Toàn bộ dữ liệu level và thống kê đã được reset!",
                color=discord.Color.green()
            )
            await ctx.send(embed=embed)
            
        except Exception as e:
            await ctx.send(f"❌ Lỗi khi reset: {str(e)}")

async def setup(bot):
    await bot.add_cog(StatsLevel(bot))
# [file content end]