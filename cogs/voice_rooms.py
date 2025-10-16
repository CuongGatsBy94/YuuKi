# -*- coding: utf-8 -*-
# @Author: Your name
# @Date:   2025-10-10 22:51:51
# @Last Modified by:   Your name
# @Last Modified time: 2025-10-10 23:39:11
import discord
from discord.ext import commands
from utils.config import VOICE_CREATOR_CHANNEL_ID, ADMIN_IDS
from utils.logger import Logger
import os
import json

# File to persist voice rooms invited lists across restarts
VOICE_ROOMS_STORE = os.path.join(os.getcwd(), "voice_rooms.json")

class VoiceRooms(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        self.logger = Logger(bot)
        # mapping: voice_channel_id -> {'text_id': int, 'owner_id': int, 'invited': [ids]}
        self.voice_rooms = {}
        # load persisted invited lists if present
        try:
            self._load_rooms()
        except Exception:
            self.voice_rooms = {}

    def _save_rooms(self):
        try:
            # convert keys to str for json
            serializable = {}
            for k, v in self.voice_rooms.items():
                serializable[str(k)] = {
                    'text_id': v.get('text_id'),
                    'owner_id': v.get('owner_id'),
                    'invited': list(map(int, v.get('invited', [])))
                }
            with open(VOICE_ROOMS_STORE, 'w', encoding='utf-8') as f:
                json.dump(serializable, f, ensure_ascii=False, indent=2)
        except Exception as e:
            print(f"Lỗi khi lưu voice rooms: {e}")

    def _load_rooms(self):
        if not os.path.exists(VOICE_ROOMS_STORE):
            return
        try:
            with open(VOICE_ROOMS_STORE, 'r', encoding='utf-8') as f:
                data = json.load(f)
            self.voice_rooms = {}
            for k, v in data.items():
                try:
                    key = int(k)
                except Exception:
                    continue
                self.voice_rooms[key] = {
                    'text_id': v.get('text_id'),
                    'owner_id': v.get('owner_id'),
                    'invited': list(map(int, v.get('invited', [])))
                }
        except Exception as e:
            print(f"Lỗi khi đọc voice rooms: {e}")

    def is_admin(self, ctx):
        return ctx.author.id in ADMIN_IDS

    @commands.Cog.listener()
    async def on_voice_state_update(self, member, before, after):
        """Xử lý sự kiện khi người dùng tham gia/rời voice channel"""
        try:
            # Kiểm tra nếu người dùng tham gia voice creator channel
            if (after.channel and after.channel.id == VOICE_CREATOR_CHANNEL_ID and 
                after.channel.id not in self.voice_rooms):
                await self.create_voice_room(member, after.channel)
            
            # Kiểm tra nếu người dùng rời khỏi voice room và room trống
            if before.channel and before.channel.id in self.voice_rooms:
                mapping = self.voice_rooms.get(before.channel.id, {})
                # If room is empty -> delete
                if len(before.channel.members) == 0:
                    await self.delete_voice_room(before.channel)
                else:
                    # If owner left but others remain -> transfer ownership
                    owner_id = mapping.get('owner_id')
                    if owner_id and member.id == owner_id:
                        new_owner = before.channel.members[0]
                        mapping['owner_id'] = new_owner.id
                        # remove old owner's explicit overwrite
                        try:
                            await before.channel.set_permissions(member, overwrite=None)
                        except Exception:
                            pass
                        # grant perms to new owner
                        try:
                            await before.channel.set_permissions(new_owner, connect=True, speak=True)
                        except Exception:
                            pass
                        # update text channel perms if exists
                        text_id = mapping.get('text_id')
                        if text_id:
                            text_ch = before.channel.guild.get_channel(text_id)
                            if text_ch:
                                try:
                                    await text_ch.set_permissions(member, overwrite=None)
                                except Exception:
                                    pass
                                try:
                                    await text_ch.set_permissions(new_owner, view_channel=True, send_messages=True)
                                    await text_ch.send(f"🔁 Chủ phòng đã rời, quyền chủ đã chuyển cho {new_owner.mention}")
                                except Exception:
                                    pass
                
        except Exception as e:
            print(f"Lỗi trong on_voice_state_update: {e}")

    async def create_voice_room(self, member, creator_channel):
        """Tạo voice room mới khi có người tham gia creator channel"""
        try:
            guild = creator_channel.guild
            category = creator_channel.category
            
            # Tạo voice channel mới
            voice_channel = await guild.create_voice_channel(
                name=f"🎙️ Phòng của {member.display_name}",
                category=category,
                position=creator_channel.position + 1
            )
            
            # Create a dedicated text channel for this voice room and set permissions (private)
            overwrites = {}
            # deny view for everyone
            overwrites[guild.default_role] = discord.PermissionOverwrite(view_channel=False)
            # allow owner
            overwrites[member] = discord.PermissionOverwrite(view_channel=True, send_messages=True, read_messages=True)
            # allow bot
            bot_member = guild.me
            if bot_member:
                overwrites[bot_member] = discord.PermissionOverwrite(view_channel=True, send_messages=True)

            text_channel = await guild.create_text_channel(
                name=f"💬 chat-{member.display_name}",
                category=category,
                position=voice_channel.position + 1,
                overwrites=overwrites
            )

            # Set voice channel permissions: deny connect for everyone by default, allow owner
            await voice_channel.set_permissions(guild.default_role, connect=False)
            await voice_channel.set_permissions(member, connect=True, speak=True)

            # Save mapping with owner
            self.voice_rooms[voice_channel.id] = {'text_id': text_channel.id, 'owner_id': member.id}

            # Move the user into the new voice channel
            await member.move_to(voice_channel)

            # Send welcome embed inside the newly created text channel
            embed = discord.Embed(
                title="🎉 VOICE ROOM ĐÃ ĐƯỢC TẠO!",
                description=f"Chào mừng {member.mention} đến với voice room của bạn!",
                color=discord.Color.blue()
            )
            embed.add_field(name="🎤 Voice Channel", value=voice_channel.mention, inline=True)
            embed.add_field(name="💬 Text Channel", value=text_channel.mention, inline=True)
            embed.add_field(name="👑 Chủ phòng", value=member.mention, inline=True)
            embed.set_footer(text="Phòng sẽ tự động xóa khi mọi người rời đi")

            await text_channel.send(embed=embed)

            self.logger.log_action(f"Đã tạo voice room cho {member} trong server {guild.name}")
            
        except Exception as e:
            print(f"Lỗi khi tạo voice room: {e}")

    async def delete_voice_room(self, voice_channel):
        """Xóa voice room khi không còn ai trong room"""
        try:
            if voice_channel.id in self.voice_rooms:
                mapping = self.voice_rooms[voice_channel.id]
                text_channel_id = mapping.get('text_id')
                text_channel = voice_channel.guild.get_channel(text_channel_id) if text_channel_id else None

                # Xóa các channel
                await voice_channel.delete()
                if text_channel:
                    try:
                        await text_channel.delete()
                    except Exception:
                        pass

                # Xóa khỏi danh sách quản lý
                del self.voice_rooms[voice_channel.id]

                self.logger.log_action(f"Đã xóa voice room {voice_channel.name}")
                
        except Exception as e:
            print(f"Lỗi khi xóa voice room: {e}")

    @commands.command(name="setupvoicerooms")
    @commands.check(is_admin)
    async def setup_voice_system(self, ctx, category_name: str = "VOICE ROOMS"):  # Đổi tên method
        """Thiết lập hệ thống tự động tạo voice rooms"""
        try:
            guild = ctx.guild
            
            # Tạo category mới
            category = await guild.create_category(name=category_name)
            
            # Tạo voice creator channel
            voice_creator = await guild.create_voice_channel(
                name="🎯 Tạo Phòng Voice",
                category=category
            )
            
            # Tạo text channel hướng dẫn
            text_channel = await guild.create_text_channel(
                name="📋 hướng-dẫn-voice",
                category=category
            )
            
            # Cập nhật biến môi trường (chỉ trong bộ nhớ)
            global VOICE_CREATOR_CHANNEL_ID
            VOICE_CREATOR_CHANNEL_ID = voice_creator.id
            
            # Tạo embed hướng dẫn
            embed = discord.Embed(
                title="🎤 HỆ THỐNG TỰ ĐỘNG TẠO VOICE ROOMS",
                description="Chào mừng bạn đến với hệ thống voice rooms tự động!",
                color=discord.Color.green()
            )
            
            embed.add_field(
                name="🎯 Cách sử dụng",
                value="1. Vào voice channel **Tạo Phòng Voice**\n"
                      "2. Bot sẽ tự động tạo voice room riêng cho bạn\n"
                      "3. Mời bạn bè vào room của bạn\n"
                      "4. Room sẽ tự động xóa khi không còn ai",
                inline=False
            )
            
            embed.add_field(
                name="🔧 Tính năng",
                value="• Tự động tạo voice + text channel\n"
                      "• Quyền quản lý cho chủ phòng\n"
                      "• Tự động dọn dẹp khi phòng trống\n"
                      "• Tùy chỉnh tên phòng",
                inline=False
            )
            
            embed.add_field(
                name="⚡ Lệnh nhanh",
                value=f"`{ctx.prefix}renamevoice <tên mới>` - Đổi tên phòng\n"
                      f"`{ctx.prefix}voicelimit <số người>` - Giới hạn số người",
                inline=False
            )
            
            embed.set_footer(text="Hệ thống được quản lý bởi bot")
            
            await text_channel.send(embed=embed)
            
            # Thông báo thành công
            success_embed = discord.Embed(
                title="✅ THIẾT LẬP THÀNH CÔNG",
                description="Đã thiết lập hệ thống voice rooms tự động!",
                color=discord.Color.green()
            )
            success_embed.add_field(name="🎯 Voice Creator", value=voice_creator.mention, inline=True)
            success_embed.add_field(name="📋 Hướng dẫn", value=text_channel.mention, inline=True)
            success_embed.add_field(name="📁 Category", value=category.name, inline=True)
            
            await ctx.send(embed=success_embed)
            
            self.logger.log_action(f"Đã thiết lập voice rooms system trong server {guild.name}")
            
        except Exception as e:
            error_embed = discord.Embed(
                title="❌ LỖI THIẾT LẬP",
                description=f"Không thể thiết lập hệ thống: {str(e)}",
                color=discord.Color.red()
            )
            await ctx.send(embed=error_embed)

    @commands.command(name="renamevoice")
    async def rename_voice_channel(self, ctx, *, new_name: str):  # Đổi tên method
        """Đổi tên voice room của bạn"""
        try:
            if not ctx.author.voice:
                await ctx.send("❌ Bạn cần ở trong một voice room để sử dụng lệnh này!")
                return
                
            voice_channel = ctx.author.voice.channel
            
            # Kiểm tra xem có phải là voice room không
            if voice_channel.id not in self.voice_rooms:
                await ctx.send("❌ Đây không phải là voice room được tạo tự động!")
                return
            mapping = self.voice_rooms.get(voice_channel.id)
            if mapping.get('owner_id') != ctx.author.id:
                await ctx.send("❌ Chỉ chủ phòng mới có thể đổi tên!")
                return
                
            # Giới hạn độ dài tên
            if len(new_name) > 25:
                new_name = new_name[:25] + "..."
                
            old_name = voice_channel.name
            await voice_channel.edit(name=f"🎙️ {new_name}")
            
            # Cập nhật tên text channel tương ứng
            text_channel_id = mapping.get('text_id')
            text_channel = ctx.guild.get_channel(text_channel_id) if text_channel_id else None
            if text_channel:
                await text_channel.edit(name=f"💬 chat-{new_name}")
            
            embed = discord.Embed(
                title="✏️ ĐÃ ĐỔI TÊN PHÒNG",
                description=f"Đã đổi tên phòng từ **{old_name}** thành **{new_name}**",
                color=discord.Color.blue()
            )
            await ctx.send(embed=embed)
            
        except Exception as e:
            await ctx.send(f"❌ Lỗi khi đổi tên: {str(e)}")

    @commands.command(name="voicelimit")
    async def set_voice_limit(self, ctx, limit: int):
        """Thiết lập giới hạn số người trong voice room"""
        try:
            if not ctx.author.voice:
                await ctx.send("❌ Bạn cần ở trong một voice room để sử dụng lệnh này!")
                return
                
            voice_channel = ctx.author.voice.channel
            
            # Kiểm tra xem có phải là voice room không
            if voice_channel.id not in self.voice_rooms:
                await ctx.send("❌ Đây không phải là voice room được tạo tự động!")
                return
            mapping = self.voice_rooms.get(voice_channel.id)
            if mapping.get('owner_id') != ctx.author.id:
                await ctx.send("❌ Chỉ chủ phòng mới có thể đặt giới hạn!")
                return
                
            # Kiểm tra giới hạn hợp lệ
            if limit < 1 or limit > 99:
                await ctx.send("❌ Giới hạn phải từ 1 đến 99 người!")
                return
                
            await voice_channel.edit(user_limit=limit)
            
            embed = discord.Embed(
                title="👥 ĐÃ THIẾT LẬP GIỚI HẠN",
                description=f"Đã đặt giới hạn **{limit}** người cho voice room",
                color=discord.Color.green()
            )
            await ctx.send(embed=embed)
            
        except Exception as e:
            await ctx.send(f"❌ Lỗi khi đặt giới hạn: {str(e)}")

    @commands.command(name="voiceinvite")
    async def voice_invite(self, ctx, member: discord.Member):
        """Mời user vào voice room (chỉ chủ phòng) - #voiceinvite @user"""
        try:
            if not ctx.author.voice:
                await ctx.send("❌ Bạn cần ở trong một voice room để mời người khác!")
                return
            voice_channel = ctx.author.voice.channel
            if voice_channel.id not in self.voice_rooms:
                await ctx.send("❌ Đây không phải là voice room được tạo tự động!")
                return
            mapping = self.voice_rooms.get(voice_channel.id)
            if mapping.get('owner_id') != ctx.author.id:
                await ctx.send("❌ Chỉ chủ phòng mới có thể mời người khác!")
                return

            # Grant permissions on voice and text channel
            await voice_channel.set_permissions(member, connect=True, speak=True)
            text_id = mapping.get('text_id')
            invited = mapping.get('invited', []) or []
            if member.id not in invited:
                invited.append(member.id)
            mapping['invited'] = invited
            self._save_rooms()

            if text_id:
                text_ch = ctx.guild.get_channel(text_id)
                if text_ch:
                    await text_ch.set_permissions(member, view_channel=True, send_messages=True)
                    await text_ch.send(f"📨 {member.mention} đã được mời vào phòng bởi {ctx.author.mention}")

            await ctx.send(f"✅ Đã mời {member.mention} vào phòng.")
        except Exception as e:
            await ctx.send(f"❌ Lỗi khi mời: {e}")

    @commands.command(name="lock")
    async def lock_room(self, ctx):
        """Khóa voice room (chỉ chủ phòng) - #lock"""
        try:
            if not ctx.author.voice:
                await ctx.send("❌ Bạn cần ở trong một voice room để khóa phòng!")
                return
            voice_channel = ctx.author.voice.channel
            if voice_channel.id not in self.voice_rooms:
                await ctx.send("❌ Đây không phải là voice room được tạo tự động!")
                return
            mapping = self.voice_rooms.get(voice_channel.id)
            if mapping.get('owner_id') != ctx.author.id:
                await ctx.send("❌ Chỉ chủ phòng mới có thể khóa phòng!")
                return

            await voice_channel.set_permissions(ctx.guild.default_role, connect=False)
            # when locked, only invited users + owner + bot can join
            invited = mapping.get('invited', []) or []
            for uid in invited:
                try:
                    member_obj = ctx.guild.get_member(uid)
                    if member_obj:
                        await voice_channel.set_permissions(member_obj, connect=True)
                except Exception:
                    pass

            text_id = mapping.get('text_id')
            if text_id:
                text_ch = ctx.guild.get_channel(text_id)
                if text_ch:
                    await text_ch.set_permissions(ctx.guild.default_role, view_channel=False)
                    await text_ch.send("🔒 Phòng đã bị khóa bởi chủ phòng.")

            await ctx.send("🔒 Đã khóa phòng.")
        except Exception as e:
            await ctx.send(f"❌ Lỗi khi khóa phòng: {e}")

    @commands.command(name="unlock")
    async def unlock_room(self, ctx):
        """Mở khóa voice room (chỉ chủ phòng) - #unlock"""
        try:
            if not ctx.author.voice:
                await ctx.send("❌ Bạn cần ở trong một voice room để mở khóa phòng!")
                return
            voice_channel = ctx.author.voice.channel
            if voice_channel.id not in self.voice_rooms:
                await ctx.send("❌ Đây không phải là voice room được tạo tự động!")
                return
            mapping = self.voice_rooms.get(voice_channel.id)
            if mapping.get('owner_id') != ctx.author.id:
                await ctx.send("❌ Chỉ chủ phòng mới có thể mở khóa phòng!")
                return

            # When unlocking, restore @everyone connect to False if owner wants invite-only behavior.
            # Here we make @everyone able to connect again but keep invited list untouched.
            await voice_channel.set_permissions(ctx.guild.default_role, connect=True)
            text_id = mapping.get('text_id')
            if text_id:
                text_ch = ctx.guild.get_channel(text_id)
                if text_ch:
                    await text_ch.set_permissions(ctx.guild.default_role, view_channel=True)
                    await text_ch.send("🔓 Phòng đã được mở khóa bởi chủ phòng.")

            await ctx.send("🔓 Đã mở khóa phòng.")
            # no changes to invited list
        except Exception as e:
            await ctx.send(f"❌ Lỗi khi mở khóa phòng: {e}")

    @commands.command(name="kickfromroom")
    async def kick_from_room(self, ctx, member: discord.Member):
        """Kick user khỏi phòng (chỉ chủ phòng) - #kickfromroom @user"""
        try:
            if not ctx.author.voice:
                await ctx.send("❌ Bạn cần ở trong một voice room để kick người khác!")
                return
            voice_channel = ctx.author.voice.channel
            if voice_channel.id not in self.voice_rooms:
                await ctx.send("❌ Đây không phải là voice room được tạo tự động!")
                return
            mapping = self.voice_rooms.get(voice_channel.id)
            if mapping.get('owner_id') != ctx.author.id:
                await ctx.send("❌ Chỉ chủ phòng mới có thể kick người khác!")
                return

            # Move the member out (to None) if they are in the channel
            try:
                if member in voice_channel.members:
                    await member.move_to(None)
            except Exception:
                pass

            # Revoke permissions
            try:
                await voice_channel.set_permissions(member, overwrite=None)
            except Exception:
                pass
            text_id = mapping.get('text_id')
            if text_id:
                text_ch = ctx.guild.get_channel(text_id)
                if text_ch:
                    try:
                        await text_ch.set_permissions(member, overwrite=None)
                        await text_ch.send(f"⛔ {member.mention} đã bị kick khỏi phòng bởi {ctx.author.mention}")
                    except Exception:
                        pass

            # Remove from invited list if present
            invited = mapping.get('invited', []) or []
            if member.id in invited:
                invited = [uid for uid in invited if uid != member.id]
                mapping['invited'] = invited
                self._save_rooms()

            await ctx.send(f"✅ Đã kick {member.mention} khỏi phòng.")
        except Exception as e:
            await ctx.send(f"❌ Lỗi khi kick: {e}")

async def setup(bot):
    await bot.add_cog(VoiceRooms(bot))