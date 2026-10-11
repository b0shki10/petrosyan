import disnake
import time
from datetime import datetime

from disnake.ext import commands
from .connector import connect

page = 1
title = {'all_voicetime': "Таблица лидеров по активности на сервере\n(Начиная с ~16:00 МСК 09.11.2023)",
         "month_voicetime": "Таблица лидеров по активности на сервере\n(Начиная с 00:00 МСК 01.08.2024 по 31.08.2024)"}


class ButtonPage(disnake.ui.View):

    def __init__(self):
        super().__init__(timeout=300)

    @disnake.ui.button(label="Назад", style=disnake.ButtonStyle.blurple, custom_id="backpage")
    async def backpage_button(self, button: disnake.ui.Button, inter: disnake.Interaction):
        global page
        page -= 1
        board = ""

        for i in range(10 * page - 10, 10 * page):
            voicetime = table[i].get(type_time)
            msg_month = table[i]['month_msg'] * 5
            if voicetime >= 3600:
                hour = voicetime // 3600
                minute = (voicetime % 3600) // 60
            else:
                hour = 0
                minute = voicetime // 60
            board += (f"### **{i + 1}. **`{inter.guild.get_member(table[i].get('userid'))} - {msg_month + voicetime} очков` \n **•　　　　{hour} час(ов) "
                      f"{minute} минут** \n**•　　　　{table[i]['month_msg']} сообщений.**\n")

        embed = disnake.Embed(title=title[type_time], description=board, colour=disnake.Colour.blurple(), timestamp=datetime.now())
        embed.set_author(icon_url=inter.author.display_avatar, name=inter.author.name)
        embed.set_footer(text=f"Страница {page}/{max_page}\n{place_top}")
        if page != 1:
            view = ButtonPage()
            await inter.response.edit_message(embed=embed, view=view)
        else:
            view = ButtonPage()
            view.remove_item(view.backpage_button)
            await inter.response.edit_message(embed=embed, view=view)

    @disnake.ui.button(label="Далее", style=disnake.ButtonStyle.blurple, custom_id="nextpage")
    async def nextpage_button(self, button: disnake.ui.Button, inter: disnake.Interaction):
        global page
        page += 1
        board = ""
        if page != max_page:
            for i in range(10 * (page - 1), 10 * page):
                voicetime = table[i].get(type_time)
                msg_month = table[i]['month_msg'] * 5
                if voicetime >= 3600:
                    hour = voicetime // 3600
                    minute = (voicetime % 3600) // 60
                else:
                    hour = 0
                    minute = voicetime // 60
                board += (f"### **{i + 1}. **`{inter.guild.get_member(table[i].get('userid'))} - {msg_month + voicetime} очков` \n **•　　　　{hour} час(ов) "
                          f"{minute} минут** \n**•　　　　{table[i]['month_msg']} сообщений.**\n")

            embed = disnake.Embed(title=title[type_time], description=board, colour=disnake.Colour.blurple(), timestamp=datetime.now())
            embed.set_footer(text=f"Страница {page}/{max_page}\n{place_top}")
            embed.set_author(icon_url=inter.author.display_avatar, name=inter.author.name)

            view = ButtonPage()

            await inter.response.edit_message(embed=embed, view=view)
        else:
            for i in range(10 * page - 10, 10 * (page - 1) + last_people_page):
                voicetime = table[i].get(type_time)
                msg_month = table[i]['month_msg'] * 5
                if voicetime >= 3600:
                    hour = voicetime // 3600
                    minute = (voicetime % 3600) // 60
                else:
                    hour = 0
                    minute = voicetime // 60
                board += (f"### **{i + 1}. **`{inter.guild.get_member(table[i].get('userid'))} - {msg_month + voicetime} очков` \n **•　　　　{hour} час(ов) "
                          f"{minute} минут** \n**•　　　　{table[i]['month_msg']} сообщений.**\n")

            embed = disnake.Embed(title=title[type_time], description=board, colour=disnake.Colour.blurple(), timestamp=datetime.now())
            embed.set_footer(text=f"Страница {page}/{max_page}\n{place_top}")
            embed.set_author(icon_url=inter.author.display_avatar, name=inter.author.name)

            view = ButtonPage()
            view.remove_item(view.nextpage_button)
            await inter.response.edit_message(embed=embed, view=view)


class NewCheckVoice(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @commands.Cog.listener()
    async def on_voice_state_update(self, member: disnake.Member, before: disnake.VoiceState, after: disnake.VoiceState):
        if not member.bot and before.self_stream == after.self_stream and before.self_video == after.self_video:
            if ((before.channel is None or before.afk) and after.channel is not None and not after.afk and
                    not (after.mute or after.self_mute or after.deaf or after.self_deaf)):
                if member.get_role(1127877988420177932) is not None:
                    embed = disnake.Embed(title="", description=f"{member.mention} зашел в войс. Отчет начат в {time.ctime(time.time())}", timestamp=datetime.now())
                    await member.guild.get_channel(1174696500874453062).send(embed=embed)
                else:
                    await member.guild.get_channel(1174696500874453062).send(
                        f"{member.mention} зашел в войс. Отчет начат в {time.ctime(time.time())}")
                base, cur = await connect()
                cur.execute(f"UPDATE members SET voicetime = {time.time()} WHERE userid = {member.id}")
                base.commit()
                base.close()

            if (not (after.mute or after.self_mute or after.deaf or after.self_deaf)
                    and (before.mute or before.self_mute or before.deaf or before.self_deaf) and after.channel is not None
                    and not after.afk):
                if member.get_role(1127877988420177932) is not None:
                    embed = disnake.Embed(title="", description=f"{member.mention} размутился. Отчет начат в {time.ctime(time.time())}", timestamp=datetime.now())
                    await member.guild.get_channel(1174696500874453062).send(embed=embed)
                else:
                    await member.guild.get_channel(1174696500874453062).send(
                        f"{member.mention} размутился. Отчет начат в {time.ctime(time.time())}")
                base, cur = await connect()
                cur.execute(f"UPDATE members SET voicetime = {time.time()} WHERE userid = {member.id}")
                base.commit()
                base.close()

            if ((after.mute or after.self_mute or after.deaf or after.self_deaf) and
                    not (before.mute or before.self_mute or before.deaf or before.self_deaf) and
                    after.channel is not None and not after.afk):
                base, cur = await connect()
                cur.execute(f"SELECT * FROM members WHERE userid = {member.id}")
                user = cur.fetchone()
                time_in_voice = time.time() - user.get('voicetime') + user.get("all_voicetime")
                time_in_voice_month = time.time() - user.get('voicetime') + user.get('month_voicetime')
                time_now = time.time() - user.get('voicetime')
                if member.get_role(1127877988420177932) is not None:
                    embed = disnake.Embed(title="", description=
                    f"{member.mention} замутился. Отчет закончен в {time.ctime(time.time())}. Время в гс: {time_now // 60} минут", timestamp=datetime.now())
                    await member.guild.get_channel(1174696500874453062).send(embed=embed)
                else:
                    await member.guild.get_channel(1174696500874453062).send(
                        f"{member.mention} замутился. Отчет закончен в {time.ctime(time.time())}. Время в гс: {time_now // 60} минут")
                if user.get('voicetime') != 0:
                    cur.execute(f"UPDATE members SET all_voicetime = {time_in_voice} WHERE userid = {member.id}")
                    base.commit()
                    cur.execute(f"UPDATE members SET month_voicetime = {time_in_voice_month} WHERE userid = {member.id}")
                    base.commit()
                    cur.execute(f"UPDATE members SET voicetime = 0 WHERE userid = {member.id}")
                    base.commit()
                base.close()

            if (after.channel is None or after.afk) and before.channel is not None and not before.afk:
                base, cur = await connect()
                cur.execute(f"SELECT * FROM members WHERE userid = {member.id}")
                user = cur.fetchone()
                time_in_voice = time.time() - user.get('voicetime') + user.get('all_voicetime')
                time_in_voice_month = time.time() - user.get('voicetime') + user.get('month_voicetime')
                time_now = time.time() - user.get('voicetime')
                if member.get_role(1127877988420177932) is not None:
                    embed = disnake.Embed(title="", description=f"{member.mention} вышел из войса. Отчет закончен в {time.ctime(time.time())}. "
                                                                f"Время в гс: {time_now // 60} минут", timestamp=datetime.now())
                    await member.guild.get_channel(1174696500874453062).send(embed=embed)
                else:
                    await member.guild.get_channel(1174696500874453062).send(
                        f"{member.mention} вышел из войса. Отчет закончен в {time.ctime(time.time())}. Время в гс: {time_now // 60} минут")
                if user.get('voicetime') != 0:
                    cur.execute(f"UPDATE members SET all_voicetime = {time_in_voice} WHERE userid = {member.id}")
                    base.commit()
                    cur.execute(f"UPDATE members SET month_voicetime = {time_in_voice_month} WHERE userid = {member.id}")
                    base.commit()
                    cur.execute(f"UPDATE members SET voicetime = 0 WHERE userid = {member.id}")
                    base.commit()
                base.close()

    @commands.Cog.listener()
    async def on_message(self, msg: disnake.Message):
        if not msg.author.bot and len(msg.attachments) == 0:
            base, cur = await connect()
            cur.execute(f"SELECT * FROM members WHERE userid = {msg.author.id}")
            auth = cur.fetchone()
            if time.time() - auth['time_msg'] >= 5:
                cur.execute(f"UPDATE members SET month_msg = {auth['month_msg'] + 1} WHERE userid = {msg.author.id}")
                base.commit()
                cur.execute(f"UPDATE members SET time_msg = {time.time()} WHERE userid = {msg.author.id}")
                base.commit()
            base.close()

    @commands.Cog.listener()
    async def on_message_delete(self, msg: disnake.Message):
        if not msg.author.bot:
            base, cur = await connect()
            cur.execute(f"SELECT * FROM members WHERE userid = {msg.author.id}")
            auth = cur.fetchone()
            cur.execute(f"UPDATE members SET month_msg = {auth['month_msg'] - 1} WHERE userid = {msg.author.id}")
            base.commit()
            base.close()

    @commands.slash_command(name="top", description="Таблица лидеров по активности на сервере")
    async def top(self, inter: disnake.ApplicationCommandInteraction, choice: str = commands.Param(choices=["Месяц(КОНКУРС)", "Всеобщий"],
                                                                                                   name="тип_таблицы")):
        global table, max_page, last_people_page, place_top, type_time, page
        base, cur = await connect()
        user = inter.author
        board = ""
        count = 0
        page = 1
        view = ButtonPage()
        view = view.remove_item(view.backpage_button)
        choice_dict = {"Всеобщий": "all_voicetime", "Месяц(КОНКУРС)": "month_voicetime"}
        type_time = choice_dict[choice]

        cur.execute(f"SELECT * FROM members WHERE {type_time} != 0 OR month_msg != 0")
        table = cur.fetchall()
        table = sorted(table, key=lambda p: p[choice_dict[choice]] + (p['month_msg'] * 25), reverse=True)
        max_page = len(table) // 10 + 1
        last_people_page = len(table) % 10

        if max_page == 1:
            for i in range(0, len(table)):
                voicetime = table[i].get(type_time)
                msg_month = table[i]['month_msg'] * 5
                if voicetime >= 3600:
                    hour = voicetime // 3600
                    minute = (voicetime % 3600) // 60
                else:
                    hour = 0
                    minute = voicetime // 60
                board += (f"### **{i + 1}. **`{inter.guild.get_member(table[i].get('userid'))} - {msg_month + voicetime} очков` \n **•　　　　{hour} час(ов) "
                          f"{minute} минут** \n**•　　　　{table[i]['month_msg']} сообщений.**\n")
            view.remove_item(view.nextpage_button)
        else:
            for i in range(0, 10):
                voicetime = table[i].get(type_time)
                msg_month = table[i]['month_msg'] * 5
                if voicetime >= 3600:
                    hour = voicetime // 3600
                    minute = (voicetime % 3600) // 60
                else:
                    hour = 0
                    minute = voicetime // 60
                board += (f"### **{i + 1}. **`{inter.guild.get_member(table[i].get('userid'))} - {msg_month + voicetime} очков` \n **•　　　　{hour} час(ов) "
                          f"{minute} минут** \n**•　　　　{table[i]['month_msg']} сообщений.**\n")
        embed = disnake.Embed(title=title[type_time], description=board, colour=disnake.Colour.blurple(), timestamp=datetime.now())

        for i in table:
            count += 1
            if user.id == i.get("userid"):
                place_top = f"Твое место в топе: {count}"
                break
            else:
                place_top = "Тебя нет в топе :("

        embed.set_footer(text=f"Страница 1/{max_page}\n{place_top}")
        embed.set_author(icon_url=inter.author.display_avatar, name=inter.author.name)
        base.close()
        await inter.response.send_message(embed=embed, view=view)


def setup(bot):
    bot.add_cog(NewCheckVoice(bot))
