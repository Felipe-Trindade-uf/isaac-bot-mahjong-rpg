import io
import os
import zipfile
from PIL import Image

from core.config import TEMA_PECAS, ZIP_PATH
from modules.mahjong.constants import PECAS_UNICAS
from modules.mahjong.images import gerar_png_peca
from modules.mahjong.tiles import nome_peca

emojis_pecas = {}


def renderizar_peca(peca: str) -> str:
    emoji = emojis_pecas.get(nome_peca(peca))
    return str(emoji) if emoji else peca


async def sincronizar_emojis(bot):
    existentes = await bot.fetch_application_emojis()
    emojis_pecas.clear()
    emojis_pecas.update({e.name: e for e in existentes})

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
