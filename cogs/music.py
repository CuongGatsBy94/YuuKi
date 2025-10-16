# -*- coding: utf-8 -*-
# @Author: Your name
# @Date:   2025-10-10 22:51:43
# @Last Modified by:   Your name
# @Last Modified time: 2025-10-10 23:52:45
import discord
from discord.ext import commands
from discord import FFmpegPCMAudio, Embed
from yt_dlp import YoutubeDL
import asyncio
import math
import time

class MusicControlView(discord.ui.View):
    """View chứa các nút điều khiển nhạc"""
    def __init__(self, music_cog):
        super().__init__(timeout=300)  # Timeout 5 phút
        self.music_cog = music_cog

    @discord.ui.button(emoji="⏸️", style=discord.ButtonStyle.secondary)
    async def pause_button(self, interaction: discord.Interaction, button: discord.ui.Button):
        """Nút tạm dừng"""
        if interaction.guild.voice_client and interaction.guild.voice_client.is_playing():
            interaction.guild.voice_client.pause()
            button.emoji = "▶️"
            await interaction.response.edit_message(view=self)
            await interaction.followup.send("⏸️ Đã tạm dừng", ephemeral=True)
        else:
            await interaction.response.send_message("❌ Không có bài hát nào đang phát", ephemeral=True)

    @discord.ui.button(emoji="▶️", style=discord.ButtonStyle.secondary)
    async def resume_button(self, interaction: discord.Interaction, button: discord.ui.Button):
        """Nút tiếp tục"""
        if interaction.guild.voice_client and interaction.guild.voice_client.is_paused():
            interaction.guild.voice_client.resume()
            await interaction.response.edit_message(view=self)
            await interaction.followup.send("▶️ Đã tiếp tục phát nhạc", ephemeral=True)
        else:
            await interaction.response.send_message("❌ Không có bài hát nào đang tạm dừng", ephemeral=True)

    @discord.ui.button(emoji="⏭️", style=discord.ButtonStyle.primary)
    async def skip_button(self, interaction: discord.Interaction, button: discord.ui.Button):
        """Nút bỏ qua bài hát"""
        if interaction.guild.voice_client and interaction.guild.voice_client.is_playing():
            interaction.guild.voice_client.stop()
            await interaction.response.edit_message(view=self)
            await interaction.followup.send("⏭️ Đã bỏ qua bài hát", ephemeral=True)
        else:
            await interaction.response.send_message("❌ Không có bài hát nào đang phát", ephemeral=True)

    @discord.ui.button(emoji="⏹️", style=discord.ButtonStyle.danger)
    async def stop_button(self, interaction: discord.Interaction, button: discord.ui.Button):
        """Nút dừng hẳn"""
        if interaction.guild.voice_client:
            await interaction.guild.voice_client.disconnect()
            self.music_cog.queue.clear()
            self.music_cog.now_playing = None
            await interaction.response.edit_message(content="🛑 Đã dừng phát nhạc", embed=None, view=None)
        else:
            await interaction.response.send_message("❌ Bot không trong voice channel", ephemeral=True)

    @discord.ui.button(emoji="🔀", style=discord.ButtonStyle.success)
    async def shuffle_button(self, interaction: discord.Interaction, button: discord.ui.Button):
        """Nút xáo trộn hàng chờ"""
        if len(self.music_cog.queue) > 1:
            import random
            random.shuffle(self.music_cog.queue)
            await interaction.response.send_message("🔀 Đã xáo trộn hàng chờ!", ephemeral=True)
        else:
            await interaction.response.send_message("❌ Không đủ bài hát để xáo trộn", ephemeral=True)

class Music(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        self.queue = []
        self.now_playing = None
        self.last_search_results = {}
        self.now_playing_message = None  # Lưu message đang phát để cập nhật
        self.now_playing_start = None
        self.progress_task = None
        self.pause_start = None
        self.accumulated_pause = 0.0

    FFMPEG_OPTIONS = {
        'before_options': '-reconnect 1 -reconnect_streamed 1 -reconnect_delay_max 5 -nostdin',
        'options': '-vn -filter:a "volume=0.8" -ac 2 -ar 48000'
    }

    def format_duration(self, seconds):
        """Định dạng thời lượng từ giây sang phút:giây"""
        if not seconds:
            return "Không rõ"
        
        try:
            seconds = int(seconds)  # Đảm bảo là integer
            minutes = seconds // 60
            seconds = seconds % 60
            return f"{minutes}:{seconds:02d}"
        except (ValueError, TypeError):
            return "Không rõ"

    async def play_next_song(self, ctx):
        # Kiểm tra voice client
        if not ctx.voice_client or not ctx.voice_client.is_connected():
            return

        # Kiểm tra queue
        if not self.queue:
            self.now_playing = None
            if self.now_playing_message:
                try:
                    await self.now_playing_message.edit(content="🎵 Hàng chờ đã hết bài hát!", embed=None, view=None)
                except:
                    pass
            else:
                await ctx.send("🎵 Hàng chờ đã hết bài hát!")
            return

        try:
            # Lấy bài hát tiếp theo
            yt = self.queue.pop(0)
            if not yt:
                await self.play_next_song(ctx)
                return
                
            self.now_playing = yt
            
            # Lấy URL stream
            download_url = yt.get('webpage_url') or yt.get('url')
            if not download_url:
                await ctx.send("❌ Không có URL hợp lệ, bỏ qua bài này...")
                return await self.play_next_song(ctx)

            # Cấu hình yt-dlp
            ydl_opts = {
                'format': 'bestaudio/best',
                'quiet': True,
                'no_warnings': True,
                'ignoreerrors': True,
                'no_check_certificate': True,
                'extractaudio': True,
                'audioformat': 'best',
            }
            
            with YoutubeDL(ydl_opts) as ydl:
                info = ydl.extract_info(download_url, download=False)
                if not info:
                    await ctx.send("❌ Không thể lấy thông tin stream, bỏ qua bài này...")
                    return await self.play_next_song(ctx)
                
                # Lấy URL stream
                url = info.get('url')
                if not url:
                    await ctx.send("❌ Không thể lấy URL stream, bỏ qua bài này...")
                    return await self.play_next_song(ctx)

            # Hàm callback khi phát xong
            def after_playing(error):
                if error:
                    print(f"Lỗi phát nhạc: {error}")
                asyncio.run_coroutine_threadsafe(self.play_next_song(ctx), self.bot.loop)

            # Cancel any previous progress task
            try:
                self._cancel_progress_task()
            except Exception:
                pass

            # Phát nhạc
            if ctx.voice_client.is_playing():
                ctx.voice_client.stop()

            source = FFmpegPCMAudio(url, **self.FFMPEG_OPTIONS)
            ctx.voice_client.play(source, after=after_playing)
            
            # Set play start timestamp and reset pause tracking
            self.now_playing_start = time.time()
            self.pause_start = None
            self.accumulated_pause = 0.0

            # Tạo embed thông báo bài hát đang phát với view tương tác
            info_for_embed = dict(yt) if isinstance(yt, dict) else {}
            info_for_embed['_elapsed'] = 0
            info_for_embed['_progress_percentage'] = 0
            embed = await self.create_now_playing_embed(info_for_embed, ctx)
            view = MusicControlView(self)
            
            # Gửi hoặc cập nhật message
            if self.now_playing_message:
                try:
                    await self.now_playing_message.edit(embed=embed, view=view)
                except:
                    self.now_playing_message = await ctx.send(embed=embed, view=view)
            else:
                self.now_playing_message = await ctx.send(embed=embed, view=view)

            # Start progress updater task
            try:
                self._start_progress(ctx)
            except Exception:
                pass
            
        except Exception as e:
            error_msg = f"❌ Lỗi khi phát nhạc: {str(e)[:100]}"
            await ctx.send(error_msg)
            return await self.play_next_song(ctx)

    async def create_now_playing_embed(self, song_data, ctx):
        """Tạo embed cho bài hát đang phát"""
        title = song_data.get('title', 'Không có tiêu đề')
        uploader = song_data.get('uploader', 'Không rõ')
        duration = song_data.get('duration')
        thumbnail = song_data.get('thumbnail')
        webpage_url = song_data.get('webpage_url')
        
        # Tạo progress bar đơn giản
        # If elapsed provided in song_data (or via ctx), use percentage calculation
        percentage = song_data.get('_progress_percentage', 0) if isinstance(song_data, dict) else 0
        elapsed = song_data.get('_elapsed', None) if isinstance(song_data, dict) else None
        duration_val = song_data.get('duration')
        if duration_val and elapsed is not None:
            try:
                pct = int(min(100, (elapsed / duration_val) * 100))
            except Exception:
                pct = 0
        else:
            pct = percentage or 0
        progress_bar = self.create_progress_bar(pct)
        
        embed = Embed(
            title="🎵 Đang phát nhạc",
            description=f"**{title}**",
            color=discord.Color.green(),
            url=webpage_url
        )
        
        embed.add_field(name="🎤 Nghệ sĩ", value=uploader, inline=True)
        
        if duration:
            duration_str = self.format_duration(duration)
            if elapsed is not None:
                elapsed_str = self.format_duration(int(elapsed))
                embed.add_field(name="⏱️ Thời lượng", value=f"{elapsed_str} / {duration_str}", inline=True)
            else:
                embed.add_field(name="⏱️ Thời lượng", value=duration_str, inline=True)
        
        embed.add_field(name="📊 Hàng chờ", value=f"{len(self.queue)} bài", inline=True)
        embed.add_field(name="🎶 Tiến trình", value=progress_bar, inline=False)
        embed.add_field(name="🎤 Yêu cầu bởi", value=song_data.get('requested_by', ctx.author).mention, inline=True)
        
        if thumbnail:
            embed.set_thumbnail(url=thumbnail)
        
        embed.set_footer(text="Sử dụng các nút bên dưới để điều khiển")
        
        return embed

    def _start_progress(self, ctx):
        # Start background updater task
        if self.progress_task and not self.progress_task.done():
            return
        loop = asyncio.get_event_loop()
        self.progress_task = loop.create_task(self._progress_updater(ctx))

    def _cancel_progress_task(self):
        try:
            if self.progress_task:
                self.progress_task.cancel()
        except Exception:
            pass
        finally:
            self.progress_task = None
            self.now_playing_start = None
            self.pause_start = None
            self.accumulated_pause = 0.0

    def _on_pause(self):
        if self.pause_start is None:
            self.pause_start = time.time()

    def _on_resume(self):
        if self.pause_start is not None:
            self.accumulated_pause += (time.time() - self.pause_start)
            self.pause_start = None

    async def _progress_updater(self, ctx):
        try:
            while True:
                if not self.now_playing or not self.now_playing.get('duration'):
                    break
                if not ctx.voice_client or not ctx.voice_client.is_connected():
                    break

                duration = self.now_playing.get('duration')
                # compute elapsed accounting for pauses
                if self.now_playing_start is None:
                    elapsed = 0
                else:
                    if self.pause_start is not None:
                        elapsed = self.pause_start - self.now_playing_start - self.accumulated_pause
                    else:
                        elapsed = time.time() - self.now_playing_start - self.accumulated_pause

                if elapsed < 0:
                    elapsed = 0

                pct = int(min(100, (elapsed / duration) * 100)) if duration else 0

                # prepare a shallow copy of now_playing with progress info
                info = dict(self.now_playing) if isinstance(self.now_playing, dict) else {}
                info['_elapsed'] = elapsed
                info['_progress_percentage'] = pct

                # update embed
                try:
                    embed = await self.create_now_playing_embed(info, ctx)
                    if self.now_playing_message:
                        await self.now_playing_message.edit(embed=embed)
                except Exception:
                    pass

                # stop updating when song finished
                if duration and elapsed >= duration:
                    break

                await asyncio.sleep(1)
        except asyncio.CancelledError:
            return
        except Exception:
            return

    def create_progress_bar(self, percentage=0, length=15):
        """Tạo progress bar đơn giản"""
        filled = int(length * percentage / 100)
        bar = "▰" * filled + "▱" * (length - filled)
        return f"{bar} {percentage}%"

    def is_playlist_url(self, url):
        """Kiểm tra xem URL có phải là playlist không"""
        if not url:
            return False
        playlist_indicators = ['playlist', 'list=', '&index=']
        return any(indicator in url.lower() for indicator in playlist_indicators)

    @commands.command(name="play")
    async def play_music(self, ctx, *, query: str):
        """Phát nhạc từ YouTube - tự động nhận diện bài hát đơn hoặc playlist"""
        if not ctx.author.voice:
            await ctx.send("❌ Bạn cần tham gia một voice channel trước!")
            return

        # Kiểm tra query rỗng
        if not query or query.strip() == "":
            await ctx.send("❌ Vui lòng cung cấp tên bài hát hoặc URL!")
            return

        # Cấu hình yt-dlp cơ bản
        ydl_opts = {
            'format': 'bestaudio/best',
            'quiet': True,
            'no_warnings': True,
            'ignoreerrors': True,
            'no_check_certificate': True,
        }

        try:
            processing_msg = await ctx.send("🔍 Đang xử lý yêu cầu...")

            # Kiểm tra loại URL
            is_playlist = self.is_playlist_url(query)
            is_url = query.startswith(('http://', 'https://', 'www.'))

            if is_playlist:
                # Xử lý playlist
                await processing_msg.edit(content="🎵 Đang tải playlist...")
                
                # Cấu hình cho playlist
                playlist_opts = ydl_opts.copy()
                playlist_opts.update({
                    'extract_flat': True,  # Chỉ lấy metadata, không tải toàn bộ
                    'playlistend': 20,     # Giới hạn 20 bài
                })

                with YoutubeDL(playlist_opts) as ydl:
                    try:
                        info = ydl.extract_info(query, download=False)
                        
                        if not info or 'entries' not in info:
                            await processing_msg.edit(content="❌ Không thể tải playlist hoặc playlist trống!")
                            return

                        entries = list(info.get('entries', []))
                        if not entries:
                            await processing_msg.edit(content="❌ Playlist trống!")
                            return

                        # Giới hạn playlist để tránh quá tải
                        max_playlist_size = 20
                        added_count = 0
                        skipped_count = 0
                        
                        for entry in entries:
                            if added_count >= max_playlist_size:
                                skipped_count = len(entries) - max_playlist_size
                                break
                                
                            if entry and (entry.get('url') or entry.get('webpage_url')):
                                # Chuẩn hóa thông tin bài hát
                                normalized_entry = {
                                    'title': entry.get('title', 'Không có tiêu đề'),
                                    'url': entry.get('url'),
                                    'webpage_url': entry.get('webpage_url', entry.get('url')),
                                    'duration': entry.get('duration'),
                                    'uploader': entry.get('uploader', 'Không rõ'),
                                    'thumbnail': entry.get('thumbnail'),
                                    'requested_by': ctx.author
                                }
                                self.queue.append(normalized_entry)
                                added_count += 1
                        
                        status_msg = f"✅ Đã thêm {added_count} bài hát từ playlist vào hàng chờ!"
                        if skipped_count > 0:
                            status_msg += f" (Bỏ qua {skipped_count} bài do giới hạn)"
                        
                        # Tạo embed thông báo playlist
                        embed = Embed(
                            title="🎵 Đã thêm playlist",
                            description=f"**{info.get('title', 'Playlist')}**",
                            color=discord.Color.blue()
                        )
                        embed.add_field(name="📥 Đã thêm", value=f"{added_count} bài", inline=True)
                        if skipped_count > 0:
                            embed.add_field(name="📤 Đã bỏ qua", value=f"{skipped_count} bài", inline=True)
                        embed.add_field(name="📊 Tổng hàng chờ", value=f"{len(self.queue)} bài", inline=True)
                        
                        await processing_msg.edit(content=None, embed=embed)
                        
                    except Exception as playlist_error:
                        error_detail = str(playlist_error)
                        if "Private video" in error_detail:
                            await processing_msg.edit(content="❌ Playlist chứa video riêng tư, không thể truy cập!")
                        elif "Unavailable" in error_detail:
                            await processing_msg.edit(content="❌ Playlist không khả dụng hoặc đã bị xóa!")
                        elif "format is not available" in error_detail:
                            await processing_msg.edit(content="❌ Có vấn đề với định dạng playlist, thử lại sau!")
                        else:
                            await processing_msg.edit(content=f"❌ Lỗi khi tải playlist: {error_detail[:100]}...")
                        return

            else:
                # Xử lý bài hát đơn hoặc tìm kiếm
                await processing_msg.edit(content="🎵 Đang tải thông tin bài hát...")
                
                # Cấu hình cho bài hát đơn
                single_opts = ydl_opts.copy()
                if not is_url:
                    # Nếu không phải URL, thêm tiền tố tìm kiếm
                    query = f"ytsearch:{query}"
                
                with YoutubeDL(single_opts) as ydl:
                    try:
                        info = ydl.extract_info(query, download=False)
                        
                        if not info:
                            await processing_msg.edit(content="❌ Không tìm thấy bài hát!")
                            return
                            
                        # Xử lý kết quả tìm kiếm
                        if 'entries' in info:
                            # Lấy kết quả đầu tiên từ tìm kiếm
                            entries = list(info.get('entries', []))
                            if not entries:
                                await processing_msg.edit(content="❌ Không tìm thấy bài hát phù hợp!")
                                return
                            info = entries[0]
                        
                        # Kiểm tra thông tin bài hát
                        if not info.get('url') and not info.get('webpage_url'):
                            await processing_msg.edit(content="❌ Không thể lấy URL bài hát!")
                            return

                        # Chuẩn hóa thông tin bài hát
                        normalized_info = {
                            'title': info.get('title', 'Không có tiêu đề'),
                            'url': info.get('url'),
                            'webpage_url': info.get('webpage_url', info.get('url')),
                            'duration': info.get('duration'),
                            'uploader': info.get('uploader', 'Không rõ'),
                            'thumbnail': info.get('thumbnail'),
                            'requested_by': ctx.author
                        }
                        
                        self.queue.append(normalized_info)
                        title = normalized_info['title']
                        position = len(self.queue)
                        
                        # Tạo embed thông báo đẹp
                        embed = Embed(
                            title="✅ ĐÃ THÊM VÀO HÀNG CHỜ",
                            description=f"**{title}**",
                            color=discord.Color.green()
                        )
                        embed.add_field(name="🎤 Nghệ sĩ", value=normalized_info['uploader'], inline=True)
                        embed.add_field(name="📊 Vị trí", value=f"#{position}", inline=True)
                        
                        if normalized_info.get('duration'):
                            duration_str = self.format_duration(normalized_info['duration'])
                            embed.add_field(name="⏱️ Thời lượng", value=duration_str, inline=True)
                        
                        embed.set_footer(text=f"Yêu cầu bởi {ctx.author.display_name}")
                        
                        await processing_msg.edit(content=None, embed=embed)
                        
                    except Exception as single_error:
                        error_detail = str(single_error)
                        if "Video unavailable" in error_detail:
                            await processing_msg.edit(content="❌ Video không khả dụng hoặc đã bị xóa!")
                        elif "Private video" in error_detail:
                            await processing_msg.edit(content="❌ Video riêng tư, không thể truy cập!")
                        elif "Age restricted" in error_detail:
                            await processing_msg.edit(content="❌ Video bị giới hạn độ tuổi, không thể truy cập!")
                        elif "format is not available" in error_detail:
                            await processing_msg.edit(content="❌ Có vấn đề với định dạng video, thử bài hát khác!")
                        else:
                            await processing_msg.edit(content=f"❌ Lỗi khi tải bài hát: {error_detail[:100]}...")
                        return

            # Kết nối voice channel và bắt đầu phát
            if not ctx.voice_client:
                try:
                    channel = ctx.author.voice.channel
                    await channel.connect()
                    await asyncio.sleep(1)
                except Exception as connect_error:
                    await ctx.send(f"❌ Không thể kết nối voice channel: {str(connect_error)}")
                    return

            # Bắt đầu phát nhạc nếu chưa phát
            if not ctx.voice_client.is_playing() and self.queue:
                await self.play_next_song(ctx)
                
        except Exception as e:
            await ctx.send(f"❌ Lỗi không xác định khi xử lý yêu cầu: {str(e)[:100]}")

    @commands.command(name="skip")
    async def skip_song(self, ctx):
        """Bỏ qua bài hát hiện tại"""
        if ctx.voice_client and ctx.voice_client.is_playing():
            ctx.voice_client.stop()
            await ctx.send("⏭️ Đã bỏ qua bài hát hiện tại")
        else:
            await ctx.send("❌ Không có bài hát nào đang phát")

    @commands.command(name="queue")
    async def show_queue_list(self, ctx):
        """Hiển thị danh sách phát"""
        if not self.queue:
            embed = Embed(title="📋 Danh sách phát", description="Hàng chờ đang trống", color=discord.Color.orange())
            await ctx.send(embed=embed)
            return
        
        # Tạo embed với pagination đơn giản
        items_per_page = 10
        total_pages = math.ceil(len(self.queue) / items_per_page)
        
        # Hiển thị trang đầu tiên
        await self.show_queue_page(ctx, 1, items_per_page, total_pages)

    async def show_queue_page(self, ctx, page, items_per_page, total_pages):
        """Hiển thị một trang của danh sách phát"""
        start_index = (page - 1) * items_per_page
        end_index = start_index + items_per_page
        current_items = self.queue[start_index:end_index]
        
        embed = Embed(
            title="📋 Danh sách phát",
            description=f"Trang {page}/{total_pages} • Tổng cộng {len(self.queue)} bài hát",
            color=discord.Color.blue()
        )
        
        for i, song in enumerate(current_items, start=start_index + 1):
            title = song.get('title', 'Không có tiêu đề')
            duration = song.get('duration')
            
            duration_str = self.format_duration(duration)
                
            embed.add_field(
                name=f"{i}. {title[:40]}{'...' if len(title) > 40 else ''}",
                value=f"⏱️ {duration_str} | 🎤 {song.get('uploader', 'Không rõ')}",
                inline=False
            )
        
        # Thêm thông tin về bài đang phát
        if self.now_playing:
            embed.add_field(
                name="🎵 Đang phát",
                value=f"**{self.now_playing.get('title', 'Không có tiêu đề')}**",
                inline=False
            )
        
        await ctx.send(embed=embed)

    @commands.command(name="nowplaying")
    async def show_now_playing(self, ctx):
        """Hiển thị bài hát đang phát"""
        if not ctx.voice_client or not ctx.voice_client.is_playing() or not self.now_playing:
            embed = Embed(title="❌ Không có bài hát nào đang phát", color=discord.Color.red())
            await ctx.send(embed=embed)
            return
        
        embed = await self.create_now_playing_embed(self.now_playing, ctx)
        view = MusicControlView(self)
        await ctx.send(embed=embed, view=view)

    @commands.command(name="stop")
    async def stop_music(self, ctx):
        """Dừng phát nhạc và xóa hàng chờ"""
        if ctx.voice_client:
            await ctx.voice_client.disconnect()
            self.queue.clear()
            self.now_playing = None
            if self.now_playing_message:
                try:
                    await self.now_playing_message.delete()
                except:
                    pass
                self.now_playing_message = None
            await ctx.send("🛑 Đã dừng phát nhạc và xóa danh sách phát")

    @commands.command(name="pause")
    async def pause_music(self, ctx):
        """Tạm dừng nhạc"""
        if ctx.voice_client and ctx.voice_client.is_playing():
            ctx.voice_client.pause()
            await ctx.send("⏸️ Đã tạm dừng phát nhạc")
        else:
            await ctx.send("❌ Không có bài hát nào đang phát")

    @commands.command(name="resume")
    async def resume_music(self, ctx):
        """Tiếp tục phát nhạc"""
        if ctx.voice_client and ctx.voice_client.is_paused():
            ctx.voice_client.resume()
            await ctx.send("▶️ Đã tiếp tục phát nhạc")
        else:
            await ctx.send("❌ Không có bài hát nào đang tạm dừng")

    @commands.command(name="volume")
    async def set_volume(self, ctx, level: int):
        """Điều chỉnh âm lượng (0-100)"""
        if level < 0 or level > 100:
            await ctx.send("❌ Âm lượng phải nằm trong khoảng 0 đến 100.")
            return

        try:
            from pycaw.pycaw import AudioUtilities, IAudioEndpointVolume
            sessions = AudioUtilities.GetAllSessions()
            for session in sessions:
                volume = session.SimpleAudioVolume
                volume.SetMasterVolume(level / 100, None)
            await ctx.send(f"🔊 Đã đặt âm lượng thành {level}%.")
        except Exception as e:
            await ctx.send(f"❌ Không thể điều chỉnh âm lượng: {e}")

    @commands.command(name="clearqueue")
    async def clear_queue(self, ctx):
        """Xóa toàn bộ hàng chờ"""
        if self.queue:
            queue_size = len(self.queue)
            self.queue.clear()
            await ctx.send(f"🗑️ Đã xóa {queue_size} bài hát khỏi hàng chờ!")
        else:
            await ctx.send("❌ Hàng chờ đã trống!")

    @commands.command(name="shuffle")
    async def shuffle_queue(self, ctx):
        """Xáo trộn hàng chờ"""
        if len(self.queue) > 1:
            import random
            random.shuffle(self.queue)
            await ctx.send("🔀 Đã xáo trộn hàng chờ!")
        else:
            await ctx.send("❌ Không đủ bài hát để xáo trộn")

async def setup(bot):
    await bot.add_cog(Music(bot))