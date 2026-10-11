import disnake

from disnake.ext import commands


class Buttons(disnake.ui.View):
    
    def __init__(self):
        super().__init__(timeout=None)

    @disnake.ui.button(label="Майнкрафтер", style=disnake.ButtonStyle.blurple, emoji="🧊", custom_id="minecraft", row=1)
    async def minecraft(self, button: disnake.ui.Button, inter: disnake.Interaction):
        roleid = 1169356343199678474
        role = inter.guild.get_role(roleid)
        if role in inter.author.roles:
            await inter.author.remove_roles(role)
            await inter.response.send_message("Вы успешно **убрали** роль *Майнкрафтера*", ephemeral=True)
        else:
            await inter.author.add_roles(role)
            await inter.response.send_message("Вы успешно **взяли** роль *Майнкрафтера*", ephemeral=True)

    @disnake.ui.button(label="Танкист", style=disnake.ButtonStyle.blurple, emoji="🚭", custom_id="tank")
    async def tank(self, button: disnake.ui.Button, inter: disnake.Interaction):
        roleid = 1169368575778230413
        role = inter.guild.get_role(roleid)
        if role in inter.author.roles:
            await inter.author.remove_roles(role)
            await inter.response.send_message("Вы успешно **убрали** роль *Танкиста*", ephemeral=True)
        else:
            await inter.author.add_roles(role)
            await inter.response.send_message("Вы успешно **взяли** роль *Танкиста*", ephemeral=True)

    @disnake.ui.button(label="Assetto Corsa", style=disnake.ButtonStyle.blurple, emoji="🚗", custom_id="assetto", row=1)
    async def assetto(self, button: disnake.ui.Button, inter: disnake.Interaction):
        roleid = 1170384830639382609
        role = inter.guild.get_role(roleid)
        if role in inter.author.roles:
            await inter.author.remove_roles(role)
            await inter.response.send_message("Вы успешно **убрали** роль *Ассето Корсера*", ephemeral=True)
        else:
            await inter.author.add_roles(role)
            await inter.response.send_message("Вы успешно **взяли** роль *Ассето Корсера*", ephemeral=True)

    @disnake.ui.button(label="GTA 5", style=disnake.ButtonStyle.blurple, emoji="💣", custom_id="gta5")
    async def gta(self, button: disnake.ui.Button, inter: disnake.Interaction):
        roleid = 1169611236799950888
        role = inter.guild.get_role(roleid)
        if role in inter.author.roles:
            await inter.author.remove_roles(role)
            await inter.response.send_message("Вы успешно **убрали** роль *Гташера*", ephemeral=True)
        else:
            await inter.author.add_roles(role)
            await inter.response.send_message("Вы успешно **взяли** роль *Гташера*", ephemeral=True)

    @disnake.ui.button(label="ETS 2", style=disnake.ButtonStyle.blurple, emoji="🚦", custom_id="ets2")
    async def ets2(self, button: disnake.ui.Button, inter: disnake.Interaction):
        roleid = 1155952403368136855
        role = inter.guild.get_role(roleid)
        if role in inter.author.roles:
            await inter.author.remove_roles(role)
            await inter.response.send_message("Вы успешно **убрали** роль *Участник конвоя*", ephemeral=True)
        else:
            await inter.author.add_roles(role)
            await inter.response.send_message("Вы успешно **взяли** роль *Участник конвоя*", ephemeral=True)


class ButtonRoles(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        self.persistents_views_added = False

    @commands.Cog.listener()
    async def on_connect(self):
        if self.persistents_views_added:
            return
        self.bot.add_view(Buttons(), message_id=1171534197953921045)

    @commands.command()
    @commands.has_permissions(administrator=True)
    async def allroles(self, ctx):
        button = Buttons()
        roles = disnake.Embed(title="Список ролей", colour=disnake.Colour.blurple())
        roles.add_field(name="", value="<@&1128006036293423114> - дефолтная роль, которая выдается всем при заходе на сервер\n\n\
        <@&1169368575778230413> - для типов, которые любят погонять в танки или подобные им игры. **Дает доступ к каналам, связанным с WOT**\n\n\
        <@&1170384830639382609> - для любителей поиграть в ассето корсу. **Дает доступ к каналам, связанным с Assetto Corsa**\n\n\
        <@&1169356343199678474> - для тех, кто любит поиграть в майнкрафт. **Дает доступ к каналам, связанным с Minecraft**\n\n\
        <@&1169611236799950888> - для людей, которые играют в гта 5 или гта 5 рп. **Дает доступ к каналам, связанным с GTA 5**\n\n\
        <@&1155952403368136855> - роль для тех, кто хочет постоянно участвовать в конвоях или просто играет в ETS 2. **Дает доступ к каналам, связанным с ETS 2**\n\n")
        roles.add_field(name="", value="<@&1146441496065744997> - выдается любому желающему в канале <#1145336095689687091>, с этой ролью бот может раз в час спросить с вас анекдот, который потом будут оценивать модеры\n\n\
        <@&1144374326980776026> - выдается если вы проигнорили просьбу бота скинуть анекдот. Держится *3 дня*\n\n\
        <@&1144589593438601297> - дается полным ебланам, которые вместо анекдота пишут хуйню. Держится *3 дня*\n\n\
        <@&1144374153500164136> - роль дают тем, кто скинул анекдот, но он не смешной\n\n\
        <@&1144374296672739378> - ну тут все понятно, дается тем, кто пиздато пошутил. Держится *3 дня*\n\n", inline=False)
        roles.add_field(name="", value="<@&1157713269486796910> - челики, которые заменяют петросяна на случай если с ним происходит какая-то хрень. **Никак нельзя получить**\n\n\
        <@&1155951080144896170> - люди, которые шарят за конвои и умеют организовывать их. **Получить можно по усмотрению модеров**\n\n\
        <@&1128033032792719472> - тупа красавчики, которые содержат наш сервер, любим всех\n\n\
        <@&1146447455722950747> - они шарят за юмор и оценивают анекдоты, которые вы кидаете в <#1144020234735468665>. **Никак не получить**\n\n\
        <@&1127877583292338197> - наполовину правят сервером, но не самые главные. **Никак нельзя получить**\n\n\
        <@&1127877988420177932> - а это уже повелители сервера, могут и пизды дать за просто так. **Получить никак нельзя**", inline=False)
        roles.set_author(name=self.bot.user.name, icon_url=self.bot.user.display_avatar)

        embed = disnake.Embed(title="Если вы хотите получить роль, то нажмите на соответствующую кнопку снизу", colour=disnake.Colour.blurple())
        embed.set_author(name=self.bot.user.name, icon_url=self.bot.user.display_avatar)
        embed.set_image(url="https://cdn.discordapp.com/attachments/1161281350297464852/1161747355658367016/imgonline-com-ua-BigPicture-xvIqpXPaS8.png")
        await ctx.send(embed=roles)
        await ctx.send(embed=embed, view=button)


def setup(bot):
    bot.add_cog(ButtonRoles(bot))
