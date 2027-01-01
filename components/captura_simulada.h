#ifndef ANC_CAPTURA_SIMULADA_H
#define ANC_CAPTURA_SIMULADA_H

#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>

enum {
    ANC_TAXA_HZ = 48000,
    ANC_CANAIS = 4,
    ANC_QUADROS_POR_BLOCO = 480,
    ANC_AMOSTRAS_POR_BLOCO = ANC_QUADROS_POR_BLOCO * ANC_CANAIS,
    ANC_BYTES_POR_BLOCO = ANC_AMOSTRAS_POR_BLOCO * 3
};

typedef struct {
    uint32_t blocos_previstos;
    uint32_t proximo_bloco;
    uint32_t blocos_perdidos;
} anc_captura;

void anc_captura_iniciar(anc_captura *captura, uint32_t blocos_previstos);

/* Cada quadro contém os quatro canais do mesmo instante. A entrada é PCM24 little-endian.
 * Em caso de erro (tamanho, bloco repetido ou fora da faixa), a captura não avança. */
bool anc_captura_ler(anc_captura *captura, uint32_t indice, const uint8_t *pcm, size_t bytes,
                     int32_t *amostras, size_t quantidade);

void anc_captura_encerrar(anc_captura *captura);
uint64_t anc_captura_quadros_perdidos(const anc_captura *captura);

#endif
