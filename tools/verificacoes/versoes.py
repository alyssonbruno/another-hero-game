"""As versões fixadas das ferramentas do jogo ficam na linha aceita.

Uso:
    uv run python tools/verificar.py --so versoes

O que confere: para cada ferramenta da pilha do jogo, a versão fixada em cada lugar
em que ela mora pertence à linha aceita, declarada em `linhas_de_versao`, em
[tool.modelo] do pyproject.toml (ADR 0016). Cada item da lista é `ferramenta=linha`:

    linhas_de_versao = ["go=1.27", "godot=4.7", "postgres=18"]

Uma versão pertence à linha quando é igual a ela ou começa por ela seguida de ponto:
`1.27.5` está na linha `1.27`, e `1.28.0` não está. `18.7` está na linha `18`.

Onde cada ferramenta mora (`LUGARES`):

- go: as diretivas `go` e `toolchain` de server/go.mod;
- godot: `GODOT_VERSAO` de .github/workflows/deploy.yml, que vem com o `GODOT_SHA512`
  do arquivo baixado, e o número de versão em `config/features` de client/project.godot;
- postgres: a etiqueta da imagem `postgres` em compose.yaml.

Por que existe: o bot de atualização ignora versão maior nas atualizações de rotina,
mas um PR de segurança ou uma edição à mão ainda pode trocar a linha. Trocar de linha
é decisão da pessoa responsável: muda-se `linhas_de_versao` junto, numa sessão.

Reprova também: o lugar que falta ou não traz a versão, a ferramenta sem linha
declarada quando o arquivo dela existe, e a linha declarada para uma ferramenta que
esta verificação não conhece. Sem `linhas_de_versao` e sem nenhum dos arquivos, não
há nada a conferir.

Exceções em tools/excecoes/versoes.txt, com a chave `ferramenta:arquivo`.
"""

from __future__ import annotations

import re
from collections.abc import Callable

from tools.comum import REPROVOU, Achado, Contexto, ErroDeUso, lista_de_textos

NOME = "versoes"
DESCRICAO = "as versões fixadas de Go, Godot e PostgreSQL ficam na linha de `linhas_de_versao`"

CHAVE = "linhas_de_versao"
CONSERTO_LINHA = (
    "volte a versão para a linha aceita; trocar de linha é decisão da pessoa responsável, que muda "
    f"`{CHAVE}` no pyproject.toml na mesma sessão (ADR 0016)"
)

_RE_GO = re.compile(r"^go\s+(\S+)\s*$", re.MULTILINE)
_RE_TOOLCHAIN = re.compile(r"^toolchain\s+go(\S+)\s*$", re.MULTILINE)
_RE_GODOT_VERSAO = re.compile(r"^\s*GODOT_VERSAO:\s*[\"']?([0-9][0-9.]*)[\"']?\s*$", re.MULTILINE)
_RE_GODOT_SHA = re.compile(r"^\s*GODOT_SHA512:\s*[\"']?([0-9a-f]{128})[\"']?\s*$", re.MULTILINE)
_RE_FEATURES = re.compile(r"^config/features=PackedStringArray\(([^)]*)\)\s*$", re.MULTILINE)
_RE_NUMERO = re.compile(r"\"([0-9]+(?:\.[0-9]+)*)\"")
_RE_POSTGRES = re.compile(r"^\s*image:\s*[\"']?(?:\S+/)?postgres:([0-9][^\s\"'@-]*)", re.MULTILINE)

Extrator = Callable[[str], list[tuple[str, str]]]


def _go(texto: str) -> list[tuple[str, str]]:
    achados = [("diretiva `go`", m.group(1)) for m in _RE_GO.finditer(texto)]
    achados += [("diretiva `toolchain`", m.group(1)) for m in _RE_TOOLCHAIN.finditer(texto)]
    return achados


def _godot_fluxo(texto: str) -> list[tuple[str, str]]:
    versoes = [("`GODOT_VERSAO`", m.group(1)) for m in _RE_GODOT_VERSAO.finditer(texto)]
    if versoes and not _RE_GODOT_SHA.search(texto):
        # Sem o resumo do arquivo, o motor baixado não é conferido.
        versoes.append(("`GODOT_SHA512` (128 dígitos hexadecimais)", ""))
    return versoes


def _godot_projeto(texto: str) -> list[tuple[str, str]]:
    achados = []
    for m in _RE_FEATURES.finditer(texto):
        numeros = _RE_NUMERO.findall(m.group(1))
        achados.append(("`config/features`", numeros[0] if numeros else ""))
    return achados


def _postgres(texto: str) -> list[tuple[str, str]]:
    return [("etiqueta da imagem `postgres`", m.group(1)) for m in _RE_POSTGRES.finditer(texto)]


# ferramenta -> [(arquivo, extrator)]
LUGARES: dict[str, list[tuple[str, Extrator]]] = {
    "go": [("server/go.mod", _go)],
    "godot": [
        (".github/workflows/deploy.yml", _godot_fluxo),
        ("client/project.godot", _godot_projeto),
    ],
    "postgres": [("compose.yaml", _postgres)],
}


def na_linha(versao: str, linha: str) -> bool:
    """`versao` é a própria linha ou começa por ela seguida de ponto."""
    return bool(versao) and (versao == linha or versao.startswith(linha + "."))


def ler_linhas(config: dict[str, object]) -> tuple[dict[str, str], list[str]]:
    """Devolve (ferramenta -> linha, itens mal escritos)."""
    linhas: dict[str, str] = {}
    ruins: list[str] = []
    for item in lista_de_textos(config, CHAVE):
        ferramenta, sinal, linha = (parte.strip() for parte in item.partition("="))
        if not sinal or not ferramenta or not re.fullmatch(r"[0-9]+(?:\.[0-9]+)*", linha):
            ruins.append(item)
        else:
            linhas[ferramenta] = linha
    return linhas, ruins


def _achado(arquivo: str, mensagem: str, conserto: str = CONSERTO_LINHA) -> Achado:
    return Achado(
        nivel=REPROVOU, verificacao=NOME, arquivo=arquivo, mensagem=mensagem, conserto=conserto
    )


def verificar(ctx: Contexto) -> list[Achado]:
    try:
        linhas, ruins = ler_linhas(ctx.config)
    except ErroDeUso as erro:
        return [_achado("pyproject.toml", str(erro), f"escreva `{CHAVE}` como lista de textos")]
    excecoes = ctx.excecoes(NOME)
    achados = [
        _achado(
            "pyproject.toml",
            f"item `{item}` de `{CHAVE}` fora do formato `ferramenta=linha` (ex.: `go=1.27`)",
            f"corrija o item em `{CHAVE}`, em [tool.modelo] do pyproject.toml",
        )
        for item in ruins
    ]
    for ferramenta in sorted(set(linhas) - set(LUGARES)):
        achados.append(
            _achado(
                "pyproject.toml",
                f"`{CHAVE}` traz `{ferramenta}`, que esta verificação não sabe onde mora "
                f"(conhece: {', '.join(sorted(LUGARES))})",
                "tire o item ou ensine o lugar da ferramenta em tools/verificacoes/versoes.py",
            )
        )
    for ferramenta, lugares in LUGARES.items():
        linha = linhas.get(ferramenta)
        for arquivo, extrair in lugares:
            if f"{ferramenta}:{arquivo}" in excecoes:
                continue
            texto = ctx.texto(arquivo)
            if texto is None:
                if linha is not None:
                    achados.append(
                        _achado(
                            arquivo,
                            f"a linha `{ferramenta}={linha}` está declarada, mas {arquivo} "
                            "não existe",
                            f"recupere {arquivo} ou tire `{ferramenta}` de `{CHAVE}`",
                        )
                    )
                continue
            if linha is None:
                achados.append(
                    _achado(
                        arquivo,
                        f"{arquivo} fixa a versão de `{ferramenta}`, mas `{CHAVE}` não declara a "
                        "linha aceita",
                        f'acrescente `"{ferramenta}=<linha>"` a `{CHAVE}`, no pyproject.toml',
                    )
                )
                continue
            versoes = extrair(texto)
            if not versoes:
                achados.append(
                    _achado(
                        arquivo,
                        f"{arquivo} não traz a versão de `{ferramenta}` no formato esperado",
                        "veja em tools/verificacoes/versoes.py o formato de cada lugar",
                    )
                )
            for onde, versao in versoes:
                if not versao:
                    achados.append(_achado(arquivo, f"{arquivo}: falta {onde}", "veja a ADR 0016"))
                elif not na_linha(versao, linha):
                    achados.append(
                        _achado(
                            arquivo,
                            f"{arquivo}: {onde} é `{versao}`, fora da linha aceita "
                            f"`{ferramenta}={linha}`",
                        )
                    )
    return achados
