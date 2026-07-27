TAMANHO_MAPA = 8
COLINA_CELULAS = frozenset({(3, 3), (3, 4), (4, 3), (4, 4)})
TURNOS_MAXIMOS = 120

DIRECOES_BISPO = [(1, 1), (1, -1), (-1, 1), (-1, -1)]
DIRECOES_TORRE = [(1, 0), (-1, 0), (0, 1), (0, -1)]
DIRECOES_RAINHA = DIRECOES_BISPO + DIRECOES_TORRE
SALTOS_CAVALO = [(1, 2), (2, 1), (-1, 2), (-2, 1), (1, -2), (2, -1), (-1, -2), (-2, -1)]

def posicao_inicial():
    tabuleiro = {}
    ordem_fileira = ["torre", "cavalo", "bispo", "rainha", "rei", "bispo", "cavalo", "torre"]
    for x in range(8):
        tabuleiro[(x, 0)] = ("preto", ordem_fileira[x])
        tabuleiro[(x, 1)] = ("preto", "peao")
        tabuleiro[(x, 6)] = ("branco", "peao")
        tabuleiro[(x, 7)] = ("branco", ordem_fileira[x])
    return tabuleiro

def novo_estado():
    return {
        "tabuleiro": posicao_inicial(),
        "turno": "jogador",
        "turno_numero": 0,
        "vencedor": None,
    }

def cor_do_jogador(jogador):
    return "branco" if jogador == "jogador" else "preto"

def jogador_da_cor(cor):
    return "jogador" if cor == "branco" else "ia"

def dentro_do_mapa(pos):
    x, y = pos
    return 0 <= x < TAMANHO_MAPA and 0 <= y < TAMANHO_MAPA

def distancia_chebyshev(a, b):
    return max(abs(a[0] - b[0]), abs(a[1] - b[1]))

def esta_na_colina(pos):
    return pos in COLINA_CELULAS

def distancia_ate_colina(pos):
    return min(distancia_chebyshev(pos, celula) for celula in COLINA_CELULAS)

def encontrar_rei(tabuleiro, cor):
    for pos, peca in tabuleiro.items():
        if peca == (cor, "rei"):
            return pos
    return None

def _movimentos_deslizantes(tabuleiro, pos, cor, direcoes):
    movimentos = []
    x, y = pos
    for dx, dy in direcoes:
        nx, ny = x + dx, y + dy
        while dentro_do_mapa((nx, ny)):
            alvo = tabuleiro.get((nx, ny))
            if alvo is None:
                movimentos.append((nx, ny))
            else:
                if alvo[0] != cor:
                    movimentos.append((nx, ny))
                break
            nx, ny = nx + dx, ny + dy
    return movimentos

def _movimentos_peao(tabuleiro, pos, cor):
    x, y = pos
    dy = -1 if cor == "branco" else 1
    linha_inicial = 6 if cor == "branco" else 1
    movimentos = []
    if dentro_do_mapa((x, y + dy)) and (x, y + dy) not in tabuleiro:
        movimentos.append((x, y + dy))
        if y == linha_inicial and (x, y + 2 * dy) not in tabuleiro:
            movimentos.append((x, y + 2 * dy))
    for dx in (-1, 1):
        alvo_pos = (x + dx, y + dy)
        if dentro_do_mapa(alvo_pos):
            alvo = tabuleiro.get(alvo_pos)
            if alvo is not None and alvo[0] != cor:
                movimentos.append(alvo_pos)
    return movimentos

def _movimentos_cavalo(tabuleiro, pos, cor):
    x, y = pos
    resultado = []
    for dx, dy in SALTOS_CAVALO:
        p = (x + dx, y + dy)
        if dentro_do_mapa(p):
            alvo = tabuleiro.get(p)
            if alvo is None or alvo[0] != cor:
                resultado.append(p)
    return resultado

def _movimentos_rei(tabuleiro, pos, cor):
    x, y = pos
    resultado = []
    for dx in (-1, 0, 1):
        for dy in (-1, 0, 1):
            if dx == 0 and dy == 0:
                continue
            p = (x + dx, y + dy)
            if dentro_do_mapa(p):
                alvo = tabuleiro.get(p)
                if alvo is None or alvo[0] != cor:
                    resultado.append(p)
    return resultado

def movimentos_pseudolegais_peca(tabuleiro, pos):
    if pos not in tabuleiro:
        raise KeyError(f"nao ha peca em {pos}")
    cor, tipo = tabuleiro[pos]
    if tipo == "peao": return _movimentos_peao(tabuleiro, pos, cor)
    if tipo == "cavalo": return _movimentos_cavalo(tabuleiro, pos, cor)
    if tipo == "bispo": return _movimentos_deslizantes(tabuleiro, pos, cor, DIRECOES_BISPO)
    if tipo == "torre": return _movimentos_deslizantes(tabuleiro, pos, cor, DIRECOES_TORRE)
    if tipo == "rainha": return _movimentos_deslizantes(tabuleiro, pos, cor, DIRECOES_RAINHA)
    if tipo == "rei": return _movimentos_rei(tabuleiro, pos, cor)
    raise ValueError(f"tipo de peca desconhecido: {tipo!r} em {pos}")

def casas_atacadas_por(tabuleiro, cor):
    casas = set()
    for pos, peca in tabuleiro.items():
        if peca[0] == cor:
            casas.update(movimentos_pseudolegais_peca(tabuleiro, pos))
    return casas

def em_xeque(tabuleiro, cor):
    rei_pos = encontrar_rei(tabuleiro, cor)
    if rei_pos is None: return False
    cor_adversaria = "preto" if cor == "branco" else "branco"
    return rei_pos in casas_atacadas_por(tabuleiro, cor_adversaria)

def mover_no_tabuleiro(tabuleiro, origem, destino):
    if origem not in tabuleiro:
        raise KeyError(f"nao ha peca na origem {origem}")
    if not dentro_do_mapa(destino):
        raise ValueError(f"destino fora do tabuleiro: {destino}")
    novo_tabuleiro = dict(tabuleiro)
    peca = novo_tabuleiro.pop(origem)
    cor, tipo = peca
    if tipo == "peao" and destino[1] in (0, 7):
        peca = (cor, "rainha")
    novo_tabuleiro[destino] = peca
    return novo_tabuleiro

def movimentos_legais_peca(estado, pos):
    tabuleiro = estado["tabuleiro"]
    if pos not in tabuleiro:
        raise KeyError(f"nao ha peca em {pos}")
    cor = tabuleiro[pos][0]
    legais = []
    for destino in movimentos_pseudolegais_peca(tabuleiro, pos):
        novo_tabuleiro = mover_no_tabuleiro(tabuleiro, pos, destino)
        if not em_xeque(novo_tabuleiro, cor):
            legais.append(destino)
    return legais

def acoes_possiveis(estado, jogador):
    cor = cor_do_jogador(jogador)
    tabuleiro = estado["tabuleiro"]
    acoes = []
    for pos, peca in list(tabuleiro.items()):
        if peca[0] == cor:
            for destino in movimentos_legais_peca(estado, pos):
                acoes.append((pos, destino))
    return acoes

def aplicar_acao(estado, acao, jogador):
    if acao is None:
        raise ValueError("acao nula: nao ha jogada para aplicar")
    origem, destino = acao
    cor = cor_do_jogador(jogador)
    peca = estado["tabuleiro"].get(origem)
    if peca is None:
        raise ValueError(f"acao invalida {acao}: nao ha peca em {origem}")
    if peca[0] != cor:
        raise ValueError(f"acao invalida {acao}: peca em {origem} nao pertence a {jogador}")
    novo_tabuleiro = mover_no_tabuleiro(estado["tabuleiro"], origem, destino)
    outro = "ia" if jogador == "jogador" else "jogador"

    novo = {
        "tabuleiro": novo_tabuleiro,
        "turno": outro,
        "turno_numero": estado["turno_numero"] + 1,
        "vencedor": None,
    }
    novo["vencedor"] = _verificar_fim(novo, jogador)
    return novo

def _verificar_fim(estado, quem_acabou_de_jogar):
    tabuleiro = estado["tabuleiro"]
    cor_quem_jogou = cor_do_jogador(quem_acabou_de_jogar)

    rei_pos = encontrar_rei(tabuleiro, cor_quem_jogou)
    if rei_pos is not None and esta_na_colina(rei_pos):
        return quem_acabou_de_jogar

    proximo = estado["turno"]
    cor_proximo = cor_do_jogador(proximo)
    tem_movimento = len(acoes_possiveis(estado, proximo)) > 0
    if not tem_movimento:
        if em_xeque(tabuleiro, cor_proximo):
            return quem_acabou_de_jogar
        return "empate"

    if estado["turno_numero"] >= TURNOS_MAXIMOS:
        return "empate"

    return None

def fim_de_jogo(estado):
    return estado["vencedor"] is not None