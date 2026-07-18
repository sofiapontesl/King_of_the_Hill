"""
agente_ia.py

O "cérebro" do adversário. Três peças que você vai implementar:
  1) avaliar(estado)        -> a heurística: "quão bom é esse estado pra IA?"
  2) minimax(...)            -> Minimax puro, sem otimização
  3) minimax_alfabeta(...)   -> mesma ideia, mas cortando ramos inúteis (poda)

Funções que você vai usar de jogo.py (já prontas, não precisa mexer lá):
  - aplicar_acao(estado, acao, jogador) -> retorna um NOVO estado
  - acoes_possiveis(estado, jogador)     -> lista de jogadas legais (origem, destino)
  - fim_de_jogo(estado)                   -> True se a partida acabou
  - encontrar_rei(tabuleiro, cor)         -> posição do rei daquela cor, ou None
  - esta_na_colina(pos) / distancia_ate_colina(pos)

`contador_nos` é uma variável global só pra medir quantos estados cada
versão do algoritmo precisou explorar (usado no experimentos.py pra gerar
o gráfico comparando com/sem poda).
"""

import math
from jogo import (
    aplicar_acao, acoes_possiveis, fim_de_jogo,
    encontrar_rei, esta_na_colina, distancia_ate_colina,
)

contador_nos = 0

# Valor de cada peça em xadrez (padrão usado em praticamente todo engine).
# Rei não entra aqui: a segurança do rei já é garantida pelas regras (não dá
# pra fazer jogada que deixa o próprio rei em xeque).
VALOR_PECA = {
    "peao": 1,
    "cavalo": 3,
    "bispo": 3,
    "torre": 5,
    "rainha": 9,
}


def avaliar(estado):
    """
     implementar a heurística

    Ideia geral: some o valor das peças pretas (a favor da IA) e subtraia o
    valor das peças brancas (a favor do jogador) usando VALOR_PECA. Depois,
    dá um empurrãozinho extra pro rei da IA se aproximar da colina (e um
    empurrão negativo se o rei do jogador estiver se aproximando


    Testem bastante com pesos diferentes!
    """
    raise NotImplementedError("Implementar avaliar()")


def minimax(estado, profundidade, maximizando):
    """
     implementar o Minimax sem poda.

    'maximizando=True' = vez da IA (tentando maximizar o valor de avaliar()).
    'maximizando=False' = vez do jogador (o Minimax assume que ele vai jogar
    o melhor possível contra a IA, ou seja, minimizando o valor da IA).

    Retorna uma tupla (valor_do_melhor_estado, melhor_acao).

    Estrutura geral (baseado no que foi visto em aula sobre Jogos Min-Max):

        1. Caso base: se profundidade == 0 ou fim_de_jogo(estado), retorna
           (avaliar(estado), None) — não tem mais decisão a tomar, só avalia.
        2. Descobre de quem é a vez ("ia" se maximizando, "jogador" se não)
           e pega as ações possíveis com acoes_possiveis(estado, jogador_atual).
        3. Pra cada ação: aplica com aplicar_acao(), chama minimax()
           recursivamente com profundidade-1 e maximizando invertido.
        4. Se maximizando: guarda a ação com o MAIOR valor.
           Se não: guarda a ação com o MENOR valor.
    """
    global contador_nos
    contador_nos += 1
    raise NotImplementedError("Implementar minimax()")


def minimax_alfabeta(estado, profundidade, alfa, beta, maximizando):
    """
    Implementar o Minimax com poda alfa-beta.

    - alfa = melhor valor que o MAXIMIZADOR (IA) já garantiu em algum ramo
    - beta  = melhor valor que o MINIMIZADOR (jogador) já garantiu em algum ramo
    - Se em algum ponto beta <= alfa, pode parar de explorar os ramos
      restantes daquele nó (poda) — o adversário racional nunca ia deixar
      o jogo chegar ali mesmo.

    O resultado final (qual ação escolher) deve ser IDÊNTICO ao minimax()
    sem poda a poda só economiza tempo, nunca muda a decisão.
    """
    global contador_nos
    contador_nos += 1
    raise NotImplementedError("Implementar minimax_alfabeta()")


def escolher_acao(estado, profundidade=2, usar_poda=True):



    global contador_nos
    contador_nos = 0
    if usar_poda:
        _, acao = minimax_alfabeta(estado, profundidade, -math.inf, math.inf, True)
    else:
        _, acao = minimax(estado, profundidade, True)
    return acao