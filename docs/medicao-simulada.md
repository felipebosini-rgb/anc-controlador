# Medição simulada da fatia 1

O laboratório implementa as etapas A1 e A2 do [plano de simulação](plano-simulacao.md). A demonstração acrescenta a leitura simulada em C11 de quatro canais sincronizados e exporta os indicadores em CSV.

## Executar no computador

Na raiz do repositório, prepare o ambiente Python conforme a [verificação local](fatos-da-base.md). Com o ambiente ativo, compile a biblioteca e execute a demonstração:

```bash
mkdir -p build
gcc -std=c11 -O2 -shared -fPIC components/captura_simulada.c -o build/captura_simulada.so
python -m simulation.demo --saida build/ensaio.csv --fuso America/Sao_Paulo --semente 42
```

Abra `build/ensaio.csv` no computador. Use um novo nome de arquivo em cada execução. A mesma semente e configuração, com a mesma versão do NumPy, reproduzem o sinal. A hora UTC registra o instante da nova execução.

O sinal de exemplo tem um tom de 100 Hz, harmônicas de 200 Hz e 300 Hz, ruído de fundo gaussiano e fases distintas para os quatro canais. A leitura usa PCM de 24 bits com sinal, a 48 kHz, em blocos de 480 quadros (10 ms). Cada quadro reúne uma amostra de cada canal no mesmo instante simulado. O Python envia os bytes por memória ao leitor C11, que decodifica as amostras e contabiliza as lacunas nos índices dos blocos esperados.

## Conferir o CSV

| Indicador | Resultado esperado do exemplo |
| --- | --- |
| Origem, horário e fuso | `simulado`, data e hora em UTC ISO 8601 com sufixo `Z` e fuso IANA informado |
| Formato da captura | 48.000 Hz, 24 bits, 4 canais e 19.200 quadros previstos |
| Pico por canal | 100 Hz |
| RMS por canal | Aproximadamente −8,90 dBFS |
| Fase relativa ao canal 1 a 100 Hz | Aproximadamente 0°, 30°, −45° e 90° nos canais 1 a 4 |
| Perdas | Blocos 0, 15, 16 e 39, com índice a partir de zero. Total de 1.920 quadros, 1.920 amostras por canal e 7.680 amostras somando os quatro canais |
| Trecho analisado | 10.560 quadros a partir do quadro 8.160, com índice a partir de zero |

O CSV tem uma linha por frequência do espectro e por canal. `pico_hz` indica a frequência do maior componente alternado, excluindo a componente DC. `amplitude_dbfs` usa o pico espectral em relação à escala cheia e `rms_dbfs` usa a raiz da média dos quadrados em relação à mesma escala. Uma senoide de pico 0,5, sem ruído ou harmônicas, tem pico de −6,02 dBFS e RMS de −9,03 dBFS. As fases são estimadas na frequência informada na coluna `frequencia_da_fase_hz`, em relação ao canal 1. Um resultado de fase indefinido, como em um canal silencioso, fica em branco. Níveis exatamente zero em amplitude ficam como `-inf` dBFS.

A análise usa o maior trecho contínuo recebido, com preferência pelo primeiro em caso de empate. Assim o intervalo entre quadros da FFT não atravessa as lacunas. O exemplo oferece espaçamento de aproximadamente 4,55 Hz entre bins. Fora das frequências dos bins, a energia pode aparecer em vários bins. A exportação guarda somente indicadores e metadados. As amostras PCM ficam em memória durante a execução.

## Estado da validação

O exemplo e os testes abrangem sinais sintéticos e o leitor no computador. A validação física da fatia 1 permanece pendente, incluindo sincronismo dos microfones, medição das perdas no equipamento, gravação no cartão e visualização local do espectro.
