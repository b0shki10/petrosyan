import disnake
from disnake.ext import commands
import time
from datetime import datetime


class Logs(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @commands.Cog.listener()
    async def on_audit_log_entry_create(self, entry: disnake.AuditLogEntry):
        act = entry.action
        dictact = str(act)[str(act).find(".") + 1:]
        spisok = ["member_move", "member_disconnect", "message_delete", "kick", "ban", "unban", "role_create", "channel_create", "role_delete", "channel_delete"]
        if dictact in spisok and not(entry.user.id == 894811786434469908):
            if entry.target is None:
                try:
                    all_act = {"member_move": f"**Модератор {entry.user.mention} переместил другого участника в войс {entry.extra.channel.mention}**",
                               "member_disconnect": f"**Модератор {entry.user.mention} кикнул другого участника с войса**"}
                except AttributeError:
                    all_act = {"member_disconnect": f"**Модератор {entry.user.mention} кикнул другого участника с войса**"}
            elif entry.target is not None and entry.extra is not None:
                all_act = {
                    "message_delete": f'**Модератор {entry.user.mention} удалил сообщение участника {entry.target.mention} в канале {entry.extra.channel.mention}**'}
            else:
                try:
                    all_act = {'kick': f"**Модератор {entry.user.mention} кикнул участника {entry.target.mention} по причине {entry.reason}**",
                               "ban": f"**Модератор {entry.user.mention} забанил участника {entry.target.mention} с причиной {entry.reason}**",
                               "unban": f"**Модератор {entry.user.mention} разабанил участника {entry.target.mention}**",
                               "role_create": f'**Модератор {entry.user.mention} создал роль {entry.target.mention}**',
                               "channel_create": f"**Модератор {entry.user.mention} создал канал {entry.target.mention}**"}
                except AttributeError:
                    all_act = {"channel_delete": f"**Модератор {entry.user.mention} удалил канал с названием {entry.before.name}**",
                               "role_delete": f"**Модератор {entry.user.mention} удалил роль {entry.before.name}**"}
            if dictact in all_act:
                logchan = 1265981154679586937
                embed = disnake.Embed(title="", description=all_act[dictact], colour=disnake.Colour.orange(), timestamp=datetime.now())
                embed.add_field(name=time.ctime(time.time() + 10800), value="")
                embed.set_author(name=entry.user.name, icon_url=entry.user.display_avatar)
                await entry.guild.get_channel(logchan).send(embed=embed)
        else:
            logchan = 1265981154679586937
            opt = {"channel_update": {"nsfw": "18+ ограничение?", "name": "Название", "bitrate": "Битрейт", "user_limit": "Лимит участников", "slowmode_delay": "Задержка сообщений"},
                   "member_update": {"nick": "Ник", "mute": "Мут?", "deaf": "Мут наушников?", "timeout": "Дата/время окончания таймаута"},
                   "role_update": {"colour": "Цвет", "mentionable": "Возможно упоминать?", "name": "Название", "permissions": "Полномочия"}}
            if dictact in opt and entry.user != entry.target and not entry.user.bot:
                old = entry.before
                new = entry.after
                text_old = '>>> '
                text_new = '>>> '
                for i in old:
                    text_old += f"{opt[dictact][i[0]]}: `{i[1]}`\n"
                for i in new:
                    text_new += f"{opt[dictact][i[0]]}: `{i[1]}`\n"
                embed = disnake.Embed(title="", description=f"**Модератор {entry.user.mention} обновил {entry.target.mention}**\n\n",
                                      colour=disnake.Colour.orange(), timestamp=datetime.now())
                embed.add_field(name="Старые данные", value=text_old)
                embed.add_field(name="Новые данные", value=text_new)
                embed.add_field(name="", value="", inline=False)
                embed.add_field(name=str(time.ctime(time.time() + 10800)), value="", inline=False)
                embed.set_author(name=entry.user.name, icon_url=entry.user.display_avatar)
                await entry.guild.get_channel(logchan).send(embed=embed)

    @commands.command()
    @commands.has_permissions(administrator=True)
    async def join(self, ctx: disnake.ext.commands.Context):
        voice = ctx.guild.get_channel(1271497611668623482)
        await voice.connect()


def setup(bot):
    bot.add_cog(Logs(bot))
