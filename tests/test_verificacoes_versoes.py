"""Testes da verificação `versoes` (ADR 0016).

Cada caso monta, numa pasta temporária, os lugares em que as versões moram e confere
o que a verificação aprova e o que reprova. Um caso roda contra o repositório de
verdade, só para leitura.
"""

from __future__ import annotations

from pathlib import Path

import pytest

from tests.conftest import RAIZ, escrever
from tools import verificar
from tools.comum import REPROVOU, Achado, Contexto, configuracao
from tools.verificacoes import versoes

SHA = "a" * 128

GO_MOD = "module exemplo.test/servidor\n\ngo 1.27\n\ntoolchain go1.27.5\n"
DEPLOY = f'env:\n  GODOT_VERSAO: "4.7.2"\n  GODOT_SHA512: "{SHA}"\n'
PROJETO = (
    'config_version=5\n\n[application]\n\nconfig/features=PackedStringArray("4.7", "Mobile")\n'
)
COMPOSE = "services:\n  banco:\n    image: docker.io/library/postgres:18.7-alpine\n"
LINHAS = ["go=1.27", "godot=4.7", "postgres=18"]


def montar(raiz: Path, trocas: dict[str, str | None] | None = None) -> Path:
    """Escreve os quatro lugares; `trocas` muda o texto de um deles ou o tira (None)."""
    arquivos: dict[str, str | None] = {
        "server/go.mod": GO_MOD,
        ".github/workflows/deploy.yml": DEPLOY,
        "client/project.godot": PROJETO,
        "compose.yaml": COMPOSE,
    }
    arquivos.update(trocas or {})
    for caminho, texto in arquivos.items():
        if texto is not None:
            escrever(raiz, caminho, texto)
    return raiz


def rodar(raiz: Path, linhas: list[str] | str | None = None) -> list[Achado]:
    config = configuracao(raiz)
    config["linhas_de_versao"] = LINHAS if linhas is None else linhas
    achados = versoes.verificar(Contexto(raiz=raiz, config=config))
    for achado in achados:
        assert achado.nivel == REPROVOU
        assert achado.mensagem and achado.conserto
        assert achado.verificacao == "versoes"
    return achados


def mensagens(achados: list[Achado]) -> list[str]:
    return [f"{a.arquivo}: {a.mensagem}" for a in achados]


def test_o_modulo_segue_o_contrato() -> None:
    assert "versoes" in {modulo.NOME for modulo in verificar.modulos()}
    assert versoes.DESCRICAO and "\n" not in versoes.DESCRICAO


@pytest.mark.parametrize(
    ("versao", "linha", "esperado"),
    [
        ("1.27", "1.27", True),
        ("1.27.5", "1.27", True),
        ("1.270", "1.27", False),
        ("1.28.0", "1.27", False),
        ("18.7", "18", True),
        ("19.0", "18", False),
        ("", "18", False),
    ],
)
def test_na_linha(versao: str, linha: str, esperado: bool) -> None:
    assert versoes.na_linha(versao, linha) is esperado


def test_tudo_na_linha_passa(tmp_path: Path) -> None:
    assert rodar(montar(tmp_path)) == []


def test_sem_linhas_e_sem_arquivos_nao_ha_o_que_conferir(tmp_path: Path) -> None:
    assert rodar(tmp_path, linhas=[]) == []


def test_postgres_de_versao_maior_nova_reprova(tmp_path: Path) -> None:
    raiz = montar(tmp_path, {"compose.yaml": COMPOSE.replace("18.7", "19.0")})
    (achado,) = rodar(raiz)
    assert achado.arquivo == "compose.yaml"
    assert "`19.0`" in achado.mensagem and "postgres=18" in achado.mensagem


def test_go_de_linha_nova_reprova_nas_duas_diretivas(tmp_path: Path) -> None:
    raiz = montar(tmp_path, {"server/go.mod": GO_MOD.replace("1.27", "1.28")})
    achados = rodar(raiz)
    assert len(achados) == 2, mensagens(achados)
    assert all(a.arquivo == "server/go.mod" for a in achados)


def test_go_so_com_a_diretiva_go_passa(tmp_path: Path) -> None:
    raiz = montar(tmp_path, {"server/go.mod": "module m\n\ngo 1.27.3\n"})
    assert rodar(raiz) == []


def test_godot_do_fluxo_e_do_projeto_sao_conferidos_cada_um(tmp_path: Path) -> None:
    raiz = montar(tmp_path, {"client/project.godot": PROJETO.replace('"4.7"', '"4.8"')})
    (achado,) = rodar(raiz)
    assert achado.arquivo == "client/project.godot"
    raiz = montar(tmp_path / "b", {".github/workflows/deploy.yml": DEPLOY.replace("4.7.2", "4.8")})
    (achado,) = rodar(raiz)
    assert achado.arquivo == ".github/workflows/deploy.yml"


def test_godot_sem_o_sha512_reprova(tmp_path: Path) -> None:
    raiz = montar(tmp_path, {".github/workflows/deploy.yml": 'env:\n  GODOT_VERSAO: "4.7.2"\n'})
    (achado,) = rodar(raiz)
    assert "GODOT_SHA512" in achado.mensagem


def test_lugar_sem_versao_reprova(tmp_path: Path) -> None:
    raiz = montar(tmp_path, {"compose.yaml": "services: {}\n"})
    (achado,) = rodar(raiz)
    assert "formato esperado" in achado.mensagem


def test_linha_declarada_sem_o_arquivo_reprova(tmp_path: Path) -> None:
    raiz = montar(tmp_path, {"compose.yaml": None})
    (achado,) = rodar(raiz)
    assert achado.arquivo == "compose.yaml" and "não existe" in achado.mensagem


def test_arquivo_sem_linha_declarada_reprova(tmp_path: Path) -> None:
    achados = rodar(montar(tmp_path), linhas=["go=1.27", "godot=4.7"])
    assert [a.arquivo for a in achados] == ["compose.yaml"]
    assert "não declara a linha" in achados[0].mensagem


def test_item_mal_escrito_e_ferramenta_desconhecida_reprovam(tmp_path: Path) -> None:
    achados = rodar(montar(tmp_path), linhas=[*LINHAS, "go 1.27", "node=22"])
    textos = mensagens(achados)
    assert len(achados) == 2, textos
    assert any("`go 1.27`" in t for t in textos)
    assert any("`node`" in t for t in textos)


def test_valor_que_nao_e_lista_reprova_sem_quebrar(tmp_path: Path) -> None:
    config = configuracao(tmp_path)
    config["linhas_de_versao"] = 7
    (achado,) = versoes.verificar(Contexto(raiz=tmp_path, config=config))
    assert achado.arquivo == "pyproject.toml"


def test_excecao_com_motivo_deixa_passar(tmp_path: Path) -> None:
    raiz = montar(tmp_path, {"compose.yaml": COMPOSE.replace("18.7", "19.0")})
    escrever(raiz, "tools/excecoes/versoes.txt", "postgres:compose.yaml | migração em teste\n")
    assert rodar(raiz) == []


def test_o_repositorio_de_verdade_passa() -> None:
    assert versoes.verificar(Contexto(raiz=RAIZ)) == []
