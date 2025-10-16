# -*- coding: utf-8 -*-
# @Author: Your name
# @Date:   2025-10-15 21:42:13
# @Last Modified by:   Your name
# @Last Modified time: 2025-10-16 22:35:15

import discord
from discord.ext import commands
import json
import os
import asyncio
import random
from datetime import datetime, timedelta
from utils.config import ADMIN_IDS
from utils.logger import Logger

class Economy(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        self.logger = Logger(bot)
        
        # File paths
        self.data_file = "data/economy.json"
        self.shop_file = "data/shop_items.json"
        
        # Ensure data directory exists
        os.makedirs("data", exist_ok=True)
        
        # Default shop items
        self.default_shop = {
            "1": {
                "name": "🎨 Custom Color Role",
                "price": 5000,
                "description": "Role màu sắc tùy chỉnh",
                "type": "role"
            },
            "2": {
                "name": "🌟 VIP Role", 
                "price": 10000,
                "description": "Role VIP đặc biệt",
                "type": "role"
            },
            "3": {
                "name": "💰 Money Boost",
                "price": 3000,
                "description": "x2 tiền kiếm được trong 24h",
                "type": "boost"
            },
            "4": {
                "name": "🎉 Mystery Box",
                "price": 1500,
                "description": "Hộp bí ẩn - may rủi!",
                "type": "mystery"
            },
            # THÊM ITEM MỚI VÀO ĐÂY
            "5": {
                "name": "🛡️ Premium Role",
                "price": 8000,
                "description": "Role Premium với màu độc quyền",
                "type": "role"
            },
            "6": {
                "name": "⚡ Speed Boost",
                "price": 4000,
                "description": "Giảm cooldown work/crime 50% trong 12h",
                "type": "boost"
            },
            "7": {
                "name": "🎁 Lucky Box",
                "price": 2000,
                "description": "Hộp may mắn - phần thưởng ngẫu nhiên!",
                "type": "mystery"
            }
        }
        
        # Khởi tạo dữ liệu
        self.user_data = {}
        self.shop_items = {}
        self.load_data()

    def load_data(self):
        """Load economy data"""
        try:
            if os.path.exists("data/economy.json"):
                with open("data/economy.json", "r", encoding="utf-8") as f:
                    self.user_data = json.load(f)
            
            if os.path.exists("data/shop_items.json"):
                with open("data/shop_items.json", "r", encoding="utf-8") as f:
                    self.shop_items = json.load(f)
            else:
                self.shop_items = self.default_shop.copy()
                self.save_shop()
                    
            print("✅ Đã tải dữ liệu economy system")
        except Exception as e:
            print(f"❌ Lỗi khi tải dữ liệu economy: {e}")
            self.user_data = {}
            self.shop_items = self.default_shop.copy()

    def save_data(self):
        """Save user economy data"""
        try:
            with open("data/economy.json", "w", encoding="utf-8") as f:
                json.dump(self.user_data, f, ensure_ascii=False, indent=2)
        except Exception as e:
            print(f"❌ Lỗi khi lưu economy data: {e}")

    def save_shop(self):
        """Save shop items"""
        try:
            with open("data/shop_items.json", "w", encoding="utf-8") as f:
                json.dump(self.shop_items, f, ensure_ascii=False, indent=2)
        except Exception as e:
            print(f"❌ Lỗi khi lưu shop items: {e}")

    def get_user_data(self, user_id):
        """Get or create user economy data"""
        user_id = str(user_id)
        if user_id not in self.user_data:
            self.user_data[user_id] = {
                'balance': 1000,
                'bank': 0,
                'inventory': {},
                'daily_streak': 0,
                'last_daily': None,
                'last_work': None,
                'last_crime': None,
                'boosts': {}
            }
        return self.user_data[user_id]

    @commands.command(name="balance")
    async def check_balance(self, ctx, member: discord.Member = None):
        """Kiểm tra số dư - #balance [@user]"""
        try:
            if not member:
                member = ctx.author
            
            user_data = self.get_user_data(member.id)
            balance = user_data['balance']
            bank = user_data['bank']
            total = balance + bank
            
            embed = discord.Embed(
                title=f"💰 SỐ DƯ CỦA {member.display_name}",
                color=discord.Color.gold()
            )
            
            embed.add_field(name="💵 Tiền mặt", value=f"**{balance:,}** 🪙", inline=True)
            embed.add_field(name="🏦 Ngân hàng", value=f"**{bank:,}** 🪙", inline=True)
            embed.add_field(name="📊 Tổng cộng", value=f"**{total:,}** 🪙", inline=True)
            
            # Xếp hạng
            sorted_users = sorted(
                [(uid, data['balance'] + data['bank']) for uid, data in self.user_data.items()],
                key=lambda x: x[1],
                reverse=True
            )
            rank = next((i for i, (uid, _) in enumerate(sorted_users, 1) if uid == str(member.id)), "N/A")
            
            embed.add_field(name="🏆 Xếp hạng", value=f"**#{rank}**", inline=True)
            embed.add_field(name="📈 Daily Streak", value=f"**{user_data['daily_streak']}** ngày", inline=True)
            
            # Boosts active
            boosts = user_data.get('boosts', {})
            if boosts:
                boost_text = "\n".join([f"• {k}: {v}h còn lại" for k, v in boosts.items()])
                embed.add_field(name="🚀 Boosts", value=boost_text, inline=False)
            
            embed.set_thumbnail(url=member.display_avatar.url)
            
            await ctx.send(embed=embed)
            
        except Exception as e:
            await ctx.send(f"❌ Lỗi khi kiểm tra số dư: {str(e)}")

    @commands.command(name="daily")
    async def daily_reward(self, ctx):
        """Nhận thưởng hàng ngày - #daily"""
        try:
            user_data = self.get_user_data(ctx.author.id)
            now = datetime.now()
            
            # Kiểm tra cooldown
            if user_data['last_daily']:
                last_daily = datetime.fromtimestamp(user_data['last_daily'])
                if (now - last_daily).days < 1:
                    next_daily = last_daily + timedelta(days=1)
                    await ctx.send(f"⏰ Bạn đã nhận thưởng hôm nay rồi! Quay lại <t:{int(next_daily.timestamp())}:R>")
                    return
            
            # Tính toán reward
            base_reward = 1000
            streak = user_data['daily_streak']
            
            # Bonus theo streak
            if streak >= 7:
                bonus = base_reward * 2  # x2 sau 7 ngày
            elif streak >= 30:
                bonus = base_reward * 3  # x3 sau 30 ngày
            else:
                bonus = base_reward + (streak * 50)  # +50 mỗi ngày
            
            # Cập nhật dữ liệu
            user_data['balance'] += bonus
            user_data['daily_streak'] += 1
            user_data['last_daily'] = now.timestamp()
            self.save_data()
            
            embed = discord.Embed(
                title="🎁 THƯỞNG HÀNG NGÀY",
                description=f"Chúc mừng {ctx.author.mention} đã nhận thưởng!",
                color=discord.Color.green()
            )
            
            embed.add_field(name="💰 Nhận được", value=f"**{bonus:,}** 🪙", inline=True)
            embed.add_field(name="📊 Daily Streak", value=f"**{user_data['daily_streak']}** ngày", inline=True)
            embed.add_field(name="💵 Số dư mới", value=f"**{user_data['balance']:,}** 🪙", inline=True)
            
            if streak >= 6:  # Sắp được bonus
                embed.add_field(
                    name="🎯 Sắp đạt bonus!",
                    value=f"Còn **{7 - streak}** ngày nữa để nhận x2 reward!",
                    inline=False
                )
            
            await ctx.send(embed=embed)
            
        except Exception as e:
            await ctx.send(f"❌ Lỗi khi nhận daily: {str(e)}")

    @commands.command(name="work")
    async def work_command(self, ctx):
        """Làm việc kiếm tiền - #work"""
        try:
            user_data = self.get_user_data(ctx.author.id)
            now = datetime.now().timestamp()
            
            # Cooldown 1 giờ
            if user_data.get('last_work') and (now - user_data['last_work']) < 3600:
                next_work = user_data['last_work'] + 3600
                await ctx.send(f"⏰ Bạn đã làm việc gần đây! Làm lại <t:{int(next_work)}:R>")
                return
            
            # Tính toán thu nhập
            base_income = random.randint(500, 1000)
            
            # Bonus từ boosts
            boosts = user_data.get('boosts', {})
            if 'money' in boosts:
                base_income *= 2
            
            # Công việc ngẫu nhiên
            jobs = [
                {"name": "👨‍💼 Lập trình viên", "income": base_income},
                {"name": "👨‍🍳 Đầu bếp", "income": base_income},
                {"name": "👷 Công nhân", "income": base_income},
                {"name": "🎨 Họa sĩ", "income": base_income},
                {"name": "📚 Gia sư", "income": base_income},
            ]
            
            job = random.choice(jobs)
            income = job['income']
            
            # Cập nhật dữ liệu
            user_data['balance'] += income
            user_data['last_work'] = now
            self.save_data()
            
            embed = discord.Embed(
                title="💼 CÔNG VIỆC HOÀN THÀNH",
                description=f"{ctx.author.mention} đã làm việc và kiếm được tiền!",
                color=discord.Color.blue()
            )
            
            embed.add_field(name="🏢 Công việc", value=job['name'], inline=True)
            embed.add_field(name="💰 Thu nhập", value=f"**{income:,}** 🪙", inline=True)
            embed.add_field(name="💵 Số dư mới", value=f"**{user_data['balance']:,}** 🪙", inline=True)
            
            if 'money' in boosts:
                embed.add_field(name="🚀 Boost", value="Đang có x2 Money Boost!", inline=True)
            
            await ctx.send(embed=embed)
            
        except Exception as e:
            await ctx.send(f"❌ Lỗi khi làm việc: {str(e)}")

    @commands.command(name="crime")
    async def crime_command(self, ctx):
        """Thực hiện hành vi phạm tội (may rủi) - #crime"""
        try:
            user_data = self.get_user_data(ctx.author.id)
            now = datetime.now().timestamp()
            
            # Cooldown 2 giờ
            if user_data.get('last_crime') and (now - user_data['last_crime']) < 7200:
                next_crime = user_data['last_crime'] + 7200
                await ctx.send(f"⏰ Bạn cần nghỉ ngơi! Thử lại <t:{int(next_crime)}:R>")
                return
            
            # Tỷ lệ thành công 60%
            success = random.random() < 0.6
            
            if success:
                # Thành công - kiếm tiền
                reward = random.randint(1000, 3000)
                user_data['balance'] += reward
                message = f"✅ **Thành công!** Bạn đã kiếm được **{reward:,}** 🪙"
                color = discord.Color.green()
            else:
                # Thất bại - mất tiền
                penalty = random.randint(500, 1500)
                user_data['balance'] = max(0, user_data['balance'] - penalty)
                message = f"❌ **Bị bắt!** Bạn mất **{penalty:,}** 🪙"
                color = discord.Color.red()
            
            user_data['last_crime'] = now
            self.save_data()
            
            embed = discord.Embed(
                title="🕵️ HÀNH VI PHẠM TỘI",
                description=message,
                color=color
            )
            
            embed.add_field(name="💵 Số dư mới", value=f"**{user_data['balance']:,}** 🪙", inline=True)
            
            await ctx.send(embed=embed)
            
        except Exception as e:
            await ctx.send(f"❌ Lỗi khi thực hiện crime: {str(e)}")

    @commands.command(name="shop")
    async def show_shop(self, ctx):
        """Hiển thị cửa hàng - #shop"""
        try:
            embed = discord.Embed(
                title="🏪 CỬA HÀNG",
                description="Sử dụng `#buy <mã_số>` để mua vật phẩm",
                color=discord.Color.gold()
            )
            
            for item_id, item in self.shop_items.items():
                embed.add_field(
                    name=f"{item['name']} - {item['price']:,} 🪙",
                    value=f"**Mã:** `{item_id}`\n{item['description']}",
                    inline=True
                )
            
            embed.set_footer(text=f"Sử dụng #buy <mã_số> để mua hàng")
            
            await ctx.send(embed=embed)
            
        except Exception as e:
            await ctx.send(f"❌ Lỗi khi hiển thị shop: {str(e)}")

    @commands.command(name="buy")
    async def buy_item(self, ctx, item_id: str):
        """Mua vật phẩm từ cửa hàng - #buy [mã_số]"""
        try:
            if item_id not in self.shop_items:
                await ctx.send("❌ Mã vật phẩm không tồn tại! Dùng `#shop` để xem danh sách.")
                return
            
            item = self.shop_items[item_id]
            user_data = self.get_user_data(ctx.author.id)
            
            if user_data['balance'] < item['price']:
                await ctx.send(f"❌ Bạn không đủ tiền! Cần **{item['price']:,}** 🪙")
                return
            
            # Xử lý mua hàng
            user_data['balance'] -= item['price']
            
            if item['type'] == 'role':
                # Tạo hoặc cấp role
                role_name = f"Color-{ctx.author.name}"
                role = discord.utils.get(ctx.guild.roles, name=role_name)
                
                if not role:
                    role = await ctx.guild.create_role(
                        name=role_name,
                        color=discord.Color.random(),
                        reason=f"Custom role for {ctx.author}"
                    )
                
                await ctx.author.add_roles(role)
                message = f"✅ Đã mua {item['name']} và nhận role {role.mention}"
                
            elif item['type'] == 'boost':
                # Thêm boost
                if 'boosts' not in user_data:
                    user_data['boosts'] = {}
                
                user_data['boosts']['money'] = 24  # 24 hours
                message = f"✅ Đã kích hoạt {item['name']} trong 24h!"
                
            elif item['type'] == 'mystery':
                # Hộp bí ẩn
                rewards = [
                    {"type": "money", "value": random.randint(1000, 5000), "name": "tiền"},
                    {"type": "item", "value": "special", "name": "vật phẩm đặc biệt"},
                    {"type": "nothing", "value": 0, "name": "không có gì"}
                ]
                
                reward = random.choice(rewards)
                
                if reward['type'] == 'money':
                    user_data['balance'] += reward['value']
                    message = f"🎁 Trong hộp có **{reward['value']:,}** 🪙!"
                elif reward['type'] == 'item':
                    message = "🎁 Trong hộp có vật phẩm đặc biệt! (Coming soon)"
                else:
                    message = "🎁 Hộp trống rỗng... Thử lại lần sau!"
            
            # Thêm vào inventory
            if 'inventory' not in user_data:
                user_data['inventory'] = {}
            
            if item['name'] not in user_data['inventory']:
                user_data['inventory'][item['name']] = 0
            
            user_data['inventory'][item['name']] += 1
            self.save_data()
            
            embed = discord.Embed(
                title="🛒 MUA HÀNG THÀNH CÔNG",
                description=message,
                color=discord.Color.green()
            )
            
            embed.add_field(name="🛍️ Vật phẩm", value=item['name'], inline=True)
            embed.add_field(name="💵 Đã trả", value=f"**{item['price']:,}** 🪙", inline=True)
            embed.add_field(name="💰 Số dư mới", value=f"**{user_data['balance']:,}** 🪙", inline=True)
            
            await ctx.send(embed=embed)
            
        except Exception as e:
            await ctx.send(f"❌ Lỗi khi mua hàng: {str(e)}")

    @commands.command(name="inventory")
    async def show_inventory(self, ctx, member: discord.Member = None):
        """Xem kho đồ - #inventory [@user]"""
        try:
            if not member:
                member = ctx.author
            
            user_data = self.get_user_data(member.id)
            inventory = user_data.get('inventory', {})
            
            if not inventory:
                await ctx.send(f"📦 {member.mention} không có vật phẩm nào!")
                return
            
            embed = discord.Embed(
                title=f"🎒 KHO ĐỒ CỦA {member.display_name}",
                color=discord.Color.blue()
            )
            
            for item_name, quantity in inventory.items():
                embed.add_field(
                    name=item_name,
                    value=f"Số lượng: **{quantity}**",
                    inline=True
                )
            
            await ctx.send(embed=embed)
            
        except Exception as e:
            await ctx.send(f"❌ Lỗi khi xem inventory: {str(e)}")

    @commands.command(name="transfer")
    async def transfer_money(self, ctx, member: discord.Member, amount: int):
        """Chuyển tiền cho người khác - #transfer @user [số_tiền]"""
        try:
            if member == ctx.author:
                await ctx.send("❌ Bạn không thể chuyển tiền cho chính mình!")
                return
            
            if amount <= 0:
                await ctx.send("❌ Số tiền phải lớn hơn 0!")
                return
            
            sender_data = self.get_user_data(ctx.author.id)
            receiver_data = self.get_user_data(member.id)
            
            if sender_data['balance'] < amount:
                await ctx.send(f"❌ Bạn không đủ tiền! Số dư: **{sender_data['balance']:,}** 🪙")
                return
            
            # Thực hiện chuyển tiền
            sender_data['balance'] -= amount
            receiver_data['balance'] += amount
            self.save_data()
            
            embed = discord.Embed(
                title="💸 CHUYỂN TIỀN THÀNH CÔNG",
                color=discord.Color.green()
            )
            
            embed.add_field(name="👤 Người gửi", value=ctx.author.mention, inline=True)
            embed.add_field(name="👤 Người nhận", value=member.mention, inline=True)
            embed.add_field(name="💰 Số tiền", value=f"**{amount:,}** 🪙", inline=True)
            embed.add_field(name="💵 Số dư mới", value=f"**{sender_data['balance']:,}** 🪙", inline=True)
            
            await ctx.send(embed=embed)
            
            # Thông báo cho người nhận
            try:
                notify_embed = discord.Embed(
                    title="🎁 BẠN VỪA NHẬN ĐƯỢC TIỀN!",
                    description=f"{ctx.author.mention} đã chuyển cho bạn **{amount:,}** 🪙",
                    color=discord.Color.gold()
                )
                await member.send(embed=notify_embed)
            except:
                pass  # User chặn DM
            
        except Exception as e:
            await ctx.send(f"❌ Lỗi khi chuyển tiền: {str(e)}")

    @commands.command(name="addmoney")
    @commands.check(lambda ctx: ctx.author.id in ADMIN_IDS)
    async def add_money(self, ctx, member: discord.Member, amount: int):
        """Thêm tiền cho thành viên (Admin only) - #addmoney @user [số_tiền]"""
        try:
            user_data = self.get_user_data(member.id)
            user_data['balance'] += amount
            self.save_data()
            
            embed = discord.Embed(
                title="💰 ĐÃ THÊM TIỀN",
                color=discord.Color.green()
            )
            
            embed.add_field(name="👤 Thành viên", value=member.mention, inline=True)
            embed.add_field(name="💵 Số tiền", value=f"**+{amount:,}** 🪙", inline=True)
            embed.add_field(name="💰 Số dư mới", value=f"**{user_data['balance']:,}** 🪙", inline=True)
            
            await ctx.send(embed=embed)
            self.logger.log_action(f"{ctx.author} đã thêm {amount} tiền cho {member}")
            
        except Exception as e:
            await ctx.send(f"❌ Lỗi khi thêm tiền: {str(e)}")

    @commands.command(name="addshopitem")
    @commands.check(lambda ctx: ctx.author.id in ADMIN_IDS)
    async def add_shop_item(self, ctx, item_id: str, price: int, item_type: str, *, item_info: str):
        """Thêm vật phẩm vào cửa hàng - #addshopitem <mã> <giá> <loại> <tên|mô_tả>"""
        try:
            # Parse item info (format: "Tên Vật Phẩm | Mô tả chi tiết")
            if "|" in item_info:
                name, description = item_info.split("|", 1)
                name = name.strip()
                description = description.strip()
            else:
                name = item_info
                description = "Không có mô tả"
            
            # Kiểm tra item_id đã tồn tại chưa
            if item_id in self.shop_items:
                await ctx.send(f"❌ Mã `{item_id}` đã tồn tại! Hãy chọn mã khác.")
                return
            
            # Kiểm tra loại item hợp lệ
            valid_types = ["role", "boost", "mystery", "item"]
            if item_type.lower() not in valid_types:
                await ctx.send(f"❌ Loại không hợp lệ! Các loại hợp lệ: {', '.join(valid_types)}")
                return
            
            # Thêm item mới
            self.shop_items[item_id] = {
                "name": name,
                "price": price,
                "description": description,
                "type": item_type.lower()
            }
            self.save_shop()
            
            embed = discord.Embed(
                title="✅ ĐÃ THÊM VẬT PHẨM VÀO CỬA HÀNG",
                color=discord.Color.green()
            )
            embed.add_field(name="🆔 Mã vật phẩm", value=item_id, inline=True)
            embed.add_field(name="🛍️ Tên", value=name, inline=True)
            embed.add_field(name="💰 Giá", value=f"{price:,} 🪙", inline=True)
            embed.add_field(name="📝 Loại", value=item_type, inline=True)
            embed.add_field(name="📄 Mô tả", value=description, inline=False)
            
            await ctx.send(embed=embed)
            self.logger.log_action(f"{ctx.author} đã thêm vật phẩm {name} vào shop")
            
        except Exception as e:
            await ctx.send(f"❌ Lỗi khi thêm vật phẩm: {str(e)}")

    @commands.command(name="editshopitem")
    @commands.check(lambda ctx: ctx.author.id in ADMIN_IDS)
    async def edit_shop_item(self, ctx, item_id: str, field: str, *, new_value: str):
        """Chỉnh sửa vật phẩm trong cửa hàng - #editshopitem <mã> <tên|giá|mô_tả|loại> <giá_trị_mới>"""
        try:
            if item_id not in self.shop_items:
                await ctx.send("❌ Mã vật phẩm không tồn tại!")
                return
            
            item = self.shop_items[item_id]
            field = field.lower()
            
            if field == "tên":
                item["name"] = new_value
            elif field == "giá":
                try:
                    item["price"] = int(new_value)
                except ValueError:
                    await ctx.send("❌ Giá phải là số!")
                    return
            elif field == "mô_tả":
                item["description"] = new_value
            elif field == "loại":
                valid_types = ["role", "boost", "mystery", "item"]
                if new_value.lower() not in valid_types:
                    await ctx.send(f"❌ Loại không hợp lệ! Các loại hợp lệ: {', '.join(valid_types)}")
                    return
                item["type"] = new_value.lower()
            else:
                await ctx.send("❌ Trường không hợp lệ! Các trường: tên, giá, mô_tả, loại")
                return
            
            self.save_shop()
            
            embed = discord.Embed(
                title="✏️ ĐÃ CHỈNH SỬA VẬT PHẨM",
                color=discord.Color.blue()
            )
            embed.add_field(name="🆔 Mã", value=item_id, inline=True)
            embed.add_field(name="📝 Trường", value=field, inline=True)
            embed.add_field(name="🔄 Giá trị mới", value=new_value, inline=True)
            
            await ctx.send(embed=embed)
            
        except Exception as e:
            await ctx.send(f"❌ Lỗi khi chỉnh sửa: {str(e)}")

    @commands.command(name="removeshopitem")
    @commands.check(lambda ctx: ctx.author.id in ADMIN_IDS)
    async def remove_shop_item(self, ctx, item_id: str):
        """Xóa vật phẩm khỏi cửa hàng - #removeshopitem <mã>"""
        try:
            if item_id not in self.shop_items:
                await ctx.send("❌ Mã vật phẩm không tồn tại!")
                return
            
            removed_item = self.shop_items.pop(item_id)
            self.save_shop()
            
            embed = discord.Embed(
                title="🗑️ ĐÃ XÓA VẬT PHẨM",
                color=discord.Color.green()
            )
            embed.add_field(name="🆔 Mã", value=item_id, inline=True)
            embed.add_field(name="🛍️ Tên", value=removed_item["name"], inline=True)
            embed.add_field(name="💰 Giá cũ", value=f"{removed_item['price']:,} 🪙", inline=True)
            
            await ctx.send(embed=embed)
            self.logger.log_action(f"{ctx.author} đã xóa vật phẩm {removed_item['name']} khỏi shop")
            
        except Exception as e:
            await ctx.send(f"❌ Lỗi khi xóa vật phẩm: {str(e)}")

    @commands.command(name="shopinfo")
    @commands.check(lambda ctx: ctx.author.id in ADMIN_IDS)
    async def shop_info(self, ctx):
        """Thông tin quản lý cửa hàng - #shopinfo"""
        try:
            total_items = len(self.shop_items)
            total_value = sum(item["price"] for item in self.shop_items.values())
            
            # Phân loại items
            type_count = {}
            for item in self.shop_items.values():
                item_type = item["type"]
                type_count[item_type] = type_count.get(item_type, 0) + 1
            
            embed = discord.Embed(
                title="🏪 THÔNG TIN CỬA HÀNG",
                color=discord.Color.gold()
            )
            
            embed.add_field(name="📦 Tổng vật phẩm", value=f"**{total_items}** items", inline=True)
            embed.add_field(name="💰 Tổng giá trị", value=f"**{total_value:,}** 🪙", inline=True)
            
            # Thống kê theo loại
            type_stats = "\n".join([f"• **{t}**: {c} items" for t, c in type_count.items()])
            embed.add_field(name="📊 Phân loại", value=type_stats, inline=False)
            
            # Top 5 item đắt nhất
            expensive_items = sorted(
                self.shop_items.items(),
                key=lambda x: x[1]["price"],
                reverse=True
            )[:5]
            
            if expensive_items:
                top_items = "\n".join([
                    f"• `{id}`: {item['name']} - {item['price']:,} 🪙" 
                    for id, item in expensive_items
                ])
                embed.add_field(name="🏆 Top đắt nhất", value=top_items, inline=False)
            
            await ctx.send(embed=embed)
            
        except Exception as e:
            await ctx.send(f"❌ Lỗi khi lấy thông tin shop: {str(e)}")

async def setup(bot):
    await bot.add_cog(Economy(bot))