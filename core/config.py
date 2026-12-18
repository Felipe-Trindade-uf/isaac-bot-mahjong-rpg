from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

COMMAND_PREFIX = '!'
TOKEN = ''  # Mantido vazio como no original (troque por os.getenv(...) quando quiser ler do .env)

ASSETS_DIR = BASE_DIR / "assets"
DATA_DIR = BASE_DIR / "data"

SAVE_FILE = DATA_DIR / "jogos_save.json"
ZIP_PATH = ASSETS_DIR / "riichi-mahjong-tiles-master.zip"
TEMA_PECAS = "Regular"  # Troque para "Black" se preferir as peças pretas
