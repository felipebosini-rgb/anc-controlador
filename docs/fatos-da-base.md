# Base técnica e verificação local

## Contrato da fatia 0

Leitura obrigatória das [premissas](premissas.md). Entregar instruções de trabalho, documentação, limites, formatação, análise estática, detecção de segredos e testes reproduzíveis em Linux. A prova exige que cada violação deliberada interrompa o mesmo comando executado na CI pelo motivo esperado.

O firmware, os algoritmos de controle, a simulação e o servidor continuam pendentes. Nenhum ensaio acústico foi realizado nesta etapa.

## Execução

Na raiz do projeto, use Linux com Bash, Git, curl, GCC, G++, sha256sum e Python 3.12 com venv. O fluxo do GitHub usa Ubuntu 24.04.

```bash
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements-dev.txt
export UNITY_DIR="$PWD/.cache/unity"
mkdir -p "$UNITY_DIR"
for file in unity.c unity.h unity_internals.h; do
  curl -fsSL --retry 3 "https://raw.githubusercontent.com/ThrowTheSwitch/Unity/v2.6.1/src/$file" -o "$UNITY_DIR/$file"
done
bash tools/check.sh
```

O script confere as somas SHA-256 do Unity antes de compilá-lo. Ao abrir outro terminal, reative o ambiente e exporte UNITY_DIR novamente. Inclua arquivos novos no índice do Git para testar os mesmos caminhos da CI.

## Cobertura e limites

- O GitHub Actions executa o fluxo Qualidade em pushes, pull requests e disparos manuais. A falha deixa o fluxo vermelho. Bloquear uma mesclagem depende das configurações da branch.
- O detect-secrets examina o conteúdo atual dos arquivos rastreados, sem validar credenciais pela rede. É uma defesa adicional. Inspecione o conteúdo antes de publicar.
- Ruff verifica formatação e lint em Python. Clang-format verifica C/C++. GCC e G++ conferem unidades de tradução locais com avisos como erros. O futuro firmware precisará de compilação com ESP-IDF ao introduzir os cabeçalhos do dispositivo.
- Contar linhas físicas, incluindo comentários e linhas vazias. Python usa a árvore sintática e inclui decoradores. C/C++ usa as funções reconhecidas pelo Lizard. Macros complexas podem exigir revisão manual.
- Unity testa no computador a representação numérica necessária às amostras. Pytest cria repositórios descartáveis, introduz defeitos sintéticos e confirma a mensagem de cada rejeição sem tocar no índice do projeto.
- O conjunto de ferramentas está em [requirements-dev.txt](../requirements-dev.txt). A política de licenças exige revisão antes de incluir dependências. Não há auditoria automática de licenças nesta etapa.
