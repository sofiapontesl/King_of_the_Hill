import jogo


def _estado(tabuleiro, turno="jogador", turno_numero=0, vencedor=None):
    return {
        "tabuleiro": tabuleiro,
        "turno": turno,
        "turno_numero": turno_numero,
        "vencedor": vencedor,
    }


# ---------------------------------------------------------------------------
# Setup / estado inicial
# ---------------------------------------------------------------------------

def test_posicao_inicial_tem_32_pecas():
    tab = jogo.posicao_inicial()
    assert len(tab) == 32
    brancas = [p for p in tab.values() if p[0] == "branco"]
    pretas = [p for p in tab.values() if p[0] == "preto"]
    assert len(brancas) == 16
    assert len(pretas) == 16


def test_posicao_inicial_reis_e_peoes():
    tab = jogo.posicao_inicial()
    assert tab[(4, 0)] == ("preto", "rei")
    assert tab[(4, 7)] == ("branco", "rei")
    assert all(tab[(x, 1)] == ("preto", "peao") for x in range(8))
    assert all(tab[(x, 6)] == ("branco", "peao") for x in range(8))
    assert tab[(0, 0)] == ("preto", "torre")
    assert tab[(3, 0)] == ("preto", "rainha")


def test_novo_estado():
    est = jogo.novo_estado()
    assert est["turno"] == "jogador"
    assert est["turno_numero"] == 0
    assert est["vencedor"] is None
    assert len(est["tabuleiro"]) == 32


# ---------------------------------------------------------------------------
# Helpers de cor / geometria
# ---------------------------------------------------------------------------

def test_cor_do_jogador():
    assert jogo.cor_do_jogador("jogador") == "branco"
    assert jogo.cor_do_jogador("ia") == "preto"


def test_jogador_da_cor():
    assert jogo.jogador_da_cor("branco") == "jogador"
    assert jogo.jogador_da_cor("preto") == "ia"


def test_cor_e_jogador_sao_inversos():
    for jgd in ("jogador", "ia"):
        assert jogo.jogador_da_cor(jogo.cor_do_jogador(jgd)) == jgd


def test_dentro_do_mapa():
    assert jogo.dentro_do_mapa((0, 0))
    assert jogo.dentro_do_mapa((7, 7))
    assert not jogo.dentro_do_mapa((-1, 0))
    assert not jogo.dentro_do_mapa((0, 8))
    assert not jogo.dentro_do_mapa((8, 8))


def test_distancia_chebyshev():
    assert jogo.distancia_chebyshev((0, 0), (0, 0)) == 0
    assert jogo.distancia_chebyshev((0, 0), (3, 1)) == 3
    assert jogo.distancia_chebyshev((2, 5), (5, 2)) == 3


def test_esta_na_colina():
    for c in [(3, 3), (3, 4), (4, 3), (4, 4)]:
        assert jogo.esta_na_colina(c)
    assert not jogo.esta_na_colina((0, 0))
    assert not jogo.esta_na_colina((5, 5))


def test_distancia_ate_colina():
    assert jogo.distancia_ate_colina((3, 3)) == 0
    assert jogo.distancia_ate_colina((4, 4)) == 0
    assert jogo.distancia_ate_colina((2, 2)) == 1
    assert jogo.distancia_ate_colina((0, 0)) == 3


def test_encontrar_rei():
    tab = {(2, 2): ("branco", "rei"), (5, 5): ("preto", "rei")}
    assert jogo.encontrar_rei(tab, "branco") == (2, 2)
    assert jogo.encontrar_rei(tab, "preto") == (5, 5)


def test_encontrar_rei_ausente():
    tab = {(2, 2): ("branco", "torre")}
    assert jogo.encontrar_rei(tab, "branco") is None


# ---------------------------------------------------------------------------
# Movimentos pseudolegais por peca
# ---------------------------------------------------------------------------

def test_movimentos_torre_em_tabuleiro_vazio():
    tab = {(4, 4): ("branco", "torre")}
    movs = set(jogo.movimentos_pseudolegais_peca(tab, (4, 4)))
    # 7 na horizontal + 7 na vertical
    assert len(movs) == 14
    assert (0, 4) in movs and (7, 4) in movs
    assert (4, 0) in movs and (4, 7) in movs
    assert (3, 3) not in movs  # diagonal nao permitida


def test_movimentos_torre_bloqueada_e_captura():
    tab = {
        (4, 4): ("branco", "torre"),
        (4, 6): ("branco", "peao"),   # aliado bloqueia
        (4, 2): ("preto", "peao"),    # inimigo pode ser capturado
    }
    movs = set(jogo.movimentos_pseudolegais_peca(tab, (4, 4)))
    assert (4, 5) in movs
    assert (4, 6) not in movs  # nao captura aliado
    assert (4, 7) not in movs  # bloqueado alem do aliado
    assert (4, 2) in movs      # captura inimigo
    assert (4, 1) not in movs  # nao passa alem da captura


def test_movimentos_bispo():
    tab = {(4, 4): ("branco", "bispo")}
    movs = set(jogo.movimentos_pseudolegais_peca(tab, (4, 4)))
    assert (5, 5) in movs and (3, 3) in movs
    assert (4, 5) not in movs  # sem movimentos ortogonais


def test_movimentos_rainha_combina_torre_e_bispo():
    tab = {(4, 4): ("branco", "rainha")}
    movs = set(jogo.movimentos_pseudolegais_peca(tab, (4, 4)))
    assert (4, 0) in movs  # vertical
    assert (0, 4) in movs  # horizontal
    assert (7, 7) in movs  # diagonal


def test_movimentos_cavalo():
    tab = {(4, 4): ("branco", "cavalo")}
    movs = set(jogo.movimentos_pseudolegais_peca(tab, (4, 4)))
    esperado = {(5, 6), (6, 5), (3, 6), (2, 5), (5, 2), (6, 3), (3, 2), (2, 3)}
    assert movs == esperado


def test_movimentos_cavalo_perto_da_borda_nao_sai_do_mapa():
    tab = {(0, 0): ("branco", "cavalo")}
    movs = set(jogo.movimentos_pseudolegais_peca(tab, (0, 0)))
    assert movs == {(1, 2), (2, 1)}


def test_movimentos_cavalo_nao_captura_aliado():
    tab = {(4, 4): ("branco", "cavalo"), (5, 6): ("branco", "peao")}
    movs = set(jogo.movimentos_pseudolegais_peca(tab, (4, 4)))
    assert (5, 6) not in movs


def test_movimentos_rei():
    tab = {(4, 4): ("branco", "rei")}
    movs = set(jogo.movimentos_pseudolegais_peca(tab, (4, 4)))
    assert len(movs) == 8
    assert (4, 4) not in movs


def test_movimentos_rei_no_canto():
    tab = {(0, 0): ("branco", "rei")}
    movs = set(jogo.movimentos_pseudolegais_peca(tab, (0, 0)))
    assert movs == {(1, 0), (0, 1), (1, 1)}


def test_peao_branco_avanca_e_duplo():
    tab = {(4, 6): ("branco", "peao")}
    movs = set(jogo.movimentos_pseudolegais_peca(tab, (4, 6)))
    assert movs == {(4, 5), (4, 4)}  # branco anda "pra cima" (y diminui)


def test_peao_branco_fora_da_linha_inicial_so_um_passo():
    tab = {(4, 5): ("branco", "peao")}
    movs = set(jogo.movimentos_pseudolegais_peca(tab, (4, 5)))
    assert movs == {(4, 4)}


def test_peao_preto_avanca_e_duplo():
    tab = {(4, 1): ("preto", "peao")}
    movs = set(jogo.movimentos_pseudolegais_peca(tab, (4, 1)))
    assert movs == {(4, 2), (4, 3)}  # preto anda "pra baixo" (y aumenta)


def test_peao_captura_na_diagonal():
    tab = {
        (4, 6): ("branco", "peao"),
        (3, 5): ("preto", "peao"),
        (5, 5): ("preto", "peao"),
    }
    movs = set(jogo.movimentos_pseudolegais_peca(tab, (4, 6)))
    assert (3, 5) in movs and (5, 5) in movs


def test_peao_bloqueado_de_frente():
    tab = {(4, 6): ("branco", "peao"), (4, 5): ("preto", "peao")}
    movs = set(jogo.movimentos_pseudolegais_peca(tab, (4, 6)))
    assert movs == set()  # nao anda de frente nem captura de frente


def test_movimentos_pseudolegais_tipo_desconhecido():
    tab = {(4, 4): ("branco", "dragao")}
    assert jogo.movimentos_pseudolegais_peca(tab, (4, 4)) == []


# ---------------------------------------------------------------------------
# Ataques / xeque
# ---------------------------------------------------------------------------

def test_casas_atacadas_por():
    tab = {(4, 4): ("branco", "torre")}
    casas = jogo.casas_atacadas_por(tab, "branco")
    assert (0, 4) in casas
    assert jogo.casas_atacadas_por(tab, "preto") == set()


def test_em_xeque_verdadeiro():
    tab = {(4, 7): ("branco", "rei"), (4, 0): ("preto", "torre")}
    assert jogo.em_xeque(tab, "branco")


def test_em_xeque_falso():
    tab = {(4, 7): ("branco", "rei"), (0, 0): ("preto", "torre")}
    # torre na coluna 0 nao ataca rei na coluna 4 -> mas ataca a coluna 0/linha 0
    assert not jogo.em_xeque(tab, "branco")


def test_em_xeque_sem_rei_retorna_false():
    tab = {(4, 0): ("preto", "torre")}
    assert not jogo.em_xeque(tab, "branco")


# ---------------------------------------------------------------------------
# mover_no_tabuleiro / promocao
# ---------------------------------------------------------------------------

def test_mover_no_tabuleiro_nao_muta_original():
    tab = {(4, 4): ("branco", "torre")}
    novo = jogo.mover_no_tabuleiro(tab, (4, 4), (4, 0))
    assert (4, 4) in tab and (4, 0) not in tab  # original intacto
    assert novo[(4, 0)] == ("branco", "torre") and (4, 4) not in novo


def test_mover_captura_substitui_peca():
    tab = {(4, 4): ("branco", "torre"), (4, 0): ("preto", "peao")}
    novo = jogo.mover_no_tabuleiro(tab, (4, 4), (4, 0))
    assert novo[(4, 0)] == ("branco", "torre")


def test_promocao_peao_branco():
    tab = {(4, 1): ("branco", "peao")}
    novo = jogo.mover_no_tabuleiro(tab, (4, 1), (4, 0))
    assert novo[(4, 0)] == ("branco", "rainha")


def test_promocao_peao_preto():
    tab = {(4, 6): ("preto", "peao")}
    novo = jogo.mover_no_tabuleiro(tab, (4, 6), (4, 7))
    assert novo[(4, 7)] == ("preto", "rainha")


def test_sem_promocao_no_meio_do_tabuleiro():
    tab = {(4, 5): ("branco", "peao")}
    novo = jogo.mover_no_tabuleiro(tab, (4, 5), (4, 4))
    assert novo[(4, 4)] == ("branco", "peao")


# ---------------------------------------------------------------------------
# movimentos_legais / acoes_possiveis
# ---------------------------------------------------------------------------

def test_movimentos_legais_removem_movimento_que_deixa_rei_em_xeque():
    # torre branca cravada: mover ela expoe o rei a torre preta
    tab = {
        (4, 7): ("branco", "rei"),
        (4, 5): ("branco", "torre"),
        (4, 0): ("preto", "torre"),
    }
    est = _estado(tab)
    legais = jogo.movimentos_legais_peca(est, (4, 5))
    # torre so pode andar dentro da coluna 4 (mantendo bloqueio) ou capturar
    for destino in legais:
        assert destino[0] == 4
    assert (4, 0) in legais  # capturar a torre atacante e legal


def test_acoes_possiveis_conta_20_no_inicio():
    est = jogo.novo_estado()
    acoes = jogo.acoes_possiveis(est, "jogador")
    # como no xadrez: 16 de peao + 4 de cavalo
    assert len(acoes) == 20
    for origem, destino in acoes:
        assert est["tabuleiro"][origem][0] == "branco"


def test_acoes_possiveis_apenas_da_cor_do_jogador():
    est = jogo.novo_estado()
    acoes_ia = jogo.acoes_possiveis(est, "ia")
    for origem, _ in acoes_ia:
        assert est["tabuleiro"][origem][0] == "preto"


# ---------------------------------------------------------------------------
# aplicar_acao e fim de jogo
# ---------------------------------------------------------------------------

def test_aplicar_acao_troca_turno_e_incrementa():
    est = jogo.novo_estado()
    novo = jogo.aplicar_acao(est, ((4, 6), (4, 5)), "jogador")
    assert novo["turno"] == "ia"
    assert novo["turno_numero"] == 1
    assert (4, 5) in novo["tabuleiro"] and (4, 6) not in novo["tabuleiro"]
    # estado original nao mutado
    assert est["turno"] == "jogador" and est["turno_numero"] == 0


def test_aplicar_acao_ia_volta_para_jogador():
    est = _estado(jogo.posicao_inicial(), turno="ia")
    novo = jogo.aplicar_acao(est, ((4, 1), (4, 2)), "ia")
    assert novo["turno"] == "jogador"


def test_vitoria_rei_na_colina():
    # rei branco entra na colina; jogador acabou de jogar -> jogador vence
    tab = {(4, 4): ("branco", "rei"), (0, 0): ("preto", "rei")}
    est = _estado(tab, turno="jogador")
    vencedor = jogo._verificar_fim(est, "jogador")
    assert vencedor == "jogador"


def test_verificar_fim_stalemate_e_empate():
    # rei preto sem movimento mas sem estar em xeque -> empate
    tab = {
        (7, 0): ("preto", "rei"),
        (5, 1): ("branco", "rainha"),  # controla fuga sem dar xeque direto
        (1, 2): ("branco", "rei"),
    }
    est = _estado(tab, turno="ia")
    # garante que preto realmente nao tem movimentos legais
    assert jogo.acoes_possiveis(est, "ia") == []
    assert not jogo.em_xeque(tab, "preto")
    assert jogo._verificar_fim(est, "jogador") == "empate"


def test_verificar_fim_checkmate():
    # xeque-mate simples: rei preto no canto, duas torres brancas
    tab = {
        (7, 0): ("preto", "rei"),
        (0, 0): ("branco", "torre"),   # da xeque na linha 0
        (0, 1): ("branco", "torre"),   # cobre a linha 1
        (2, 4): ("branco", "rei"),     # fora da colina, para forcar o ramo de mate
    }
    est = _estado(tab, turno="ia")
    assert jogo.em_xeque(tab, "preto")
    assert jogo.acoes_possiveis(est, "ia") == []
    assert jogo._verificar_fim(est, "jogador") == "jogador"


def test_verificar_fim_empate_por_limite_de_turnos():
    tab = jogo.posicao_inicial()
    est = _estado(tab, turno="ia", turno_numero=jogo.TURNOS_MAXIMOS)
    # ninguem na colina, ha movimentos -> cai no limite de turnos
    assert jogo._verificar_fim(est, "jogador") == "empate"


def test_verificar_fim_jogo_em_andamento():
    est = jogo.novo_estado()
    est["turno"] = "ia"
    assert jogo._verificar_fim(est, "jogador") is None


def test_fim_de_jogo():
    assert not jogo.fim_de_jogo(jogo.novo_estado())
    assert jogo.fim_de_jogo(_estado({}, vencedor="empate"))
    assert jogo.fim_de_jogo(_estado({}, vencedor="jogador"))
