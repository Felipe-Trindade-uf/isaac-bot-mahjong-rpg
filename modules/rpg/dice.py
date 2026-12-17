import random as rd
import re


def rolar_dados(conteudo: str):
    conteudo = conteudo.replace(" ", "").lower()

    match = re.match(r'^(?:(\d+))?d(\d+)(?:([+-])(\d+))?$', conteudo)

    if not match:
        return None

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

    return {
        'resultado_final': resultado_final,
        'texto_dados': texto_dados,
        'n_dados': n_dados,
        'tamanho_dado': tamanho_dado,
        'texto_mod': texto_mod,
    }
