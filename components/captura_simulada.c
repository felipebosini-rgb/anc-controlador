#include "captura_simulada.h"

void anc_captura_iniciar(anc_captura *captura, uint32_t blocos_previstos) {
    *captura = (anc_captura){.blocos_previstos = blocos_previstos};
}

bool anc_captura_ler(anc_captura *captura, uint32_t indice, const uint8_t *pcm, size_t bytes,
                     int32_t *amostras, size_t quantidade) {
    if (indice < captura->proximo_bloco || indice >= captura->blocos_previstos || pcm == NULL ||
        bytes != ANC_BYTES_POR_BLOCO || amostras == NULL || quantidade != ANC_AMOSTRAS_POR_BLOCO) {
        return false;
    }

    for (size_t i = 0; i < quantidade; i++) {
        const uint8_t *sample = pcm + i * 3;
        uint32_t bits =
            (uint32_t)sample[0] | ((uint32_t)sample[1] << 8) | ((uint32_t)sample[2] << 16);
        int32_t valor = (int32_t)bits;
        amostras[i] = bits < UINT32_C(0x800000) ? valor : valor - INT32_C(0x1000000);
    }

    captura->blocos_perdidos += indice - captura->proximo_bloco;
    captura->proximo_bloco = indice + 1U;
    return true;
}

void anc_captura_encerrar(anc_captura *captura) {
    captura->blocos_perdidos += captura->blocos_previstos - captura->proximo_bloco;
    captura->proximo_bloco = captura->blocos_previstos;
}

uint64_t anc_captura_quadros_perdidos(const anc_captura *captura) {
    return (uint64_t)captura->blocos_perdidos * ANC_QUADROS_POR_BLOCO;
}
