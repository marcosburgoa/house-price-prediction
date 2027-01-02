# Aprendizados: house-price-prediction

Cinco lições para fixar depois de ler o projeto. O porquê técnico de cada escolha está em `docs/specs/decisoes.md`.

1. **Separe o teste antes de tudo.** O conjunto de teste foi isolado no início e usado uma única vez. Decidir o modelo olhando o teste dá uma nota que não vale fora dele.
2. **Compare com uma referência simples.** A mediana por distrito já erra 12,6%. Só se sabe que o modelo de 9,5% vale a pena porque há essa base de comparação.
3. **Uma faixa é mais honesta que um número.** A faixa de 80% contém o preço real em 82,9% dos imóveis. Ela diz o quanto confiar, e a cobertura foi conferida.
4. **Olhe onde o modelo erra, não só o erro médio.** Imóveis de alto padrão (3% dos dados) são subestimados em 36%, um problema que a média esconde.
5. **Dados sintéticos permitem conferir a resposta, mas não valem para o mundo real.** Como a regra de preço é conhecida, deu para checar o que o modelo aprendeu. Com dados reais o erro seria maior.

Termos desconhecidos? Procure em [`GLOSSARIO.md`](GLOSSARIO.md).
