# A3 — Resposta dos percursos acústicos no computador

A etapa A3 do [plano de simulação](plano-simulacao.md) recupera o ganho e o atraso dos oito percursos entre dois alto-falantes e quatro microfones. O ensaio virtual começa com os percursos diretos e é repetido com um eco controlado por percurso. Em cada cenário, um alto-falante emite por vez e os quatro microfones registram a mesma janela a 48 kHz.

## Executar e conferir

Na raiz do repositório, ative o ambiente Python da [verificação local](fatos-da-base.md) e execute:

```bash
mkdir -p build
python -m simulation.demo_a3 --saida build/percursos-a3.csv --fuso America/Sao_Paulo --semente 42
```

Use um nome novo em cada execução. A semente recria a sonda de 2.048 amostras. O horário UTC indica o instante da execução e o fuso IANA indica a instalação simulada.

Abra o CSV e confira as 24 linhas com origem `simulado`. O cenário `sem_eco` tem oito linhas do percurso direto. O cenário `com_eco` tem oito linhas do percurso direto e oito do eco. O CSV guarda os identificadores de alto-falante e microfone, o atraso em amostras e milissegundos, o ganho linear com sinal e os erros em relação às referências injetadas. As gravações sintéticas ficam na memória.

| Cenário | Alto-falante → microfone | Componente | Atraso | Ganho linear |
| --- | --- | --- | --- | --- |
| Sem eco | 1 → 3 | Direto | 104 amostras (≈2,167 ms) | 0,32 |
| Com eco | 1 → 3 | Direto | 104 amostras (≈2,167 ms) | 0,32 |
| Com eco | 1 → 3 | Eco | 193 amostras (≈4,021 ms) | 0,44 |

O exemplo recupera todos os atrasos com erro de zero amostras e todos os ganhos com erro absoluto abaixo de 10⁻¹². O maior pico do percurso 1 → 3 corresponde ao eco. A ordem de chegada permite reconhecer o componente direto. Em outros percursos, o sinal negativo do ganho identifica a inversão de polaridade do eco.

## Modelo e limites

O ganho é a razão entre as amplitudes simuladas, com sinal. O simulador usa convolução linear da sonda com uma resposta impulsiva de 512 amostras. Cada componente é uma cópia deslocada da sonda, multiplicada pelo seu ganho. Os ganhos e atrasos verdadeiros entram na simulação e na comparação do CSV.

O estimador recebe a sonda conhecida e as quatro gravações completas, incluindo a cauda. Ele divide o espectro de cada gravação pelo espectro da sonda e retorna ao domínio do tempo. Os componentes com ganho absoluto de pelo menos 10⁻⁶ são ordenados por atraso. Esse limiar separa os componentes do erro numérico em sinais sintéticos ideais. Se a sonda tiver frequências com energia insuficiente para a divisão, o estimador rejeita a entrada.

A resolução é de uma amostra (≈20,83 µs a 48 kHz). Componentes que chegam na mesma amostra somam seus ganhos e aparecem juntos. O modelo assume atrasos inteiros, ganhos constantes, referência temporal comum e gravações sem ruído, saturação, perdas ou reverberação difusa. Os ganhos e atrasos são definidos diretamente. A geometria da sala, os transdutores e a latência eletrônica não fazem parte deste exemplo. Calibração, latência real e repetibilidade física continuam pendentes.
