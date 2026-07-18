'''
DEFINE AS REGRAS DE JOGO

mapa, esado, ações etc...

Ou seja, nesse código estão todas as funções necessárias para que o jogo "exista" e funcione



'''

TAMANHO_MAPA = 7          # grid de 7x7
COLINA = (3, 3)            # célula central = a colina que os jogadores disputam 
HP_INICIAL = 100    
DANO_ATAQUE = 20
TURNOS_MAXIMOS = 40         # jogo acaba em empate técnico após esse nº de turnos
 

def novo_estado():
    """Cria e retorna o estado inicial do jogo (posições, vida, pontos, turno)."""
    return {
        "pos_ia": (0, 0),
        "pos_jogador": (6, 6),
        "hp_ia": HP_INICIAL,
        "hp_jogador": HP_INICIAL,
        "pontos_ia": 0,
        "pontos_jogador": 0,
        "turno": "jogador",        # de quem é a vez agora
        "turno_numero": 0,
        "vencedor": None,           # None = jogo continua; senão "ia"/"jogador"/"empate"
    }