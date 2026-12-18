import json
import os
from pathlib import Path


def ler_json(caminho: Path | str):
    if not os.path.exists(caminho):
        return None
    with open(caminho, "r", encoding="utf-8") as f:
        return json.load(f)


def salvar_json(caminho: Path | str, dados):
    caminho_path = Path(caminho)
    caminho_path.parent.mkdir(parents=True, exist_ok=True)
    with open(caminho_path, "w", encoding="utf-8") as f:
        json.dump(dados, f, ensure_ascii=False, indent=4)
