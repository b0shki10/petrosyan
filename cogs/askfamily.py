import disnake

from disnake.ext import commands


class FormFamily(disnake.ui.Modal):
    def __init__(self):
        options = [
            disnake.ui.TextInput(label="1. Ваш ник", placeholder="Masuhiro_Sasaki", custom_id="Ник"),
            disnake.ui.TextInput(label="2. Ваш статик", placeholder="#93567", custom_id="Статик"),
            disnake.ui.TextInput(label="3. Расскажите о себе", style=disnake.TextInputStyle.paragraph, custom_id="О себе"),
            disnake.ui.TextInput(label="4. Удобное время(для принятия приглашения)", placeholder="16:00 МСК", custom_id="Время")
        ]
        super().__init__(title="Заявка в семью ELOV FAMQ", components=options, custom_id="formfamily")

    async def callback(self, inter: disnake.ModalInteraction):
        checkrole = 1173560873646829639
        embed = disnake.Embed(title=f"Заявка от участника {inter.author.name}", description=inter.author.id, colour=disnake.Colour.green())
        embed.set_author(name=inter.author.name, icon_url=inter.author.display_avatar)
        for key, value in inter.text_values.items():
            embed.add_field(name=key.capitalize(), value=value, inline=False)

        view = ButtonFamily()
        view.remove_item(view.formbutton)
        await inter.guild.get_channel(1173612220651937852).send(f"{inter.guild.get_role(checkrole).mention} {inter.author.mention}", embed=embed, view=view)
        await inter.response.send_message("Ваша заявка успшено отправлена, ожидайте решения", ephemeral=True)


class ButtonFamily(disnake.ui.View):
    def __init__(self):
        super().__init__(timeout=None)

    @disnake.ui.button(label="Заявка в семью", style=disnake.ButtonStyle.gray)
    async def formbutton(self, button: disnake.ui.Button, inter: disnake.Interaction):
        modal = FormFamily()
        await inter.response.send_modal(modal=modal)

    @disnake.ui.button(label="Одобрено", style=disnake.ButtonStyle.green, custom_id="yesbutton")
    async def yesbutton(self, button: disnake.ui.Button, inter: disnake.MessageInteraction):
        family_role = inter.guild.get_role(1173345938153160737)
        for embed in inter.message.embeds:
            print(embed.description)
            await inter.guild.get_member(int(embed.description)).send("Ваша заявка была одобрена, вам была выдана семейная роль")
            await inter.guild.get_member(int(embed.description)).add_roles(family_role)

        await inter.response.edit_message(view=None)
        await inter.send(f"Заявка одобрена {inter.author.mention}")

    @disnake.ui.button(label="Отказано", style=disnake.ButtonStyle.red, custom_id="nobutton")
    async def nobutton(self, button: disnake.ui.Button, inter: disnake.MessageInteraction):
        checkchan = 1173612220651937852
        timeout = 20

        def check(m):
            return not m.author.bot and m.channel.id == checkchan

        await inter.bot.get_channel(checkchan).send("Напишите причину отказа в этот чат")
        await inter.response.defer()
        try:
            msg = await inter.bot.wait_for('message', check=check, timeout=timeout)
        except TimeoutError:
            await inter.bot.get_channel(checkchan).send("Время ожидания вышло, нажмите на кнопку ещё раз")
            inter.message.embeds = None
        else:
            for embed in inter.message.embeds:
                user = inter.guild.get_member(int(embed.description))
                try:
                    await user.send(
                        f"Ваша заявка была отклонена с причиной: {msg.content}")
                except disnake.errors.Forbidden:
                    await inter.guild.get_channel(1127556404631326777).send(
                        f"{user.mention}, ваша заявка в семью была отклонена с причиной: {msg.content}")
            await inter.edit_original_message(view=None)
            await inter.send(f"Заявка отклонена {inter.author.mention}")


class AskFamily(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        self.persistents_views_added = False

    @commands.Cog.listener()
    async def on_connect(self):
        if self.persistents_views_added:
            return
        self.bot.add_view(ButtonFamily(), message_id=1207028425785614346)

    @commands.command()
    @commands.has_permissions(administrator=True)
    async def askfamily(self, ctx):
        view = ButtonFamily()
        view.clear_items()
        view.add_item(view.formbutton)

        embed = disnake.Embed(title="Если вы хотите вступить в семью на маджестике, сервер Los-Angeles(RU7), то можете оставить заявку, нажав на кнопку ниже.",
                              colour=disnake.Colour.green())
        embed.set_image(url="https://media.discordapp.net/attachments/1161281350297464852/1207027667774218270/ELOV.png")
        embed.set_author(icon_url=self.bot.user.display_avatar, name=self.bot.user.name)
        await ctx.send(view=view, embed=embed)


def setup(bot):
    bot.add_cog(AskFamily(bot))
