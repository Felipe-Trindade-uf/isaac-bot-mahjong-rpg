from discord.ext import commands

from modules.mahjong.emojis import renderizar_peca, sincronizar_emojis
from modules.mahjong.engine import (
    comprar_peca,
    contar_restantes,
    criar_jogo,
    obter_fileiras_descartes,
)
from modules.mahjong.repository import jogos
from modules.mahjong.views import DescarteView, JogarView


class MahjongCog(commands.Cog):
    def __init__(self, bot: commands.Bot):
        self.bot = bot

    @commands.Cog.listener()
    async def on_ready(self):
        await sincronizar_emojis(self.bot)
        print(f'\n[SUCESSO] Bot conectado como {self.bot.user}!')

    @commands.command()
    async def jogar(self, ctx):
        user_id = ctx.author.id
        jogo = criar_jogo(user_id)
        mao = jogo['mao']

        view = JogarView(ctx, user_id)

        await ctx.send(
            f"**{ctx.author.name}**, seu jogo começou!  🀄\n\n"
            f"{''.join(renderizar_peca(p) for p in mao)}\n"
            f"*Começa a puxar com `!comprar`.*",
            view=view
        )

    @commands.command(aliases=['c'])
    async def comprar(self, ctx):
        user_id = ctx.author.id
        if user_id not in jogos:
            await ctx.send("Maninha! Eu já falei que pra fazer isso precisa usar primeiro o `!jogar`!")
            return

        jogo = jogos[user_id]

        if jogo['peca_comprada'] is not None:
            await ctx.send("Tu já puxou uma! Escolhe uma pra descartar, maninha.")
            return

        peca_comprada = comprar_peca(user_id)

        view = DescarteView(
            ctx=ctx,
            user_id=user_id,
            user_name=ctx.author.name,
            mao=jogo['mao'],
            peca_comprada=peca_comprada
        )

        await ctx.send(
            content=(
                f"{''.join(renderizar_peca(p) for p in jogo['mao'])}  {renderizar_peca(peca_comprada)}\n"
                f"**Qual vai descartar agora**:"
            ),
            view=view
        )

    @commands.command()
    async def descartes(self, ctx):
        user_id = ctx.author.id
        if user_id not in jogos:
            await ctx.send("Maninha! Você precisa iniciar um jogo com `!jogar` primeiro.")
            return

        lista_descartes = jogos[user_id]['descartes']
        if not lista_descartes:
            await ctx.send("Como vai ver os descartes se nem sequer descartou algo!")
            return

        fileiras = [
            ''.join(renderizar_peca(p) for p in fileira)
            for fileira in obter_fileiras_descartes(lista_descartes)
        ]

        await ctx.send(
            f"**Aqui está o que você jogou fora, maninha.**\n ({len(lista_descartes)} peças)\n"
            + "\n".join(fileiras)
        )

    @commands.command()
    async def restantes(self, ctx):
        user_id = ctx.author.id
        if user_id not in jogos:
            await ctx.send("Maninha! Você precisa iniciar um jogo com `!jogar` primeiro.")
            return

        muro = jogos[user_id]['muro']
        linhas_naipes = [
            " ".join(f"{renderizar_peca(p)}×{qtd}" for p, qtd in grupo)
            for grupo in contar_restantes(muro)
        ]
        await ctx.send(
            f"Estas peças são as que faltam. Já conseguiu pensar em algo, maninha?\n"
            + "\n".join(linhas_naipes)
        )


async def setup(bot: commands.Bot):
    await bot.add_cog(MahjongCog(bot))
