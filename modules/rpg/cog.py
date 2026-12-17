import random as rd
from discord.ext import commands

from modules.rpg.characters import obter_fala_rolagem, obter_nome_exibicao
from modules.rpg.dice import rolar_dados
from modules.rpg.initiative import listar_ordenada, registrar


class RpgCog(commands.Cog):
    def __init__(self, bot: commands.Bot):
        self.bot = bot

    @commands.command()
    async def d20ini(self, ctx):
        nome_usuario = ctx.author.name.split()[0]
        nome_exibicao = obter_nome_exibicao(nome_usuario)
        inic = rd.randint(1, 20)
        registrar(nome_exibicao, inic)

    @commands.command(aliases=['rolar', 'rola', 'roll'])  # comando para rolar dados
    async def r(self, ctx, conteudo=""):
        nome_usuario = ctx.author.name.split()[0]
        rolagem = rolar_dados(conteudo)

        if not rolagem:
            await ctx.send("❌ Formato de dado inválido! Use algo como `!r d20+5` ou `!r 1d20+5`.")
            return

        fala = obter_fala_rolagem(nome_usuario)
        await ctx.send(
            f"{fala}\n` {rolagem['resultado_final']} ` ⟵ [{rolagem['texto_dados']}] {rolagem['n_dados']}d{rolagem['tamanho_dado']}{rolagem['texto_mod']}"
        )

    @commands.command()
    async def resultado(self, ctx):
        ordenado = listar_ordenada()
        if not ordenado:
            await ctx.send("⚠️ Nenhuma rolagem de iniciativa registrada ainda! Digite `!d20` primeiro.")
            return

        mensagem = "📋 **Ordem de Iniciativa:**\n" + "\n".join([f"**{nome}**: {valor}" for nome, valor in ordenado])
        await ctx.send(mensagem)


async def setup(bot: commands.Bot):
    await bot.add_cog(RpgCog(bot))
