# Decisões do ANC-Controlador

A fonte de referência é a seção [Arquitetura e decisões](premissas.md#arquitetura-e-decisões). Este índice explica as consequências para o desenvolvimento.

## 01/01/2027

- **Mercado inicial.** Começar pela sala industrial que recebe tons estáveis de máquinas. Priorizar o desempenho acústico sobre o custo. Os tetos das demais configurações estão nas premissas.
- **Entrega inicial.** Medir, registrar e cancelar um tom na bancada. A decisão sobre manter o ESP32-S3 depende da medição do atraso e das perdas de amostras.
- **Licenciamento.** Código próprio sob Apache-2.0. Dependências MIT, Apache-2.0, BSD-2-Clause, BSD-3-Clause e ISC aceitas. Avaliar individualmente outras licenças antes de incorporar código. Preservar as atribuições aplicáveis.
- **Qualidade.** Limitar o código próprio a 400 linhas por arquivo e 60 por função. Conferir com testes que os limites exatos passam e que uma linha a mais reprova.
- **Simulação.** Usar sinais sintéticos no computador para revelar erros de cálculo antes da compra ou integração do hardware. O ensaio acústico continua obrigatório.
- **Horário.** Registrar o instante em UTC ISO 8601 e preservar o fuso da instalação para apresentação local.
- **Calibração industrial.** Mapear fontes e receptores, relacionar vibrações ao som medido e justificar a permanência de acelerômetros por ensaios comparativos. O objetivo é controlar o ruído nos pontos de escuta.
- **Firmware em C11.** Manter a integração com ESP-IDF e ESP-DSP. Rejeitar arquivos de implementação C++ no firmware e nos componentes próprios. Revisar conversões numéricas e verificar erros de memória e de aritmética nos testes do computador. O simulador continua em Python.
- **Autonomia automotiva.** Usar microfones e acelerômetros próprios para reduzir a dependência de interfaces específicas de cada montadora. O ANC deve funcionar sem CAN, OBD-II ou comunicação com a ECU. A integração com o áudio é modular. Validar a [autonomia no veículo](premissas.md#autonomia-do-anc-automotivo) na fatia 6.

## Fatia 1 no computador

- **Sinais e indicadores.** A1 e A2 conferem espectro, RMS e fase em sinais sintéticos reproduzíveis. O NumPy (BSD-3-Clause) fornece as operações numéricas.
- **Captura e registro.** Quatro canais PCM24 a 48 kHz são lidos em C11 no computador. A sequência dos blocos permite contar perdas no início, no meio e no fim. Para preservar o intervalo entre quadros, o espectro usa o maior trecho contínuo.
- **Identificação do ensaio.** O CSV de indicadores registra origem simulada, hora UTC ISO 8601 com Z e fuso IANA. A validação física continua pendente. Consulte a [demonstração reprodutível](medicao-simulada.md).

## A3 no computador

- **Identificação por alto-falante.** Emitir uma sonda de banda larga por vez e estimar os quatro percursos a partir dos sinais sincronizados. A emissão isolada permite atribuir cada resposta ao alto-falante ativo.
- **Percurso direto e eco.** Comparar o modelo sem reflexões com uma cópia atrasada por percurso. Ordenar os componentes estimados pela chegada distingue o direto mesmo quando o eco tem maior amplitude.
- **Evidência.** O [ensaio A3](percursos-simulados.md) compara ganhos e atrasos injetados e estimados em um CSV identificado como simulado. O orçamento de atraso continua em aberto até a medição física.

## Seleção de soluções abertas

- **01/01/2027.** Priorizar soluções consolidadas com resultados positivos documentados por terceiros em uso comparável. A [avaliação prévia](premissas.md#avaliação-de-soluções-abertas) evita duplicar trabalho e explicita riscos técnicos antes de escolher uma dependência ou implementar uma alternativa própria.

## A4 no computador

Felipe aprovou a correção tonal com passo 0,5 para reduzir o erro progressivamente,
suspensão ao primeiro reforço acima da tolerância numérica para conter divergência,
percurso direto e eco para reaproveitar a A3 e [seis configurações](a4.md) de
observação/atualização para comparar rapidez e precisão. A4.1 (sala virtual 3D)
e A4.2 (mapas e validação modal) entram antes da A5 para separar o efeito da
geometria do desempenho do controle. Cada uma terá contrato e autorização próprios.

## Próximas decisões

Consultar a [lista em aberto](premissas.md#em-aberto). Apresentar as dúvidas em cards de decisão.
