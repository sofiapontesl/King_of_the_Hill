"""
experimentos.py 

Scripts para gerar os gráficos comparativos da apresentação:
  1) Minimax COM poda alfa-beta vs SEM poda (nós explorados e tempo)
Rodem este arquivo separadamente do jogo (não precisa do pygame nem de jogar):

    python experimentos.py

Gera o arquivo comparacao_poda.png com os dois gráficos lado a lado.
"""

import time
import matplotlib.pyplot as plt
from jogo import novo_estado
import agente_ia
from agente_ia import minimax, minimax_alfabeta


def comparar_poda(profundidade_max=4):
    estado = novo_estado()
    profundidades = list(range(1, profundidade_max + 1))
    nos_sem_poda, nos_com_poda = [], []
    tempo_sem_poda, tempo_com_poda = [], []

    for prof in profundidades:
        agente_ia.contador_nos = 0
        inicio = time.time()
        minimax(estado, prof, True)
        tempo_sem_poda.append(time.time() - inicio)
        nos_sem_poda.append(agente_ia.contador_nos)

        agente_ia.contador_nos = 0
        inicio = time.time()
        minimax_alfabeta(estado, prof, float("-inf"), float("inf"), True)
        tempo_com_poda.append(time.time() - inicio)
        nos_com_poda.append(agente_ia.contador_nos)

        print(f"Profundidade {prof}: sem poda={nos_sem_poda[-1]} nós "
              f"({tempo_sem_poda[-1]:.4f}s)  |  com poda={nos_com_poda[-1]} nós "
              f"({tempo_com_poda[-1]:.4f}s)")

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 5))

    ax1.plot(profundidades, nos_sem_poda, "o-", label="Sem poda")
    ax1.plot(profundidades, nos_com_poda, "o-", label="Com poda alfa-beta")
    ax1.set_xlabel("Profundidade de busca")
    ax1.set_ylabel("Nós explorados")
    ax1.set_title("Nós explorados por profundidade")
    ax1.legend()

    ax2.plot(profundidades, tempo_sem_poda, "o-", label="Sem poda")
    ax2.plot(profundidades, tempo_com_poda, "o-", label="Com poda alfa-beta")
    ax2.set_xlabel("Profundidade de busca")
    ax2.set_ylabel("Tempo (segundos)")
    ax2.set_title("Tempo de decisão por profundidade")
    ax2.legend()

    plt.tight_layout()
    try:
        plt.savefig("comparacao_poda.png")
    except OSError as erro:
        raise RuntimeError(f"nao foi possivel salvar comparacao_poda.png: {erro}") from erro
    print("\nGráfico salvo em comparacao_poda.png")
    plt.show()


if __name__ == "__main__":
    comparar_poda(profundidade_max=4)