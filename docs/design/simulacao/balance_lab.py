#!/usr/bin/env python3
"""
balance_lab.py — Laboratório de balanceamento (valores MOCK da Seção 8 do GDD, versões 0.1 e 0.2)

Objetivo didático: mostrar como verificar, por simulação de Monte Carlo, se as
regras escritas no GDD produzem o comportamento que o designer imagina.

O que é simulado (por personagem, do Nível 1 até a morte):
  * VIT no Nível 1 (piso 1, teto racial) e ganhos de VIT a cada Level Up (0..teto),
    ponderados pela Maestria (Seção 8.5) quando VIT é atributo-chave da profissão.
  * Marco da velhice: VIT_nivel10 * 10.
  * Cotas de filhos: 1 a cada 5 níveis, de 10 até antes da velhice.
  * Evolução da Sorte (tabela da Seção 8.4).
  * Teste de morte por velhice: P = 1 - VIT/100, a cada Level Up APÓS o marco.
  * Ordem em cada Level Up (Seção 2.3): ganhos -> Sorte -> teste de morte.

Uso, da raiz do repositório:
    uv run python docs/design/simulacao/balance_lab.py [--n 20000] [--seed 42]
Sem dependências externas.
"""

import argparse
import random
import statistics as st

# Tetos de VIT por raça (Seção 4.2)
VIT_CAP = {"Silvanos": 1, "Serranos": 2, "Terranos": 2, "Fluvianos": 1}

# Probabilidade de subir a Sorte, indexada pelo decil atual (1 = 0.10 ... 8 = 0.80)
LUCK_UP = {1: 0.50, 2: 0.25, 3: 0.125, 4: 0.06, 5: 0.03, 6: 0.01, 7: 0.005, 8: 0.001}

MAX_LEVEL = 5000  # trava de segurança da simulação


def roll_gain(rng, cap, mastery, key_attr):
    """Sorteio de ganho 0..cap com pesos da Seção 8.5."""
    if not key_attr or mastery == 0:
        return rng.randint(0, cap)
    weights = [1 - 0.8 * mastery] + [1 + k * mastery for k in range(1, cap + 1)]
    return rng.choices(range(cap + 1), weights=weights)[0]


def simulate_life(rng, cap, mastery, vit_is_key):
    vit = rng.randint(1, cap)  # Nível 1, piso 1
    luck = 1  # decil: 1 = 0.10
    old_age = None
    quotas = 0
    level = 1
    while level < MAX_LEVEL:
        level += 1
        vit += roll_gain(rng, cap, mastery, vit_is_key)
        if luck < 9 and rng.random() < LUCK_UP[luck]:
            luck += 1
        if level == 10:
            old_age = vit * 10
        if old_age is not None and level % 5 == 0 and level < old_age:
            quotas += 1  # (sem aplicar o teto de 3 acumuladas: supõe uso imediato)
        if old_age is not None and level > old_age:
            p_death = max(0.0, 1 - vit / 100)
            if p_death == 0.0:
                # VIT >= 100 e VIT nunca diminui: o personagem nunca mais pode morrer.
                return dict(
                    death=None,
                    immortal_at=level,
                    old_age=old_age,
                    vit=vit,
                    luck=luck,
                    quotas=quotas,
                )
            if rng.random() < p_death:
                return dict(
                    death=level,
                    immortal_at=None,
                    old_age=old_age,
                    vit=vit,
                    luck=luck,
                    quotas=quotas,
                )
    return dict(
        death=None, immortal_at=MAX_LEVEL, old_age=old_age, vit=vit, luck=luck, quotas=quotas
    )


def pct(xs, p):
    xs = sorted(xs)
    return xs[min(len(xs) - 1, int(p * len(xs)))]


def report(label, lives):
    n = len(lives)
    mortal = [x for x in lives if x["death"] is not None]
    immortal = [x for x in lives if x["death"] is None]
    o = [x["old_age"] for x in lives]
    q = [x["quotas"] for x in lives]
    print(f"\n## {label}  (n={n})")
    print(f"  Velhice (nível):  média {st.mean(o):6.1f} | mín {min(o)} | máx {max(o)}")
    linha = f"  IMORTAIS (VIT >= 100 após a velhice): {pct_de(immortal, n):.2f}%"
    if immortal:
        media = st.mean(x["immortal_at"] for x in immortal)
        linha += f" | tornam-se imortais no nível médio {media:.1f}"
    print(linha)
    if mortal:
        d = [x["death"] for x in mortal]
        print(
            f"  Morte dos mortais (nível): média {st.mean(d):6.1f}"
            f" | mediana {st.median(d):.0f} | p90 {pct(d, 0.9)} | máx {max(d)}"
        )
        vividos = st.mean(x["death"] - x["old_age"] for x in mortal)
        print(f"  Níveis vividos após a velhice (mortais): média {vividos:.2f}")
        lk = [x["luck"] for x in mortal]
        print(
            f"  Sorte na morte (mortais): média {st.mean(lk) / 10:.2f}"
            f" | >=0.50: {pct_de([x for x in lk if x >= 5], len(lk)):.2f}%"
            f" | >=0.80: {pct_de([x for x in lk if x >= 8], len(lk)):.3f}%"
            f" | =0.90: {pct_de([x for x in lk if x >= 9], len(lk)):.3f}%"
        )
    if immortal:
        lk = [x["luck"] for x in immortal]
        print(
            f"  Sorte ao virar imortal: média {st.mean(lk) / 10:.2f}"
            " (a partir daí sobe sem limite de tempo até 0.90)"
        )
    print(
        f"  Cotas de filhos na vida: média {st.mean(q):.2f}"
        f" | 0 cotas: {pct_de([x for x in q if x == 0], n):.2f}%"
    )


def pct_de(itens, total):
    """Porcentagem de `itens` em `total`."""
    return 100 * len(itens) / total


def ttk_table(rng, n=4000):
    """Golpes necessários para derrubar um alvo de mesmo nível com ataque básico (PoderBase=10),
    supondo FOR = RES (mitigação de 50%) -> 5 de dano por golpe, sem esquivas."""
    print("\n## Tempo para matar (TTK) — ataque básico PoderBase=10, FOR=RES (5 de dano/golpe)")
    print("  Nível | VIT média (teto 1) | HP | golpes | VIT média (teto 2) | HP | golpes")
    for lvl in (1, 10, 25, 50, 100, 200):
        row = []
        for cap in (1, 2):
            vits = []
            for _ in range(n):
                v = rng.randint(1, cap) + sum(rng.randint(0, cap) for _ in range(lvl - 1))
                vits.append(v)
            mv = st.mean(vits)
            hp = 20 + mv * 10
            row.append((mv, hp, hp / 5))
        print(
            f"  {lvl:5d} | {row[0][0]:18.1f} | {row[0][1]:5.0f} | {row[0][2]:6.0f} | "
            f"{row[1][0]:18.1f} | {row[1][1]:5.0f} | {row[1][2]:6.0f}"
        )


def float_trap():
    print("\n## Armadilha de ponto flutuante no teste de Sorte  (1 - P) <= Sorte")
    for p, s in ((0.7, 0.3), (0.3, 0.7), (0.9, 0.1), (0.25, 0.75)):
        ok_float = (1 - p) <= s
        ok_int = (1000 - round(p * 1000)) <= round(s * 1000)
        print(
            f"  P={p:<4} Sorte={s:<4} | float: {ok_float!s:5} (1-P = {1 - p!r})"
            f" | inteiro (milésimos): {ok_int}"
        )


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, default=20000)
    ap.add_argument("--seed", type=int, default=42)
    a = ap.parse_args()
    rng = random.Random(a.seed)

    scenarios = [
        ("Teto VIT 1 (Silvanos/Fluvianos), VIT fora do foco (M irrelevante)", 1, 0.0, False),
        ("Teto VIT 2 (Serranos/Terranos), VIT fora do foco", 2, 0.0, False),
        ("Teto VIT 1, profissão com VIT-chave (Soldado/Druida), Grão-Mestre M=1.0", 1, 1.0, True),
        ("Teto VIT 2, profissão com VIT-chave, Grão-Mestre M=1.0", 2, 1.0, True),
    ]
    print("# balance_lab — resultados com os valores MOCK do GDD v0.1")
    for label, cap, m, key in scenarios:
        lives = [simulate_life(rng, cap, m, key) for _ in range(a.n)]
        report(label, lives)

    ttk_table(rng)
    float_trap()


if __name__ == "__main__":
    main()
