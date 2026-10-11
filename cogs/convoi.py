import disnake
from disnake.ext import commands


class ButtonConvoi(disnake.ui.View):
    def __init__(self):
        super().__init__(timeout=None)
    
    @disnake.ui.button(label="Заявка на конвой", url="https://forms.gle/DXx7v5witPgFqvb68") #отправка заявки
    async def formbutton(self, button: disnake.ui.Button, inter: disnake.Interaction): await inter.response.defer()

    @disnake.ui.button(label="Одобрено", style=disnake.ButtonStyle.green, custom_id="yesbutton") #одобрить заявку
    async def yesbutton(self, button: disnake.ui.Button, inter: disnake.MessageInteraction):
        genchan = 1158531029905199204
        roleconvoi = 1155952403368136855
        for embed in inter.message.embeds:
            await inter.guild.get_channel(genchan).send(f"{inter.guild.get_role(roleconvoi).mention}",embed=embed)
        await inter.response.edit_message(view=None)
        await inter.send(f"Заявка одобрена организатором {inter.author.mention}")

    @disnake.ui.button(label="Отказано", style=disnake.ButtonStyle.red, custom_id="nobutton") #отказать в заявке
    async def nobutton(self, button: disnake.ui.Button, inter: disnake.MessageInteraction):
        checkchan = 1155955619556241539
        timeout = 60
        def check(m):
            return not(m.author.bot) and m.channel.id == checkchan
        await inter.bot.get_channel(checkchan).send("Напишите причину отказа в этот чат")
        await inter.response.defer()
        try:
            msg = await inter.bot.wait_for('message', check=check, timeout=timeout)
        except TimeoutError:
            await inter.bot.get_channel(checkchan).send("Время ожидания вышло, нажмите на кнопку ещё раз")
            inter.message.embeds = None
        for embed in inter.message.embeds:
            await inter.send(f"Заявка отклонена организатором {inter.author.mention}")
            try:
                await inter.guild.get_member_named(embed.fields[0].value).send(f"Ваша заявка на конвой была отклонена с причиной: {msg.content}")
            except AttributeError:
                pass
            await inter.edit_original_message(view=None)

class Convoi(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        self.persistents_views_added = False
    
    @commands.Cog.listener()
    async def on_connect(self):
        if self.persistents_views_added:
            return
        self.bot.add_view(ButtonConvoi(), message_id=1165697581653971015)

    @commands.Cog.listener()
    async def on_message(self, message):
        checkchan = 1155955619556241539
        spamchan = 1149772285981507735
        rolecheck = 1155951080144896170
        if message.channel.id == spamchan:
             view = ButtonConvoi()
             view.clear_items()
             view = view.add_item(view.yesbutton)
             view = view.add_item(view.nobutton)
             for membed in message.embeds:
                 try:
                     membed.set_author(name=message.guild.get_member_named(membed.fields[0].value),
                     icon_url=message.guild.get_member_named(membed.fields[0].value).display_avatar)
                 except AttributeError:
                     membed.set_author(name=membed.fields[0].value)
                 membed.set_image(url=str(membed.fields[7].value))
                 try:
                    await message.guild.get_channel(checkchan).send(f"{message.guild.get_role(rolecheck).mention}",embed=membed, view=view)
                 except disnake.errors.HTTPException:
                    membed.set_image(url=None)
                    await message.guild.get_channel(checkchan).send(f"{message.guild.get_role(rolecheck).mention}",embed=membed, view=view)
                 await message.delete()
                 break
    
    @commands.command()
    @commands.has_permissions(administrator=True)
    async def ask_party(self, ctx):
        view = ButtonConvoi()
        view = view.clear_items()
        view = view.add_item(view.formbutton)
        embed = disnake.Embed(title="В данном канале можно оставить заявку на проведение конвоя. Чтобы это сделать, нужно просто нажать на серую кнопку", colour=disnake.Colour.green())
        embed.set_author(name=self.bot.user.name, icon_url=self.bot.user.display_avatar)
        await ctx.send(embed=embed, view=view)

def setup(bot):
    bot.add_cog(Convoi(bot))