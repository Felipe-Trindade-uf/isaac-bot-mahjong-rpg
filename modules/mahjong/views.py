import discord

from modules.mahjong.emojis import emojis_pecas, renderizar_peca
from modules.mahjong.engine import descartar_peca
from modules.mahjong.repository import jogos
from modules.mahjong.tiles import nome_peca, rotulo_peca


# Classes do Discord pra deixar tudo bonitin
# Escolher o descarte
class SeletorPecas(discord.ui.Select):
    def __init__(self, mao: list[str], peca_comprada: str):
        opcoes = []

        # Adiciona as peças da mão
        for i, peca in enumerate(mao):
            rotulo = rotulo_peca(peca)
            emoji_peca = emojis_pecas.get(nome_peca(peca))
            opcoes.append(
                discord.SelectOption(
                    label=f"{rotulo}",
                    value=str(i),
                    emoji=emoji_peca
                )
            )

        # Adiciona a peça comprada por último
        emoji_comprada = emojis_pecas.get(nome_peca(peca_comprada))
        opcoes.append(
            discord.SelectOption(
                label=f"Puxada: {rotulo_peca(peca_comprada)} {peca_comprada}",
                description="Peça nova",
                value="13",
                emoji=emoji_comprada
            )
        )

        super().__init__(
            placeholder="Escolha uma peça para descartar",
            min_values=1,
            max_values=1,
            options=opcoes
        )

    async def callback(self, interaction: discord.Interaction):
        view: DescarteView = self.view

        if interaction.user.id != view.user_id:
            await interaction.response.send_message(
                "Não atrapalhe a maninha!",
                ephemeral=True
            )
            return

        jogo = jogos.get(view.user_id)
        if not jogo or jogo['peca_comprada'] is None:
            await interaction.response.send_message(
                "Não adianta voltar atrás, maninha...",
                ephemeral=True
            )
            return

        indice_selecionado = int(self.values[0])
        peca_descartada, mao, restantes, fim_de_jogo = descartar_peca(
            view.user_id, indice_selecionado
        )

        # Desativa o select para evitar novas ações na mesma mensagem
        self.disabled = True

        if fim_de_jogo:
            await interaction.response.edit_message(
                content=(
                    f"**{view.user_name}** descartou o: {renderizar_peca(peca_descartada)}\n\n"
                    f"**Fim de jogo! A maninha deve ter destruido!**"
                ),
                view=view
            )
            return

        # Agora que o descarte foi feito, podemos ativar os botões auxiliares na View
        for item in view.children:
            if isinstance(item, discord.ui.Button):
                item.disabled = False

        await interaction.response.edit_message(
            content=(
                f"**{view.user_name}** jogou fora o {renderizar_peca(peca_descartada)}\n\n"
                f"{''.join(renderizar_peca(p) for p in mao)}\n"
                f"Ainda tem {restantes} peças, eu acredito no Yakuman, maninha!"
            ),
            view=view
        )


class DescarteView(discord.ui.View):
    def __init__(self, ctx, user_id: int, user_name: str, mao: list[str], peca_comprada: str):
        super().__init__(timeout=None)
        self.ctx = ctx
        self.user_id = user_id
        self.user_name = user_name
        # Adiciona o seletor Dropdown à nossa visualização
        self.add_item(SeletorPecas(mao, peca_comprada))

    @discord.ui.button(label="Comprar 🀄", style=discord.ButtonStyle.primary, disabled=True, row=1)
    async def puxar_novamente_button(self, interaction: discord.Interaction, button: discord.ui.Button):
        if interaction.user.id != self.user_id:
            await interaction.response.send_message("Não atrapalhe a maninha!", ephemeral=True)
            return

        # Desativa os botões da view atual para evitar múltiplos cliques
        for item in self.children:
            if isinstance(item, discord.ui.Button):
                item.disabled = True
        await interaction.response.edit_message(view=self)

        # Executa o comando comprar novamente
        await self.ctx.invoke(self.ctx.bot.get_command('comprar'))

    @discord.ui.button(label="Descartes", style=discord.ButtonStyle.secondary, disabled=True, row=1)
    async def ver_descartes_button(self, interaction: discord.Interaction, button: discord.ui.Button):
        if interaction.user.id != self.user_id:
            await interaction.response.send_message("Não atrapalhe a maninha!", ephemeral=True)
            return

        # Apenas responde confirmando a interação sem alterar nada, e executa o comando de descartes
        await interaction.response.defer()
        await self.ctx.invoke(self.ctx.bot.get_command('descartes'))


# View para colocar o botão interativo de compra no !jogar
class JogarView(discord.ui.View):
    def __init__(self, ctx, user_id: int):
        super().__init__(timeout=None)
        self.ctx = ctx
        self.user_id = user_id

    @discord.ui.button(label="Comprar peça 🀄", style=discord.ButtonStyle.primary)
    async def puxar_peca_button(self, interaction: discord.Interaction, button: discord.ui.Button):
        # Desativa a view para que o botão não seja clicado novamente
        self.clear_items()
        await interaction.response.edit_message(view=self)
        await self.ctx.invoke(self.ctx.bot.get_command('comprar'))
