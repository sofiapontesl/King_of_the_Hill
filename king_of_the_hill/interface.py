"""
interface.py — já pronto (essa parte é secundária ao conteúdo da disciplina)

Toda a parte visual (pygame) e a captura de teclado do jogador humano.
Não precisa mexer aqui a menos que queiram melhorar a estética.
Requer: pip install pygame
"""

import pygame
from jogo import TAMANHO_MAPA, COLINA

TAM_CELULA = 70
LARGURA = ALTURA = TAMANHO_MAPA * TAM_CELULA
BARRA_INFO_ALTURA = 60

COR_FUNDO = (30, 30, 30)
COR_GRADE = (60, 60, 60)
COR_COLINA = (90, 70, 20)
COR_IA = (220, 60, 60)
COR_JOGADOR = (60, 140, 220)
COR_TEXTO = (240, 240, 240)

TECLA_PARA_ACAO = {
    pygame.K_UP: "cima",
    pygame.K_DOWN: "baixo",
    pygame.K_LEFT: "esquerda",
    pygame.K_RIGHT: "direita",
    pygame.K_SPACE: "atacar",
    pygame.K_RETURN: "esperar",
}


def iniciar_janela():
    pygame.init()
    tela = pygame.display.set_mode((LARGURA, ALTURA + BARRA_INFO_ALTURA))
    pygame.display.set_caption("King of the Hill — IA com Minimax")
    return tela


def capturar_acao_humano():
    """Bloqueia até o jogador apertar uma tecla válida. Retorna None se fechar a janela."""
    while True:
        for evento in pygame.event.get():
            if evento.type == pygame.QUIT:
                return None
            if evento.type == pygame.KEYDOWN and evento.key in TECLA_PARA_ACAO:
                return TECLA_PARA_ACAO[evento.key]
        pygame.time.wait(20)


def desenhar(tela, estado, mensagem=""):
    tela.fill(COR_FUNDO)
    fonte = pygame.font.SysFont(None, 26)

    for x in range(TAMANHO_MAPA):
        for y in range(TAMANHO_MAPA):
            rect = pygame.Rect(x * TAM_CELULA, y * TAM_CELULA, TAM_CELULA, TAM_CELULA)
            cor = COR_COLINA if (x, y) == COLINA else COR_FUNDO
            pygame.draw.rect(tela, cor, rect)
            pygame.draw.rect(tela, COR_GRADE, rect, 1)

    for pos, cor in [(estado["pos_ia"], COR_IA), (estado["pos_jogador"], COR_JOGADOR)]:
        cx = pos[0] * TAM_CELULA + TAM_CELULA // 2
        cy = pos[1] * TAM_CELULA + TAM_CELULA // 2
        pygame.draw.circle(tela, cor, (cx, cy), TAM_CELULA // 3)

    barra = pygame.Rect(0, ALTURA, LARGURA, BARRA_INFO_ALTURA)
    pygame.draw.rect(tela, (15, 15, 15), barra)
    texto_ia = fonte.render(
        f"IA — HP: {estado['hp_ia']}  Pontos: {estado['pontos_ia']}", True, COR_IA)
    texto_jogador = fonte.render(
        f"Você — HP: {estado['hp_jogador']}  Pontos: {estado['pontos_jogador']}", True, COR_JOGADOR)
    tela.blit(texto_ia, (10, ALTURA + 5))
    tela.blit(texto_jogador, (10, ALTURA + 30))

    if mensagem:
        texto_msg = fonte.render(mensagem, True, COR_TEXTO)
        tela.blit(texto_msg, (LARGURA - texto_msg.get_width() - 10, ALTURA + 15))

    pygame.display.flip()


def mostrar_fim_de_jogo(tela, estado):
    fonte = pygame.font.SysFont(None, 48)
    mapa_texto = {"ia": "A IA venceu!", "jogador": "Você venceu!", "empate": "Empate!"}
    texto = fonte.render(mapa_texto[estado["vencedor"]], True, (255, 255, 0))
    tela.blit(texto, (LARGURA // 2 - texto.get_width() // 2, ALTURA // 2 - 20))
    pygame.display.flip()
    pygame.time.wait(3000)