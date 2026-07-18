import pygame
from jogo import novo_estado, aplicar_acao, fim_de_jogo
from agente_ia import escolher_acao
import interface

PROFUNDIDADE_IA = 2 #Pode dimiuir ou aumentar!!! 
USAR_PODA = True # tem que manter True para podar os lances "ruins"

def main():
    tela = interface.iniciar_janela()
    estado = novo_estado()

    interface.desenhar(tela, estado, "Sua vez (Clique na peça e no destino)")

    while not fim_de_jogo(estado):
        if estado["turno"] == "jogador":
            acao = interface.capturar_acao_humano(estado, tela) # <-- Passa a tela e o estado agora!
            if acao is None:
                pygame.quit()
                return
            estado = aplicar_acao(estado, acao, "jogador")
            interface.desenhar(tela, estado, "Vez da IA...")
            pygame.time.wait(100)
        else:
            acao = escolher_acao(estado, profundidade=PROFUNDIDADE_IA, usar_poda=USAR_PODA)
            estado = aplicar_acao(estado, acao, "ia")
            interface.desenhar(tela, estado, "Sua vez")

    interface.mostrar_fim_de_jogo(tela, estado)
    pygame.quit()

if __name__ == "__main__":
    main()