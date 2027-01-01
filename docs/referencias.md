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

## Ferramentas da fatia 0

As ferramentas de desenvolvimento ficam fora do produto embarcado. As versões estão em [requirements-dev.txt](../requirements-dev.txt) e no [fluxo de qualidade](../.github/workflows/quality.yml).

- [Ruff](https://github.com/astral-sh/ruff), [Pytest](https://github.com/pytest-dev/pytest), [Lizard](https://github.com/terryyin/lizard) e [Unity 2.6.1](https://github.com/ThrowTheSwitch/Unity/tree/v2.6.1) usam MIT.
- [detect-secrets](https://github.com/Yelp/detect-secrets) usa Apache-2.0. [Clang-format](https://github.com/llvm/llvm-project/tree/main/clang/tools/clang-format) integra o LLVM, sob Apache-2.0 com exceções LLVM. Seu uso aqui é externo, para formatação.
