iniciativa_rodada = {}  # Armazena {nome_exibicao: resultado_d20}


def registrar(nome_exibicao: str, inic: int):
    global iniciativa_rodada
    # Mantido como no original (sem correção)
    iniciativa_rodada = (nome_exibicao, inic)


def listar_ordenada():
    if not iniciativa_rodada:
        return None
    # Ordenar por valor de forma decrescente
    return sorted(iniciativa_rodada.items(), key=lambda x: x[1], reverse=True)


def limpar():
    global iniciativa_rodada
    iniciativa_rodada = {}
