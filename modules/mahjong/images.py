import io
import zipfile
from PIL import Image

from core.config import TEMA_PECAS


def gerar_png_peca(zf: zipfile.ZipFile, fundo: Image.Image, nome_arquivo: str) -> bytes:
    caminho_simbolo = f"riichi-mahjong-tiles-master/Export/{TEMA_PECAS}/{nome_arquivo}.png"
    simbolo = Image.open(io.BytesIO(zf.read(caminho_simbolo))).convert("RGBA")
    peca_final = Image.alpha_composite(fundo, simbolo)

    buffer = io.BytesIO()
    peca_final.save(buffer, format="PNG")
    return buffer.getvalue()
