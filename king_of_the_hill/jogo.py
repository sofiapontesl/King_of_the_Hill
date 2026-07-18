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

def dentro_do_mapa(pos): 
    x, y = pos
    return 0 <= x < TAMANHO_MAPA and 0 <= y < TAMANHO_MAPA
 

def distancia_chebyshev(a, b):
    """Distância que conta movimentos na diagonal como 1 passo (útil para 'está perto?')."""
    return max(abs(a[0] - b[0]), abs(a[1] - b[1]))


def acoes_possiveis(estado, jogador):
    """
    Retorna a lista de ações válidas para 'jogador' ('ia' ou 'jogador') no estado atual.
    É essa lista que o Minimax percorre para simular cada possibilidade.
    """
    pos = estado[f"pos_{jogador}"]
    outro = "jogador" if jogador == "ia" else "ia"
    pos_outro = estado[f"pos_{outro}"]
 
    acoes = []
    movimentos = {
        "cima": (0, -1), "baixo": (0, 1),
        "esquerda": (-1, 0), "direita": (1, 0),
    }
    for nome, (dx, dy) in movimentos.items():
        nova_pos = (pos[0] + dx, pos[1] + dy)
        if dentro_do_mapa(nova_pos):
            acoes.append(nome)
 
    if distancia_chebyshev(pos, pos_outro) <= 1:
        acoes.append("atacar")
 
    # "esperar" vai por ÚLTIMO de propósito: como o Minimax usa ">" (estritamente
    # maior) pra decidir se troca de melhor ação, empates favorecem quem já está
    # na lista. Se "esperar" viesse primeiro, todo empate (muito comum, já que a
    # heurística olha só a posição final) faria a IA nunca se mover. Colocando por
    # último, qualquer movimento empatado com "esperar" vence.
    acoes.append("esperar")
 
    return acoes
 
 
def aplicar_acao(estado, acao, jogador):
    """
    Retorna um NOVO estado (não modifica o original!) resultante de 'jogador'
    executar 'acao'. Essa função é chamada tanto pelo jogo real (main.py)
    quanto pelo Minimax (que a chama milhares de vezes só "imaginando" jogadas).
    """
    novo = dict(estado)  # cópia rasa é suficiente: todos os valores são imutáveis
    outro = "jogador" if jogador == "ia" else "ia"
 
    movimentos = {
        "cima": (0, -1), "baixo": (0, 1),
        "esquerda": (-1, 0), "direita": (1, 0),
    }
 
    if acao in movimentos:
        dx, dy = movimentos[acao]
        pos = estado[f"pos_{jogador}"]
        nova_pos = (pos[0] + dx, pos[1] + dy)
        if dentro_do_mapa(nova_pos):
            novo[f"pos_{jogador}"] = nova_pos
 
    elif acao == "atacar":
        pos = estado[f"pos_{jogador}"]
        pos_outro = estado[f"pos_{outro}"]
        if distancia_chebyshev(pos, pos_outro) <= 1:
            novo[f"hp_{outro}"] = max(0, estado[f"hp_{outro}"] - DANO_ATAQUE)
 
    # "esperar" não altera posição nem hp — só passa o turno
 
    # Pontuação: quem estiver SOZINHO na colina no fim do turno marca ponto
    ia_na_colina = novo["pos_ia"] == COLINA
    jogador_na_colina = novo["pos_jogador"] == COLINA
    if ia_na_colina and not jogador_na_colina:
        novo["pontos_ia"] = estado["pontos_ia"] + 1
    elif jogador_na_colina and not ia_na_colina:
        novo["pontos_jogador"] = estado["pontos_jogador"] + 1
 
    novo["turno_numero"] = estado["turno_numero"] + 1
    novo["turno"] = outro
 
    novo["vencedor"] = verificar_fim(novo)
    return novo
 
 
def verificar_fim(estado):
    """Retorna 'ia', 'jogador', 'empate' ou None (jogo continua)."""
    if estado["hp_ia"] <= 0:
        return "jogador"
    if estado["hp_jogador"] <= 0:
        return "ia"
    if estado["turno_numero"] >= TURNOS_MAXIMOS:
        if estado["pontos_ia"] > estado["pontos_jogador"]:
            return "ia"
        elif estado["pontos_jogador"] > estado["pontos_ia"]:
            return "jogador"
        else:
            return "empate"
    return None
 
 
def fim_de_jogo(estado):
    return estado["vencedor"] is not None