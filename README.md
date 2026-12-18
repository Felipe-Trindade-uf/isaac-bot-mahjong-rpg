# Guia de Desenvolvimento pro Bot - by Arthur

Bom, pra facilitar um pouco a visualização do código novo já recortado e organizado. A função de cada parte anterior *(não adicionei nada de novo)* estão importadas em outros arquivos pra especificar e separar melhor cada função do bot.

Caso for rodar o bot, primeiro de tudo, rode um:

```Shell
pip install -r requirements.txt
```

Desse jeito, vai baixar as APIs e ferramentas necessárias para a utilização e funcionamento do bot.

Além disso, sempre que for iniciar o develop, faça uma copia do .example e preencha com as informações necessárias, caso haja alguma nova senha, adicione a variavel no .env.example e dê commit.

E agora, especificando cada função das files e folders:

| Nomes                                                               | Funções                                                           |
| ------------------------------------------------------------------- | ------------------------------------------------------------------- |
| [`main.py`](./main.py)                                             | `Ponto de entrada: intents, setup_hook e inicialização`         |
| [`assets/`](./assets/)                                             | `Recursos estáticos`                                             |
| [`data/`](./data/)                                                 | `Dados persistidos e tabelas editáveis`                          |
| [`core/`](./core/)                                                 | `Base compartilhada (não conhece Mahjong nem RPG)`               |
| [`core/config.py`](./core/config.py)                               | `BASE_DIR, TOKEN (.env), prefixo, caminhos e TEMA_PECAS`          |
| [`core/storage.py`](./core/storage.py)                             | `Funções genéricas ler_json() e salvar_json()`                 |
| [`modules/`](./modules/)                                           | `Cada área do bot isolada no próprio pacote`                    |
| [`modules/geral/cog.py`](./modules/geral/cog.py)                   | `!oi (e futuros !ping, !help)`                                    |
| [`modules/mahjong/constants.py`](./modules/mahjong/constants.py)   | `HONRAS, bases, PECAS_UNICAS, MURO_BASE, ORDEM_NAIPES, grupos`    |
| [`modules/mahjong/tiles.py`](./modules/mahjong/tiles.py)           | `Regras puras: puxar_do_muro, nome_peca, ordem_peca, rotulo_peca` |
| [`modules/mahjong/engine.py`](./modules/mahjong/engine.py)         | `Fluxo da partida: criar jogo, comprar, descartar, contar muro`   |
| [`modules/mahjong/repository.py`](./modules/mahjong/repository.py) | ``Gerencia o dict `jogos` e usa core/storage.py (int <-> str)``     |
| [`modules/mahjong/image.py`](./modules/mahjong/image.py)           | `Pillow + zipfile: gerar_png_peca()`                              |
| [`modules/mahjong/emojis.py`](./modules/mahjong/emojis.py)         | `Cache emojis_pecas, renderizar_peca() e sync com o Discord`      |
| [`modules/mahjong/views.py`](./modules/mahjong/views.py)           | `SeletorPecas, DescarteView e JogarView`                          |
| [`modules/mahjong/cog.py`](./modules/mahjong/cog.py)               | `Comandos (!jogar, !comprar, !descartes, !restantes) + on_ready`  |
| [`modules/rpg/dice.py`](./modules/rpg/dice.py)                     | `Regex, validação e cálculo da rolagem (sem discord)`          |
| [`modules/rpg/initiative.py`](./modules/rpg/initiative.py)         | `Estado da rodada, registrar, ordenar e limpar iniciativa`        |
| [`modules/rpg/characters.py`](./modules/rpg/characters.py)         | `Dicionário personagens e falas personalizadas por usuário`     |
| [`modules/rpg/cog.py`](./modules/rpg/cog.py)                       | `Comandos (!d20ini, !r, !resultado)`                              |
