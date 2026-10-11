import disnake
from disnake.ext import commands


class MenuNavigate(disnake.ui.StringSelect):
    
    def __init__(self):
        options = [
            disnake.SelectOption(label="Навигация по каналам на сервере", description="Список каналов, которые есть на сервере", emoji="💬", value="channels"),
            disnake.SelectOption(label="Приватные каналы", description="Список команд для управления румами", emoji="🔑", value="private_channels"),
            disnake.SelectOption(label="Общая информация", description="Команды для общего пользования", emoji="⚡", value="info"),
            disnake.SelectOption(label="Казино и прочая хрень", description="Список команд для игры в казино", emoji="🎰", value="casino"),
            disnake.SelectOption(label="Работа, грабежи, проституция", description="Список команд для зарабатывания денег", emoji="💵", value="money"),
        ]

        super().__init__(
            placeholder="Выберите пункт, чтобы посмотреть информацию",
            options=options,
            custom_id="menu_navigate"
        )
    
    async def callback(self, inter: disnake.MessageInteraction):

        casino = disnake.Embed(title="Казино и прочая хуета", description="Тут написаны команды для пользования азартными играми",
                               colour=disnake.Colour.orange())

        casino.add_field(name="Блекджек", value="**blackjack** [ставка] - сделать ставку\n\n\
        **hit** - взять ещё одну карту\n\n\
        **stand** - не брать карту\n\n\
        **double down** - удвоить ставку и взять карту\n\n\
        **split** - 'разбить' руку на две части")
        casino.add_field(name="Рулетка", value="\n\n**roulette** [ставка] \n[на что будете ставить] - сделать ставку на определенный слот \n***Пример: roulette 100 odd***\
        \n\n**roulette-info** - выводит картинку схемы стола рулетки", inline=True)
        casino.add_field(name="Русская рулетка", value="Первый игрок, который напишет команду запуска русской рулетки,\
        запускает 'лобби', к которому могут присоединится остальные игроки\n\n\
        **russian-roulette** [ставка] - запуск 'лобби' или присоединение к существующему\n\n\
        **russian-roulette** start - начало игры(игра не начнется, если игроков не хватает)\n\n", inline=True)
        casino.add_field(name="Слот-машина", value="Обычная слот-машина, если у вас выпадает три одиннаковых значка, то вы выйграли\n\n\
        **slot-machine** [ставка] - использование слот-машины", inline=True)
        casino.set_author(name=inter.bot.user.name, icon_url=inter.bot.user.display_avatar)
        casino.set_image(url="https://media.discordapp.net/attachments/1149772285981507735/1155225411639312495/imgonline-com-ua-BigPicture-KvZ5eli2SELw.png?width=1009&height=671")

        money = disnake.Embed(title="Работа(рабство), Грабежи, Проституция", description="На сервере можно заработать не только через казино, например:\
        работа, грабежи, проституция",
                              colour=disnake.Colour.green())

        money.add_field(name="Работа", value="Зарабатывая деньги на работе, вы ничего не потеряете, но и получите немного\n\n\
        С помощью команды **work** раз в 2 часа можно получать деньги со 100 процентными шансом")
        money.add_field(name="Проституция или Грабежи", value="Проституция или грабеж приносит больше денег, чем работа,\
        однако появляется шанс проебать свои деньги))\n\n\
        С помощью команды **slut** раз в 2 часа можно получить неплохие деньги, но и проебать тоже можно много\
        \n\n**crime** - команда с таким же функционалом", inline=True)
        money.add_field(name="Грабеж игроков", value="Ну тут объяснять нечего, раз в 3 часа у вас есть возможность ограбить другого игрока))\n\n\
        **rob** @игрок")
        money.add_field(name='Сбор монет', value="На сервере есть роли, которые дают вам возможность получать монеты раз в день\n\n\
        **collect-income** - получить монеты", inline=False)
        money.set_author(name=inter.bot.user.name, icon_url=inter.bot.user.display_avatar)
        money.set_image(url="https://media.discordapp.net/attachments/1149772285981507735/1155238122364342272/U87l6YeGdhQ.png")

        info = disnake.Embed(title="Общая информация", description="Дефолт команды для общего пользования",
                             colour=disnake.Colour.gold())

        info.add_field(name="Инвентарь и магазин", value="**store** [страница] - посмотреть магазин и товары в нем\n\n\
        **inventory** [игрок] [страница] - посмотреть свой или чей-то инвентарь\n\n\
        **item-info** [название предмета] - посмотреть инфомарцию о предмете\n\n\
        **buy-item** [количество] [название предмета] - купить предмет(количество писать необязательно, если вы хотите купить 1 айтем)\n\n\
        **sell-item** [игрок] [количество] [название предмета] - продать предмет(количество писать необязательно, если хотите продать 1 айтем)\n\n\
        **use-item** [количество] [название предмета] - использовать предмет(количество писать необязательно, если хотите использовать 1 айтем)\n\n")
        info.add_field(name="Экономика", value="**economy-stats** - показывает ваш баланс\n\n\
        **deposit** [количество или all] - перекладывает деньги на банк\n\n\
        **withdraw** [количество или all] - перекладывает деньги с банка на руки\n\n\
        **give-money** [игрок] [количество или all] - передать деньги игроку\n\n\
        **money** [игрок] - показывает баланс игрока\n\n\
        **leaderboard** [страница] [cash | bank | total] - таблица богачей(страницу и фильтр вписывать необязательно)", inline=True)
        info.set_author(name=inter.bot.user.name, icon_url=inter.bot.user.display_avatar)
        info.set_image(url="https://media.discordapp.net/attachments/1149772285981507735/1155244681572139161/ce6686e2e1e2a5effa4656c2885e65ab.png")

        channels = disnake.Embed(title="Список каналов", colour=disnake.Colour.red())
        channels.add_field(name="Каналы для общения", value="<#1127556404631326777> - дефолтный общий чат для общения со всеми. Доступен для всех\n\n\
        <#1155266070131781792> - здесь вы можете создать тему с идеей для сервера\n\n\
        <#1155255198671978526> - в данном чате можно флудить командами для использования ботов\n\n\
        <#1152243386309423154> - cюда можно кидать любые пикчи/гифки, **которые не будут нарушать правила сервера**\n\n\
        <#1156209823768129596> - увидели баг? есть проблема? пишите туда\n\n\
        <#1150134667266240522> - если нужна музыка в голосовом канале, то вызывайте бота через этот канал")
        channels.add_field(name="Каналы связанные с ETS 2", value="<#1165697549441695876> - тут тема простая - заходите, нажимаете на кнопку и получаете роль, либо оставляете заявку на конвой\n\n\
        <#1158531029905199204> - а тут уже показываются одобренные заявки\n\n\
        <#1159189482508136541> - в этот канал можно кидать пикчи с конвоя или просто связанные с ets 2\n\n\
        <#1155259575180730468> - здесь можно кидать ссылки на моды\n\n\
        <#1160533771876048897> - если у вас хорошая фантазия или вы просто смелый, то можете скинуть свою идея стиля для конвоя", inline=True)
        channels.add_field(name="Анекдоты", value="На сервере есть бот, который раз в час спрашивает анекдот у онлайн челов с ролью <@&1146441496065744997>, если вы\
        хотите, чтобы он вас спрашивал, то жмите реакцию в <#1145336095689687091>\n\n\
        <#1144020234735468665> - тут бот вас будет спрашивать и вы там можете написать анекдот", inline=True)
        channels.set_author(name=inter.bot.user.name, icon_url=inter.bot.user.display_avatar)
        channels.set_image(url="https://memepedia.ru/wp-content/uploads/2023/10/muzhik-bet-krokodila.jpg")

        private_channels = disnake.Embed(title="Команды для управления приватными румами", colour=disnake.Colour.from_rgb(0, 239, 255))
        private_channels.add_field(name="Приватные румы и как ими управлять", value="На сервере вы можете создать приватный голосовой чат для себя и своих друзей,\
        здесь написаны команды для того, чтобы управлять этим каналом. Все команды пишутся через /\n\n\
        **битрейт** - изменяет битрейт канала\n\n**блокировка** - заблокировать пользователя в канале\n\n\
        **владелец** - передать права владения на канал\n\n**выгнать** - выгнать пользователя с канала\n\n\
        **заглушение** - замутить пользователя в канале\n\n**закрыть** - блокировка канала\n\n\
        **переименовать** - изменить название канала\n\n**скрыть** - скрыть канал\n\n**лимит** - изменить лимит пользователей в канале")
        private_channels.set_author(name=inter.bot.user.name, icon_url=inter.bot.user.display_avatar)
        private_channels.set_image(url="https://i.ytimg.com/vi/GANHez3wqKM/hqdefault.jpg")

        guide = {"casino": casino, "money": money, "info": info, "channels": channels, "private_channels": private_channels}
        await inter.response.send_message(embed=guide[self.values[0]], ephemeral=True)


class Navigate(commands.Cog):

    def __init__(self, bot):
        self.bot = bot
        self.persistents_views_added = False

    @commands.command()
    @commands.has_permissions(administrator=True)
    async def menu(self, ctx):
        embed = disnake.Embed(title="Общая помощь и навигация по серверу", description="Ниже вы можете выбрать раздел, чтобы узнать подробную информацию о нём",
        colour=disnake.Colour.red())
        view = disnake.ui.View(timeout=None)
        view.add_item(MenuNavigate())
        await ctx.send(embed=embed, view=view)

    @commands.Cog.listener()
    async def on_connect(self):
        if self.persistents_views_added:
            return
        view = disnake.ui.View(timeout=None)
        view.add_item(MenuNavigate())
        self.bot.add_view(view, message_id=1171533908161069176)


def setup(bot):
    bot.add_cog(Navigate(bot))
