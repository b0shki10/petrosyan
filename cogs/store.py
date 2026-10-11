import disnake

from .connector import connect
from disnake.ext import commands

page = 1


class ButtonPage(disnake.ui.View):

    def __init__(self):
        super().__init__(timeout=None)

    @disnake.ui.button(label="Назад", style=disnake.ButtonStyle.blurple, custom_id="backpage_store")
    async def backpage_button(self, button: disnake.ui.Button, inter: disnake.Interaction):
        global page
        page -= 1
        store = disnake.Embed(title="Харчевня", description="Чтобы купить что-то, пропиши команду /buy\n\
        Чтобы узнать информацию о предмете, напиши /info item", colour=disnake.Colour.gold())
        store.set_footer(text=f"Страница {page}/{max_page}")

        for i in range(5 * (page - 1), 5 * page):
            store.add_field(name="<:e6e081761f834dbfb0b442a9839ddb48:1153761122843897876>" + str(items[i].get('cost')) +
                                 " - " + items[i].get('name'), value=items[i].get('description'), inline=False)

        if page != 1:
            view = ButtonPage()
            await inter.response.edit_message(embed=store, view=view)
        else:
            view = ButtonPage()
            view.remove_item(view.backpage_button)
            await inter.response.edit_message(embed=store, view=view)

    @disnake.ui.button(label="Далее", style=disnake.ButtonStyle.blurple, custom_id="nextpage_store")
    async def nextpage_button(self, button: disnake.ui.Button, inter: disnake.Interaction):
        global page
        page += 1
        store = disnake.Embed(title="Харчевня", description="Чтобы купить что-то, пропиши команду /buy\n\
        Чтобы узнать информацию о предмете, напиши /info item", colour=disnake.Colour.gold())
        store.set_footer(text=f"Страница {page}/{max_page}")

        if page != max_page:
            for i in range(5 * (page - 1), 5 * page):
                store.add_field(
                    name="<:e6e081761f834dbfb0b442a9839ddb48:1153761122843897876>" + str(items[i].get('cost')) +
                         " - " + items[i].get('name'), value=items[i].get('description'), inline=False)

            view = ButtonPage()
            await inter.response.edit_message(embed=store, view=view)
        else:
            for i in range(5 * (page - 1), 5 * (page - 1) + last_max_page):
                store.add_field(
                    name="<:e6e081761f834dbfb0b442a9839ddb48:1153761122843897876>" + str(items[i].get('cost')) +
                         " - " + items[i].get('name'), value=items[i].get('description'), inline=False)

            view = ButtonPage()
            view.remove_item(view.nextpage_button)
            await inter.response.edit_message(embed=store, view=view)


class Store(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @commands.slash_command(name="store", description="Магазин, где можно купить что-то")
    @commands.has_permissions(administrator=True)
    async def store(self, inter):
        global items, max_page, last_max_page
        base, cur = await connect()

        cur.execute("SELECT * FROM store")
        items = cur.fetchall()
        base.close()

        max_page = len(items) // 5 + 1
        last_max_page = len(items) % 5
        view = ButtonPage()
        view.remove_item(view.backpage_button)

        store = disnake.Embed(title="Харчевня", description="Чтобы купить что-то, пропиши команду /buy\n\
        Чтобы узнать информацию о предмете, напиши /info item", colour=disnake.Colour.gold())
        store.set_footer(text=f"Страница 1/{max_page}")

        try:
            for i in range(0, 5):
                store.add_field(
                    name="<:e6e081761f834dbfb0b442a9839ddb48:1153761122843897876>" + str(items[i].get('cost')) +
                         " - " + items[i].get('name'), value=items[i].get('description'), inline=False)
        except IndexError:
            view.remove_item(view.nextpage_button)

        await inter.send(embed=store, view=view)

    @commands.slash_command(name="buy", description="Используй эту команду, чтобы купить предмет из магазина")
    @commands.has_permissions(administrator=True)
    async def buy(self, inter, name: str = commands.Param(name="имя_предмета", description="Имя предмета в магазине")):
        base, cur = await connect()
        cur.execute(f"SELECT * FROM store WHERE name = '{name}'")
        item = cur.fetchone()
        user = inter.author
        name_items = {1: self.custom_role}

        if not (item is None):
            cur.execute(f"SELECT money FROM economy WHERE userid = {user.id}")
            new_money = cur.fetchone().get('money') - item.get('cost')
            base.close()
            if new_money < 0:
                await inter.response.send_message(f"У вас не хватает \
<:e6e081761f834dbfb0b442a9839ddb48:1153761122843897876> {-new_money} для покупки этого предмета", ephemeral=True)
            else:
                await name_items.get(item.get('id'))(inter, new_money)
        else:
            base.close()
            await inter.response.send_message(f"Предмета с названием {name} не существует в магазине", ephemeral=True)

    async def custom_role(self, inter, new_money):
        timeout = 90

        def check(m):
            return m.author == inter.author and m.channel == inter.channel and not m.author.bot

        await inter.response.send_message("Введите название роли", ephemeral=True)
        try:
            msg = await self.bot.wait_for('message', check=check, timeout=timeout)
            await inter.edit_original_response("Введите цвет роли **СТРОГО** в формате RGB. Например - 255 0 0\
            \nВ данном случае это *красный цвет*")
            try:
                colour = await self.bot.wait_for('message', check=check, timeout=timeout)
                colour = colour.content.split(" ")
                try:
                    role = await inter.guild.create_role(name=msg.content,
                                                         colour=disnake.Colour.from_rgb(int(colour[0]),
                                                                                        int(colour[1]),
                                                                                        int(colour[2])))
                    await inter.author.add_roles(role)
                    await inter.edit_original_response(f"Роль с названием **{msg.content}** была успешно выдана, деньги списаны")
                    base, cur = await connect()
                    cur.execute(f"UPDATE economy SET money = {new_money} WHERE userid = {inter.author.id}")
                    base.commit()
                    base.close()
                except (IndexError, ValueError):
                    await inter.edit_original_response("Ошибка! Неправильный формат сообщения")
            except TimeoutError:
                await inter.edit_original_response("Время ожидания вышло, деньги не были списаны")
        except TimeoutError:
            await inter.edit_original_response("Время ожидания вышло, деньги не были списаны")


def setup(bot):
    bot.add_cog(Store(bot))
