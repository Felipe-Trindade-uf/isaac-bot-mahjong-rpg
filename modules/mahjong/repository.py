from core.config import SAVE_FILE
from core.storage import ler_json, salvar_json

jogos = {}


def salvar_partidas():
    # Como as chaves do dicionário 'jogos' são IDs numéricos (int),
    # convertemos para string para que o JSON salve corretamente.
    jogos_serializaveis = {str(k): v for k, v in jogos.items()}
    salvar_json(SAVE_FILE, jogos_serializaveis)


def carregar_partidas():
    try:
        dados = ler_json(SAVE_FILE)
        if dados is None:
            jogos.clear()
            return
        # Converte as chaves de volta para int
        jogos.clear()
        jogos.update({int(k): v for k, v in dados.items()})
    except Exception as e:
        print(f"Erro ao carregar partidas salvas: {e}")
        jogos.clear()


# Inicializa as partidas ao rodar
carregar_partidas()
