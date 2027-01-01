# Plano do laboratório virtual

Leitura obrigatória das [premissas](premissas.md). As etapas acompanham a bancada. A fatia 0 entregou o plano e as ferramentas de verificação. A [demonstração da fatia 1](medicao-simulada.md) executa A1 e A2 no computador.

## Cenário reproduzível proposto

Sala retangular de 8 × 5 × 3 m, amostragem de 48 kHz e tons de 60, 80, 100, 120, 150 e 200 Hz. Começar com um tom. Variar de um a oito emissores e de um a oito microfones de controle. Reservar cem posições virtuais de verificação independentes do ajuste. Registrar coordenadas, ganhos, atrasos, reflexões e semente aleatória. Todos os resultados recebem a identificação “simulado”.

| Etapa | Fatia | Entrega e prova proposta |
| --- | --- | --- |
| A1 | 1 | Gerar tom, harmônicas e ruído de fundo. Repetir a configuração com a mesma semente e comparar as amostras. |
| A2 | 1 | Medir espectro, RMS e fase. Comparar uma senoide com a solução analítica e separar dBFS de dB SPL. |
| A3 | 2 | [Recuperar ganho e atraso](percursos-simulados.md) dos oito percursos entre dois alto-falantes e quatro microfones, primeiro sem eco e depois com eco controlado. |
| A4 | 3 | [Controle tonal simulado](a4.md), comparação de janelas e suspensão por reforço. |
| A4.1 | 3 | Sala virtual tridimensional com múltiplas reflexões. Avaliar Pyroomacoustics. |
| A4.2 | 3 | Mapas de pressão sonora e comparação com referência modal independente. |
| A5 | 3 | Avaliar FxLMS com erro de ganho, atraso e perda de referência. Conferir limitação e suspensão do canal. |
| A6 | 4 | Combinar canais. Confirmar que a piora num ponto fica visível mesmo quando a média melhora. |
| A7 | 4 | Comparar posições e número de emissores nas mesmas condições. Validar o perfil fixo nos pontos reservados. |
| A8 | 4 | Relatar a redução por tom e ponto, média, pior caso e variação por repetição. Separar resultados simulados e físicos. |

## Como interpretar o resultado

Calcular ΔL como nível desligado menos nível ligado, na mesma banda e posição. Com amplitudes iguais, um desvio residual de fase de 18° corresponde a 0,25 ms em 200 Hz. Esse valor não fixa o atraso total permitido ao equipamento. A fatia 2 deve medir o atraso e sua variação.

Na sala industrial, verificar as duas condições nos tons selecionados. A redução média deve atingir pelo menos 10 dB e a piora em cada ponto deve ser de no máximo 3 dB. Uma sala simulada que atenda a essas metas ainda precisa de validação física. Em baixas frequências, comparar as previsões com as ressonâncias e respostas medidas na sala real.

## Ensaio virtual com múltiplas fontes

Representar máquinas, sensores e ouvintes no mesmo mapa. Simular duas máquinas com tons distintos, depois ambas a 120 Hz e por fim uma delas com mudança de rotação. Comparar vibração e som sincronizados. Quando as referências forem indistinguíveis, o relatório deve indicar atribuição indeterminada.

Comparar os mesmos pontos com e sem cada referência de vibração. Usar a simulação para selecionar configurações candidatas. A decisão de manter um acelerômetro na instalação exige confirmação em campo.
