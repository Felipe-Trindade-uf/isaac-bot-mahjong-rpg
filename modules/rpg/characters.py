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


def obter_nome_exibicao(nome_usuario: str) -> str:
    return personagens.get(nome_usuario, nome_usuario)


def obter_fala_rolagem(nome_usuario: str) -> str:
    if nome_usuario == 'babel._.':
        return 'Você vai conseguir maninha!!!!'
    elif nome_usuario == 'memerak':
        return 'Você vai conseguir maninha... Chinesa?'
    elif nome_usuario == 'seb_alter':
        return 'Espero que você não consiga!!'
    else:
        return 'Você consegue!!'
