# Premissas do projeto de cancelamento ativo de ruído

Premissas iniciais de 01/01/2027. As revisões aprovadas constam do histórico de decisões.

## Escopo

O produto é um controlador de cancelamento ativo de ruído, vendido comercialmente, que reduz tons graves (40 a 200 Hz) no ar e mede o que ainda chega aos ouvintes. Este documento reúne o arquivo Premissas-ANC e as decisões tomadas por Felipe no briefing de 01/01/2027.

**Ambientes atendidos**

| Ambiente | O que é | Ordem |
| --- | --- | --- |
| Sala industrial | Sala que recebe ruído de maquinário, não a fábrica inteira | Primeiro produto |
| Carro | Cabine de veículo; HB20 como referência de ensaio | Depois |
| Residência | Quarto ou sala, para zumbidos graves e constantes | Depois |

Os três ambientes usam o mesmo núcleo de software. Cada instalação tem seu próprio conjunto de sensores, canais de áudio, limites de atuação e calibração.

**Usuários**

- Técnico treinado: instala, posiciona sensores e alto-falantes, calibra e emite o relatório de antes e depois.
- Cliente final: usa o ambiente tratado e consulta o resultado. Não calibra.
- Equipe do fabricante: acompanha as instalações pelo servidor e distribui versões e configurações aprovadas.

**Fluxos principais**

1. Medir: registrar o ruído sem cancelamento e identificar os tons dominantes.
2. Calibrar a resposta de cada alto-falante em cada microfone nos tons de atuação e medir o atraso completo. Priorizar a calibração diferencial complexa com a máquina em regime estável.
3. Cancelar: emitir o antirruído, adaptar fase e amplitude e limitar a saída.
4. Comprovar: comparar desligado e ligado em ensaios repetidos e gerar o relatório.
5. Supervisionar: gravar indicadores no equipamento e sincronizar com o servidor quando houver rede.

**Critério de sucesso na sala industrial**

Definir antes do ensaio os tons e pontos de verificação da sala. A faixa de interesse é de 40 a 200 Hz. A promessa comercial é restrita aos tons e pontos definidos de antemão e aprovados em ensaio físico naquela sala. O relatório identifica o que passou, o que falhou e o que ficou sem comprovação.

Para cada tom, calcular a média de ΔL em dB entre os pontos predefinidos. Para aprovação, essa média deve ser de pelo menos 10 dB e nenhum desses pontos pode piorar mais de 3 dB, inclusive perto de nulos acústicos. Informar a incerteza da medição e, nos canais calibrados, os níveis absolutos com o ANC desligado e ligado. Uma leitura inconclusiva fica registrada sem aprovação.

No carro, a meta experimental do documento de origem é de 6 a 12 dB nos tons selecionados junto ao motorista, sem garantia nos demais assentos. A meta da residência está em aberto.

**Fora do escopo do produto**

- Manutenção preditiva e diagnóstico das máquinas. Vibração e rotação servem só como referência para o cancelamento.
- Ruído agudo, de impacto ou imprevisível sem referência antecipada.
- Proteção auditiva individual: o produto não substitui o protetor auricular.

**Fora da primeira versão**

Servidor, painel remoto, soma com música, carro e residência. A primeira versão é o instrumento de bancada que mede, grava no cartão e cancela um tom.

## Requisitos não funcionais

O projeto distingue o atraso absoluto da cadeia de áudio, a variação desse atraso e o erro de fase residual depois do ajuste. Um atraso fixo entra na calibração de um tom com referência estável. A variação pode desfazer o alinhamento. O atraso absoluto ainda importa durante mudanças de rotação e transientes. Avaliar também o erro de amplitude. Por exemplo, com erro residual de fase de 18°, a redução teórica é de 10,09 dB com amplitudes iguais e de 9,04 dB se o antirruído estiver 1 dB acima do necessário.

| Requisito | Valor | Origem |
| --- | --- | --- |
| Faixa de atuação | 40 a 200 Hz | Premissas-ANC |
| Erro de fase residual para 10 dB em um ponto, com amplitudes iguais | Aproximadamente 18° (0,25 ms a 200 Hz e 1,25 ms a 40 Hz, como erros temporais equivalentes) | Soma de dois fasores no tom |
| Funcionamento sem internet | Controle e adaptação operam normalmente; supervisão grava no equipamento e sincroniza depois | Premissas-ANC |
| Áudio e rotação na bancada | Áudio de 48 kHz e 24 bits nominais. Conversores e registro da rotação referidos ao mesmo relógio | Premissas-ANC e revisão aprovada |
| Canais do instrumento inicial | 4 microfones sincronizados, 2 saídas, entrada de rotação, até 2 acelerômetros triaxiais | Premissas-ANC |
| Espectro na tela local | 5 a 10 atualizações por segundo | Premissas-ANC |
| Resumos ao servidor | A cada 1 a 5 s; séries históricas a cada 1 a 10 s | Premissas-ANC |
| Retenção de indicadores | 12 meses, inicialmente | Premissas-ANC |
| Reenvio após queda de rede | Fila local, sem duplicar registros | Premissas-ANC |
| Vários clientes | Um banco na nuvem, com isolamento por cliente | Decisão de 01/01/2027 |

O orçamento de atraso total (entrada do microfone até a emissão acústica) e a variação máxima desse atraso serão fixados com a primeira medição da bancada. Até lá, ficam em aberto.

Para dois monopolos ideais em campo livre, com ajuste complexo que minimiza a potência acústica total irradiada, a fração de potência restante é 1 − (sen(kd)/(kd))², com distância d entre as fontes e k = 2π/λ. Uma redução de 10 dB corresponde a uma separação de aproximadamente 0,089 λ. A 343 m/s, isso equivale a cerca de 15,3 cm a 200 Hz e 76,3 cm a 40 Hz. Com separação de meia onda, a redução ótima da potência total é de 0 dB. Esse resultado integrado sobre todas as direções não garante redução em uma direção específica nem em uma sala. Reflexões, modos da sala e posições das fontes e dos receptores exigem verificação física.

## Modelo de dados e regras invioláveis

O dado central é o ensaio: uma medição com identificação completa, que nunca é apagada nem editada. Cada regra abaixo ganha uma trava no equipamento ou um teste automático; regra sem teste é tratada como defeito na revisão.

**Registro mínimo por ensaio**

| Grupo | Campos e unidades |
| --- | --- |
| Identificação | Data e hora, cliente, equipamento, perfil, versão do firmware, calibração, posição de cada sensor, canal, ANC ligado ou desligado |
| Acústica | Frequência em Hz, espectro por canal, nível RMS e pico, fase relativa, coerência, residual e atenuação por banda, com a marca de medido ou estimado |
| Controlador | Latência total, variação do atraso, carga de CPU, memória, saturação, falhas, ganho, tempo de convergência, amostras perdidas |
| Sala industrial | RPM por eixo, número de pás, carga, frequência do inversor, identificação e posição das máquinas, dos sensores, dos emissores e dos receptores no mapa virtual |
| Carro | RPM, velocidade, marcha, piso, ocupação, janelas, climatização, volume musical, aceleração por eixo em m/s² |
| Residência | Dimensões, materiais, móveis, aberturas, origem do ruído, posições de escuta, resposta impulsiva, reverberação por faixa |

**Unidades**

- Nível sonoro: dBFS e diferenças em dB enquanto o canal não estiver calibrado; dB SPL só depois da calibração.
- Redução: ΔL = L desligado − L ligado, por banda e posição. De 78 para 63 dB, a redução é 15 dB. Valor negativo indica aumento.
- Frequência em Hz, rotação em rpm, atraso em milissegundos, aceleração em m/s².
- Data e hora dos ensaios em UTC no formato ISO 8601, com sufixo Z. Guardar também o fuso da instalação para exibir a hora local. O horário do ensaio não substitui o sincronismo das amostras.

**Regras invioláveis**

| Regra | Motivo | Como será conferida |
| --- | --- | --- |
| A saída de áudio sempre passa pelo limitador, e existe desligamento físico | Proteger pessoas e alto-falantes | Teste que força saturação e mede a saída; ensaio do desligamento |
| Falha crítica, como instabilidade ou perda de referência, suspende a emissão imediatamente e restaura a última configuração válida, com a emissão suspensa até rearme | Conter a falha e evitar religamento automático | Teste que corta a referência, injeta divergência e confere a suspensão e a restauração |
| Desempenho abaixo da meta exige revalidar o benefício nas condições atuais antes de suspender por desempenho | Preservar a redução que ainda existe e interromper a emissão quando o benefício deixa de ser confirmado | Teste com benefício abaixo da meta, operação degradada e perda de benefício |
| O servidor nunca participa do cálculo do antirruído | O cancelamento não pode depender de rede | Teste de fronteira de código e ensaio com a rede desligada |
| Alarmes e avisos sonoros continuam audíveis com o sistema ligado | Segurança no local | Etapa do protocolo de ensaio |
| Áudio bruto não é gravado nem enviado por padrão | Privacidade de quem está no ambiente | Teste da configuração padrão e da autorização por ensaio |
| Sem calibração, o nível aparece em dBFS, nunca em dB SPL | Não informar um número que não foi medido | Teste da exibição e da exportação |
| Todo resultado diz se foi medido ou estimado, e a piora aparece tanto quanto a melhora | Cancelar em um ponto pode reforçar em outro | Teste do relatório com dado de piora |
| O produto não é vendido nem descrito como substituto do protetor auricular | Exposição ocupacional é avaliada à parte | Sem trava automática: revisão dos textos de tela, relatório e venda |

**Dado gravado**

Mudança de formato de ensaio, perfil ou calibração sobe a versão e ganha conversão. Arquivo antigo continua abrindo. Registro reenviado não vale duas vezes.

## Arquitetura e decisões

O sistema tem quatro camadas, e só as duas primeiras, que rodam no equipamento, participam do cancelamento.

| Camada | Responsabilidade | Se a rede cair |
| --- | --- | --- |
| Controle local | Ler sensores sincronizados, calcular o antirruído e limitar a saída | Opera normalmente |
| Adaptação local | Medir o residual e ajustar fase e amplitude dentro dos limites validados | Continua com o perfil local |
| Supervisão | Exibir espectros, registrar indicadores e comparar ensaios | Grava no equipamento e sincroniza depois |
| Servidor | Consolidar históricos e distribuir configurações e versões aprovadas | Aguarda reconexão |

**Equipamento**

- Instrumento inicial com ESP32-S3, microSD e Wi-Fi, com firmware próprio em C11 usando ESP-IDF e FreeRTOS.
- A tarefa de áudio é separada das tarefas de rede, registro e interface.
- Referência x(n), saída de controle y(n) e residual e(n) são sincronizados. Desde a bancada, registrar a rotação com o mesmo relógio e registrar amostras perdidas e atrasos.
- O controle começa tonal, sincronizado à rotação. A expansão para outras frequências usa o filtro adaptativo FxLMS, com a resposta medida entre cada alto-falante e cada microfone.
- Se o ESP32-S3 perder amostras ou exceder o atraso disponível, o áudio migra para um processador de áudio dedicado. As posições aprovadas e o regime de operação orientam o dimensionamento dos canais na sala.

**Servidor (proposta do documento de origem, para depois da primeira versão)**

MQTT com TLS, FastAPI, PostgreSQL com TimescaleDB e Grafana.

**Decisões registradas**

| Data | Decisão | Motivo |
| --- | --- | --- |
| 01/01/2027 | Produto comercial para sala industrial, carro e residência | Definição de Felipe |
| 01/01/2027 | Sala industrial é o primeiro produto depois da bancada | Máquina em rotação constante gera tom estável, e a sala tem energia e espaço |
| 01/01/2027 | A formulação inicial previa redução na sala inteira. A revisão aprovada limita a promessa ao que for comprovado em cada sala | Ver [a revisão aprovada](#revisão-aprovada) |
| 01/01/2027 | Fixar meta de 10 dB na média e piora máxima de 3 dB. A revisão explicita a apuração por tom e pontos predefinidos | Escolha de Felipe |
| 01/01/2027 | Técnico treinado instala e calibra | A posição de microfones e alto-falantes decide o resultado e muda a cada local |
| 01/01/2027 | Primeira versão mede, grava e cancela um tom na bancada | Provar cedo a parte mais arriscada, que é o atraso |
| 01/01/2027 | Banco único na nuvem, isolado por cliente | Menor custo de manutenção com muitos clientes |
| 01/01/2027 | Equipe e regras de trabalho pela skill fable-coding | Definição de Felipe |
| 01/01/2027 | Repositório felipebosini-rgb/anc-controlador, público | Escolha de Felipe, ciente de que código público pode ser lido e copiado |
| 01/01/2027 | Código aberto sob a [Apache License 2.0](../LICENSE) | Licença escolhida por Felipe para o código do projeto. |
| 01/01/2027 | Custos de fabricação por aplicação aprovados por Felipe | Na indústria, o desempenho orienta o dimensionamento. Nas demais aplicações, os tetos orientam a escolha dos componentes. |
| 01/01/2027 | Dependências MIT, Apache-2.0, BSD-2-Clause, BSD-3-Clause e ISC. Outras licenças dependem de análise individual. | Facilitar o reúso com rastreabilidade das licenças. |
| 01/01/2027 | Limites de 400 linhas por arquivo e 60 por função no código próprio em Python e C/C++. | Manter as unidades pequenas e revisáveis. |
| 01/01/2027 | Laboratório virtual em Python em paralelo à bancada, com Pytest e Unity para testes e GitHub Actions para verificação. | Comparar resultados com sinais conhecidos antes da validação física. |
| 01/01/2027 | Registrar UTC em ISO 8601 e o fuso da instalação. | Comparar ensaios de locais diferentes e mostrar a hora local. |
| 01/01/2027 | Mapear as máquinas e sincronizar vibração e pressão sonora na calibração industrial. | Distinguir fontes e justificar por ensaio onde manter acelerômetros permanentes. |
| 01/01/2027 | Firmware próprio em C11. Análise estática, conversões numéricas estritas e testes com sanitizadores no computador. | Identificar falhas antes da bancada sem instrumentar a versão de produção. |
| 01/01/2027 | ANC automotivo autônomo, com microfones e acelerômetros próprios. A integração de áudio é modular e independente da rede de dados do veículo. | Permitir o cancelamento sem depender de CAN, OBD-II, comunicação com a ECU ou protocolos proprietários da montadora. |

### Revisão aprovada

| Decisão | Motivo |
| --- | --- |
| **D1. Promessa por sala.** Restringir a oferta aos tons e pontos predefinidos e aprovados em ensaio físico naquela sala. Listar as falhas e os resultados sem comprovação | A resposta varia com a frequência e a posição, e a validade da promessa depende da sala ensaiada |
| **D2. Aprovação por tom.** Exigir média de pelo menos 10 dB e piora de no máximo 3 dB em cada ponto predefinido, inclusive perto de nulos. Informar incerteza e níveis absolutos nos canais calibrados | A média pode ocultar reforços locais, e a leitura perto de um nulo precisa de contexto |
| **D3. Proteção e operação degradada.** Revalidar o benefício atual antes da suspensão por desempenho insuficiente. Manter em estado degradado se ainda houver benefício abaixo da meta. Suspender se a revalidação mostrar que o controle não ajuda ou piora o som. Falha crítica suspende imediatamente e restaura a última configuração válida, com a emissão suspensa até rearme | Preservar o benefício confirmado sem retardar a resposta a falhas críticas |
| **D4. Calibração tonal.** Priorizar a diferença complexa no tom entre medições com e sem emissão de calibração, com a máquina ligada e estável. Aguardar o assentamento após mudanças. Manter A3 para diagnóstico | A subtração dos fasores isola a contribuição do emissor se a máquina permanecer estável |
| **D5. Rotação sincronizada.** Registrar rotação no relógio comum desde a bancada | Permitir correlacionar a fase da máquina com o áudio e acompanhar o tom |
| **D6. Janelas de controle.** Usar 50/50 ms provisoriamente pela estabilidade, manter 20/5 ms para rapidez e 100/100 ms como referência. Preservar as seis configurações de regressão | Comparar o efeito da janela em condições iguais e adiar a seleção final até a bancada |
| **D7. Ordem de execução.** Executar em quatro PRs separados. 1) Premissas. 2) Medição tonal, reverberação, tons vizinhos e limitador. 3) Proteção e revalidação. 4) Calibração diferencial tonal. Depois executar a bancada física e só então avançar para A5 | Obter evidência de medição, proteção e calibração no equipamento antes de ampliar o controle |
| **D8. Simulações locais.** Preservar A4.1 e A4.2 localmente e usá-las nos ensaios como apoio à preparação e à interpretação. A base desta revisão ainda não inclui as duas etapas | Conservar a evidência de simulação e manter a aprovação condicionada ao ensaio físico |

### Custos de fabricação por equipamento

| Aplicação | Custo ideal | Teto aprovado |
| --- | ---: | ---: |
| Bancada experimental | R$ 1.000 | R$ 1.500 |
| Sala industrial | Conforme dimensionamento | Sem teto fixo |
| Automotivo com áudio original | R$ 500 | R$ 800 |
| Automotivo com alto-falantes dedicados | R$ 900 | R$ 1.500 |
| Residencial localizado | R$ 500 | R$ 800 |
| Residencial para ambiente completo | R$ 1.200 | R$ 2.000 |

O custo ideal é a meta de projeto. O teto é o limite de fabricação por unidade. A viabilidade de cada configuração ainda depende de cotação e ensaio.

Na sala industrial, dimensionar os canais, o processamento e a amplificação para atender aos critérios de segurança e desempenho. Aplicar como critério de desempenho os limites por tom e ponto definidos para a sala industrial. Entre configurações que atendam aos critérios, buscar o menor custo sem comprometer a confiabilidade.

## Negativas

Estas proibições valem para o produto e para quem desenvolve, e foram confirmadas por Felipe em 01/01/2027.

**De negócio**

- Ensaio gravado não se apaga nem se edita. Um erro se corrige anulando o ensaio, com registro.
- Um cliente nunca vê dado de outro.
- Não prometer redução do nível global nem extrapolar resultados para posições sem medição. A promessa da sala industrial se limita aos tons e pontos predefinidos e aprovados em ensaio físico naquela sala.
- Não descrever o produto como substituto do protetor auricular.

**Técnicas**

- Limite de segurança não depende da tela. Quem impõe é o equipamento e o servidor.
- Senha e chave nunca ficam no código.
- Nada é alterado à mão em equipamento ou servidor em uso. Toda mudança passa por versão aprovada.
- Nunca interligar diretamente as saídas de dois amplificadores.
- O servidor não entra no caminho do áudio.

**Para todo agente de IA que trabalhe no projeto**

- Não alterar nem apagar teste para fazê-lo passar.
- Não mexer fora da fatia combinada. Outra melhoria percebida vai listada no fim, sem executar.
- Não inventar dado, API ou comportamento. Quando não souber, reportar o bloqueio.

## Segurança e dados pessoais

O único dado pessoal previsível é a voz captada pelos microfones, e por isso o áudio bruto fica desligado por padrão.

- Gravação permanente e envio de áudio bruto: desativados por padrão. Exportação em WAV só em ensaio autorizado; indicadores saem em CSV.
- Comunicação com o servidor: MQTT com TLS.
- Isolamento entre clientes: dado novo começa fechado. Sem regra de acesso, ninguém vê. Um teste tenta ler e gravar o dado de outro cliente em toda rota e tem de ser recusado.
- O repositório felipebosini-rgb/anc-controlador é público. Segredos, arquivos de cliente e dados pessoais nunca entram no Git, em PR nem em exemplo de teste. Varredura de segredos roda na CI.
- Versões e configurações só chegam ao equipamento depois de aprovadas, e o equipamento consegue voltar à última configuração válida.
- Registro de falha em campo leva versão e contexto, sem áudio e sem dado pessoal.

## Plano de entrega em fatias

A ordem abaixo é uma proposta: cada fatia é uma sessão de trabalho, e o plano detalhado de cada uma será apresentado para aprovação antes de qualquer código.

| Fatia | Entrega | Pronto quando |
| --- | --- | --- |
| 0 | Repositório com as travas: formatador, lint com aviso virando erro, testes na CI, limite de tamanho, varredura de segredos | A CI falha quando uma trava é violada de propósito |
| 1 | Medição na bancada: capturar os microfones sincronizados, gravar o ensaio no cartão e mostrar o espectro | Um tom gerado em frequência conhecida aparece no pico certo, o ensaio abre no computador e as amostras perdidas são contadas |
| 2 | Atraso e resposta: medir o atraso completo, sua variação e a resposta de cada alto-falante em cada microfone | O atraso medido se repete entre ensaios e cabe no orçamento fixado nesta fatia |
| 3 | Cancelar um tom na bancada, com limitador e suspensão do canal | Redução de pelo menos 10 dB no microfone de erro em três pares desligado e ligado; saturação e perda de referência testadas |
| 4 | Sala industrial piloto, com vários pontos de medição | Para cada tom predefinido, média de pelo menos 10 dB e piora de no máximo 3 dB em cada ponto predefinido, em ensaios físicos repetidos |
| 5 | Servidor e painel: envio de resumos, histórico e isolamento por cliente | Queda de rede não duplica registro, e o teste de isolamento recusa o acesso cruzado |
| 6 | Carro | Meta e critério definidos no plano da fatia |
| 7 | Residência | Meta e critério definidos no plano da fatia |

A frente de [simulação](plano-simulacao.md) acompanha as fatias 1 a 4. Cada etapa exige autorização própria. Identificar resultados simulados nos relatórios. A aprovação física continua dependendo do ensaio no equipamento.

A sequência aprovada prevê quatro PRs corretivos na ordem indicada em D7. A execução da bancada física vem depois dos quatro PRs e antes da A5. A aprovação desta sequência estabelece o plano. A execução de cada etapa exige autorização própria e fica registrada separadamente.

As fatias 1 a 3 formam a primeira versão. A decisão de migrar do ESP32-S3 para um processador de áudio dedicado é tomada com os números da fatia 2.

### Parte da fatia 1 autorizada no computador

A fatia 1 inclui a geração reproduzível de sinais sintéticos e a conferência de espectro, RMS e fase contra referências analíticas (A1 e A2). A leitura em C11 no computador usa quatro canais de 24 bits a 48 kHz e conta lacunas injetadas na sequência dos blocos. O ensaio exporta somente indicadores em CSV com a origem simulada, o horário UTC com sufixo Z e o fuso IANA. Isso permite verificar cálculos, contagem e formato antes do ensaio físico e preserva a regra de manter o áudio bruto fora do registro.

Na [demonstração](medicao-simulada.md), os índices de bloco preservam a posição na sequência. A análise usa um trecho contínuo para manter a relação temporal entre as amostras. O NumPy, sob BSD-3-Clause, fornece o gerador com semente, a FFT e o ajuste de fase. A captura permanece em C11. O teste no equipamento, a gravação no cartão e o espectro local seguem pendentes.


### Etapa A3 da fatia 2 no computador

A [identificação de percursos simulados](percursos-simulados.md) usa uma sonda de banda larga a 48 kHz, com um alto-falante ativo por vez. Isso permite estimar a resposta de cada um dos oito percursos a partir da sonda conhecida e das gravações sincronizadas. A simulação aplica ganhos lineares e atrasos inteiros. Primeiro verifica o percurso direto, depois repete o ensaio com um eco controlado por percurso para conferir se a ordem de chegada identifica o direto mesmo quando o eco é mais forte.

O CSV marca os resultados como simulados e separa os valores injetados dos estimados. A medição da latência e de sua variação no equipamento segue pendente. Os resultados da A3 não fixam o orçamento de atraso da fatia 2.

## Autonomia do ANC automotivo

Na fatia 6, identificar os tons e acompanhar suas variações com os sensores acústicos e vibracionais do controlador. O uso dos alto-falantes originais ou dedicados não deve exigir acesso à rede de dados do carro. RPM, velocidade e marcha servem como contexto de ensaio quando disponíveis. Identificar valores estimados e registrar como indisponível o dado ausente.

Validar no veículo sem conexão à rede de dados. Verificar a partida do controlador, o rastreamento dos tons em rotação estável e durante acelerações, o cancelamento e a preservação dos avisos sonoros. Comparar o ANC desligado e ligado nas posições de escuta. A meta de atenuação será confirmada no plano da fatia 6.

## Calibração industrial com várias máquinas

1. No mapa virtual, identificar cada máquina, inclusive as externas à sala, e marcar sua posição em relação às paredes, aberturas e pontos de entrada do ruído. Usar a mesma origem e coordenadas em metros para microfones, acelerômetros, alto-falantes e pontos de verificação.
2. Com o ANC desligado, medir simultaneamente vibração nos pontos de fixação e pressão sonora na sala. Registrar eixo, posição, regime de operação e referência temporal comum. Com poucos sensores, manter um ponto de referência fixo e comparar medições sucessivas apenas se o regime for repetível.
3. Relacionar os tons da sala às vibrações por frequência, fase, coerência e variação com a rotação. Frequências iguais ou alta coerência isolada não provam a origem. Comparar regimes distintos quando disponíveis e autorizados. Marcar contribuições inseparáveis como indeterminadas.
4. Calibrar separadamente a resposta complexa de cada alto-falante em cada microfone no tom de interesse. Com a máquina ligada e estável, comparar a medição sem e com emissão de calibração usando a mesma referência de fase. Após cada mudança, aguardar a estabilização acústica. Para um comando conhecido U diferente de zero, estimar a resposta no tom por (E_com − E_sem)/U, usando os fasores medidos no microfone. Repetir a medição se o regime da máquina mudar. Manter a sonda de banda larga da A3 como diagnóstico. Verificar o resultado nos pontos de controle e em posições independentes do ajuste.
5. Comparar o desempenho com e sem cada referência de vibração em regimes equivalentes. Manter acelerômetros permanentes somente onde o ensaio demonstrar necessidade. Registrar a evidência no relatório. A aprovação acústica usa os microfones e os critérios da sala industrial.

## Testes e protocolo de ensaio

Há dois tipos de prova: teste automático de software, que roda sem equipamento, e ensaio acústico, que só vale quando executado no equipamento. Ensaio não executado aparece como não executado, nunca como aprovado.

**Testes automáticos**

- As contas (espectro, ΔL, fase, coerência, filtro adaptativo) rodam no computador com sinais sintéticos de resposta conhecida.
- Cada regra inviolável tem um teste, e em conta crítica uma linha é quebrada de propósito para confirmar que o teste acusa.
- A regra de negócio não depende de tela, banco nem rede, e um teste acusa a dependência proibida.
- Teste que falhou e depois passou sem correção é defeito até prova em contrário.

**Protocolo de ensaio acústico**

1. Calibrar: fixar posições e ganhos; medir ruído de fundo, resposta dos canais e atraso completo da entrada até a emissão acústica.
2. Comparar: alternar ANC desligado e ligado em pelo menos três pares de medições de mesma duração, com fonte, carga e posição equivalentes.
3. Quantificar ΔL por banda, tom e posição. Registrar a mediana e a variação das repetições, os níveis absolutos quando calibrados e a incerteza. Aplicar os critérios por tom e listar falhas e resultados inconclusivos.
4. Verificar: medir nos pontos vizinhos com o perfil de controle fixo; simular queda de rede, falha de sensor e saturação; confirmar que alarmes e avisos permanecem audíveis.

**Condições para avançar**

Da bancada ao campo, só depois de redução repetível e operação segura demonstradas. Na indústria, a exposição ocupacional é avaliada separadamente.

## Implantação e checklist de produção

Nenhuma instalação em cliente acontece antes de todos os itens abaixo estarem cumpridos; os que ainda não se aplicam entram na fatia indicada.

| Item | Fatia |
| --- | --- |
| Limitador, desligamento físico e supervisão do processador ensaiados | 3 |
| Retorno à última configuração válida ensaiado, inclusive com dados gravados pela versão nova | 3 |
| Relatório de antes e depois gerado pelo técnico em cada instalação | 4 |
| Limite de piora de 3 dB conferido por tom em cada ponto predefinido, inclusive nos pontos vizinhos e perto de nulos | 4 |
| Falha em campo registrada com versão e contexto, sem dado pessoal, com envio pelo técnico | 4 |
| Versão nova publicada primeiro para poucos equipamentos | 5 |
| Backup do servidor restaurado numa cópia, com data marcada e dados conferidos | 5 |
| Teste de isolamento entre clientes passando em toda rota | 5 |
| Orçamento de tempo e memória dos fluxos principais medido com volume realista | 2 para o equipamento, 5 para o servidor |

Onde o servidor roda e quanto pode custar por mês estão em aberto.

## Avaliação de soluções abertas

Antes de programar cada funcionalidade, a equipe e qualquer assistente de IA devem pesquisar soluções abertas e consultar o [catálogo de referências](referencias.md). Priorizar projetos consolidados que tenham relatos independentes de uso bem-sucedido em condições comparáveis.

1. Identificar as opções relevantes, ler o código dos módulos candidatos e verificar manutenção, testes, versões e problemas conhecidos. Registrar versão ou commit e links consultados.
2. Procurar relatos de terceiros com método, plataforma, condições, resultados positivos e limitações. Procurar também falhas reportadas. Distinguir exemplos do autor, simulação, bancada e operação em campo. Popularidade e citações isoladas não demonstram eficácia.
3. Conferir licença, atribuições, dependências e compatibilidade com a plataforma. Comparar precisão, atraso, variação do atraso, CPU e memória conforme a função. Marcar como pendente o que ainda não foi medido.
4. No contrato da etapa, justificar a escolha entre reutilizar, adaptar ou desenvolver. Quando faltar evidência, apontar a lacuna e como testar a candidata antes de adotá-la. Se nenhuma atender, explicar a limitação concreta que justifica a implementação própria.
5. Quando houver referência independente, comparar os resultados nas mesmas entradas e registrar critérios, diferenças e testes de regressão. O revisor confere as fontes e a reprodução dos resultados antes de aceitar a integração.

A inclusão no catálogo não autoriza importar código ou instalar dependências. A aprovação de cada etapa e os ensaios físicos previstos continuam necessários.

## Desenvolvimento com IA

O trabalho segue a skill fable-coding: nada que mude arquivo, dependência, dado ou implantação acontece sem aprovação explícita de Felipe na conversa. As regras desta seção e da seção Negativas valem para qualquer assistente de IA usado no projeto, não só para os modelos da tabela.

| Papel | Modelo | O que faz |
| --- | --- | --- |
| Diretor | Fable | Conduz o briefing e escreve o plano com Felipe |
| Gerente | Opus | Escreve o contrato de cada tarefa |
| Desenvolvedor | Haiku | Programa, sempre com contrato fechado |
| Revisor | Opus, em agente separado | Critica todo plano e todo código; só lê |
| Testador | Haiku | Roda a suíte completa depois da revisão |
| Documentador | Haiku | Atualiza a documentação |

- Dúvidas de projeto são apresentadas a Felipe em cards de decisão.
- Todo contrato de tarefa cita este documento como leitura obrigatória.
- Uma fatia por sessão, com o pronto quando definido antes de programar.
- Aprovação para planejar não vale como aprovação para implementar.
- Defeito corrigido deixa uma trava que o pegue sozinho na próxima vez.
- Ao fim de cada sessão, as decisões tomadas e seus motivos são registradas aqui.
- Depois de aprovado este documento, são criados no repositório o CLAUDE.md curto, o decisoes.md e o fatos-da-base.md.

## A4 no computador

A [A4 simulada](a4.md) usou correção tonal de passo 0,5, percurso direto e eco da A3 e suspensão ao primeiro reforço acima da tolerância numérica. A revisão aprovada em D3 estabelece a política a implementar antes da bancada. Entre as seis janelas de observação/atualização das regressões, 50/50 ms é a escolha provisória por estabilidade, 20/5 ms fica para a comparação de rapidez e 100/100 ms serve de referência.

A4.1 (sala virtual 3D) e A4.2 (mapas e validação modal) foram executadas localmente, seguem fora da branch `main` e ficam preservadas para apoiar os ensaios. A bancada física permanece pendente.

## Em aberto

Nada abaixo foi decidido, e nenhum agente deve preencher por conta própria.

| Questão | Quem decide | Quando precisa estar fechada |
| --- | --- | --- |
| Orçamento de atraso total e variação máxima | Felipe, com a medição da fatia 2 | Fim da fatia 2 |
| Permanência no ESP32-S3 ou migração para processador de áudio dedicado | Felipe, com a medição da fatia 2 | Fim da fatia 2 |
| Meta de redução na residência | Felipe | Plano da fatia 7 |
| Confirmação da meta do carro (6 a 12 dB junto ao motorista) | Felipe | Plano da fatia 6 |
| Onde o servidor roda e teto de custo mensal | Felipe | Plano da fatia 5 |
| Homologações e certificações exigidas para vender o equipamento | Felipe, com apoio especializado | Antes da primeira venda |
| Responsável pelo tratamento de dados pessoais perante a LGPD | Felipe | Antes da fatia 5 |
