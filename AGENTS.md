# Regras de trabalho

Siga o [planejamento geral](PLANEJAMENTO.md) e o plano da [Pessoa 1](PLANEJAMENTO_PESSOA_1.md) ou da [Pessoa 2](PLANEJAMENTO_PESSOA_2.md).

- Inicie apenas a etapa ou o bloco autorizado pelo usuário, com as dependências validadas. Um pedido direto para implementar uma etapa autoriza seu escopo. A aprovação do plano ou a validação de uma etapa não autoriza a próxima.
- **Antes de criar commits ou abrir PRs, inclusive em rascunho, obtenha autorização explícita do usuário para a ação.** A autorização para implementar ou validar uma etapa não inclui commits ou PRs.
- Cada pessoa implementa, testa, executa os experimentos e escreve a metodologia e os resultados do próprio bloco. Combine com a dupla a edição dos arquivos compartilhados e faça revisão cruzada dos testes e resultados.
- Mantenha a `main` executável e use branches de curta duração. Ao criar uma branch, escolha um nome que identifique a entrega da etapa.
- Preserve trabalho fora do escopo e o CSV original. Registre decisões que afetem outros blocos, fórmulas e critérios experimentais. Consulte o usuário quando a decisão mudar o escopo ou depender de orientação do professor.
- Seguindo o enunciado, implemente os métodos e operadores no projeto. Use bibliotecas de apoio para dados, cálculos elementares, testes e visualização.
- A partir da etapa 1, execute `python -m unittest discover -s tests` e uma rodada curta com semente fixa antes da bateria completa. Use casos pequenos verificáveis. Marque cada item do plano somente após concluí-lo. Registre comandos, evidências e observações de estado quando houver informação relevante. Valide a etapa quando cumprir os critérios, ou mediante critério substituto aprovado pelo usuário.
