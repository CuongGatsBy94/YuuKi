# -*- coding: utf-8 -*-
# @Author: Your name
# @Date:   2025-10-15 21:41:34
# @Last Modified by:   Your name
# @Last Modified time: 2025-10-15 21:41:59
import discord
from discord.ext import commands
import json
import os
from utils.config import ADMIN_IDS
from utils.logger import Logger

class ReactionRoles(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        self.logger = Logger(bot)
        self.reaction_roles = {}
        self.load_data()
        
        self.data_file = "data/reaction_roles.json"
        os.makedirs("data", exist_ok=True)

    def load_data(self):
        """Load reaction roles data"""
        try:
            if os.path.exists("data/reaction_roles.json"):
                with open("data/reaction_roles.json", "r", encoding="utf-8") as f:
                    self.reaction_roles = json.load(f)
            print("✅ Đã tải dữ liệu reaction roles")
        except Exception as e:
            print(f"❌ Lỗi khi tải reaction roles: {e}")
            self.reaction_roles = {}

    def save_data(self):
        """Save reaction roles data"""
        try:
            with open("data/reaction_roles.json", "w", encoding="utf-8") as f:
                json.dump(self.reaction_roles, f, ensure_ascii=False, indent=2)
        except Exception as e:
            print(f"❌ Lỗi khi lưu reaction roles: {e}")

    @commands.command(name="reactionrole")
    @commands.has_permissions(manage_roles=True)
    async def setup_reaction_role(self, ctx, message_id: str = None, emoji: str = None, role: discord.Role = None):
        """Thiết lập reaction role - #reactionrole [message_id] [emoji] @role"""
        try:
            if not message_id or not emoji or not role:
                # Hiển thị hướng dẫn
                embed = discord.Embed(
                    title="🎭 HƯỚNG DẪN REACTION ROLES",
                    description="Thiết lập hệ thống tự động cấp role qua reaction",
                    color=discord.Color.blue()
                )
                
                embed.add_field(
                    name="⚡ Cách sử dụng",
                    value=(
                        "`#reactionrole <message_id> <emoji> @role`\n\n"
                        "**Ví dụ:**\n"
                        "`#reactionrole 123456789012345678 🎮 @Gamer`\n"
                        "→ Reaction 🎮 vào message đó sẽ cấp role @Gamer"
                    ),
                    inline=False
                )
                
                embed.add_field(
                    name="📋 Lệnh quản lý",
                    value=(
                        "• `#reactionrole list` - Danh sách reaction roles\n"
                        "• `#reactionrole remove <message_id> <emoji>` - Xóa reaction role\n"
                        "• `#reactionrole clear <message_id>` - Xóa tất cả reaction roles của message"
                    ),
                    inline=False
                )
                
                await ctx.send(embed=embed)
                return
            
            # Tìm message
            try:
                message = await ctx.channel.fetch_message(int(message_id))
            except:
                # Thử tìm trong toàn bộ server
                message = None
                for channel in ctx.guild.text_channels:
                    try:
                        message = await channel.fetch_message(int(message_id))
                        if message:
                            break
                    except:
                        continue
                
                if not message:
                    await ctx.send("❌ Không tìm thấy message với ID đã cho!")
                    return
            
            # Thêm reaction vào message
            try:
                await message.add_reaction(emoji)
            except Exception as e:
                await ctx.send(f"❌ Không thể thêm reaction: {str(e)}")
                return
            
            # Lưu dữ liệu
            guild_id = str(ctx.guild.id)
            message_id_str = str(message_id)
            
            if guild_id not in self.reaction_roles:
                self.reaction_roles[guild_id] = {}
            
            if message_id_str not in self.reaction_roles[guild_id]:
                self.reaction_roles[guild_id][message_id_str] = {}
            
            self.reaction_roles[guild_id][message_id_str][emoji] = role.id
            self.save_data()
            
            # Thông báo thành công
            embed = discord.Embed(
                title="✅ ĐÃ THIẾT LẬP REACTION ROLE",
                color=discord.Color.green()
            )
            
            embed.add_field(name="📝 Message", value=f"[Jump to Message]({message.jump_url})", inline=True)
            embed.add_field(name="🎯 Emoji", value=emoji, inline=True)
            embed.add_field(name="👤 Role", value=role.mention, inline=True)
            embed.add_field(name="📊 Channel", value=message.channel.mention, inline=True)
            
            await ctx.send(embed=embed)
            self.logger.log_action(f"{ctx.author} đã tạo reaction role: {emoji} -> {role.name}")
            
        except Exception as e:
            await ctx.send(f"❌ Lỗi khi thiết lập reaction role: {str(e)}")

    @commands.command(name="reactionrole_list")
    @commands.has_permissions(manage_roles=True)
    async def list_reaction_roles(self, ctx):
        """Danh sách reaction roles - #reactionrole list"""
        try:
            guild_id = str(ctx.guild.id)
            
            if guild_id not in self.reaction_roles or not self.reaction_roles[guild_id]:
                await ctx.send("📭 Chưa có reaction role nào được thiết lập!")
                return
            
            embed = discord.Embed(
                title="📋 DANH SÁCH REACTION ROLES",
                color=discord.Color.blue()
            )
            
            for message_id, reactions in self.reaction_roles[guild_id].items():
                try:
                    # Tìm message
                    message = None
                    for channel in ctx.guild.text_channels:
                        try:
                            message = await channel.fetch_message(int(message_id))
                            if message:
                                break
                        except:
                            continue
                    
                    if not message:
                        continue
                    
                    # Tạo danh sách reactions
                    reaction_list = []
                    for emoji, role_id in reactions.items():
                        role = ctx.guild.get_role(role_id)
                        if role:
                            reaction_list.append(f"{emoji} → {role.mention}")
                    
                    if reaction_list:
                        embed.add_field(
                            name=f"📝 Message in #{message.channel.name}",
                            value=f"[Jump to Message]({message.jump_url})\n" + "\n".join(reaction_list),
                            inline=False
                        )
                        
                except Exception as e:
                    continue
            
            if not embed.fields:
                await ctx.send("📭 Không có reaction role nào khả dụng!")
                return
            
            await ctx.send(embed=embed)
            
        except Exception as e:
            await ctx.send(f"❌ Lỗi khi hiển thị danh sách: {str(e)}")

    @commands.command(name="reactionrole_remove")
    @commands.has_permissions(manage_roles=True)
    async def remove_reaction_role(self, ctx, message_id: str, emoji: str):
        """Xóa reaction role - #reactionrole remove [message_id] [emoji]"""
        try:
            guild_id = str(ctx.guild.id)
            message_id_str = str(message_id)
            
            if (guild_id not in self.reaction_roles or 
                message_id_str not in self.reaction_roles[guild_id] or
                emoji not in self.reaction_roles[guild_id][message_id_str]):
                await ctx.send("❌ Không tìm thấy reaction role này!")
                return
            
            role_id = self.reaction_roles[guild_id][message_id_str][emoji]
            role = ctx.guild.get_role(role_id)
            
            # Xóa khỏi dữ liệu
            del self.reaction_roles[guild_id][message_id_str][emoji]
            
            # Nếu không còn reaction nào, xóa luôn message entry
            if not self.reaction_roles[guild_id][message_id_str]:
                del self.reaction_roles[guild_id][message_id_str]
            
            self.save_data()
            
            embed = discord.Embed(
                title="🗑️ ĐÃ XÓA REACTION ROLE",
                color=discord.Color.green()
            )
            
            embed.add_field(name="🎯 Emoji", value=emoji, inline=True)
            if role:
                embed.add_field(name="👤 Role", value=role.mention, inline=True)
            
            await ctx.send(embed=embed)
            self.logger.log_action(f"{ctx.author} đã xóa reaction role: {emoji}")
            
        except Exception as e:
            await ctx.send(f"❌ Lỗi khi xóa reaction role: {str(e)}")

    @commands.command(name="reactionrole_clear")
    @commands.has_permissions(manage_roles=True)
    async def clear_reaction_roles(self, ctx, message_id: str):
        """Xóa tất cả reaction roles của message - #reactionrole clear [message_id]"""
        try:
            guild_id = str(ctx.guild.id)
            message_id_str = str(message_id)
            
            if (guild_id not in self.reaction_roles or 
                message_id_str not in self.reaction_roles[guild_id]):
                await ctx.send("❌ Không tìm thấy message này trong dữ liệu!")
                return
            
            # Đếm số reaction roles bị xóa
            count = len(self.reaction_roles[guild_id][message_id_str])
            
            # Xóa dữ liệu
            del self.reaction_roles[guild_id][message_id_str]
            self.save_data()
            
            embed = discord.Embed(
                title="🧹 ĐÃ XÓA REACTION ROLES",
                description=f"Đã xóa **{count}** reaction roles từ message",
                color=discord.Color.green()
            )
            
            await ctx.send(embed=embed)
            self.logger.log_action(f"{ctx.author} đã xóa {count} reaction roles từ message {message_id}")
            
        except Exception as e:
            await ctx.send(f"❌ Lỗi khi xóa reaction roles: {str(e)}")

    @commands.Cog.listener()
    async def on_raw_reaction_add(self, payload):
        """Xử lý khi có reaction được thêm"""
        await self.handle_reaction(payload, "add")

    @commands.Cog.listener()
    async def on_raw_reaction_remove(self, payload):
        """Xử lý khi có reaction được xóa"""
        await self.handle_reaction(payload, "remove")

    async def handle_reaction(self, payload, action):
        """Xử lý reaction add/remove"""
        try:
            if payload.user_id == self.bot.user.id:
                return
            
            guild_id = str(payload.guild_id)
            message_id = str(payload.message_id)
            emoji = str(payload.emoji)
            
            # Kiểm tra dữ liệu
            if (guild_id not in self.reaction_roles or 
                message_id not in self.reaction_roles[guild_id] or
                emoji not in self.reaction_roles[guild_id][message_id]):
                return
            
            guild = self.bot.get_guild(payload.guild_id)
            if not guild:
                return
            
            member = guild.get_member(payload.user_id)
            if not member:
                return
            
            role_id = self.reaction_roles[guild_id][message_id][emoji]
            role = guild.get_role(role_id)
            if not role:
                return
            
            # Thêm hoặc xóa role
            if action == "add":
                if role not in member.roles:
                    await member.add_roles(role)
                    print(f"✅ Đã thêm role {role.name} cho {member.display_name}")
            elif action == "remove":
                if role in member.roles:
                    await member.remove_roles(role)
                    print(f"✅ Đã xóa role {role.name} khỏi {member.display_name}")
                    
        except Exception as e:
            print(f"❌ Lỗi xử lý reaction: {e}")

    @commands.command(name="quickrole")
    @commands.has_permissions(manage_roles=True)
    async def quick_reaction_role(self, ctx, *, title: str = "Chọn Role của bạn"):
        """Tạo nhanh reaction role menu - #quickrole [tiêu đề]"""
        try:
            embed = discord.Embed(
                title="🎭 REACTION ROLE MENU",
                description=title,
                color=discord.Color.blue()
            )
            
            embed.add_field(
                name="📝 Hướng dẫn",
                value=(
                    "Sử dụng các reaction bên dưới để nhận role tương ứng:\n\n"
                    "🇦 → Thông báo sự kiện\n"
                    "🎮 → Gamer\n"
                    "📢 → Thông báo\n"
                    "🎵 → Music Lover\n"
                    "🎨 → Artist\n"
                ),
                inline=False
            )
            
            embed.set_footer(text="React để nhận role, bỏ react để xóa role")
            
            message = await ctx.send(embed=embed)
            
            # Thêm các reaction mặc định
            reactions = ["🇦", "🎮", "📢", "🎵", "🎨"]
            for reaction in reactions:
                await message.add_reaction(reaction)
            
            # Tạo role tương ứng nếu chưa có
            role_names = {
                "🇦": "Sự Kiện",
                "🎮": "Gamer", 
                "📢": "Thông Báo",
                "🎵": "Music Lover",
                "🎨": "Artist"
            }
            
            guild_id = str(ctx.guild.id)
            message_id = str(message.id)
            
            if guild_id not in self.reaction_roles:
                self.reaction_roles[guild_id] = {}
            
            self.reaction_roles[guild_id][message_id] = {}
            
            for emoji, role_name in role_names.items():
                role = discord.utils.get(ctx.guild.roles, name=role_name)
                if not role:
                    # Tạo role mới
                    role = await ctx.guild.create_role(
                        name=role_name,
                        color=discord.Color.random(),
                        reason="Auto-create for reaction roles"
                    )
                
                self.reaction_roles[guild_id][message_id][emoji] = role.id
            
            self.save_data()
            
            success_embed = discord.Embed(
                title="✅ ĐÃ TẠO REACTION ROLE MENU",
                description=f"Đã tạo menu reaction roles tại [message này]({message.jump_url})",
                color=discord.Color.green()
            )
            
            await ctx.send(embed=success_embed, delete_after=10)
            
        except Exception as e:
            await ctx.send(f"❌ Lỗi khi tạo quick role menu: {str(e)}")

async def setup(bot):
    await bot.add_cog(ReactionRoles(bot))
# [file content end]