# Decisões tomadas durante a execução

1. **Preço em escala logarítmica.** O erro percentual mediano na validação cruzada caiu de 11,5% (preço em R$) para 10,3% (log) no Gradient Boosting, pois o ruído do mercado simulado é proporcional ao preço.
2. **Meta de erro cumprida com folga:** 9,5% no teste (meta: abaixo de 12%). O ruído simulado é de 12% lognormal, e o erro mediano absoluto esperado do ruído sozinho fica perto de 8%; o modelo está perto do piso.
3. **A referência é forte.** Mediana por distrito × área erra 12,6% no teste; o ganho do modelo final é de 25%, e não de uma ordem de grandeza. Localização e área explicam a maior parte do preço.
4. **Random Forest ficou atrás** dos lineares na validação cruzada (13,4% contra 10,8%). Uma explicação provável é que árvores aproximam mal relações suaves e multiplicativas (preço × área) e o distrito com 30 categorias dilui as divisões; não foi investigado a fundo.
5. **Estimador do navegador errou menos que o modelo completo** (8,3% contra 9,5%). Mantido como está, com o aviso no relatório e no notebook 04: é consequência da regra multiplicativa simulada.
6. **Conformal por faixa de preço** adotada nos resultados finais (cobertura de 82,9% para 80% nominal e 91,4% para 90%); a conformal simples deu 82,6% e 91,5%. A diferença é pequena e a versão por faixa adapta a largura ao preço previsto. Proposta de spec cumprida: conformal como principal, quantílica como comparação (cobertura de 74%).
7. **Imóveis de alto padrão** são subestimados em 36% e a faixa cobre só 22% deles (64 imóveis no teste). Registrado como limitação; não se tentou corrigir, pois o modelo não tem variável que capte o luxo.
8. **Variáveis ocultas.** `fator_distrito`, `luxo` e `imovel_id` ficam no arquivo gerado apenas para conferência e diagnóstico; nunca entram no modelo (`COLUNAS_X`).
9. **Ausentes:** imputação pela mediana com indicador de ausência, dentro do pipeline. O `andar` e o `condominio_rs` ausentes em casas são estruturais; o indicador os separa.
10. **Busca de hiperparâmetros** aleatória (15 combinações, 5 partições, critério: erro absoluto mediano), sem paralelismo por causa de um erro de limpeza de arquivos temporários do joblib no Windows.
11. **Testes automatizados:** reprodutibilidade dos dados, divisão estratificada sem sobreposição, pré-processamento aprendido só no ajuste, cobertura das faixas entre 74% e 86%, estimador offline idêntico ao ajuste (e o JavaScript do relatório conferido manualmente contra o Python para um imóvel), critérios de aceite e privacidade.
