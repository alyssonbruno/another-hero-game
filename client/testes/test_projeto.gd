extends RefCounted
## Testes da configuração do projeto que o resto do repositório lê.


func test_o_motor_e_da_linha_declarada_no_projeto() -> String:
	var info := Engine.get_version_info()
	var linha := "%d.%d" % [info["major"], info["minor"]]
	var recursos: PackedStringArray = ProjectSettings.get_setting("application/config/features")
	if linha not in recursos:
		return "o motor é da linha %s, e config/features traz %s" % [linha, recursos]
	return ""


func test_o_renderizador_e_o_de_celular() -> String:
	var metodo: String = ProjectSettings.get_setting("rendering/renderer/rendering_method")
	if metodo != "mobile":
		return "o renderizador é %s, e o jogo é para celular" % metodo
	return ""
