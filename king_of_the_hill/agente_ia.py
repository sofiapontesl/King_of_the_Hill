import math #usado pra pegar o infinito e o menos infinito nas jogadas iniciais do jogo
from jogo import (
    aplicar_acao, acoes_possiveis, fim_de_jogo,
    esta_na_colina, distancia_ate_colina, encontrar_rei
) #regra do jogo para nosso agente de ia enteder, resumindo: ele é burro, essas funções vão servir p ele entender as regras

contador_nos = 0 #toda vez que o agente imagina uma jogada ele conta 1 


#Adicionando a função para realizar o Move Ordinaring, é a o nosos medidor
def ordenar_movimentos(estado, acoes):
    #melhora a poda alfa-beta
    tabuleiro = estado["tabuleiro"]
    acoes_com_nota = []

    for acao in acoes:
        origem, destino = acao
        nota = 0
        if origem not in tabuleiro:
            raise ValueError(f"acao invalida {acao}: nao ha peca em {origem}")
        cor_peca, tipo_peca = tabuleiro[origem]

        # 1. Prioridade alta: Capturar peças adversárias
        if destino in tabuleiro:
            nota += 10 

        # 2. Prioridade máxima: Mover o próprio rei para a colina (vitória)
        if tipo_peca == "rei" and esta_na_colina(destino):
            nota += 100 
            
        # 3. Prioridade média: Aproximar o rei da colina
        if tipo_peca == "rei":
            # Lances que diminuem a distância para a colina ganham uns pontinhos
            distancia_atual = distancia_ate_colina(origem)
            nova_distancia = distancia_ate_colina(destino)
            if nova_distancia < distancia_atual:
                nota += 5

        acoes_com_nota.append((nota, acao))

    # Ordena da maior nota (melhor lance hipotético) para a menor
    acoes_com_nota.sort(key=lambda x: x[0], reverse=True)

    # Retorna apenas a lista de ações já ordenadas
    return [item[1] for item in acoes_com_nota]


def avaliar(estado): #nossa heuristica!!!! 
    tabuleiro = estado["tabuleiro"]
    valor = 0
    # Peso tradicional das peças de xadrez, com isso o agente vai meio que "somar" os valorespara saber o melhor caminho, se ele esta ganhando ou perdendo
    valores_pecas = {"peao": 1, "cavalo": 3, "bispo": 3, "torre": 5, "rainha": 9, "rei": 0}

    #Conta o valor das peças 
    for pos, (cor, tipo) in tabuleiro.items():
        if tipo not in valores_pecas:
            raise ValueError(f"tipo de peca desconhecido: {tipo!r} em {pos}")
        sinal = 1 if cor == "preto" else -1 # Pretas = IA (positivo) / Brancas = Jogador (negativo)
        valor += valores_pecas[tipo] * sinal * 10 

    #Conta proximidade da area da colina 
    rei_ia = encontrar_rei(tabuleiro, "preto")
    rei_jogador = encontrar_rei(tabuleiro, "branco")

    if rei_ia:
        if esta_na_colina(rei_ia):
            valor += 500  #Vitória 
        else:
            valor -= distancia_ate_colina(rei_ia) * 2

    if rei_jogador:
        if esta_na_colina(rei_jogador):
            valor -= 500  #Derrota 
        else:
            valor += distancia_ate_colina(rei_jogador) * 2  #o 2 é um peso

    return valor

def minimax(estado, profundidade, maximizando): #Nossa arvore de possibilidade
    global contador_nos
    contador_nos += 1

    if profundidade == 0 or fim_de_jogo(estado):
        return avaliar(estado), None #devolve a nota do tabuleiro imaginado

    jogador_atual = "ia" if maximizando else "jogador" 
    acoes = acoes_possiveis(estado, jogador_atual)
    
    if not acoes: #caso der errado, 
        return avaliar(estado), None
    
    acoes = ordenar_movimentos(estado, acoes) #injetei a função de ordenar no minmax 
        
    melhor_acao = acoes[0]

    if maximizando:
        melhor_valor = -math.inf
        for acao in acoes:
            novo_estado = aplicar_acao(estado, acao, "ia")
            valor, _ = minimax(novo_estado, profundidade - 1, False) #Função RECURSIVA para ir descendo na arvore de possibilidades
            if valor > melhor_valor:
                melhor_valor = valor
                melhor_acao = acao
        return melhor_valor, melhor_acao
    else:
        melhor_valor = math.inf
        for acao in acoes:
            novo_estado = aplicar_acao(estado, acao, "jogador")
            valor, _ = minimax(novo_estado, profundidade - 1, True)
            if valor < melhor_valor:
                melhor_valor = valor
                melhor_acao = acao
        return melhor_valor, melhor_acao

def minimax_alfabeta(estado, profundidade, alfa, beta, maximizando):
    
    #alfa no caso vai ser a melhor nota e beta pior (maior e menor respectivamente) que o agente de IA pode conseguir, se ele conseguir um lance melhor que alfa, ele vai podar os outros lances ruins, e se o jogador conseguir um lance pior que beta, ele vai podar os lances ruins do jogador
    
    global contador_nos
    contador_nos += 1

    if profundidade == 0 or fim_de_jogo(estado):
        return avaliar(estado), None

    jogador_atual = "ia" if maximizando else "jogador"
    acoes = acoes_possiveis(estado, jogador_atual)
    
    if not acoes:
        return avaliar(estado), None
    
    acoes = ordenar_movimentos(estado, acoes) #move ordinary para melhoar a poda
    melhor_acao = acoes[0]

    if maximizando:
        melhor_valor = -math.inf
        for acao in acoes:
            novo_estado = aplicar_acao(estado, acao, "ia")
            valor, _ = minimax_alfabeta(novo_estado, profundidade - 1, alfa, beta, False)
            if valor > melhor_valor:
                melhor_valor = valor
                melhor_acao = acao
            alfa = max(alfa, melhor_valor)
            if beta <= alfa:
                break
        return melhor_valor, melhor_acao
    else:
        melhor_valor = math.inf
        for acao in acoes:
            novo_estado = aplicar_acao(estado, acao, "jogador")
            valor, _ = minimax_alfabeta(novo_estado, profundidade - 1, alfa, beta, True)
            if valor < melhor_valor:
                melhor_valor = valor
                melhor_acao = acao
            beta = min(beta, melhor_valor)
            if beta <= alfa:  #ONDE A MAGICA DA POHA ACONTECE!

                break
        return melhor_valor, melhor_acao

def escolher_acao(estado, profundidade=3, usar_poda=True): #é quem o main chama pra esolher a jogada top
    """Devolve a melhor acao para a IA, ou None se ela nao tem jogada legal."""
    global contador_nos
    if profundidade < 1:
        raise ValueError(f"profundidade deve ser >= 1, recebido {profundidade}")
    contador_nos = 0
    if usar_poda:
        _, acao = minimax_alfabeta(estado, profundidade, -math.inf, math.inf, True)
    else:
        _, acao = minimax(estado, profundidade, True)
    return acao