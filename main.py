import discord
from discord.ext import commands
import io
import zipfile
from PIL import Image
import nest_asyncio
import random as rd
import json
import os
import re

# Ativa o suporte do nest_asyncio
nest_asyncio.apply()

# 1. Configurar as intenções (Intents)
intents = discord.Intents.default()
intents.message_content = True

# 2. Instanciar o bot
bot = commands.Bot(command_prefix='!', intents=intents)
HONRAS = {
    '🀀': ('Ton',   (3, 1), 'East'),
    '🀁': ('Nan',   (3, 2), 'South'),
    '🀂': ('Shaa',  (3, 3), 'West'),
    '🀃': ('Pei',   (3, 4), 'North'),
    '🀆': ('Haku',  (4, 1), 'White'),
    '🀅': ('Hatsu', (4, 2), 'Green'),
    '🀄': ('Chun',  (4, 3), 'Red'),
}
# Montagem de peças do muro
bases = ['🀇', '🀙', '🀐']
PECAS_UNICAS = [
    chr(ord(base) + n)
    for base in bases
    for n in range(9)
] + list(HONRAS.keys())

MURO_BASE = [peca for peca in PECAS_UNICAS for _ in range(4)]

SAVE_FILE = "jogos_save.json"

def salvar_partidas():
    # Como as chaves do dicionário 'jogos' são IDs numéricos (int),
    # convertemos para string para que o JSON salve corretamente.
    jogos_serializaveis = {str(k): v for k, v in jogos.items()}
    with open(SAVE_FILE, "w", encoding="utf-8") as f:
        json.dump(jogos_serializaveis, f, ensure_ascii=False, indent=4)

def carregar_partidas():
    global jogos
    if os.path.exists(SAVE_FILE):
        try:
            with open(SAVE_FILE, "r", encoding="utf-8") as f:
                dados = json.load(f)
                # Converte as chaves de volta para int
                jogos = {int(k): v for k, v in dados.items()}
        except Exception as e:
            print(f"Erro ao carregar partidas salvas: {e}")
            jogos = {}
    else:
        jogos = {}

# Inicializa as partidas ao rodar
carregar_partidas()

# Funcao para puxar a peca do muro
def puxar_do_muro(muro):
    c = rd.randrange(len(muro))
    peca = muro[c]
    muro[c] = muro[-1]
    muro.pop()
    return peca

#Classes do Discord pra deixar tudo bonitin
ZIP_PATH = "riichi-mahjong-tiles-master.zip"
TEMA_PECAS = "Regular"  # Troque para "Black" se preferir as peças pretas

emojis_pecas = {}
ORDEM_NAIPES = {"Man": 0, "Pin": 1, "Sou": 2}


def nome_peca(peca: str) -> str:
    if peca in HONRAS:
        return HONRAS[peca][0]
    codigo = ord(peca)
    if ord('🀇') <= codigo <= ord('🀏'):
        return f"Man{codigo - ord('🀇') + 1}"
    if ord('🀙') <= codigo <= ord('🀡'):
        return f"Pin{codigo - ord('🀙') + 1}"
    return f"Sou{codigo - ord('🀐') + 1}"

def ordem_peca(peca: str) -> tuple[int, int]:
    if peca in HONRAS:
        return HONRAS[peca][1]
    nome = nome_peca(peca)
    naipe = nome[:-1]
    numero = int(nome[-1])
    return (ORDEM_NAIPES[naipe], numero)


def rotulo_peca(peca: str) -> str:
    if peca in HONRAS:
        return HONRAS[peca][2]
    nome = nome_peca(peca)
    return f"[{nome[-1]} {nome[:-1].lower()}]"


def renderizar_peca(peca: str) -> str:
    emoji = emojis_pecas.get(nome_peca(peca))
    return str(emoji) if emoji else peca


def gerar_png_peca(zf: zipfile.ZipFile, fundo: Image.Image, nome_arquivo: str) -> bytes:
    caminho_simbolo = f"riichi-mahjong-tiles-master/Export/{TEMA_PECAS}/{nome_arquivo}.png"
    simbolo = Image.open(io.BytesIO(zf.read(caminho_simbolo))).convert("RGBA")
    peca_final = Image.alpha_composite(fundo, simbolo)

    buffer = io.BytesIO()
    peca_final.save(buffer, format="PNG")
    return buffer.getvalue()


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
        mao = jogo['mao']
        peca_comprada = jogo['peca_comprada']

        if indice_selecionado == 13:
            peca_descartada = peca_comprada
        else:
            peca_descartada = mao.pop(indice_selecionado)
            mao.append(peca_comprada)
            mao.sort(key=ordem_peca)

        jogo['descartes'].append(peca_descartada)
        jogo['peca_comprada'] = None

        salvar_partidas()

        # Desativa o select para evitar novas ações na mesma mensagem
        self.disabled = True

        if not jogo['muro']:
            del jogos[view.user_id]
            salvar_partidas()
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
                f"Ainda tem {len(jogo['muro'])} peças, eu acredito no Yakuman, maninha!"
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
        await self.ctx.invoke(bot.get_command('comprar'))

    @discord.ui.button(label="Descartes", style=discord.ButtonStyle.secondary, disabled=True, row=1)
    async def ver_descartes_button(self, interaction: discord.Interaction, button: discord.ui.Button):
        if interaction.user.id != self.user_id:
            await interaction.response.send_message("Não atrapalhe a maninha!", ephemeral=True)
            return

        # Apenas responde confirmando a interação sem alterar nada, e executa o comando de descartes
        await interaction.response.defer()
        await self.ctx.invoke(bot.get_command('descartes'))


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
        await self.ctx.invoke(bot.get_command('comprar'))


iniciativa_rodada = {}  # Armazena {nome_exibicao: resultado_d20}

personagens = {
    'memerak': 'Daaé 🀄',
    'babel._.': 'Daaé',
    'nasuuakw': 'Leonardo',
    'mobisto_': 'Dox',
    'harmonyc': 'Nyx',
    'arcanjooj': 'Amélia ★',
    'inversereaper': 'Astrid',
    'dize12': 'Maio',
    'arthur0704': 'Franz',
    'chwriot': 'Cascada',
    'vina2412': 'Emil',
    'pagott0': 'Demir',
    'hisuin': 'Emily',
    'fplassie': 'Merdeka',
    'ashitanoarthur': 'Yohanam'
}


@bot.event
async def on_ready():
    global emojis_pecas

    existentes = await bot.fetch_application_emojis()
    emojis_pecas = {e.name: e for e in existentes}

    nome_34_pecas = [
        nome_peca(p) for p in PECAS_UNICAS
    ]

    if os.path.exists(ZIP_PATH):
        with zipfile.ZipFile(ZIP_PATH, "r") as zf:
            caminho_fundo = f"riichi-mahjong-tiles-master/Export/{TEMA_PECAS}/Front.png"
            fundo = Image.open(io.BytesIO(zf.read(caminho_fundo))).convert("RGBA")

            for nome in nome_34_pecas:
                if nome not in emojis_pecas:
                    png_bytes = gerar_png_peca(zf, fundo, nome)
                    novo_emoji = await bot.create_application_emoji(
                        name=nome,
                        image=png_bytes
                    )
                    emojis_pecas[nome] = novo_emoji
    else:
         print(f"[AVISO] {ZIP_PATH} não encontrado. Usando caracteres de texto para as peças.")

    print(f'\n[SUCESSO] Bot conectado como {bot.user}!')

@bot.command()
async def oi(ctx):
    await ctx.send(f'Olá maninho {ctx.author.name}!')

@bot.command()
async def d20ini(ctx):
    global iniciativa_rodada
    nome_usuario = ctx.author.name.split()[0]
    nome_exibicao = personagens.get(nome_usuario, nome_usuario)
    inic = rd.randint(1,20)
    iniciativa_rodada = (nome_exibicao,inic)

@bot.command(aliases=['rolar','rola','roll']) #comando para rolar dados
async def r(ctx, conteudo = ""):
    nome_usuario = ctx.author.name.split()[0]
    conteudo = conteudo.replace(" ", "").lower()

    match = re.match(r'^(?:(\d+))?d(\d+)(?:([+-])(\d+))?$', conteudo)

    if not match:
        await ctx.send("❌ Formato de dado inválido! Use algo como `!r d20+5` ou `!r 1d20+5`.")
        return

    # Captura os valores de forma segura evitando atribuição no Match object
    n_dados_str, tamanho_dado_str, operador, bonus_str = match.groups()

    n_dados = int(n_dados_str) if n_dados_str else 1
    tamanho_dado = int(tamanho_dado_str)

    # Gera as rolagens individuais
    dado = [rd.randint(1, tamanho_dado) for _ in range(n_dados)]
    soma_dados = sum(dado)

    mod_valor = 0
    if bonus_str:
        valor_bonus = int(bonus_str)
        mod_valor = valor_bonus if operador == '+' else -valor_bonus

    resultado_final = soma_dados + mod_valor
    texto_mod = f" + {abs(mod_valor)}" if mod_valor > 0 else (f" - {abs(mod_valor)}" if mod_valor < 0 else "")
    texto_dados = ", ".join(str(d) for d in dado)

    if nome_usuario == 'babel._.':
        await ctx.send(f'Você vai conseguir maninha!!!!\n` {resultado_final} ` ⟵ [{texto_dados}] {n_dados}d{tamanho_dado}{texto_mod}')
    elif nome_usuario == 'memerak':
        await ctx.send(f'Você vai conseguir maninha... Chinesa?\n` {resultado_final} ` ⟵ [{texto_dados}] {n_dados}d{tamanho_dado}{texto_mod}')
    elif nome_usuario == 'seb_alter':
        await ctx.send(f'Espero que você não consiga!!\n` {resultado_final} ` ⟵ [{texto_dados}] {n_dados}d{tamanho_dado}{texto_mod}')
    else:
        await ctx.send(f'Você consegue!!\n` {resultado_final} ` ⟵ [{texto_dados}] {n_dados}d{tamanho_dado}{texto_mod}')

@bot.command()
async def resultado(ctx):
    global iniciativa_rodada
    if not iniciativa_rodada:
        await ctx.send("⚠️ Nenhuma rolagem de iniciativa registrada ainda! Digite `!d20` primeiro.")
        return

    # Ordenar por valor de forma decrescente
    ordenado = sorted(iniciativa_rodada.items(), key=lambda x: x[1], reverse=True)

    mensagem = "📋 **Ordem de Iniciativa:**\n" + "\n".join([f"**{nome}**: {valor}" for nome, valor in ordenado])
    await ctx.send(mensagem)



@bot.command()
async def jogar(ctx):
    user_id = ctx.author.id
    muro = MURO_BASE.copy()
    mao = sorted((puxar_do_muro(muro) for _ in range(13)), key=ordem_peca)

    jogos[user_id] = {
        'muro': muro,
        'mao': mao,
        'peca_comprada': None,
        'descartes': []
    }

    # Salva no arquivo sempre que o jogo inicia
    salvar_partidas()

    view = JogarView(ctx, user_id)

    await ctx.send(
        f"**{ctx.author.name}**, seu jogo começou!  🀄\n\n"
        f"{''.join(renderizar_peca(p) for p in mao)}\n"
        f"*Começa a puxar com `!comprar`.*",
        view=view
    )


@bot.command(aliases=['c'])
async def comprar(ctx):
    user_id = ctx.author.id
    if user_id not in jogos:
        await ctx.send("Maninha! Eu já falei que pra fazer isso precisa usar primeiro o `!jogar`!")
        return

    jogo = jogos[user_id]

    if jogo['peca_comprada'] is not None:
        await ctx.send("Tu já puxou uma! Escolhe uma pra descartar, maninha.")
        return

    peca_comprada = puxar_do_muro(jogo['muro'])
    jogo['peca_comprada'] = peca_comprada

    # Salva no arquivo quando uma peça é comprada
    salvar_partidas()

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

@bot.command()
async def descartes(ctx):
    user_id = ctx.author.id
    if user_id not in jogos:
        await ctx.send("Maninha! Você precisa iniciar um jogo com `!jogar` primeiro.")
        return

    lista_descartes = jogos[user_id]['descartes']
    if not lista_descartes:
        await ctx.send("Como vai ver os descartes se nem sequer descartou algo!")
        return

    fileiras = [
        ''.join(renderizar_peca(p) for p in lista_descartes[i:i + 6])
        for i in range(0, len(lista_descartes), 6)
    ]

    await ctx.send(
        f"**Aqui está o que você jogou fora, maninha.**\n ({len(lista_descartes)} peças)\n"
        + "\n".join(fileiras)
    )

@bot.command()
async def restantes(ctx):
    user_id = ctx.author.id
    if user_id not in jogos:
        await ctx.send("Maninha! Você precisa iniciar um jogo com `!jogar` primeiro.")
        return

    muro = jogos[user_id]['muro']
    grupos = [
        PECAS_UNICAS[0:9],    # Man
        PECAS_UNICAS[9:18],   # Pin
        PECAS_UNICAS[18:27],  # Sou
        PECAS_UNICAS[27:31],  # Ventos
        PECAS_UNICAS[31:34],  # Dragões
    ]

    linhas_naipes = [
        " ".join(f"{renderizar_peca(p)}×{muro.count(p)}" for p in grupo)
        for grupo in grupos
    ]
    await ctx.send(
        f"Estas peças são as que faltam. Já conseguiu pensar em algo, maninha?\n"
        + "\n".join(linhas_naipes)
    )


# 3. Iniciar o bot utilizando o seu Token
TOKEN = 'MTU3ODUxMjE4NzI4OTUwMTc4OA.GckNTf.Xq3iI4IqFvwo48FXBqNyLnakU41GLEteWkugKA'

try:
    print("Iniciando o bot...")
    bot.run(TOKEN)
except discord.errors.LoginFailure:
    print("\n[ERRO DE LOGIN] O Token fornecido é inválido ou expirou.")
except Exception as e:
    print(f"\nOcorreu um erro: {e}")
