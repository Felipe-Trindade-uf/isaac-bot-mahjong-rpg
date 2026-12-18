from discord.ext import commands


class GeralCog(commands.Cog):
    def __init__(self, bot: commands.Bot):
        self.bot = bot

    @commands.command()
    async def oi(self, ctx):
        await ctx.send(f'Olá maninho {ctx.author.name}!')


async def setup(bot: commands.Bot):
    await bot.add_cog(GeralCog(bot))
