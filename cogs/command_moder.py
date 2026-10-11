import disnake
import time
import requests

from .connector import connect
from disnake.ext import commands, tasks


class CommandsModer(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @staticmethod
    async def givewarn(inter: disnake.ApplicationCommandInteraction, user: disnake.Member, type_warn: str, reason: str, ct: int):
        base, cur = await connect()
        cur.execute(f"SELECT * FROM members WHERE userid = {user.id}")
        userinfo = cur.fetchone()
        warn = 0

        if type_warn == "Устный":
            ust_warn = userinfo.get("ust_warn") + ct
            if ust_warn == 1:
                cur.execute(f"UPDATE members SET ust_warn = {ust_warn} WHERE userid = {user.id}")
                base.commit()
                cur.execute(f"UPDATE members SET time = {time.time()} WHERE userid = {user.id}")
                base.commit()
                await inter.send(f"Модератор {inter.author.mention} выдал устное предупреждение[{ust_warn}/2] {user.mention}. Причина: {reason}")
                logchan = 1265981154679586937
                embed = disnake.Embed(title="", description=f"**Модератор {inter.author.mention} выдал устное предупреждение[{ust_warn}/2] {user.mention}. Причина: {reason}**",
                                      colour=disnake.Colour.orange())
                embed.add_field(name=str(time.ctime(time.time() + 10800)), value="", inline=False)
                embed.set_author(name=inter.user.name, icon_url=inter.user.display_avatar)
                await inter.guild.get_channel(logchan).send(embed=embed)
            elif ust_warn == 2:
                warn = userinfo.get('warn') + 1
                cur.execute(f"UPDATE members SET ust_warn = 0 WHERE userid = {user.id}")
                base.commit()
                cur.execute(f"UPDATE members SET warn = {warn} WHERE userid = {user.id}")
                base.commit()
                await inter.send(f"Модератор {inter.author.mention} выдал строгое предупреждение[{warn}/3] {user.mention}. Причина: 2/2")
                logchan = 1265981154679586937
                embed = disnake.Embed(title="", description=f"**Модератор {inter.author.mention} выдал строгое предупреждение[{warn}/3] {user.mention}. Причина: 2/2**",
                                      colour=disnake.Colour.orange())
                embed.set_author(name=inter.user.name, icon_url=inter.user.display_avatar)
                embed.add_field(name=str(time.ctime(time.time() + 10800)), value="", inline=False)
                await inter.guild.get_channel(logchan).send(embed=embed)
            else:
                await inter.send("Введено некорректное число предупреждений, попробуйте ещё раз", ephemeral=True)
        if type_warn == "Строгий":
            warn = userinfo.get("warn") + ct
            if warn > 3:
                await inter.send("Введено некорректное число предупреждений, попробуйте ещё раз", ephemeral=True)
                warn = 0
            else:
                cur.execute(f"UPDATE members SET warn = {warn} WHERE userid = {user.id}")
                base.commit()
                cur.execute(f"UPDATE members SET time = {time.time()} WHERE userid = {user.id}")
                base.commit()
                await inter.send(f"Модератор {inter.author.mention} выдал строгое предупреждение[{warn}/3] {user.mention}. Причина: {reason}")
                logchan = 1265981154679586937
                embed = disnake.Embed(title="", description=f"**Модератор {inter.author.mention} выдал строгое предупреждение[{warn}/3] {user.mention}. Причина: {reason}**",
                                      colour=disnake.Colour.orange())
                embed.add_field(name=str(time.ctime(time.time() + 10800)), value="", inline=False)
                embed.set_author(name=inter.user.name, icon_url=inter.user.display_avatar)
                await inter.guild.get_channel(logchan).send(embed=embed)

        if 0 < warn < 3:
            time_timeout = {1: 43200, 2: 86400}
            try:
                await user.timeout(duration=time_timeout.get(warn), reason=f"{reason} by {inter.author.mention}")
                logchan = 1265981154679586937
                embed = disnake.Embed(title="", description=f"**{inter.bot.user.mention} выдал тайм-аут на {(time_timeout.get(warn)) // 3600} часов. Причина: {reason} by {inter.author.mention}**", colour=disnake.Colour.orange())
                embed.set_author(name=inter.user.name, icon_url=inter.user.display_avatar)
                embed.add_field(name=str(time.ctime(time.time() + 10800)), value="", inline=False)
                await inter.guild.get_channel(logchan).send(embed=embed)
            except disnake.errors.Forbidden:
                await inter.send("Не удалось выдать наказание")
        if warn >= 3:
            cur.execute(f"UPDATE members SET warn = 0 WHERE userid = {user.id}")
            base.commit()
            cur.execute(f"UPDATE members SET ust_warn = 0 WHERE userid = {user.id}")
            base.commit()
            cur.execute(f"UPDATE members SET time = NULL WHERE userid = {user.id}")
            base.commit()
            if userinfo.get("first_ban") == 0:
                cur.execute(f"UPDATE members SET first_ban = 1 WHERE userid = {user.id}")
                base.commit()
                try:
                    await user.timeout(duration=604800, reason=f"3 преда by {inter.author.mention}")
                    await inter.send(f"Модератор {inter.author.mention} выдал {user.mention} таймаут на 7 дней. Причина: 3/3")

                except disnake.errors.Forbidden:
                    await inter.send("Не удалось выдать наказание")
            else:
                try:
                    await user.ban(reason=f"3 преда x2 by {inter.author.mention}")
                    await inter.send(f"Модератор {inter.author.mention} забанил навсегда {user.mention}. Причина: Повторное 3/3")
                except disnake.errors.Forbidden:
                    await inter.send("Не удалось выдать наказание")
                cur.execute(f"DELETE FROM members WHERE userid = {user.id}")
                base.commit()
        base.close()

    @commands.Cog.listener()
    async def on_member_join(self, member):
        base, cur = await connect()
        cur.execute(f"INSERT INTO members (userid, name) VALUES ({member.id}, '{member.name}')")
        base.commit()
        base.close()
        checkrole = member.get_role(1128006036293423114)
        if checkrole is None:
            await member.add_roles(member.guild.get_role(1128006036293423114))

    @commands.Cog.listener()
    async def on_raw_member_remove(self, payload):
        base, cur = await connect()
        cur.execute(f"DELETE FROM members WHERE userid = {payload.user.id}")
        base.commit()
        base.close()

    @commands.slash_command(name="unwarn", description="Снять варн пользователю")
    @commands.has_permissions(ban_members=True)
    async def unwarn(self, inter: disnake.ApplicationCommandInteraction,
                     user: disnake.Member = commands.Param(name="пользователь"),
                     type_warn=commands.Param(name="тип_варна", choices=["Устный", "Строгий"])):
        base, cur = await connect()
        cur.execute(f"SELECT * FROM members WHERE userid = {user.id}")
        userinfo = cur.fetchone()
        ust_warn = userinfo.get("ust_warn")
        warn = userinfo.get("warn")

        if type_warn == "Устный":
            if ust_warn > 0:
                ust_warn -= 1
                cur.execute(f"UPDATE members SET ust_warn = {ust_warn} WHERE userid = {user.id}")
                base.commit()
                if warn > 0:
                    cur.execute(f"UPDATE members SET time = {time.time()} WHERE userid = {user.id}")
                    base.commit()
                else:
                    cur.execute(f"UPDATE members SET time = NULL WHERE userid = {user.id}")
                    base.commit()
                await inter.send(f"Модератор {inter.author.mention} снял устное предупреждение [{ust_warn}/2] {user.mention}.")
                logchan = 1265981154679586937
                embed = disnake.Embed(title="", description=f"**Модератор {inter.author.mention} снял устное предупреждение [{ust_warn}/2] {user.mention}**",
                                      colour=disnake.Colour.orange())
                embed.add_field(name=str(time.ctime(time.time() + 10800)), value="", inline=False)
                embed.set_author(name=inter.user.name, icon_url=inter.user.display_avatar)
                await inter.guild.get_channel(logchan).send(embed=embed)
                try:
                    await user.timeout(duration=None)
                except disnake.errors.Forbidden:
                    pass
            else:
                if warn > 0:
                    warn -= 1
                    cur.execute(f"UPDATE members SET warn = {warn} WHERE userid = {user.id}")
                    base.commit()
                    cur.execute(f"UPDATE members SET ust_warn = 1 WHERE userid = {user.id}")
                    base.commit()
                    cur.execute(f"UPDATE members SET time = {time.time()} WHERE userid = {user.id}")
                    base.commit()
                    await inter.send(f"Модератор {inter.author.mention} снял строгое предупреждение [{warn}/3] {user.mention}. Путем снятия устного варна")
                    logchan = 1265981154679586937
                    embed = disnake.Embed(title="", description=f"**Модератор {inter.author.mention} снял строгое предупреждение [{warn}/3] {user.mention}. "
                                                                f"Путем снятия устного варна**",
                                          colour=disnake.Colour.orange())
                    embed.set_author(name=inter.user.name, icon_url=inter.user.display_avatar)
                    embed.add_field(name=str(time.ctime(time.time() + 10800)), value="", inline=False)
                    await inter.guild.get_channel(logchan).send(embed=embed)
                    try:
                        await user.timeout(duration=None)
                    except disnake.errors.Forbidden:
                        pass
                else:
                    await inter.send("У данного пользователя нету предупреждений")
        if type_warn == "Строгий":
            if warn > 0:
                warn -= 1
                cur.execute(f"UPDATE members SET warn = {warn} WHERE userid = {user.id}")
                base.commit()
                if warn == 0:
                    cur.execute(f"UPDATE members SET time = NULL WHERE userid = {user.id}")
                    base.commit()
                else:
                    cur.execute(f"UPDATE members SET time = {time.time()} WHERE userid = {user.id}")
                    base.commit()
                await inter.send(f"Модератор {inter.author.mention} снял строгое предупреждение [{warn}/3] {user.mention}")
                logchan = 1265981154679586937
                embed = disnake.Embed(title="", description=f"**Модератор {inter.author.mention} снял строгое предупреждение [{warn}/3] {user.mention}**",
                                      colour=disnake.Colour.orange())
                embed.set_author(name=inter.user.name, icon_url=inter.user.display_avatar)
                embed.add_field(name=str(time.ctime(time.time() + 10800)), value="", inline=False)
                await inter.guild.get_channel(logchan).send(embed=embed)
                try:
                    await user.timeout(duration=None)
                except disnake.errors.Forbidden:
                    pass
            else:
                await inter.send("У данного пользователя нет строгих предупреждений")
        base.close()

    @commands.slash_command(name="warn", description="Выдать варн пользователю")
    @commands.has_permissions(ban_members=True)
    async def warn(self, inter, user: disnake.Member = commands.Param(name="пользователь"), type_warn=commands.Param(name="тип_варна", choices=["Устный", "Строгий"]),
                   reason: str = commands.Param(name="причина"), ct: int = commands.Param(default=1, name='количество')):
        await self.givewarn(inter, user, type_warn, reason, ct)

    @commands.slash_command(name="warninfo", description="Показывает количество предупреждений")
    async def warninfo(self, inter: disnake.ApplicationCommandInteraction,
                       user: disnake.Member = commands.Param(name="пользователь", default=None)):
        base, cur = await connect()
        if user is None:
            cur.execute(f"SELECT * FROM members WHERE userid = {inter.author.id}")
        else:
            cur.execute(f"SELECT * FROM members WHERE userid = {user.id}")
        info = cur.fetchone()
        base.close()

        if info.get('ust_warn') == 0 and info.get('warn') == 0:
            embed = disnake.Embed(title=f"У {info.get('name')} нет устных или строгих предупреждений :)",
                                  colour=disnake.Colour.green())
            if user is None:
                embed.set_author(icon_url=inter.author.display_avatar, name=inter.author.name)
            else:
                embed.set_author(icon_url=user.display_avatar, name=user.name)
        else:
            embed = disnake.Embed(
                title=f"У {info.get('name')} {info.get('ust_warn')}/2 устных и {info.get('warn')}/3 строгих предупреждений",
                colour=disnake.Colour.red())
            if user is None:
                embed.set_author(icon_url=inter.author.display_avatar, name=inter.author.name)
            else:
                embed.set_author(icon_url=user.display_avatar, name=user.name)
        await inter.response.send_message(embed=embed)

    @commands.has_permissions(administrator=True)
    @commands.command()
    async def database(self, ctx: disnake.ext.commands.Context, action):
        count = 0
        if action == "add":
            for i in ctx.guild.members:
                count += 1
                if count % 100 == 0:
                    print(count)
                base, cur = await connect()
                cur.execute(f"SELECT * FROM members WHERE userid = {i.id}")
                info = cur.fetchall()
                if str(info) == "()":
                    cur.execute(f"INSERT INTO members (userid, name) VALUES ({i.id}, '{i.name}')")
                    base.commit()
                base.close()
        elif action == "delete":
            base, cur = await connect()
            cur.execute("SELECT * FROM members")
            users = cur.fetchall()
            base.close()
            for i in users:
                count += 1
                if count % 100 == 0:
                    print(count)
                base, cur = await connect()
                if ctx.guild.get_member(int(i["userid"])) is None:
                    cur.execute(f"DELETE FROM members WHERE userid = {i['userid']}")
                    base.commit()
                base.close()
        elif action == "role":
            for i in ctx.guild.members:
                count += 1
                if count % 100 == 0:
                    print(count)
                checkrole = i.get_role(1128006036293423114)
                if checkrole is None and not i.bot:
                    await i.add_roles(i.guild.get_role(1128006036293423114))

    @commands.command()
    @commands.has_permissions(administrator=True)
    async def clear(self, ctx: disnake.ext.commands.Context, count: int):
        await ctx.channel.purge(limit=count)

    @tasks.loop(hours=6)
    async def check(self):
        base, cur = await connect()
        print("Проверка варнов")

        cur.execute("SELECT * FROM members WHERE time != 0")
        for i in cur.fetchall():
            warntime = time.time() - i.get('time')
            if warntime > 604800:
                if i.get('ust_warn') == 1:
                    cur.execute(f"UPDATE members SET ust_warn = 0 WHERE userid = {i.get('userid')}")
                    base.commit()
                    if i.get('warn') == 0:
                        cur.execute(f"UPDATE members SET time = NULL WHERE userid = {i.get('userid')}")
                        base.commit()
                    else:
                        cur.execute(f"UPDATE members SET time = {time.time()} WHERE userid = {i.get('userid')}")
                        base.commit()
                else:
                    cur.execute(f"UPDATE members SET time = {time.time()} WHERE userid = {i.get('userid')}")
                    base.commit()
                    cur.execute(f"UPDATE members SET warn = {i.get('warn') - 1} WHERE userid = {i.get('userid')}")
                    base.commit()
                    cur.execute(f"UPDATE members SET ust_warn = 1 WHERE userid = {i.get('userid')}")
                    base.commit()
        base.close()

    @commands.command()
    @commands.has_permissions(administrator=True)
    async def checkwarn(self, ctx):
        self.check.start()
        await ctx.send('start')

    @commands.command()
    @commands.has_permissions(administrator=True)
    async def checkwarnstop(self, ctx):
        self.check.cancel()
        await ctx.send('stop')

    @commands.Cog.listener()
    async def on_connect(self):
        self.check.start()
        print("check warn start")

    @commands.Cog.listener()
    async def on_message(self, msg: disnake.Message):
        if str(msg.content).find('<@413000092266528793>') != -1 and not msg.author.bot and msg.author.id != 313552987060568064 and msg.author.id != 		  				470880503361437699:
            chan = 1127556404631326777
            bot = 1141697542535512124
            try:
                await msg.author.send("не того человечка ты тегнул, молодой")
            except disnake.errors.Forbidden:
                await msg.guild.get_channel(chan).send(f"{msg.author.mention}, не того человечка ты тегнул, молодой")
            base, cur = await connect()
            cur.execute(f"SELECT * FROM members WHERE userid = {msg.author.id}")
            userinfo = cur.fetchone()
            ust_warn = userinfo.get('ust_warn')
            cur.execute(f"UPDATE members SET ust_warn = {ust_warn + 1} WHERE userid = {msg.author.id}")
            base.commit()
            cur.execute(f"UPDATE members SET time = {time.time()} WHERE userid = {msg.author.id}")
            base.commit()
            await msg.guild.get_channel(chan).send(f"{msg.author.mention} выдан устный варн за пидорство")
            if ust_warn + 1 >= 2:
                warn = userinfo.get('warn') + 1
                cur.execute(f"UPDATE members SET ust_warn = 0 WHERE userid = {msg.author.id}")
                base.commit()
                cur.execute(f"UPDATE members SET warn = {warn} WHERE userid = {msg.author.id}")
                base.commit()
                await msg.guild.get_channel(chan).send(
                    f"Модератор {msg.guild.get_member(bot).mention} выдал строгое предупреждение[{warn}/3] {msg.author.mention}. Причина: 2/2")
            base.close()


def setup(bot):
    bot.add_cog(CommandsModer(bot))
