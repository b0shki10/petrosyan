from .connector import connect
import disnake
from disnake.ext import commands
import random
import time

page = 1


class ButtonPage(disnake.ui.View):

    def __init__(self):
        super().__init__(timeout=None)

    @disnake.ui.button(label="Назад", style=disnake.ButtonStyle.blurple, custom_id="backpage")
    async def backpage_button(self, button: disnake.ui.Button, inter: disnake.Interaction):
        global page
        page -= 1
        board = ""

        for i in range(10 * page - 10, 10 * page):
            board += f"**{i + 1}.**`{table[i].get('name')}` • \
            <:e6e081761f834dbfb0b442a9839ddb48:1153761122843897876> {table[i].get('money')}\n"

        embed = disnake.Embed(title="Таблица богачей", description=board, colour=disnake.Colour.blurple())
        embed.set_footer(text=f"Страница {page}/{max_page}\t\t{place_top}")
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
            for i in range(10 * page - 10, 10 * page):
                board += f"**{i + 1}.**`{table[i].get('name')}` • \
                <:e6e081761f834dbfb0b442a9839ddb48:1153761122843897876> {table[i].get('money')}\n"

            embed = disnake.Embed(title="Таблица богачей", description=board, colour=disnake.Colour.blurple())
            embed.set_footer(text=f"Страница {page}/{max_page}\t\t{place_top}")

            view = ButtonPage()

            await inter.response.edit_message(embed=embed, view=view)
        else:
            for i in range(10 * page - 10, 10 * (page - 1) + last_people_page):
                board += f"**{i + 1}.**`{table[i].get('name')}` • \
                <:e6e081761f834dbfb0b442a9839ddb48:1153761122843897876> {table[i].get('money')}\n"

            embed = disnake.Embed(title="Таблица богачей", description=board, colour=disnake.Colour.blurple())
            embed.set_footer(text=f"Страница {page}/{max_page}\t\t{place_top}")

            view = ButtonPage()
            view.remove_item(view.nextpage_button)
            await inter.response.edit_message(embed=embed, view=view)


class WorkMoney(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @commands.slash_command(name="leader", description="dsadasdas")
    @commands.has_permissions(administrator=True)
    async def leader(self, ctx):
        global table, max_page, last_people_page, place_top
        base, cur = await connect()
        user = ctx.author
        board = ""
        count = 0
        view = ButtonPage()
        view = view.remove_item(view.backpage_button)

        cur.execute(f"SELECT * FROM `economy` ORDER BY money DESC")
        table = cur.fetchall()
        max_page = len(table) // 10 + 1
        last_people_page = len(table) % 10

        if max_page == 1:
            for i in range(0, len(table) - 1):
                board += f"**{i + 1}.**`{table[i].get('name')}` • \
                <:e6e081761f834dbfb0b442a9839ddb48:1153761122843897876> {table[i].get('money')}\n"
            view.remove_item(view.nextpage_button)
        else:
            for i in range(0, 10):
                board += f"**{i + 1}.**`{table[i].get('name')}` • \
                <:e6e081761f834dbfb0b442a9839ddb48:1153761122843897876>{table[i].get('money')}\n"

        embed = disnake.Embed(title="Таблица богачей", description=board, colour=disnake.Colour.blurple())

        for i in table:
            count += 1
            if user.id == i.get("userid"):
                place_top = f"Твое место в топе: {count}"
                break
            else:
                place_top = "Тебя нет в топе :("

        embed.set_footer(text=f"Страница 1/{max_page}\t\t{place_top}")
        base.close()
        await ctx.send(embed=embed, view=view)

    @commands.slash_command(name="work", description="Дает возможность гарантированно заработать от 2 до 5 монет")
    @commands.has_permissions(administrator=True)
    async def work(self, ctx):
        base, cur = await connect()
        user = ctx.author
        work_dict = {0: "Раздавая листовки в костюме медсестры, возле секс-шопа ты заработал ",
                     1: "В фонтане ты успешно насобирал говна и палок на сумму ",
                     2: "Весь день ты попрошайничал в метро и напевал немецкий марш, ты заработал ",
                     3: "Собирая бутылки на улице ты заработал ",
                     4: "Ты ебашил всю смену на заводе и смог заработать "}

        cur.execute(f"SELECT userid FROM economy WHERE userid = {user.id}")
        if cur.fetchone() is None:
            cur.execute(f"INSERT INTO economy (userid, name) VALUES ({user.id}, '{user.name}')")
            base.commit()

        cur.execute(f"SELECT time_work FROM economy WHERE userid = {user.id}")
        time_work = cur.fetchone().get("time_work")

        new_money = random.randint(2, 5)

        try:
            left_time = int(time.time()) - time_work
            if left_time >= 3600:
                embed = disnake.Embed(description=work_dict.get(random.randint(0, 4)) + f"{new_money}", colour=disnake.Colour.green())
                embed.set_author(icon_url=user.display_avatar, name=user.name)
                cur.execute(f"UPDATE economy SET time_work = {time.time()} WHERE userid = {user.id}")
                base.commit()
                cur.execute(f"SELECT money FROM economy WHERE userid = {user.id}")
                cur.execute(f"UPDATE economy SET money = {cur.fetchone().get('money') + new_money} WHERE userid = {user.id}")
                base.commit()
            else:
                left_time = 3600 - left_time
                embed = disnake.Embed(description=f"Ты не можешь использовать команду *work* ещё **{time.localtime(left_time).tm_min} минут**",
                                      colour=disnake.Colour.red())
                embed.set_author(icon_url=user.display_avatar, name=user.name)
        except TypeError:
            embed = disnake.Embed(description=work_dict.get(random.randint(0, 4)) + f"{new_money}", colour=disnake.Colour.green())
            embed.set_author(icon_url=user.display_avatar, name=user.name)
            cur.execute(f"UPDATE economy SET time_work = {time.time()} WHERE userid = {user.id}")
            base.commit()
            cur.execute(f"SELECT money FROM economy WHERE userid = {user.id}")
            cur.execute(f"UPDATE economy SET money = {cur.fetchone().get('money') + new_money} WHERE userid = {user.id}")
            base.commit()

        base.close()
        await ctx.send(embed=embed)

    @commands.slash_command(name="slut", description="Дает возможность с шансом 50 процентвов заработать от 5 до 12 монет или потерять половину баланса")
    @commands.has_permissions(administrator=True)
    async def slut(self, ctx):
        base, cur = await connect()
        user = ctx.author
        success_slut_dict = {0: "После очередного вызова на дом тебе заплатили ",
                     1: "Тебе всё таки удалось поймать кого-то на трассе и ты заработал ",
                     2: "После рабочего дня клиент был настолько доволен, что дал тебе чаевые в размере ",
                     3: "Клиент оценил твои умения глубоко сосать и заплатил тебе "}
        fail_slut_dict = {0: "Тебе попался неопытный лошара, который любит БДСМ, после сеанса, лечение в больнице стоит ",
                          1: "В клубе ты нарвался не на того клиента, который обокрал тебя на ",
                          2: "Танцуя стриптиз в стрип-клубе из-за твоей жирной жопы сломался шест, ты должен заплатить штраф в размере ",
                          3: 'Клиент посчитал тебя грязной шлюхой и спиздил твои "честно" заработанные деньги '}

        cur.execute(f"SELECT userid FROM economy WHERE userid = {user.id}")
        if cur.fetchone() is None:
            cur.execute(f"INSERT INTO economy (userid, name) VALUES ({user.id}, '{user.name}')")
            base.commit()

        cur.execute(f"SELECT time_slut FROM economy WHERE userid = {user.id}")
        slut_work = cur.fetchone().get("time_slut")

        new_money = random.randint(5, 12)

        try:
            left_time = int(time.time()) - slut_work
            if left_time >= 3600:
                if random.randint(0, 1) == 1:
                    embed = disnake.Embed(description=success_slut_dict.get(random.randint(0, 3)) + f" {new_money}",
                                            colour=disnake.Colour.green())
                    embed.set_author(icon_url=user.display_avatar, name=user.name)
                    cur.execute(f"UPDATE economy SET time_slut = {time.time()} WHERE userid = {user.id}")
                    base.commit()
                    cur.execute(f"SELECT money FROM economy WHERE userid = {user.id}")
                    cur.execute(f"UPDATE economy SET money = {cur.fetchone().get('money') + new_money} WHERE userid = {user.id}")
                    base.commit()
                else:
                    cur.execute(f"SELECT money FROM economy WHERE userid = {user.id}")
                    embed = disnake.Embed(description=fail_slut_dict.get(random.randint(0, 3)) + f" {cur.fetchone().get('money') // 2}",
                                          colour=disnake.Colour.red())
                    embed.set_author(icon_url=user.display_avatar, name=user.name)
                    cur.execute(f"UPDATE economy SET time_slut = {time.time()} WHERE userid = {user.id}")
                    base.commit()
                    cur.execute(f"SELECT money FROM economy WHERE userid = {user.id}")
                    cur.execute(f"UPDATE economy SET money = {cur.fetchone().get('money') // 2} WHERE userid = {user.id}")
                    base.commit()
            else:
                left_time = 3600 - left_time
                embed = disnake.Embed(description=f"Ты не можешь использовать команду *slut* ещё **{time.localtime(left_time).tm_min} минут**",
                                      colour=disnake.Colour.red())
                embed.set_author(icon_url=user.display_avatar, name=user.name)
        except TypeError:
            if random.randint(0, 1) == 1:
                embed = disnake.Embed(description=success_slut_dict.get(random.randint(0, 3)) + f" {new_money}",
                                      colour=disnake.Colour.green())
                embed.set_author(icon_url=user.display_avatar, name=user.name)
                cur.execute(f"UPDATE economy SET time_slut = {time.time()} WHERE userid = {user.id}")
                base.commit()
                cur.execute(f"SELECT money FROM economy WHERE userid = {user.id}")
                cur.execute(
                    f"UPDATE economy SET money = {cur.fetchone().get('money') + new_money} WHERE userid = {user.id}")
                base.commit()
            else:
                cur.execute(f"SELECT money FROM economy WHERE userid = {user.id}")
                embed = disnake.Embed(description=fail_slut_dict.get(random.randint(0, 3)) + f" {cur.fetchone().get('money') // 2}",
                                      colour=disnake.Colour.red())
                embed.set_author(icon_url=user.display_avatar, name=user.name)
                cur.execute(f"UPDATE economy SET time_slut = {time.time()} WHERE userid = {user.id}")
                base.commit()
                cur.execute(f"SELECT money FROM economy WHERE userid = {user.id}")
                cur.execute(f"UPDATE economy SET money = {cur.fetchone().get('money') // 2} WHERE userid = {user.id}")
                base.commit()

        base.close()
        await ctx.send(embed=embed)

    @commands.slash_command(name="crime", description="Дает возможность с шансом 50 процентвов заработать от 5 до 12 монет или потерять половину баланса")
    @commands.has_permissions(administrator=True)
    async def crime(self, ctx):
        base, cur = await connect()
        user = ctx.author
        success_crime_dict = {0: "Притвориться школьником и отпиздить всезнайку за школой было хорошей идеей. ты украл у него ",
                              1: "Ты украл маккомбо у школьника, и заработал ",
                              2: "На рынке ты спиздил у хача арбуз стоимостью ",
                              3: "Ночью ты запиздил бомжа и украл у него "}
        fail_crime_dict = {0: "При попытке ограбить склад с едой ночью, тебя засекла камера видеонаблюдения. Полиция выписала штраф в размере ",
                           1: "Пока ты воровал булку хлеба из ларька, гопники посчитали тебя пидором и захуярили, ты потерял ",
                           2: "Ты хотел украсть машину, но полиция спалила тебя и выписала штраф в размере "}

        cur.execute(f"SELECT userid FROM economy WHERE userid = {user.id}")
        if cur.fetchone() is None:
            cur.execute(f"INSERT INTO economy (userid, name) VALUES ({user.id}, '{user.name}')")
            base.commit()

        cur.execute(f"SELECT time_crime FROM economy WHERE userid = {user.id}")
        crime_work = cur.fetchone().get("time_crime")

        new_money = random.randint(5, 12)

        try:
            left_time = int(time.time()) - crime_work
            if left_time >= 3600:
                if random.randint(0, 1) == 1:
                    embed = disnake.Embed(description=success_crime_dict.get(random.randint(0, 3)) + f" {new_money}",
                                          colour=disnake.Colour.green())
                    embed.set_author(icon_url=user.display_avatar, name=user.name)
                    cur.execute(f"UPDATE economy SET time_crime = {time.time()} WHERE userid = {user.id}")
                    base.commit()
                    cur.execute(f"SELECT money FROM economy WHERE userid = {user.id}")
                    cur.execute(f"UPDATE economy SET money = {cur.fetchone().get('money') + new_money} WHERE userid = {user.id}")
                    base.commit()
                else:
                    cur.execute(f"SELECT money FROM economy WHERE userid = {user.id}")
                    embed = disnake.Embed(description=fail_crime_dict.get(random.randint(0, 3)) + f" {cur.fetchone().get('money') // 2}",
                                          colour=disnake.Colour.red())
                    embed.set_author(icon_url=user.display_avatar, name=user.name)
                    cur.execute(f"UPDATE economy SET time_crime = {time.time()} WHERE userid = {user.id}")
                    base.commit()
                    cur.execute(f"SELECT money FROM economy WHERE userid = {user.id}")
                    cur.execute(f"UPDATE economy SET money = {cur.fetchone().get('money') // 2} WHERE userid = {user.id}")
                    base.commit()
            else:
                left_time = 3600 - left_time
                embed = disnake.Embed(description=f"Ты не можешь использовать команду *crime* ещё **{time.localtime(left_time).tm_min} минут**",
                                      colour=disnake.Colour.red())
                embed.set_author(icon_url=user.display_avatar, name=user.name)
        except TypeError:
            if random.randint(0, 1) == 1:
                embed = disnake.Embed(description=success_crime_dict.get(random.randint(0, 2)) + f" {new_money}",
                                      colour=disnake.Colour.green())
                embed.set_author(icon_url=user.display_avatar, name=user.name)
                cur.execute(f"UPDATE economy SET time_crime = {time.time()} WHERE userid = {user.id}")
                base.commit()
                cur.execute(f"SELECT money FROM economy WHERE userid = {user.id}")
                cur.execute(
                    f"UPDATE economy SET money = {cur.fetchone().get('money') + new_money} WHERE userid = {user.id}")
                base.commit()
            else:
                cur.execute(f"SELECT money FROM economy WHERE userid = {user.id}")
                embed = disnake.Embed(description=fail_crime_dict.get(random.randint(0, 2)) + f" {cur.fetchone().get('money') // 2}",
                                      colour=disnake.Colour.red())
                embed.set_author(icon_url=user.display_avatar, name=user.name)
                cur.execute(f"UPDATE economy SET time_crime = {time.time()} WHERE userid = {user.id}")
                base.commit()
                cur.execute(f"SELECT money FROM economy WHERE userid = {user.id}")
                cur.execute(f"UPDATE economy SET money = {cur.fetchone().get('money') // 2} WHERE userid = {user.id}")
                base.commit()

        base.close()
        await ctx.send(embed=embed)


def setup(bot):
    bot.add_cog(WorkMoney(bot))
