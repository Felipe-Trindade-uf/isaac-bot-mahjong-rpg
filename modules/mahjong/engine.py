from modules.mahjong.constants import GRUPOS, MURO_BASE
from modules.mahjong.repository import jogos, salvar_partidas
from modules.mahjong.tiles import ordem_peca, puxar_do_muro


def criar_jogo(user_id: int):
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

    return jogos[user_id]


def comprar_peca(user_id: int):
    jogo = jogos[user_id]
    peca_comprada = puxar_do_muro(jogo['muro'])
    jogo['peca_comprada'] = peca_comprada

    # Salva no arquivo quando uma peça é comprada
    salvar_partidas()

    return peca_comprada


def descartar_peca(user_id: int, indice_selecionado: int):
    jogo = jogos[user_id]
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

    fim_de_jogo = not jogo['muro']
    if fim_de_jogo:
        del jogos[user_id]
        salvar_partidas()

    return peca_descartada, mao, len(jogo['muro']), fim_de_jogo


def obter_fileiras_descartes(lista_descartes: list[str], tamanho: int = 6):
    return [
        lista_descartes[i:i + tamanho]
        for i in range(0, len(lista_descartes), tamanho)
    ]


def contar_restantes(muro: list[str]):
    return [
        [(p, muro.count(p)) for p in grupo]
        for grupo in GRUPOS
    ]
