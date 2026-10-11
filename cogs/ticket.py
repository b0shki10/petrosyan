import disnake
from disnake.ext import commands


class AskTicket(disnake.ui.StringSelect):

    def __init__(self):
        options = [
            disnake.SelectOption(label="На обычного участника", emoji="👷‍♂️", value="default"),
            disnake.SelectOption(label="На модера/админа", emoji="👮", value="admin")
        ]

        super().__init__(
            placeholder="На кого вы хотите подать жалобу?",
            options=options,
            custom_id="formwarn"
        )

    async def callback(self, inter: disnake.MessageInteraction):
        global select
        select = self.values[0]
        modal = FormTicket()
        await inter.response.send_modal(modal=modal)


class FormTicket(disnake.ui.Modal):
    def __init__(self):
        options = [
            disnake.ui.TextInput(label="1. Ник нарушителя или его id", placeholder="she1n6 или 313552987060568064",
                                 custom_id="Ник"),
            disnake.ui.TextInput(label="2. Описание ситуации", style=disnake.TextInputStyle.paragraph,
                                 custom_id="Ситуация"),
            disnake.ui.TextInput(label="3. Доказательства(фото/видео)",
                                 placeholder="https://www.youtube.com/watch?v=0f6C2k2lznE", custom_id="Доказательства")
        ]
        super().__init__(title="Жалоба на участника", components=options, custom_id="warning")

    async def callback(self, inter: disnake.ModalInteraction):
        checkrole = 1127877583292338197
        checkchan = 1260943598518534186
        adminchan = 1261294962083893310
        member = None
        embed = None
        for key, value in inter.text_values.items():
            if key == "Ник":
                if value.isnumeric():
                    member = inter.guild.get_member(int(value))
                else:
                    member = inter.guild.get_member_named(value)
                if member is None:
                    await inter.response.send_message("Пользователь не был найден, попробуйте ещё раз", ephemeral=True)
                    break
                else:
                    embed = disnake.Embed(title=f"Жалоба от участника {inter.author.name}", description=member.id,
                                          colour=disnake.Colour.gold())
                    embed.set_author(name=inter.author.name, icon_url=inter.author.display_avatar)
                    embed.add_field(name=key.capitalize(), value=member.mention, inline=False)
            else:
                embed.add_field(name=key.capitalize(), value=value, inline=False)
        if member is not None:
            view = ButtonTicket()
            if select == "admin":
                await inter.guild.get_channel(adminchan).send(f"**{inter.guild.get_role(checkrole).mention}\nОтправитель: {inter.author.mention}**",
                                                              embed=embed, view=view)
            elif select == "default":
                await inter.guild.get_channel(checkchan).send(f"**{inter.guild.get_role(checkrole).mention}\nОтправитель: {inter.author.mention}**",
                                                              embed=embed, view=view)
            await inter.response.send_message("Ваша жалоба успшено отправлена, ожидайте решения", ephemeral=True)


class ButtonTicket(disnake.ui.View):
    def __init__(self):
        super().__init__(timeout=None)

    @disnake.ui.button(label="Позвать в голосовой чат", style=disnake.ButtonStyle.blurple, row=2, custom_id="voicebutton")
    async def voicebutton(self, button: disnake.ui.Button, inter: disnake.MessageInteraction):
        allchan = 1261035500211540008
        human = None
        auth = None
        for embed in inter.message.embeds:
            auth = inter.guild.get_member_named(embed.to_dict()['author']['name'])
            human = inter.guild.get_member(int(embed.description))
        embed = disnake.Embed(title=f"Модератор вызывает вас в голосовой чат для обсуждения вашей жалобы на игрока {human.name}", description="Зайдите в голосовой канал "
        f"<#1260966827127865374> и ожидайте, пока вас перекинут. В случае если вас никто не перекидывает, напишите модератору {inter.author.mention} в личные сообщения",
                              colour=disnake.Colour.gold())
        embed.set_image(url="https://cdn.discordapp.com/attachments/1158530660936462426/1261093348979118131/CYus69CVtD8.jpg?ex=6691b434&is=669062b4&hm=57d54a164f2b6cb8f639c0c24224f8ee17b055c93df172679b6c30d2acab8064&")
        try:
            await auth.send(f"**{auth.mention}\nПроверяющий: {inter.author.mention}**", embed=embed)
        except disnake.errors.Forbidden:
            await inter.guild.get_channel(allchan).send(f"**{auth.mention}\nПроверяющий: {inter.author.mention}**",
                                                        embed=embed)
        await inter.response.send_message("Сообщение о вызове в гс было отправлено", ephemeral=True)

    @disnake.ui.button(label="Одобрено", style=disnake.ButtonStyle.green, custom_id="yesbutton")
    async def yesbutton(self, button: disnake.ui.Button, inter: disnake.MessageInteraction):
        allchan = 1261035500211540008
        deletechan = None
        if select == "default":
            deletechan = 1261272463862534316
        elif select == "admin":
            deletechan = 1270380154954448918
        human = None
        auth = None
        timeout = 60
        view = ButtonTicket()

        def check(m):
            return not m.author.bot and m.channel.id == inter.channel.id and m.author.id == inter.author.id

        await inter.send("Напишите меру наказания для нарушителя в этот чат", ephemeral=True)
        await inter.message.edit(view=None)

        for embed in inter.message.embeds:
            human = inter.guild.get_member(int(embed.description))
            auth = inter.guild.get_member_named(embed.to_dict()['author']['name'])

        try:
            msg = await inter.bot.wait_for('message', check=check, timeout=timeout)
        except TimeoutError:
            await inter.send("Время ожидания вышло, нажмите на кнопку ещё раз", ephemeral=True)
            await inter.message.edit(view=view)
        else:
            embed = disnake.Embed(title=f"Ваша жалоба на игрока {human.name} была рассмотрена и одобрена", description=f"Нарушитель {human.mention} получит наказание в виде: "
                                                                                                          f"**{msg.content}**", colour=disnake.Colour.green())
            embed.set_image(url="https://cdn.discordapp.com/attachments/679691311611248749/1261272558154813490/standard_5.gif?ex=66925b1b&is=6691099b&hm=14ebddaa7f06974890b499cb1a857ce01d3eac306657e2c6290a06fef32ea002&")
            try:
                await auth.send(f"**{auth.mention}\nПроверяющий: {inter.author.mention}**", embed=embed)
            except disnake.errors.Forbidden:
                await inter.guild.get_channel(allchan).send(f"**{auth.mention}\nПроверяющий: {inter.author.mention}**",
                                                            embed=embed)
            for i in inter.message.embeds:
                i.add_field(name="ОДОБРЕНО", value=f"Наказание от модератора {inter.author.mention}: {msg.content}")
                i.set_image(url="https://cdn.discordapp.com/attachments/679691311611248749/1261272558154813490/standard_5.gif?ex=66925b1b&is=6691099b&hm=14ebddaa7f06974890b499cb1a857ce01d3eac306657e2c6290a06fef32ea002&")
                await inter.guild.get_channel(deletechan).send(f"**Отправитель: {inter.guild.get_member_named(i.to_dict()['author']['name']).mention}**", embed=i)
            await inter.message.delete()
            await msg.delete()

    @disnake.ui.button(label="Отказано", style=disnake.ButtonStyle.red, custom_id="nobutton")
    async def nobutton(self, button: disnake.ui.Button, inter: disnake.MessageInteraction):
        allchan = 1261035500211540008
        deletechan = None
        if select == "default":
            deletechan = 1261272463862534316
        elif select == "admin":
            deletechan = 1270380154954448918
        human = None
        auth = None
        timeout = 60
        view = ButtonTicket()

        def check(m):
            return not m.author.bot and m.channel.id == inter.channel.id and m.author.id == inter.author.id

        await inter.message.edit(view=None)
        await inter.send("Напишите причину отказа в чат", ephemeral=True)

        for embed in inter.message.embeds:
            human = inter.guild.get_member(int(embed.description))
            auth = inter.guild.get_member_named(embed.to_dict()['author']['name'])

        try:
            msg = await inter.bot.wait_for('message', check=check, timeout=timeout)
        except TimeoutError:
            await inter.message.edit(view=view)
            await inter.send("Время ожидания вышло, нажмите на кнопку ещё раз", ephemeral=True)
        else:
            embed = disnake.Embed(title=f"Ваша жалоба на игрока {human.name} была рассмотрена и отказана", description=f"Модератор {inter.author.mention} отказал в "
            f"жалобе по причине: **{msg.content}**", colour=disnake.Colour.red())
            embed.add_field(value=f"Если вы считаете, что модератор не прав, то можете переподать жалобу на его имя", name="")
            embed.set_image(url="https://media.discordapp.net/attachments/1173325103648485539/1173702256328200223/standard.gif?ex=66918068&is=66902ee8&hm=5ab68eb6d12d506a37a765a137a20eda0d355acf041ea39a52d28a287effd2a0&")
            try:
                await auth.send(f"**{auth.mention}\nПроверяющий: {inter.author.mention}**", embed=embed)
            except disnake.errors.Forbidden:
                await inter.guild.get_channel(allchan).send(f"**{auth.mention}\nПроверяющий: {inter.author.mention}**",
                                                            embed=embed)
            for i in inter.message.embeds:
                i.add_field(name="ОТКАЗАНО", value=f"Причина от модератора {inter.author.mention}: {msg.content}")
                i.set_image(url="https://media.discordapp.net/attachments/1173325103648485539/1173702256328200223/standard.gif?ex=66918068&is=66902ee8&hm=5ab68eb6d12d506a37a765a137a20eda0d355acf041ea39a52d28a287effd2a0&")
                await inter.guild.get_channel(deletechan).send(f"**Отправитель: {inter.guild.get_member_named(i.to_dict()['author']['name']).mention}**", embed=i)
            await inter.message.delete()
            await msg.delete()


class Ticket(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        self.persistents_views_added = False

    @commands.Cog.listener()
    async def on_connect(self):
        if self.persistents_views_added:
            return
        view = disnake.ui.View(timeout=None)
        view.add_item(AskTicket())
        self.bot.add_view(view, message_id=1281257564608139348)

    @commands.command()
    @commands.has_permissions(administrator=True)
    async def askwarn(self, ctx: disnake.ext.commands.Context):
        view = disnake.ui.View(timeout=None)
        view.add_item(AskTicket())
        embed = disnake.Embed(title="В данном канале вы можете подать жалобу, которую модерация рассмотрит в ближайшее время",
                              description="", colour=disnake.Colour.green())
        embed.add_field(name="\n\nВНИМАНИЕ\nБез наличия скрина или видеодоказательств жалоба будет отказана без разбирательств", value="")
        embed.set_image(url="https://cdn.discordapp.com/attachments/1161281350297464852/1261306976411848704/photo_2024-07-12_16-03-25.jpg?ex=66927b29&is=669129a9&hm=3ec6d3141890561cdae4772a4a9fc8f3c9bf4f0693625d4ebfd32906adddc4c1&")
        await ctx.send(view=view, embed=embed)
        await ctx.message.delete()


def setup(bot):
    bot.add_cog(Ticket(bot))
