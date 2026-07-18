# King of the Hill — Agente com Minimax

Projeto da disciplina Introdução à IA. Um jogador humano (teclado) enfrenta
um agente controlado por Minimax + poda alfa-beta, disputando o controle de
uma "colina" num grid.

## Como rodar

```bash
pip install -r requirements.txt
python main.py
```

Controles: setas do teclado para mover, **espaço** para atacar (só funciona
se estiver adjacente ao adversário), **enter** para esperar.

Para gerar os gráficos comparativos (poda vs sem poda):

```bash
python experimentos.py
```

## Estrutura

```
king_of_the_hill/
├── jogo.py           # regras, estado, ações, transições (Pessoa 1 - base)
├── agente_ia.py        # Minimax, poda alfa-beta, função de avaliação (Pessoa 2)
├── interface.py         # pygame: tabuleiro estilo xadrez + captura de teclado (pronto)
├── main.py             # loop principal que junta tudo (Pessoa 3)
├── experimentos.py      # gera os gráficos comparativos pra apresentação
├── assets/
│   ├── DejaVuSans.ttf      # fonte com os símbolos de xadrez ♔♚ (não apagar!)
│   └── DejaVuSans-Bold.ttf  # fonte dos textos da interface
└── requirements.txt
```

Tabuleiro 8x8 (padrão de xadrez), colina = bloco 2x2 central (células
(3,3),(3,4),(4,3),(4,4)), igual à variante "King of the Hill" do xadrez.
Jogador = Rei branco ♔, IA = Rei preto ♚.

**Importante:** a pasta `assets/` precisa ir junto pro GitHub e pra qualquer
computador que rodar o jogo — é ela que garante que os símbolos ♔♚ aparecem
certinho em qualquer Windows/Mac/Linux, em vez de caixinhas vazias.

**Regra de ouro:** `jogo.py` não sabe nada sobre IA. `agente_ia.py` não sabe
nada sobre pygame. Isso é proposital — o Minimax "imagina" jogadas chamando
`aplicar_acao()` sem nunca desenhar nada na tela, e é isso que faz o
algoritmo ser rápido o suficiente pra pensar várias jogadas à frente.

## Parâmetros pra testar (em main.py)

- `PROFUNDIDADE_IA`: quanto maior, mais "esperta" e mais lenta a IA
- `USAR_PODA`: True usa alfa-beta, False usa Minimax puro (útil pra comparar)

## Ajustando a IA

A "personalidade" do agente vem inteira da função `avaliar()` em
`agente_ia.py`. Se ela parecer muito passiva ou muito agressiva, mexam nos
pesos ali — é normal testar bastante até ficar bom.  
