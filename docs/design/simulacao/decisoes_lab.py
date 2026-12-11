#!/usr/bin/env python3
"""
decisoes_lab.py — Laboratório das decisões pendentes do GDD v0.2 (D-01, D-02, D-04, metas 8.6)

Objetivo didático: comparar as opções de cada decisão com números, usando as fórmulas na
FORMA INTEIRA que o servidor e o cliente vão implementar (GDD, Seção 8.0). Onde dá, o cálculo é
exato (programação dinâmica); onde não dá, é Monte Carlo com semente fixa.

Partes:
  1. D-01 — longevidade e morte: quatro modelos de marco da velhice e de risco de morte.
  2. META-04 — evolução da Sorte: probabilidade EXATA de chegar a 800‰ e 900‰ em L Level Ups,
     para três tabelas, e a Sorte das dinastias ao longo das gerações (herança R-GEN-07).
  3. D-02 — tempo para derrubar (TTK) e taxa de vitória por raça (META-03 e META-05), com o
     ATB por eventos (R-ATB-06), o acumulador de acerto (8.2) e três fórmulas de dano e HP.

Suposições (valores MOCK; nenhuma é regra do jogo):
  * Atributos de nível L: sorteio da R-CHR-03 no nível 1 e L-1 ganhos uniformes 0..teto.
  * No duelo, cada combatente usa o melhor par entre (FOR, ACE) e (INT, PRE). PoderBase = 10.
  * Monstros ainda não existem: o "inimigo de mesmo nível" é um personagem de outra raça.

Uso, da raiz do repositório:
    uv run python docs/design/simulacao/decisoes_lab.py [--n 5000] [--seed 42] [--parte 1|2|3]
Sem dependências externas.
"""

import argparse
import random
import statistics as st

ATRIBUTOS = ("FOR", "ACE", "PRE", "INT", "ESQ", "VEL", "RES", "VIT")

# Seção 4.2 do GDD: tetos por raça originária.
RACAS = {
    "Silvanos": dict(FOR=1, ACE=2, PRE=3, INT=2, ESQ=2, VEL=2, RES=1, VIT=1),
    "Serranos": dict(FOR=2, ACE=2, PRE=1, INT=2, ESQ=1, VEL=1, RES=3, VIT=2),
    "Terranos": dict(FOR=3, ACE=2, PRE=2, INT=1, ESQ=1, VEL=1, RES=2, VIT=2),
    "Fluvianos": dict(FOR=1, ACE=2, PRE=2, INT=1, ESQ=2, VEL=3, RES=2, VIT=1),
}

MAX_NIVEL = 3000  # trava de segurança: quem chega aqui vivo conta como imortal


# ---------------------------------------------------------------------------------------------
# Sorteios inteiros (iguais aos do servidor)
# ---------------------------------------------------------------------------------------------


def sorteio_ponderado(rng, pesos):
    """rand_int(0, soma-1) contra os pesos acumulados (Seção 8.5)."""
    r = rng.randrange(sum(pesos))
    for k, w in enumerate(pesos):
        if r < w:
            return k
        r -= w
    raise AssertionError("inalcançável")


def ganho(rng, teto, maestria, chave):
    """Ganho de Level Up 0..teto (Seção 8.5), pesos em milésimos."""
    if not chave or maestria == 0:
        return rng.randrange(teto + 1)
    pesos = [1000 - (800 * maestria) // 1000] + [1000 + k * maestria for k in range(1, teto + 1)]
    return sorteio_ponderado(rng, pesos)


# ---------------------------------------------------------------------------------------------
# Parte 1 — D-01: modelos de longevidade
# ---------------------------------------------------------------------------------------------
# Cada modelo diz: (1) em que nível começa a velhice e (2) o risco de morte em milésimos no
# n-ésimo Level Up depois do marco (n = 1, 2, 3...). Tudo em inteiros.


def modelo_v01(vit10, teto, lon, n, vit):
    """GDD v0.1: marco = VIT10*10; P‰ = máx(0, 1000 - 10*VIT). Pode zerar: imortalidade."""
    return vit10 * 10, max(0, 1000 - 10 * vit)


def modelo_a(vit10, teto, lon, n, vit):
    """(a) Longevidade própria: LON 1..10 igual para todas as raças; marco = 30 + 5*LON;
    risco cresce com os anos de velhice: P‰ = mín(1000, 100*n)."""
    return 30 + 5 * lon, min(1000, 100 * n)


def modelo_b(vit10, teto, lon, n, vit):
    """(b) Risco crescente: marco = VIT10*10 (como hoje); P‰ = mín(1000, 200*n*100/(100+VIT)).
    A VIT desacelera, mas não zera o risco."""
    return vit10 * 10, min(1000, (200 * n * 100) // (100 + vit))


def modelo_c(vit10, teto, lon, n, vit):
    """(c) Normalização racial: marco = VIT10*10/teto; P‰ = máx(0, 1000 - 10*VIT/teto)."""
    return (vit10 * 10) // teto, max(0, 1000 - (10 * vit) // teto)


def modelo_bc(vit10, teto, lon, n, vit, passo=100):
    """(b+c) Recomendado: marco = 30 + VIT10*5/teto (35 a 80 em qualquer raça);
    P‰ = mín(1000, passo*n). Com passo 100, a morte é certa no 10º Level Up de velhice."""
    return 30 + (vit10 * 5) // teto, min(1000, passo * n)


def modelo_bc50(vit10, teto, lon, n, vit):
    """(b+c) com passo 50: morte certa no 20º Level Up de velhice."""
    return modelo_bc(vit10, teto, lon, n, vit, passo=50)


MODELOS = {
    "v0.1 (atual)": modelo_v01,
    "(a) Longevidade separada": modelo_a,
    "(b) risco crescente": modelo_b,
    "(c) normalização racial": modelo_c,
    "(b+c) passo 100": modelo_bc,
    "(b+c) passo 50": modelo_bc50,
}

# Tabelas de evolução da Sorte: chance de subir do degrau d (1 = 100‰ ... 8 = 800‰), em ppm.
TABELAS_SORTE = {
    "atual (8.4)": {
        1: 500_000,
        2: 250_000,
        3: 125_000,
        4: 60_000,
        5: 30_000,
        6: 10_000,
        7: 5_000,
        8: 1_000,
    },
    # Sobe se rand_int(0, 2^d - 1) == 0: "a chance cai pela metade a cada degrau".
    "metade (1/2^d)": {d: 1_000_000 // (2**d) for d in range(1, 9)},
    # Sobe se rand_int(0, 4*d - 1) == 0: "1 chance em 4 vezes o degrau".
    "linear (1/(4d))": {d: 1_000_000 // (4 * d) for d in range(1, 9)},
    # A mesma família com K = 6: um só botão de ajuste para a META-04.
    "linear (1/(6d))": {d: 1_000_000 // (6 * d) for d in range(1, 9)},
}


def vida(rng, modelo, teto_vit, maestria, vit_chave, tabela=None):
    """Simula uma vida do Nível 1 até a morte. Devolve um dicionário com o resumo."""
    vit = rng.randint(1, teto_vit)  # R-CHR-03, piso 1
    lon = rng.randint(1, 10)  # só o modelo (a) usa
    degrau = 1
    tab = tabela or TABELAS_SORTE["atual (8.4)"]
    marco = None
    cotas = 0
    nivel = 1
    while nivel < MAX_NIVEL:
        nivel += 1
        vit += ganho(rng, teto_vit, maestria, vit_chave)  # R-LVL-02, passo 1
        if degrau < 9 and rng.randrange(1_000_000) < tab[degrau]:  # passo 2
            degrau += 1
        if nivel == 10:  # passo 3
            marco, _ = modelo(vit, teto_vit, lon, 0, vit)
            marco = max(marco, 10)
        if marco is not None and nivel % 5 == 0 and nivel < marco:
            cotas += 1
        if marco is not None and nivel > marco:  # passo 4
            _, p = modelo(0, teto_vit, lon, nivel - marco, vit)
            if rng.randrange(1000) < p:
                return dict(morte=nivel, marco=marco, cotas=cotas, sorte=degrau)
    return dict(morte=None, marco=marco, cotas=cotas, sorte=degrau)


def p(xs, q):
    xs = sorted(xs)
    return xs[min(len(xs) - 1, int(q * len(xs)))]


def parte1(rng, n):
    print("# Parte 1 — D-01: longevidade e morte (n =", n, "vidas por cenário)")
    print("Colunas: marco médio | imortais | níveis vividos na velhice (média, p90, máx)")
    print("         | nível da morte (média) | cotas de filho (média, 0 cotas)")
    cenarios = [
        ("teto VIT 1", 1, 0, False),
        ("teto VIT 2", 2, 0, False),
        ("teto VIT 1 + VIT-chave M=1000", 1, 1000, True),
        ("teto VIT 2 + VIT-chave M=1000", 2, 1000, True),
    ]
    for nome, modelo in MODELOS.items():
        print(f"\n## {nome}")
        for rotulo, teto, m, chave in cenarios:
            vs = [vida(rng, modelo, teto, m, chave) for _ in range(n)]
            mortais = [v for v in vs if v["morte"] is not None]
            imortais = 100 * (len(vs) - len(mortais)) / len(vs)
            marco = st.mean(v["marco"] for v in vs)
            cotas = st.mean(v["cotas"] for v in vs)
            zero = 100 * sum(1 for v in vs if v["cotas"] == 0) / len(vs)
            if mortais:
                viv = [v["morte"] - v["marco"] for v in mortais]
                morte = st.mean(v["morte"] for v in mortais)
                vel = f"{st.mean(viv):5.2f} {p(viv, 0.9):4d} {max(viv):4d}"
                mor = f"{morte:6.1f}"
            else:
                vel, mor = "    —    —    —", "     —"
            print(
                f"  {rotulo:30s} marco {marco:6.1f} | imortais {imortais:6.2f}% |"
                f" velhice {vel} | morte {mor} | cotas {cotas:5.2f} ({zero:5.2f}% sem)"
            )


# ---------------------------------------------------------------------------------------------
# Parte 2 — META-04: Sorte exata por programação dinâmica e Sorte das dinastias
# ---------------------------------------------------------------------------------------------


def distribuicao_sorte(tabela, degrau_inicial, level_ups):
    """Distribuição EXATA do degrau da Sorte depois de L Level Ups (cadeia de Markov).
    Usa frações de ppm em inteiros grandes: nenhuma conta de ponto flutuante."""
    escala = 1_000_000
    dist = {d: 0 for d in range(1, 10)}
    dist[degrau_inicial] = 1
    peso = 1
    for _ in range(level_ups):
        nova = {d: 0 for d in range(1, 10)}
        for d, v in dist.items():
            if not v:
                continue
            if d == 9:
                nova[9] += v * escala
                continue
            sobe = tabela[d]
            nova[d + 1] += v * sobe
            nova[d] += v * (escala - sobe)
        dist = nova
        peso *= escala
    return {d: v / peso for d, v in dist.items()}  # só a impressão usa float


def heranca(s_pai, s_mae):
    """R-GEN-07, forma canônica: máx(100, ((S_pai + S_mãe)/4)/100*100)."""
    return max(100, ((s_pai + s_mae) // 4) // 100 * 100)


def parte2(rng, n):
    print("\n# Parte 2 — META-04: evolução da Sorte")
    print("Chance EXATA de terminar com Sorte >= 500‰ / >= 800‰ / = 900‰ depois de L Level Ups")
    for nome, tab in TABELAS_SORTE.items():
        print(f"\n## Tabela {nome}")
        esperado = sum(1_000_000 / tab[d] for d in range(1, 9))
        print(f"  Level Ups esperados de 100‰ a 900‰: {esperado:,.0f}")
        for inicio in (100, 400):
            for lups in (40, 60, 80, 120):
                dist = distribuicao_sorte(tab, inicio // 100, lups)
                a = sum(v for d, v in dist.items() if d >= 5)
                b = sum(v for d, v in dist.items() if d >= 8)
                c = dist[9]
                print(
                    f"  início {inicio}‰, {lups:3d} Level Ups:"
                    f" >=500 {100 * a:6.2f}% | >=800 {100 * b:7.3f}% | =900 {100 * c:8.4f}%"
                )

    print("\n## Dinastias: Sorte inicial e final por geração (vida pelo modelo (b+c) passo 100)")
    print("  Pareamento aleatório e pareamento seletivo (o melhor com o melhor).")
    for nome, tab in TABELAS_SORTE.items():
        for seletivo in (False, True):
            modo = "seletivo" if seletivo else "aleatório"
            pop = [100] * n  # fundadores originários
            linha = []
            for g in range(1, 7):
                finais = []
                for s0 in pop:
                    v = vida_sorte(rng, tab, s0)
                    finais.append(v)
                m = st.mean(finais)
                c8 = 100 * sum(1 for x in finais if x >= 800) / len(finais)
                c9 = 100 * sum(1 for x in finais if x >= 900) / len(finais)
                linha.append(
                    f"G{g}: início {st.mean(pop):4.0f} fim {m:4.0f} ≥800 {c8:5.2f}% 900 {c9:5.3f}%"
                )
                if seletivo:
                    finais.sort()
                else:
                    rng.shuffle(finais)
                pop = [heranca(finais[i], finais[i + 1]) for i in range(0, len(finais) - 1, 2)]
                pop = pop + pop  # dois filhos por casal mantém a população
            print(f"\n  Tabela {nome}, pareamento {modo}:")
            for item in linha:
                print("   ", item)


def vida_sorte(rng, tab, s0):
    """Só a Sorte ao longo de uma vida do modelo (b+c) passo 100, teto VIT sorteado 1 ou 2."""
    teto = rng.randint(1, 2)
    vit = rng.randint(1, teto)
    for _ in range(9):
        vit += rng.randrange(teto + 1)
    marco = 30 + (vit * 5) // teto
    morte = marco
    n = 0
    while True:
        morte += 1
        n += 1
        if rng.randrange(1000) < min(1000, 100 * n):
            break
    degrau = s0 // 100
    for _ in range(morte - 1):
        if degrau < 9 and rng.randrange(1_000_000) < tab[degrau]:
            degrau += 1
    return degrau * 100


# ---------------------------------------------------------------------------------------------
# Parte 3 — D-02 e D-04: dano, HP, TTK e taxa de vitória por raça
# ---------------------------------------------------------------------------------------------


def dano_v01(atq, res):
    """8.3 atual: maxi(1, (PB*ATQ)/(ATQ+RES)). O dano nunca passa de PB."""
    return max(1, (10 * atq) // (atq + res))


def dano_quadratico(atq, res):
    """D-02 opção 1: maxi(1, (PB*ATQ*ATQ)/((ATQ+RES)*D)), com D = 1.
    Leitura didática: dano bruto = PB*ATQ; a fração ATQ/(ATQ+RES) passa pela defesa."""
    return max(1, (10 * atq * atq) // (atq + res))


def hp_v01(vit, nivel):
    return 20 + vit * 10


def hp_base10(vit, nivel):
    return 10 + vit * 10


def dano_tier_por_nivel(nivel):
    """D-02 opção 2: PoderBase cresce com o nível (aproxima o tier da arma).
    PB = 10 + 5*(nível-1)."""

    def dano(atq, res):
        return max(1, ((10 + 5 * (nivel - 1)) * atq) // (atq + res))

    return dano


def hp_base_nivel(vit_ef, nivel):
    return 10 + 2 * vit_ef


def base_por_nivel(nivel):
    """D-02 opção 4: o atributo vira um BÔNUS sobre uma base que cresce com o nível.
    X_ef = 3*nível + X para os 8 atributos visíveis. Com base 3, o teto 3 rende ~30% a mais
    que o teto 1 (4,5 contra 3,5 por nível, em média), em vez de 3 vezes mais."""

    def transforma(f):
        return {a: 3 * nivel + f[a] for a in ATRIBUTOS}

    return transforma


def ficha(rng, raca, nivel):
    tetos = RACAS[raca]
    f = {}
    for a in ATRIBUTOS:
        t = tetos[a]
        f[a] = rng.randint(1, t) + sum(rng.randrange(t + 1) for _ in range(nivel - 1))
    return f


def ataque(f):
    """Melhor par (dano, acerto): (FOR, ACE) físico ou (INT, PRE) mágico. Suposição do lab."""
    return (f["FOR"], f["ACE"]) if f["FOR"] >= f["INT"] else (f["INT"], f["PRE"])


def taxa_acerto(acerto, esq):
    """8.2: T = 1000 se ESQ = 0; senão clampi(1000*ACE/(ACE+ESQ), 200, 1000)."""
    if esq == 0:
        return 1000
    return min(1000, max(200, (1000 * acerto) // (acerto + esq)))


def acoes_para_derrubar(fa, fd, dano, hp):
    """Ações de A até derrubar D, sem revide. Acumulador C_def começa em 500 (8.2)."""
    atq, ac = ataque(fa)
    t = taxa_acerto(ac, fd["ESQ"])
    vida_d = hp(fd["VIT"])
    c = 500
    acoes = 0
    while vida_d > 0:
        acoes += 1
        c += t
        if c >= 1000:
            c -= 1000
            vida_d -= dano(atq, fd["RES"])
    return acoes


def duelo(fa, fb, dano, hp):
    """Duelo 1v1 com ATB por eventos (R-ATB-01 a 06) e acumulador por defensor (R-HIT-01).
    Devolve 0 se A vence, 1 se B vence."""
    lados = [fa, fb]
    hpv = [hp(fa["VIT"]), hp(fb["VIT"])]
    a = [0, 0]
    c = [500, 500]
    for _ in range(100_000):
        # R-ATB-06: salta direto para o próximo tick em que alguém age
        t = min((1000 - a[i] + lados[i]["VEL"] - 1) // lados[i]["VEL"] for i in (0, 1))
        t = max(t, 0)
        for i in (0, 1):
            a[i] += t * lados[i]["VEL"]
        # R-ATB-05: maior saldo, depois maior VEL, depois menor slot
        fila = sorted(
            (i for i in (0, 1) if a[i] >= 1000), key=lambda i: (-a[i], -lados[i]["VEL"], i)
        )
        for i in fila:
            while a[i] >= 1000:  # R-ATB-04: ação múltipla no mesmo tick
                a[i] -= 1000
                j = 1 - i
                atq, ac = ataque(lados[i])
                c[j] += taxa_acerto(ac, lados[j]["ESQ"])
                if c[j] >= 1000:
                    c[j] -= 1000
                    hpv[j] -= dano(atq, lados[j]["RES"])
                    if hpv[j] <= 0:
                        return i
    return 0


def parte3(rng, n):
    print("\n# Parte 3 — D-02: TTK (ações para derrubar, com esquivas) e vitória por raça")
    opcoes = [
        ("v0.1: dano PB*ATQ/(ATQ+RES), HP 20+10*VIT", lambda niv: (dano_v01, hp_v01, None)),
        ("(1) quadrático D=1, HP 10+10*VIT", lambda niv: (dano_quadratico, hp_base10, None)),
        (
            "(2) PoderBase 10+5*(nível-1), HP 20+10*VIT",
            lambda niv: (dano_tier_por_nivel(niv), hp_v01, None),
        ),
        (
            "(4) base por nível: X_ef = 3*nível + X (8 atributos);"
            " PB 10+5*(nível-1); HP 10+2*VIT_ef",
            lambda niv: (dano_tier_por_nivel(niv), hp_base_nivel, base_por_nivel(niv)),
        ),
    ]
    racas = list(RACAS)
    for nome, fabrica in opcoes:
        print(f"\n## {nome}")
        for nivel in (1, 10, 50, 100):
            dano, hp_f, transforma = fabrica(nivel)

            def hp(v, nv=nivel, h=hp_f):
                return h(v, nv)

            fichas = {r: [ficha(rng, r, nivel) for _ in range(n)] for r in racas}
            if transforma:
                fichas = {r: [transforma(f) for f in fs] for r, fs in fichas.items()}
            ttk = {}
            for ra in racas:
                for rd in racas:
                    xs = [
                        acoes_para_derrubar(fichas[ra][k], fichas[rd][k], dano, hp)
                        for k in range(n)
                    ]
                    ttk[(ra, rd)] = st.mean(xs)
            vitorias = {r: 0 for r in racas}
            jogos = {r: 0 for r in racas}
            for ra in racas:
                for rb in racas:
                    if ra == rb:
                        continue
                    for k in range(n):
                        v = duelo(fichas[ra][k], fichas[rb][(k + 1) % n], dano, hp)
                        vencedor = ra if v == 0 else rb
                        vitorias[vencedor] += 1
                        jogos[ra] += 1
                        jogos[rb] += 1
            taxas = {r: 100 * vitorias[r] / jogos[r] for r in racas}
            tt = list(ttk.values())
            txt = " ".join(f"{r[:4]} {taxas[r]:4.1f}%" for r in racas)
            dif = max(taxas.values()) - min(taxas.values())
            print(
                f"  nível {nivel:3d}: TTK mín {min(tt):5.1f} média {st.mean(tt):5.1f}"
                f" máx {max(tt):5.1f} | vitória: {txt} | diferença {dif:4.1f} p.p."
            )


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, default=5000, help="vidas por cenário na parte 1")
    ap.add_argument("--seed", type=int, default=42)
    ap.add_argument("--parte", type=int, choices=(1, 2, 3))
    a = ap.parse_args()
    rng = random.Random(a.seed)
    print("# decisoes_lab — opções das decisões pendentes do GDD v0.2 (valores MOCK)")
    if a.parte in (None, 1):
        parte1(rng, a.n)
    if a.parte in (None, 2):
        parte2(rng, 2000)
    if a.parte in (None, 3):
        parte3(rng, 200)


if __name__ == "__main__":
    main()
