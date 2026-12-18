HONRAS = {
    '🀀': ('Ton',   (3, 1), 'East'),
    '🀁': ('Nan',   (3, 2), 'South'),
    '🀂': ('Shaa',  (3, 3), 'West'),
    '🀃': ('Pei',   (3, 4), 'North'),
    '🀆': ('Haku',  (4, 1), 'White'),
    '🀅': ('Hatsu', (4, 2), 'Green'),
    '🀄': ('Chun',  (4, 3), 'Red'),
}
# Montagem de peças do muro
bases = ['🀇', '🀙', '🀐']
PECAS_UNICAS = [
    chr(ord(base) + n)
    for base in bases
    for n in range(9)
] + list(HONRAS.keys())

MURO_BASE = [peca for peca in PECAS_UNICAS for _ in range(4)]

ORDEM_NAIPES = {"Man": 0, "Pin": 1, "Sou": 2}

GRUPOS = [
    PECAS_UNICAS[0:9],    # Man
    PECAS_UNICAS[9:18],   # Pin
    PECAS_UNICAS[18:27],  # Sou
    PECAS_UNICAS[27:31],  # Ventos
    PECAS_UNICAS[31:34],  # Dragões
]
