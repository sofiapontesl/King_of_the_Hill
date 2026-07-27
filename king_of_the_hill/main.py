import sys

import pygame
from jogo import novo_estado, aplicar_acao, fim_de_jogo
from agente_ia import escolher_acao
import interface

PROFUNDIDADE_IA = 2 #Pode dimiuir ou aumentar!!! 
USAR_PODA = True # tem que manter True para podar os lances "ruins"

def _jogar(tela):
    estado = novo_estado()
    interface.desenhar(tela, estado, "Sua vez (Clique na peça e no destino)")

    while not fim_de_jogo(estado):
        if estado["turno"] == "jogador":
            acao = interface.capturar_acao_humano(estado, tela) # <-- Passa a tela e o estado agora!
            if acao is None:
                return None
            estado = aplicar_acao(estado, acao, "jogador")
            interface.desenhar(tela, estado, "Vez da IA...")
            pygame.time.wait(100)
        else:
            acao = escolher_acao(estado, profundidade=PROFUNDIDADE_IA, usar_poda=USAR_PODA)
            if acao is None:
                estado = dict(estado, vencedor="empate")
                break
            estado = aplicar_acao(estado, acao, "ia")
            interface.desenhar(tela, estado, "Sua vez")

    return estado

def main():
    tela = interface.iniciar_janela()
    try:
        estado = _jogar(tela)
        if estado is not None:
            interface.mostrar_fim_de_jogo(tela, estado)
    finally:
        pygame.quit()

if __name__ == "__main__":
    try:
        main()
    except Exception as erro:
        print(f"Erro ao executar o jogo: {erro}", file=sys.stderr)
        raise
