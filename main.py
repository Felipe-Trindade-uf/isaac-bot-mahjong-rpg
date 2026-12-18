import discord
from discord.ext import commands
import nest_asyncio

from core.config import COMMAND_PREFIX, TOKEN

# Ativa o suporte do nest_asyncio
nest_asyncio.apply()

EXTENSIONS = (
    "modules.geral.cog",
    "modules.mahjong.cog",
    "modules.rpg.cog",
)


class IsaacBot(commands.Bot):
    async def setup_hook(self):
        for ext in EXTENSIONS:
            await self.load_extension(ext)


# 1. Configurar as intenções (Intents)
intents = discord.Intents.default()
intents.message_content = True

# 2. Instanciar o bot
bot = IsaacBot(command_prefix=COMMAND_PREFIX, intents=intents)

# 3. Iniciar o bot utilizando o seu Token
try:
    print("Iniciando o bot...")
    bot.run(TOKEN)
except discord.errors.LoginFailure:
    print("\n[ERRO DE LOGIN] O Token fornecido é inválido ou expirou.")
except Exception as e:
    print(f"\nOcorreu um erro: {e}")
