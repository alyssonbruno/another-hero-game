package sorte

import "testing"

func TestOcorre(t *testing.T) {
	casos := []struct {
		nome     string
		pMil     int64
		sorteMil int64
		ocorre   bool
	}{
		// O caso que o ponto flutuante erra: 1 - 0.7 = 0.30000000000000004 > 0.3.
		{"limiar exato que o float erra", 700, 300, true},
		{"logo abaixo do limiar", 699, 300, false},
		// Exemplo da Seção 7 do GDD: P = 250, só quem tem Sorte >= 750 recebe.
		{"exemplo do GDD com Sorte 800", 250, 800, true},
		{"exemplo do GDD com Sorte 700", 250, 700, false},
		{"exemplo do GDD, outro indivíduo com P = 350", 350, 700, true},
		{"drop garantido para qualquer Sorte", 1000, 100, true},
		{"P abaixo de 100 nunca ocorre, nem com a Sorte máxima", 99, 900, false},
		{"P = 100 ocorre só com a Sorte máxima", 100, 900, true},
		{"P = 0 nunca ocorre", 0, 900, false},
	}
	for _, c := range casos {
		t.Run(c.nome, func(t *testing.T) {
			obtido, err := Ocorre(c.pMil, c.sorteMil)
			if err != nil {
				t.Fatalf("Ocorre(%d, %d) devolveu erro: %v", c.pMil, c.sorteMil, err)
			}
			if obtido != c.ocorre {
				t.Errorf("Ocorre(%d, %d) = %v, esperado %v", c.pMil, c.sorteMil, obtido, c.ocorre)
			}
		})
	}
}

func TestOcorreRecusaValoresForaDaFaixa(t *testing.T) {
	casos := []struct {
		nome     string
		pMil     int64
		sorteMil int64
	}{
		{"probabilidade negativa", -1, 500},
		{"probabilidade acima de 1000", 1001, 500},
		{"sorte abaixo do piso", 500, 0},
		{"sorte acima do teto", 500, 1000},
		{"sorte fora do passo de 100", 500, 450},
	}
	for _, c := range casos {
		t.Run(c.nome, func(t *testing.T) {
			if _, err := Ocorre(c.pMil, c.sorteMil); err == nil {
				t.Errorf("Ocorre(%d, %d) devia devolver erro", c.pMil, c.sorteMil)
			}
		})
	}
}
