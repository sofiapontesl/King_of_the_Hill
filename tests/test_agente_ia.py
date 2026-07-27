import math

import agente_ia
import jogo


def _estado(tabuleiro, turno="ia", turno_numero=0, vencedor=None):
    return {
        "tabuleiro": tabuleiro,
        "turno": turno,
        "turno_numero": turno_numero,
        "vencedor": vencedor,
    }


# ---------------------------------------------------------------------------
# ordenar_movimentos
# ---------------------------------------------------------------------------

def test_ordenar_prioriza_captura():
    tab = {
        (4, 4): ("preto", "torre"),
        (4, 2): ("branco", "peao"),  # captura possivel
    }
    est = _estado(tab)
    captura = ((4, 4), (4, 2))
    normal = ((4, 4), (4, 5))
    ordenadas = agente_ia.ordenar_movimentos(est, [normal, captura])
    assert ordenadas[0] == captura


def test_ordenar_prioriza_rei_na_colina_acima_de_captura():
    tab = {
        (4, 5): ("preto", "rei"),
        (3, 3): ("branco", "peao"),  # captura
        (0, 0): ("preto", "torre"),
    }
    est = _estado(tab)
    mov_colina = ((4, 5), (4, 4))       # rei entra na colina (+100)
    mov_captura = ((0, 0), (3, 3))      # captura (+10)  -- torre nao chega, mas serve p/ nota
    ordenadas = agente_ia.ordenar_movimentos(est, [mov_captura, mov_colina])
    assert ordenadas[0] == mov_colina


def test_ordenar_bonus_aproximar_rei_da_colina():
    tab = {(0, 0): ("preto", "rei")}
    est = _estado(tab)
    aproxima = ((0, 0), (1, 1))   # distancia 3 -> 2
    afasta = ((0, 0), (0, 1))     # distancia continua 3 (y so muda)
    ordenadas = agente_ia.ordenar_movimentos(est, [afasta, aproxima])
    assert ordenadas[0] == aproxima


def test_ordenar_preserva_todas_as_acoes():
    tab = {(4, 4): ("preto", "torre")}
    est = _estado(tab)
    acoes = [((4, 4), (4, 0)), ((4, 4), (0, 4)), ((4, 4), (7, 4))]
    ordenadas = agente_ia.ordenar_movimentos(est, acoes)
    assert sorted(ordenadas) == sorted(acoes)


# ---------------------------------------------------------------------------
# avaliar
# ---------------------------------------------------------------------------

def test_avaliar_tabuleiro_inicial_equilibrado():
    est = jogo.novo_estado()
    # simetrico -> material zera; reis a mesma distancia da colina
    assert agente_ia.avaliar(est) == 0


def test_avaliar_vantagem_material_da_ia_positiva():
    tab = {
        (4, 0): ("preto", "rei"),
        (4, 7): ("branco", "rei"),
        (0, 0): ("preto", "rainha"),  # material extra para a IA (pretas)
    }
    est = _estado(tab)
    assert agente_ia.avaliar(est) > 0


def test_avaliar_vantagem_material_do_jogador_negativa():
    tab = {
        (4, 0): ("preto", "rei"),
        (4, 7): ("branco", "rei"),
        (0, 7): ("branco", "rainha"),  # material extra para o jogador (brancas)
    }
    est = _estado(tab)
    assert agente_ia.avaliar(est) < 0


def test_avaliar_rei_ia_na_colina_e_vitoria():
    tab = {(4, 4): ("preto", "rei"), (0, 0): ("branco", "rei")}
    est = _estado(tab)
    assert agente_ia.avaliar(est) >= 500


def test_avaliar_rei_jogador_na_colina_e_derrota():
    tab = {(4, 4): ("branco", "rei"), (0, 0): ("preto", "rei")}
    est = _estado(tab)
    assert agente_ia.avaliar(est) <= -500


# ---------------------------------------------------------------------------
# minimax / minimax_alfabeta
# ---------------------------------------------------------------------------

def test_minimax_profundidade_zero_retorna_avaliacao():
    est = jogo.novo_estado()
    valor, acao = agente_ia.minimax(est, 0, True)
    assert valor == agente_ia.avaliar(est)
    assert acao is None


def test_minimax_incrementa_contador_nos():
    est = jogo.novo_estado()
    agente_ia.contador_nos = 0
    agente_ia.minimax(est, 1, True)
    assert agente_ia.contador_nos > 0


def test_minimax_retorna_acao_valida():
    est = jogo.novo_estado()
    est = _estado(jogo.posicao_inicial(), turno="ia")
    _, acao = agente_ia.minimax(est, 2, True)
    assert acao in jogo.acoes_possiveis(est, "ia")


def test_alfabeta_e_minimax_dao_mesmo_valor():
    est = _estado(jogo.posicao_inicial(), turno="ia")
    valor_mm, _ = agente_ia.minimax(est, 2, True)
    valor_ab, _ = agente_ia.minimax_alfabeta(est, 2, -math.inf, math.inf, True)
    assert valor_mm == valor_ab


def test_alfabeta_explora_menos_ou_igual_nos():
    est = _estado(jogo.posicao_inicial(), turno="ia")
    agente_ia.contador_nos = 0
    agente_ia.minimax(est, 3, True)
    nos_mm = agente_ia.contador_nos
    agente_ia.contador_nos = 0
    agente_ia.minimax_alfabeta(est, 3, -math.inf, math.inf, True)
    nos_ab = agente_ia.contador_nos
    assert nos_ab <= nos_mm


def test_minimax_escolhe_capturar_rainha_de_graca():
    # IA (pretas) pode capturar a rainha branca sem risco -> deve preferir isso
    tab = {
        (4, 0): ("preto", "rei"),
        (4, 7): ("branco", "rei"),
        (0, 0): ("preto", "torre"),
        (0, 3): ("branco", "rainha"),  # na mesma coluna da torre preta
    }
    est = _estado(tab, turno="ia")
    _, acao = agente_ia.minimax_alfabeta(est, 2, -math.inf, math.inf, True)
    assert acao == ((0, 0), (0, 3))


def _posicao_sem_movimentos_para_ia():
    # rei preto afogado/matado, mas com vencedor ainda None no estado bruto
    tab = {
        (7, 0): ("preto", "rei"),
        (0, 0): ("branco", "torre"),
        (0, 1): ("branco", "torre"),
        (2, 4): ("branco", "rei"),
    }
    return _estado(tab, turno="ia", vencedor=None)


def test_minimax_sem_acoes_retorna_avaliacao():
    est = _posicao_sem_movimentos_para_ia()
    assert jogo.acoes_possiveis(est, "ia") == []
    valor, acao = agente_ia.minimax(est, 2, True)
    assert acao is None
    assert valor == agente_ia.avaliar(est)


def test_alfabeta_sem_acoes_retorna_avaliacao():
    est = _posicao_sem_movimentos_para_ia()
    valor, acao = agente_ia.minimax_alfabeta(est, 2, -math.inf, math.inf, True)
    assert acao is None
    assert valor == agente_ia.avaliar(est)


def test_minimax_fim_de_jogo_retorna_avaliacao():
    est = _estado({(4, 4): ("preto", "rei")}, turno="ia", vencedor="ia")
    valor, acao = agente_ia.minimax(est, 3, True)
    assert acao is None
    assert valor == agente_ia.avaliar(est)


# ---------------------------------------------------------------------------
# escolher_acao
# ---------------------------------------------------------------------------

def test_escolher_acao_com_poda():
    est = _estado(jogo.posicao_inicial(), turno="ia")
    acao = agente_ia.escolher_acao(est, profundidade=2, usar_poda=True)
    assert acao in jogo.acoes_possiveis(est, "ia")


def test_escolher_acao_sem_poda():
    est = _estado(jogo.posicao_inicial(), turno="ia")
    acao = agente_ia.escolher_acao(est, profundidade=2, usar_poda=False)
    assert acao in jogo.acoes_possiveis(est, "ia")


def test_escolher_acao_reseta_contador():
    est = _estado(jogo.posicao_inicial(), turno="ia")
    agente_ia.contador_nos = 999999
    agente_ia.escolher_acao(est, profundidade=1, usar_poda=True)
    # foi resetado para 0 no inicio e depois incrementado durante a busca
    assert agente_ia.contador_nos < 999999
