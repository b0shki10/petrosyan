import disnake
from disnake.ext import commands
from  .connector import connect

class Economy(commands.Cog):
    
    def __init__(self, bot):
        self.bot = bot
    
    @commands.Cog.listener()
    async def on_raw_member_update(self, member):
        role_lox = 1144374326980776026
        role_ebalai = 1144589593438601297
        role_pertosyan = 1144374153500164136
        ebalai = member.get_role(1154911469377429596)
        other = member.get_role(1154911519415472188)
        create_role = member.get_role(1162027527691304960)
        base, cur = await connect()

        if ebalai != None: 
            await member.remove_roles(member.guild.get_role(role_ebalai))
            await member.remove_roles(ebalai)
            cur.execute(f"UPDATE `joker` SET role = NULL WHERE userid = {member.id}")
            base.commit()
            cur.execute(f"UPDATE `joker` SET data_given_role = NULL WHERE userid = {member.id} ")
            base.commit()
        if other != None:
            try: await member.remove_roles(member.guild.get_role(role_lox))
            except: pass
            try: await member.remove_roles(member.guild.get_role(role_pertosyan))
            except: pass
            await member.remove_roles(other)
            cur.execute(f"UPDATE `joker` SET role = NULL WHERE userid = {member.id}")
            base.commit()
            cur.execute(f"UPDATE `joker` SET data_given_role = NULL WHERE userid = {member.id} ")
            base.commit()
        if create_role != None:
            def check(m):
                return str(m.channel.type) == "private" and m.author == member
            await member.remove_roles(create_role)
            await member.send("Введи название роли")
            try: msg = await self.bot.wait_for('message', timeout=3, check=check)
            except TimeoutError: 
                await member.send("Время ожидания вышло, потраченные средства возвращены")
                await member.guild.get_channel(1161281350297464852).send(f"!add-money {member.mention} 1000")
        base.close()

    # @commands.Cog.listener()
    # async def on_message(self, message):
    #     jail_role = message.guild.get_role(1155280902042157067)
    #     base, cur = connect()
    #     for embed in message.embeds:
    #         if "rob fine" in embed.description:
    #             s = embed.description
    #             userid = int(s[s.find("@") + 1:s.find(">")])
    #             user = message.guild.get_member(userid)
    #             if user.get_role(1155280902042157067) == None:
    #                 await user.add_roles(jail_role)
    #                 cur.execute(f"INSERT INTO `jail` (userid, name, time) VALUES ({userid}, '{user.name}', CURTIME())")
    #                 base.commit()
    #                 await self.bot.get_channel(1141697155275444266).send(f"{user.mention}, ПОПАЛСЯ ПИДОРАС! ТЫ ПОСАЖЕН В ТЮРЬМУ НА 4 ЧАСА ЗА ПОПЫТКУ ОГРАБЛЕНИЯ")
    #     base.close()

    # @tasks.loop(minutes=10)
    # async def checkjail(self, guild):
    #     jail_role = guild.get_role(1155280902042157067)
    #     base, cur = connect()

    #     cur.execute("SELECT * FROM `jail`")
    #     for row in cur.fetchall():
    #         cur.execute(f"SELECT HOUR(time) FROM `jail` WHERE userid = {row.get('userid')}")
    #         timejailhour = cur.fetchone().get('HOUR(time)') + 5
    #         cur.execute(f"SELECT MINUTE(time) FROM `jail` WHERE userid = {row.get('userid')}")
    #         timejailmin = cur.fetchone().get('MINUTE(time)')
    #         if timejailhour > 23: timejailhour -= 24
    #         if timejailhour == time.localtime(time.time()).tm_hour and timejailmin < time.localtime(time.time()).tm_min or\
    #         timejailhour < time.localtime(time.time()).tm_hour:
    #             await guild.get_member(row.get('userid')).remove_roles(jail_role)
    #             cur.execute(f"DELETE FROM `jail` WHERE userid = {row.get('userid')}")
    #             base.commit()
    #     base.close()
                

def setup(bot):
    bot.add_cog(Economy(bot))