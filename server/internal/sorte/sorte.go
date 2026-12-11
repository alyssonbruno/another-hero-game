// Package sorte implementa o teste universal de Sorte do GDD (regra R-SOR-02).
//
// A Sorte só existe no servidor (regra R-SOR-01). Toda grandeza é inteira, em
// milésimos (regra R-INT-01): a probabilidade vai de 0 a 1000 e a Sorte de 100 a
// 900, em passos de 100 (regra R-SOR-03).
//
// Por que inteiros: em ponto flutuante, (1 - 0.7) <= 0.3 é falso, porque 1 - 0.7
// vale 0.30000000000000004. Em milésimos, 1000 - 700 = 300 <= 300 é verdadeiro, e
// quem está exatamente no limiar recebe o item.
package sorte

import "fmt"

const (
	// Escala é o denominador das probabilidades: 1000 milésimos valem 100%.
	Escala = 1000
	// SorteMinima é a Sorte de quem nasce sem herança (regra R-SOR-03).
	SorteMinima = 100
	// SorteMaxima é o teto da Sorte (regra R-SOR-03).
	SorteMaxima = 900
	// PassoDaSorte é o tamanho de cada subida da Sorte (regra R-SOR-04).
	PassoDaSorte = 100
)

// Ocorre diz se um evento com probabilidade pMil acontece para quem tem sorteMil,
// as duas em milésimos: o evento ocorre quando (1000 - P) <= Sorte.
//
// Devolve erro quando um dos valores sai da faixa da regra, em vez de dar uma
// resposta: valor fora da faixa é defeito de quem chamou, e não pode virar drop.
func Ocorre(pMil, sorteMil int64) (bool, error) {
	if pMil < 0 || pMil > Escala {
		return false, fmt.Errorf("probabilidade %d fora de [0, %d] milésimos", pMil, Escala)
	}
	if sorteMil < SorteMinima || sorteMil > SorteMaxima || sorteMil%PassoDaSorte != 0 {
		return false, fmt.Errorf(
			"sorte %d fora de [%d, %d] em passos de %d milésimos",
			sorteMil, SorteMinima, SorteMaxima, PassoDaSorte,
		)
	}
	return Escala-pMil <= sorteMil, nil
}
