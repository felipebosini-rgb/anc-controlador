# Catálogo de projetos abertos

Triagem inicial em 01/01/2027. Estes projetos são referências para avaliação. Antes de integrar qualquer trecho, registrar versão ou commit, arquivo de licença, atribuições e dependências transitivas. Uma licença indicada na página principal pode variar em arquivos individuais. Sem licença confirmada, limitar o uso ao estudo conceitual.

| Projeto | Licença indicada | Uso a avaliar |
| --- | --- | --- |
| [ESP-IDF](https://github.com/espressif/esp-idf/tree/master/examples/peripherals/i2s) | Apache-2.0 no projeto | Aquisição TDM com ES7210 e entrada e saída simultâneas. Adaptar o exemplo para impedir gravação bruta por padrão. |
| [ESP-DSP](https://github.com/espressif/esp-dsp) | Apache-2.0 | FFT, produto escalar e filtros no ESP32-S3. Medir custo por bloco. |
| [adafilt](https://github.com/fhchl/adafilt/blob/master/examples/fxLMS.py) | MIT | Referência Python para atraso do processamento em blocos e caminho secundário. |
| [ANC-Implementation](https://github.com/iancraz/ANC-Implementation) | MIT | Síntese de harmônicas sincronizada à rotação. |
| [fxlms-anc](https://github.com/Moonwolf711/fxlms-anc) | MIT | Ensaiar erros de polaridade, ganho e atraso do modelo. |
| [pyroomacoustics](https://github.com/LCAV/pyroomacoustics) | MIT | Comparar posições e reflexões. Confrontar os graves com medições reais. |
| [pyfar](https://github.com/pyfar/pyfar) | A confirmar na versão selecionada | Deconvolução e estimativa de atraso entre canais. |
| [ANC_algorithm](https://github.com/ANC-Research/ANC_algorithm) | A confirmar | Comparar formulações multicanais. |
| [Real-time-ANC](https://github.com/DeekshaBandi/Real-time-ANC) | A confirmar | Estudar a execução do filtro em C. |
| [Multichannel Virtual Sensing ANC](https://github.com/ShiDongyuan/Multichannel_Virtual_Sensing_ANC) | A confirmar | Estudar a estimativa em pontos sem sensores. |
| [Noise Cancellation for Automobiles](https://github.com/RezzaMir/Noise-Cancellation-For-Automobiles) | MIT | Estudar ensaios automotivos para a fatia 6. |

## Evidências de uso por terceiros

Triagem de 01/01/2027. Os resultados abaixo são dos trabalhos citados. A equipe ainda não os reproduziu no ANC-Controlador.

| Candidato | Evidência encontrada | Limite e próximo teste |
| --- | --- | --- |
| ESP-DSP | [Comparação de FFT no ESP32-S3](https://github.com/guido57/esp32s3_n16r8_espidf_espdsp_fft/blob/main/README.md). Para 4.096 pontos com entrada real em SRAM interna, o autor reportou 1,689 ms com ESP-DSP e 2,105 ms com Kiss FFT. | Resultado de uma operação isolada. Repetir no hardware escolhido com quatro canais e medir a variação do tempo sob carga. |
| Pyroomacoustics | [Forum Acusticum 2025, seção 4](https://dael.euracoustics.org/confs/fa2025/data/articles/000565.pdf) usou a biblioteca para gerar respostas em uma sala reverberante e avaliar filtros adaptativos. [DAS/DAGA 2025](https://pub.dega-akustik.de/DAS-DAGA_2025/files/upload/paper/49.pdf) usou 50 mil cenários sintéticos sem reflexões em um estudo de sensoriamento virtual. | Evidência de uso em simulação. Comparar com respostas medidas na faixa de 40 a 200 Hz antes de dimensionar uma instalação. |
| ANC-Implementation, adafilt e fxlms-anc | A busca pelos repositórios específicos não localizou relatos independentes suficientes de uso bem-sucedido em ANC comparável. | Candidatos a estudo em A4 e A5. Avaliar o módulo exato com sinais conhecidos, variação de fase e atraso. Separar a validação do algoritmo da validação do código. |

As demais entradas seguem em triagem. Para cada nova avaliação, registrar no contrato a função, a versão consultada, os links de uso independente, as limitações, a licença, os resultados comparativos e o motivo da escolha. Seguir as [premissas de seleção](premissas.md#avaliação-de-soluções-abertas).

## Ferramentas da fatia 0

As ferramentas de desenvolvimento ficam fora do produto embarcado. As versões estão em [requirements-dev.txt](../requirements-dev.txt) e no [fluxo de qualidade](../.github/workflows/quality.yml).

- [Ruff](https://github.com/astral-sh/ruff), [Pytest](https://github.com/pytest-dev/pytest), [Lizard](https://github.com/terryyin/lizard) e [Unity 2.6.1](https://github.com/ThrowTheSwitch/Unity/tree/v2.6.1) usam MIT.
- [detect-secrets](https://github.com/Yelp/detect-secrets) usa Apache-2.0. [Clang-format](https://github.com/llvm/llvm-project/tree/main/clang/tools/clang-format) integra o LLVM, sob Apache-2.0 com exceções LLVM. Seu uso aqui é externo, para formatação.
