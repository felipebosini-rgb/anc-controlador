# Decisões do ANC-Controlador

A fonte de referência é a seção [Arquitetura e decisões](premissas.md#arquitetura-e-decisões). Este índice explica as consequências para o desenvolvimento.

## 01/01/2027

- **Mercado inicial.** Começar pela sala industrial que recebe tons estáveis de máquinas. Priorizar o desempenho acústico sobre o custo. Os tetos das demais configurações estão nas premissas.
- **Entrega inicial.** Medir, registrar e cancelar um tom na bancada. A decisão sobre manter o ESP32-S3 depende da medição do atraso e das perdas de amostras.
- **Licenciamento.** Código próprio sob Apache-2.0. Dependências MIT, Apache-2.0, BSD-2-Clause, BSD-3-Clause e ISC aceitas. Avaliar individualmente outras licenças antes de incorporar código. Preservar as atribuições aplicáveis.
- **Qualidade.** Limitar o código próprio a 400 linhas por arquivo e 60 por função. Conferir com testes que os limites exatos passam e que uma linha a mais reprova.
- **Simulação.** Usar sinais sintéticos no computador para revelar erros de cálculo antes da compra ou integração do hardware. O ensaio acústico continua obrigatório.

## Próximas decisões

Consultar a [lista em aberto](premissas.md#em-aberto). A próxima decisão para a fatia 1 é o formato de data, hora e fuso dos ensaios. Apresentar as opções em card antes de definir o formato.
