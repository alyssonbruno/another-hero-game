extends SceneTree
## Executor dos testes do cliente, sem tela (ADR 0015: roda no fluxo de deploy).
##
## Uso, da raiz do repositório:
##     godot --headless --path client --script res://testes/executar_testes.gd
##
## Roda cada função `test_*` dos arquivos `res://testes/test_*.gd`. Cada arquivo de teste
## estende RefCounted. A função devolve "" quando passa ou a mensagem do erro quando falha.
## O processo termina com 1 se algum teste falhar ou se nenhum teste for encontrado.

const PASTA := "res://testes"


func _initialize() -> void:
	var total := 0
	var falhas := 0
	for arquivo in DirAccess.get_files_at(PASTA):
		if not (arquivo.begins_with("test_") and arquivo.ends_with(".gd")):
			continue
		var script: GDScript = load(PASTA.path_join(arquivo))
		var caso: Object = script.new()
		for metodo in script.get_script_method_list():
			var nome: String = metodo["name"]
			if not nome.begins_with("test_"):
				continue
			total += 1
			var erro: String = caso.call(nome)
			if erro.is_empty():
				print("passou  %s::%s" % [arquivo, nome])
			else:
				falhas += 1
				printerr("falhou  %s::%s: %s" % [arquivo, nome, erro])
	print("%d testes, %d falhas" % [total, falhas])
	if total == 0:
		printerr("nenhum teste encontrado em %s" % PASTA)
		quit(1)
		return
	quit(1 if falhas > 0 else 0)
