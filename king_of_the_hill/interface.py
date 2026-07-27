import os
import pygame
from jogo import TAMANHO_MAPA, COLINA_CELULAS, acoes_possiveis

TAM_CELULA = 80
BORDA = 34
LARGURA_TABULEIRO = TAMANHO_MAPA * TAM_CELULA
LARGURA = LARGURA_TABULEIRO + BORDA * 2
ALTURA_TABULEIRO = LARGURA_TABULEIRO
BARRA_INFO_ALTURA = 90
ALTURA = ALTURA_TABULEIRO + BORDA * 2 + BARRA_INFO_ALTURA

COR_CASA_CLARA = (238, 238, 210)
COR_CASA_ESCURA = (118, 150, 86)
COR_BORDA = (35, 30, 25)
COR_COORDENADAS = (200, 200, 190)
COR_COLINA_OVERLAY = (255, 215, 0, 70)
COR_COLINA_BORDA = (212, 175, 55)
COR_PAINEL_FUNDO = (24, 22, 20)
COR_IA = (30, 30, 30)
COR_IA_CONTORNO = (230, 230, 230)
COR_JOGADOR = (250, 250, 248)
COR_JOGADOR_CONTORNO = (25, 25, 25)
COR_TEXTO = (235, 235, 230)
COR_DESTAQUE = (100, 200, 100, 150)

PECAS_UNICODE = {
    ("branco", "rei"): "\u2654", ("branco", "rainha"): "\u2655", ("branco", "torre"): "\u2656",
    ("branco", "bispo"): "\u2657", ("branco", "cavalo"): "\u2658", ("branco", "peao"): "\u2659",
    ("preto", "rei"): "\u265A", ("preto", "rainha"): "\u265B", ("preto", "torre"): "\u265C",
    ("preto", "bispo"): "\u265D", ("preto", "cavalo"): "\u265E", ("preto", "peao"): "\u265F"
}

_ASSETS_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets")
_FONTE_PECAS_PATH = os.path.join(_ASSETS_DIR, "DejaVuSans.ttf")
_FONTE_TEXTO_PATH = os.path.join(_ASSETS_DIR, "DejaVuSans-Bold.ttf")

def iniciar_janela():
    _, falhas = pygame.init()
    if falhas:
        raise RuntimeError(f"falha ao inicializar {falhas} modulo(s) do pygame")
    try:
        tela = pygame.display.set_mode((LARGURA, ALTURA))
    except pygame.error as erro:
        raise RuntimeError(f"nao foi possivel abrir a janela do jogo: {erro}") from erro
    pygame.display.set_caption("King of the Hill — IA com Minimax")
    return tela

def _abrir_fonte(caminho, tamanho):
    try:
        return pygame.font.Font(caminho, tamanho)
    except (FileNotFoundError, pygame.error) as erro:
        raise RuntimeError(
            f"nao foi possivel carregar a fonte {caminho}. "
            "A pasta assets/ precisa acompanhar o codigo."
        ) from erro

def _carregar_fontes():
    fonte_peca = _abrir_fonte(_FONTE_PECAS_PATH, int(TAM_CELULA * 0.75))
    fonte_texto = _abrir_fonte(_FONTE_TEXTO_PATH, 22)
    fonte_coord = _abrir_fonte(_FONTE_TEXTO_PATH, 16)
    return fonte_peca, fonte_texto, fonte_coord

_FONTE_PECA, _FONTE_TEXTO, _FONTE_COORD = None, None, None

def _garantir_fontes():
    global _FONTE_PECA, _FONTE_TEXTO, _FONTE_COORD
    if _FONTE_PECA is None:
        _FONTE_PECA, _FONTE_TEXTO, _FONTE_COORD = _carregar_fontes()

def capturar_acao_humano(estado, tela):
    acoes_validas = acoes_possiveis(estado, "jogador")
    origem_selecionada = None

    while True:
        desenhar(tela, estado, "Sua vez (Clique na peça e no destino)", origem_selecionada, acoes_validas)
        for evento in pygame.event.get():
            if evento.type == pygame.QUIT:
                return None
            if evento.type == pygame.MOUSEBUTTONDOWN:
                mx, my = pygame.mouse.get_pos()
                x = (mx - BORDA) // TAM_CELULA
                y = (my - BORDA) // TAM_CELULA

                if 0 <= x < 8 and 0 <= y < 8:
                    clique = (x, y)
                    if origem_selecionada is None:
                        # Seleciona peça se for do jogador
                        if clique in estado["tabuleiro"] and estado["tabuleiro"][clique][0] == "branco":
                            origem_selecionada = clique
                    else:
                        # Tenta mover
                        acao = (origem_selecionada, clique)
                        if acao in acoes_validas:
                            return acao
                        else:
                            origem_selecionada = None # Clicou fora, cancela
        pygame.time.wait(20)

def _pos_para_pixel(x, y):
    return BORDA + x * TAM_CELULA, BORDA + y * TAM_CELULA

def _desenhar_tabuleiro(tela):
    for x in range(TAMANHO_MAPA):
        for y in range(TAMANHO_MAPA):
            px, py = _pos_para_pixel(x, y)
            cor = COR_CASA_CLARA if (x + y) % 2 == 0 else COR_CASA_ESCURA
            pygame.draw.rect(tela, cor, (px, py, TAM_CELULA, TAM_CELULA))

    overlay = pygame.Surface((TAM_CELULA * 2, TAM_CELULA * 2), pygame.SRCALPHA)
    overlay.fill(COR_COLINA_OVERLAY)
    xs = [c[0] for c in COLINA_CELULAS]
    ys = [c[1] for c in COLINA_CELULAS]
    px, py = _pos_para_pixel(min(xs), min(ys))
    tela.blit(overlay, (px, py))
    pygame.draw.rect(tela, COR_COLINA_BORDA, (px, py, TAM_CELULA * 2, TAM_CELULA * 2), 3)

def _desenhar_coordenadas(tela):
    letras = "abcdefgh"[:TAMANHO_MAPA]
    for i, letra in enumerate(letras):
        px, _ = _pos_para_pixel(i, 0)
        texto = _FONTE_COORD.render(letra, True, COR_COORDENADAS)
        tela.blit(texto, (px + TAM_CELULA // 2 - texto.get_width() // 2, BORDA + ALTURA_TABULEIRO + 8))
    for i in range(TAMANHO_MAPA):
        _, py = _pos_para_pixel(0, i)
        numero = str(TAMANHO_MAPA - i)
        texto = _FONTE_COORD.render(numero, True, COR_COORDENADAS)
        tela.blit(texto, (10, py + TAM_CELULA // 2 - texto.get_height() // 2))

def _desenhar_peca(tela, pos, simbolo, cor_preenchimento, cor_contorno):
    px, py = _pos_para_pixel(*pos)
    centro = (px + TAM_CELULA // 2, py + TAM_CELULA // 2)

    for dx, dy in [(-2, 0), (2, 0), (0, -2), (0, 2), (-2, -2), (2, 2), (-2, 2), (-2, -2)]:
        sombra = _FONTE_PECA.render(simbolo, True, cor_contorno)
        rect = sombra.get_rect(center=(centro[0] + dx, centro[1] + dy))
        tela.blit(sombra, rect)

    principal = _FONTE_PECA.render(simbolo, True, cor_preenchimento)
    rect = principal.get_rect(center=centro)
    tela.blit(principal, rect)

def desenhar(tela, estado, mensagem="", origem_selecionada=None, acoes_validas=None):
    _garantir_fontes()
    tela.fill(COR_BORDA)
    _desenhar_tabuleiro(tela)
    _desenhar_coordenadas(tela)

    # Destaques de movimento
    if origem_selecionada:
        px, py = _pos_para_pixel(*origem_selecionada)
        pygame.draw.rect(tela, COR_DESTAQUE, (px, py, TAM_CELULA, TAM_CELULA), 5)
        if acoes_validas:
            for orig, dest in acoes_validas:
                if orig == origem_selecionada:
                    dx, dy = _pos_para_pixel(*dest)
                    pygame.draw.circle(tela, COR_DESTAQUE, (dx + TAM_CELULA // 2, dy + TAM_CELULA // 2), 12)

    # Desenha todas as peças
    for pos, (cor, tipo) in estado["tabuleiro"].items():
        simbolo = PECAS_UNICODE.get((cor, tipo))
        if simbolo is None:
            raise ValueError(f"peca sem simbolo definido: {(cor, tipo)} em {pos}")
        c_preenchimento = COR_JOGADOR if cor == "branco" else COR_IA
        c_contorno = COR_JOGADOR_CONTORNO if cor == "branco" else COR_IA_CONTORNO
        _desenhar_peca(tela, pos, simbolo, c_preenchimento, c_contorno)

    painel_y = BORDA + ALTURA_TABULEIRO + BORDA
    pygame.draw.rect(tela, COR_PAINEL_FUNDO, (0, painel_y, LARGURA, BARRA_INFO_ALTURA))

    texto_jogador = _FONTE_TEXTO.render("Você (Brancas)", True, COR_TEXTO)
    tela.blit(texto_jogador, (20, painel_y + 30))

    texto_ia = _FONTE_TEXTO.render("IA (Pretas)", True, COR_TEXTO)
    tela.blit(texto_ia, (LARGURA - texto_ia.get_width() - 20, painel_y + 30))

    if mensagem:
        texto_msg = _FONTE_COORD.render(mensagem, True, COR_COORDENADAS)
        tela.blit(texto_msg, (LARGURA // 2 - texto_msg.get_width() // 2, painel_y + BARRA_INFO_ALTURA - 24))

    pygame.display.flip()

def mostrar_fim_de_jogo(tela, estado):
    _garantir_fontes()
    overlay = pygame.Surface((LARGURA, ALTURA), pygame.SRCALPHA)
    overlay.fill((0, 0, 0, 160))
    tela.blit(overlay, (0, 0))

    fonte_grande = _abrir_fonte(_FONTE_TEXTO_PATH, 46)
    mapa_texto = {"ia": "A IA venceu!", "jogador": "Você venceu!", "empate": "Empate!"}
    texto = fonte_grande.render(mapa_texto.get(estado["vencedor"], "Fim de jogo"), True, (255, 215, 0))
    tela.blit(texto, (LARGURA // 2 - texto.get_width() // 2, ALTURA // 2 - 20))
    pygame.display.flip()
    pygame.time.wait(4000)