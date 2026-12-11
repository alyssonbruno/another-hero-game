"""Testes dos arquivos de .github/: os dois fluxos (o leve, dos PRs, e o pesado, do
deploy), a atualização automática de dependências e o modelo de PR.

Os arquivos são conferidos por leitura. Os invariantes daqui são os que protegem
o repositório: permissão só de leitura, ações fixadas por hash e nada que venha
de fora escrito dentro de um comando. A divisão entre o leve e o pesado segue a
ADR 0015, e as versões fixadas, a ADR 0016.
"""

from __future__ import annotations

import re
import tomllib
from pathlib import Path

import pytest
from conftest import RAIZ

from tools import verificar
from tools.comum import PASTA_SESSOES, configuracao

yaml = pytest.importorskip("yaml", reason="o PyYAML lê os arquivos de .github/ nestes testes")

FLUXO = RAIZ / ".github" / "workflows" / "verificar.yml"
DEPLOY = RAIZ / ".github" / "workflows" / "deploy.yml"
FLUXOS = {"verificar": FLUXO, "deploy": DEPLOY}
ATUALIZACOES = RAIZ / ".github" / "dependabot.yml"
MODELO_DE_PR = RAIZ / ".github" / "pull_request_template.md"
SISTEMAS = ["ubuntu-latest", "windows-latest", "macos-latest"]
VERIFICACOES_SEM_INSTALAR = "adrs,sessoes,indices,skills,links,estrutura,instrucoes,formato,versoes"
# O que executa o produto ou a suíte de testes é pesado e não roda no PR (ADR 0015).
COMANDOS_PESADOS = re.compile(r"\bpytest\b|\bgo test\b|\bgodot\b|GODOT_", re.IGNORECASE)


def _ler(arquivo: Path) -> dict:
    dados = yaml.safe_load(arquivo.read_text(encoding="utf-8"))
    if isinstance(dados, dict) and (True in dados or "on" in dados):
        # No YAML 1.1, a chave `on` vira o booleano True.
        dados["gatilhos"] = dados.pop(True) if True in dados else dados.pop("on")
    return dados


@pytest.fixture(scope="module")
def fluxo() -> dict:
    return _ler(FLUXO)


@pytest.fixture(scope="module")
def deploy() -> dict:
    return _ler(DEPLOY)


@pytest.fixture(scope="module", params=sorted(FLUXOS))
def qualquer(request: pytest.FixtureRequest) -> tuple[Path, dict]:
    arquivo = FLUXOS[request.param]
    return arquivo, _ler(arquivo)


def _passos(trabalho: dict) -> list[dict]:
    return trabalho["steps"]


def _comandos(trabalho: dict) -> list[str]:
    return [passo["run"].strip() for passo in _passos(trabalho) if "run" in passo]


def _todos_os_passos(dados: dict) -> list[tuple[str, dict]]:
    return [(nome, passo) for nome, t in dados["jobs"].items() for passo in _passos(t)]


# --------------------------------------------------------------------------
# Os dois fluxos: as regras de segurança
# --------------------------------------------------------------------------


def test_a_permissao_e_so_de_leitura(qualquer: tuple[Path, dict]) -> None:
    _, dados = qualquer
    assert dados["permissions"] == {"contents": "read"}
    for nome, trabalho in dados["jobs"].items():
        assert "permissions" not in trabalho, f"o trabalho {nome} não pode ampliar a permissão"


def test_o_shell_padrao_e_o_bash(qualquer: tuple[Path, dict]) -> None:
    _, dados = qualquer
    assert dados["defaults"] == {"run": {"shell": "bash"}}


def test_todo_trabalho_tem_tempo_maximo(qualquer: tuple[Path, dict]) -> None:
    _, dados = qualquer
    for nome, trabalho in dados["jobs"].items():
        assert isinstance(trabalho.get("timeout-minutes"), int), f"{nome} sem timeout-minutes"


def test_toda_acao_e_fixada_por_hash_com_a_versao_no_comentario(
    qualquer: tuple[Path, dict],
) -> None:
    arquivo, dados = qualquer
    usadas = [passo["uses"] for _, passo in _todos_os_passos(dados) if "uses" in passo]
    assert usadas, "o fluxo devia baixar o repositório com uma ação"
    for acao in usadas:
        assert re.fullmatch(r"[\w.-]+/[\w./-]+@[0-9a-f]{40}", acao), f"{acao}: fixe pelo hash"
    linhas = [
        linha.strip()
        for linha in arquivo.read_text(encoding="utf-8").split("\n")
        if linha.strip().startswith("uses:")
    ]
    assert len(linhas) == len(usadas)
    for linha in linhas:
        assert re.search(r"@[0-9a-f]{40}  # v\d+(\.\d+)*$", linha), f"falta a versão: {linha}"


def test_cada_acao_tem_um_hash_so_nos_dois_fluxos() -> None:
    """A mesma ação, fixada em hashes diferentes, é atualização feita pela metade."""
    hashes: dict[str, set[str]] = {}
    for arquivo in FLUXOS.values():
        for _, passo in _todos_os_passos(_ler(arquivo)):
            if "uses" in passo:
                acao, _, commit = passo["uses"].partition("@")
                hashes.setdefault(acao, set()).add(commit)
    for acao, commits in hashes.items():
        assert len(commits) == 1, f"{acao} aparece com hashes diferentes: {sorted(commits)}"


def test_o_repositorio_e_baixado_sem_guardar_a_credencial(qualquer: tuple[Path, dict]) -> None:
    _, dados = qualquer
    baixar = [
        p for _, p in _todos_os_passos(dados) if p.get("uses", "").startswith("actions/checkout@")
    ]
    assert len(baixar) == len(dados["jobs"]) - 1, "cada trabalho, menos o resumo, baixa o código"
    for passo in baixar:
        assert passo["with"]["persist-credentials"] is False
        assert passo["with"]["fetch-depth"] == 0, "as verificações com --base pedem o histórico"


def test_nenhuma_expressao_dentro_de_um_comando(qualquer: tuple[Path, dict]) -> None:
    """O que vem de fora (nome de ramo, título do PR) entra por variável de ambiente."""
    _, dados = qualquer
    for nome, passo in _todos_os_passos(dados):
        assert "${{" not in passo.get("run", ""), (
            f"o trabalho {nome} tem uma expressão dentro de `run:` ({passo.get('name')}). "
            "Passe o valor por `env:` e use a variável no comando."
        )


def test_nenhum_segredo_e_usado(qualquer: tuple[Path, dict]) -> None:
    arquivo, _ = qualquer
    assert "secrets." not in arquivo.read_text(encoding="utf-8")


def test_o_resumo_espera_os_outros_trabalhos_e_roda_sempre(qualquer: tuple[Path, dict]) -> None:
    _, dados = qualquer
    (resumo,) = [n for n, t in dados["jobs"].items() if t.get("if") == "${{ always() }}"]
    trabalho = dados["jobs"][resumo]
    outros = sorted(set(dados["jobs"]) - {resumo})
    assert sorted(trabalho["needs"]) == outros
    (passo,) = _passos(trabalho)
    assert passo["env"] == {"RESULTADOS": "${{ join(needs.*.result, ' ') }}"}
    assert '!= "success"' in passo["run"] and "exit 1" in passo["run"]


def test_a_versao_do_uv_e_a_mesma_nos_dois_fluxos_e_mora_num_lugar_so() -> None:
    versoes = set()
    for arquivo in FLUXOS.values():
        versao = _ler(arquivo)["env"]["UV_VERSAO"]
        assert isinstance(versao, str) and re.fullmatch(r"\d+\.\d+\.\d+", versao)
        assert arquivo.read_text(encoding="utf-8").count(versao) == 1, (
            f"em {arquivo.name}, a versão do uv só aparece em UV_VERSAO"
        )
        versoes.add(versao)
    assert len(versoes) == 1, f"UV_VERSAO difere entre os fluxos: {sorted(versoes)}"


def test_a_versao_do_uv_atende_ao_pyproject(fluxo: dict) -> None:
    exigida = tomllib.loads((RAIZ / "pyproject.toml").read_text(encoding="utf-8"))["tool"]["uv"]
    achou = re.fullmatch(r">=\s*(\d+(?:\.\d+)*)", exigida["required-version"])
    if not achou:
        pytest.skip(f"`required-version` não é um mínimo simples: {exigida['required-version']}")
    minimo = tuple(int(parte) for parte in achou.group(1).split("."))
    usada = tuple(int(parte) for parte in fluxo["env"]["UV_VERSAO"].split("."))
    assert usada >= minimo, "o uv do fluxo é mais velho que o `required-version` do pyproject.toml"


# --------------------------------------------------------------------------
# O fluxo leve, dos PRs
# --------------------------------------------------------------------------


def test_o_leve_roda_em_pr_em_envio_para_o_ramo_principal_e_a_mao(fluxo: dict) -> None:
    gatilhos = fluxo["gatilhos"]
    assert set(gatilhos) == {"pull_request", "push", "workflow_dispatch"}
    protegidos = configuracao(RAIZ)["ramos_protegidos"]
    assert gatilhos["push"] == {"branches": protegidos}, (
        "os ramos de `on.push.branches`, em .github/workflows/verificar.yml, têm de ser os de "
        f"`ramos_protegidos`, no pyproject.toml ({protegidos}). Quem mudou `ramos_protegidos` "
        "muda também o `branches:` do fluxo e a regra do servidor "
        "(docs/processo/proteger-o-ramo-principal.md)"
    )


def test_no_leve_um_envio_novo_cancela_a_execucao_anterior(fluxo: dict) -> None:
    assert fluxo["concurrency"]["cancel-in-progress"] is True
    assert "github.ref" in fluxo["concurrency"]["group"]


def test_o_leve_tem_os_trabalhos_da_adr_0015_e_so_em_linux(fluxo: dict) -> None:
    assert set(fluxo["jobs"]) == {"estrutura", "go", "gdscript", "sem-uv", "portao"}
    for nome, trabalho in fluxo["jobs"].items():
        assert trabalho["runs-on"] == "ubuntu-latest", f"{nome}: o fluxo leve roda só em Linux"
        assert "strategy" not in trabalho, f"{nome}: matriz de sistemas é verificação pesada"


def test_o_leve_nao_executa_testes_nem_o_motor(fluxo: dict) -> None:
    for nome, passo in _todos_os_passos(fluxo):
        comando = passo.get("run", "")
        assert not COMANDOS_PESADOS.search(comando), (
            f"o trabalho {nome} roda `{comando}`, que é verificação pesada: ela mora em "
            ".github/workflows/deploy.yml (ADR 0015)"
        )


def test_os_passos_da_estrutura(fluxo: dict) -> None:
    assert _comandos(fluxo["jobs"]["estrutura"]) == [
        'pipx install "uv==${UV_VERSAO}"',
        "uv sync --locked --all-groups",
        "uv run ruff check .",
        "uv run ruff format --check .",
        'uv run python tools/verificar.py --base "origin/${BASE}"',
        "uv run python tools/verificar.py",
    ]


def test_a_base_do_pr_entra_por_variavel_e_so_em_pr(fluxo: dict) -> None:
    passos = {p["run"].strip(): p for p in _passos(fluxo["jobs"]["estrutura"]) if "run" in p}
    com_base = passos['uv run python tools/verificar.py --base "origin/${BASE}"']
    assert com_base["env"] == {"BASE": "${{ github.base_ref }}"}
    assert "github.event_name == 'pull_request'" in com_base["if"]
    sem_base = passos["uv run python tools/verificar.py"]
    assert "github.event_name != 'pull_request'" in sem_base["if"]


def test_o_go_vem_do_go_mod_e_passa_por_gofmt_vet_e_build(fluxo: dict) -> None:
    trabalho = fluxo["jobs"]["go"]
    (instalar,) = [
        p for p in _passos(trabalho) if p.get("uses", "").startswith("actions/setup-go@")
    ]
    assert instalar["with"]["go-version-file"] == "server/go.mod"
    comandos = _comandos(trabalho)
    assert any("gofmt -l ." in comando for comando in comandos)
    assert "go vet ./..." in comandos and "go build ./..." in comandos
    assert trabalho["defaults"]["run"]["working-directory"] == "server"


def test_o_gdscript_passa_por_gdformat_e_gdlint(fluxo: dict) -> None:
    comandos = _comandos(fluxo["jobs"]["gdscript"])
    assert "uv run gdformat --check client" in comandos
    assert "uv run gdlint client" in comandos


@pytest.mark.parametrize("trabalho", ["estrutura", "go", "gdscript", "sem-uv"])
def test_cada_conferencia_roda_mesmo_que_a_anterior_falhe(fluxo: dict, trabalho: str) -> None:
    conferencias = [
        passo
        for passo in _passos(fluxo["jobs"][trabalho])
        if re.search(r"ruff|verificar\.py|go (vet|build)|gdlint|ganchos", passo.get("run", ""))
    ]
    assert conferencias
    for passo in conferencias:
        assert "!cancelled()" in passo.get("if", ""), f"{passo['name']}: falta `!cancelled()`"


def test_o_processo_sem_o_uv_so_usa_o_python(fluxo: dict) -> None:
    trabalho = fluxo["jobs"]["sem-uv"]
    for comando in _comandos(trabalho):
        assert not re.search(r"\buv\b", comando), f"o trabalho sem-uv chama o uv: {comando}"
        assert "pipx" not in comando and "pip install" not in comando
    assert _comandos(trabalho) == [
        "python3 tools/indices.py --conferir",
        f"python3 tools/verificar.py --so {VERIFICACOES_SEM_INSTALAR}",
        "python3 tools/ganchos.py instalar\npython3 tools/ganchos.py instalar --conferir",
    ]


def test_as_verificacoes_do_trabalho_sem_o_uv_existem() -> None:
    existentes = {modulo.NOME for modulo in verificar.modulos()}
    faltam = sorted(set(VERIFICACOES_SEM_INSTALAR.split(",")) - existentes)
    assert not faltam, f"o fluxo pede verificações que não existem: {', '.join(faltam)}"


def test_o_documento_da_regra_do_servidor_cita_o_nome_do_portao(fluxo: dict) -> None:
    """A pessoa marca esse resultado como obrigatório: o nome tem de ser o do fluxo."""
    documento = RAIZ / "docs" / "processo" / "proteger-o-ramo-principal.md"
    nome = fluxo["jobs"]["portao"]["name"]
    assert f"`{nome}`" in documento.read_text(encoding="utf-8")


# --------------------------------------------------------------------------
# O fluxo pesado, do deploy
# --------------------------------------------------------------------------


def test_o_deploy_roda_a_mao_e_em_etiqueta_de_versao(deploy: dict) -> None:
    assert deploy["gatilhos"] == {"workflow_dispatch": None, "push": {"tags": ["v*"]}}


def test_um_deploy_em_andamento_nao_e_cancelado(deploy: dict) -> None:
    assert deploy["concurrency"]["cancel-in-progress"] is False


def test_o_deploy_tem_os_trabalhos_da_adr_0015(deploy: dict) -> None:
    assert set(deploy["jobs"]) == {"testes", "sem-uv", "servidor", "cliente", "liberar"}


def test_os_testes_das_ferramentas_cobrem_os_tres_sistemas(deploy: dict) -> None:
    trabalho = deploy["jobs"]["testes"]
    assert trabalho["strategy"]["fail-fast"] is False
    (sistemas,) = trabalho["strategy"]["matrix"].values()
    assert sistemas == SISTEMAS
    assert "matrix." in trabalho["runs-on"]
    assert _comandos(trabalho) == [
        'pipx install "uv==${UV_VERSAO}"',
        "uv sync --locked --all-groups",
        "uv run pytest",
        "uv run python tools/verificar.py",
    ]


def test_os_testes_sem_o_uv_instalam_pelo_pip(deploy: dict) -> None:
    trabalho = deploy["jobs"]["sem-uv"]
    assert trabalho["runs-on"] == "ubuntu-latest"
    comandos = _comandos(trabalho)
    for comando in comandos:
        assert not re.search(r"\buv\b", comando), f"o trabalho sem-uv chama o uv: {comando}"
        assert "pipx" not in comando
    assert comandos == [
        "python3 -m venv .venv\n.venv/bin/python -m pip install -r requirements-dev.txt",
        ".venv/bin/python -m ruff check .",
        ".venv/bin/python -m ruff format --check .",
        ".venv/bin/python -m pytest",
        ".venv/bin/python tools/verificar.py",
    ]
    assert (RAIZ / "requirements-dev.txt").is_file()


def test_o_servidor_roda_os_testes_com_o_detector_de_corrida(deploy: dict) -> None:
    trabalho = deploy["jobs"]["servidor"]
    (instalar,) = [
        p for p in _passos(trabalho) if p.get("uses", "").startswith("actions/setup-go@")
    ]
    assert instalar["with"]["go-version-file"] == "server/go.mod"
    assert _comandos(trabalho) == ["go test -race -count=1 ./..."]


def test_o_godot_so_roda_depois_de_conferido_pelo_sha512(deploy: dict) -> None:
    assert re.fullmatch(r"\d+\.\d+(\.\d+)?", deploy["env"]["GODOT_VERSAO"])
    assert re.fullmatch(r"[0-9a-f]{128}", deploy["env"]["GODOT_SHA512"])
    baixar, importar, testar = _comandos(deploy["jobs"]["cliente"])
    linhas = baixar.split("\n")
    conferir = next(i for i, linha in enumerate(linhas) if "sha512sum --check --strict" in linha)
    descompactar = next(i for i, linha in enumerate(linhas) if linha.startswith("unzip"))
    assert conferir < descompactar, "o arquivo só se abre depois de conferido"
    assert "--headless" in importar and "--import" in importar
    assert "--headless" in testar and "res://testes/executar_testes.gd" in testar


# --------------------------------------------------------------------------
# Atualização automática de dependências e modelo de PR
# --------------------------------------------------------------------------


def test_as_dependencias_sao_atualizadas_por_semana_em_grupo_e_sem_versao_maior() -> None:
    dados = _ler(ATUALIZACOES)
    assert dados["version"] == 2
    por_ecossistema = {item["package-ecosystem"]: item for item in dados["updates"]}
    assert set(por_ecossistema) == {"uv", "github-actions", "gomod", "docker-compose"}
    diretorios = {"uv": "/", "github-actions": "/", "gomod": "/server", "docker-compose": "/"}
    tipos = configuracao(RAIZ)["tipos_de_commit"]
    for nome, item in por_ecossistema.items():
        assert item["directory"] == diretorios[nome]
        assert item["schedule"] == {"interval": "weekly"}
        assert item["groups"], f"{nome}: as atualizações saem agrupadas num PR"
        assert {"dependency-name": "*", "update-types": ["version-update:semver-major"]} in item[
            "ignore"
        ], f"{nome}: versão maior não sobe pelo bot (ADR 0016)"
        prefixo = item["commit-message"]["prefix"]
        assert prefixo in tipos, (
            f"o `prefix` de `{nome}`, em .github/dependabot.yml, é `{prefixo}`, que não está em "
            f"`tipos_de_commit`, no pyproject.toml ({', '.join(tipos)}). Quem tirou o tipo da "
            "lista troca também o `prefix` por um tipo que ficou, ou devolve o tipo à lista"
        )


def test_o_modelo_de_pr_tem_as_secoes_e_as_instrucoes_em_comentario() -> None:
    texto = MODELO_DE_PR.read_text(encoding="utf-8")
    titulos = re.findall(r"^## (.+)$", texto, flags=re.MULTILINE)
    assert titulos == [
        "Objetivo",
        "O que foi feito",
        "O que ficou de fora",
        "Decisões",
        "Como verificar",
        "Log da sessão",
    ]
    assert not re.search(r"^# ", texto, flags=re.MULTILINE), "o título do PR já é o título"
    assert texto.count("<!--") == texto.count("-->") >= len(titulos)
    assert "**Verificado pela sessão**" in texto and "**Não verificado**" in texto
    assert PASTA_SESSOES in texto, "o modelo diz onde fica o log da sessão"
    for linha in texto.split("\n"):
        assert len(linha) <= 100, f"linha com mais de 100 colunas: {linha[:40]}..."
