#include "captura_simulada.h"
#include "unity.h"

static uint8_t pcm[ANC_BYTES_POR_BLOCO];
static int32_t amostras[ANC_AMOSTRAS_POR_BLOCO];
static anc_captura captura;

void setUp(void) { anc_captura_iniciar(&captura, 8); }
void tearDown(void) {}

static bool ler(uint32_t indice) {
    return anc_captura_ler(&captura, indice, pcm, sizeof(pcm), amostras, ANC_AMOSTRAS_POR_BLOCO);
}

static void test_le_quatro_canais_por_quadro_em_pcm24(void) {
    const uint8_t dois_quadros[] = {
        0x00, 0x00, 0x80, 0xFF, 0xFF, 0x7F, 0xFF, 0xFF, 0xFF, 0x56, 0x34, 0x12,
        0x00, 0x00, 0x00, 0x01, 0x00, 0x00, 0x00, 0x01, 0x00, 0x00, 0x00, 0x01,
    };
    for (size_t i = 0; i < sizeof(dois_quadros); i++)
        pcm[i] = dois_quadros[i];
    pcm[sizeof(pcm) - 3] = 2;
    const int32_t esperado[] = {-8388608, 8388607, -1, 0x123456, 0, 1, 256, 65536};
    TEST_ASSERT_TRUE(ler(0));
    TEST_ASSERT_EQUAL_INT32_ARRAY(esperado, amostras, sizeof(esperado) / sizeof(esperado[0]));
    TEST_ASSERT_EQUAL_INT32(2, amostras[ANC_AMOSTRAS_POR_BLOCO - 1]);
    TEST_ASSERT_EQUAL_UINT32(0, captura.blocos_perdidos);
}

static void test_conta_perdas_no_inicio_meio_e_fim(void) {
    const uint32_t recebidos[] = {1, 2, 5};
    for (size_t i = 0; i < sizeof(recebidos) / sizeof(recebidos[0]); i++)
        TEST_ASSERT_TRUE(ler(recebidos[i]));
    TEST_ASSERT_EQUAL_UINT32(3, captura.blocos_perdidos);
    anc_captura_encerrar(&captura);
    anc_captura_encerrar(&captura);
    TEST_ASSERT_EQUAL_UINT32(5, captura.blocos_perdidos);
    TEST_ASSERT_EQUAL_UINT32(2400, anc_captura_quadros_perdidos(&captura));
    TEST_ASSERT_FALSE(ler(7));
}

static void test_recusa_entrada_invalida_sem_avancar(void) {
    TEST_ASSERT_FALSE(
        anc_captura_ler(&captura, 1, pcm, sizeof(pcm) - 1, amostras, ANC_AMOSTRAS_POR_BLOCO));
    TEST_ASSERT_FALSE(
        anc_captura_ler(&captura, 1, pcm, sizeof(pcm), amostras, ANC_AMOSTRAS_POR_BLOCO - 1));
    TEST_ASSERT_FALSE(ler(8));
    TEST_ASSERT_EQUAL_UINT32(0, captura.proximo_bloco);
    TEST_ASSERT_TRUE(ler(0));
    TEST_ASSERT_FALSE(ler(0));
    TEST_ASSERT_EQUAL_UINT32(1, captura.proximo_bloco);
    TEST_ASSERT_EQUAL_UINT32(0, captura.blocos_perdidos);
}

static void test_conta_todos_os_quadros_quando_nenhum_bloco_chega(void) {
    anc_captura_encerrar(&captura);
    TEST_ASSERT_EQUAL_UINT32(3840, anc_captura_quadros_perdidos(&captura));
}

int main(void) {
    UNITY_BEGIN();
    RUN_TEST(test_le_quatro_canais_por_quadro_em_pcm24);
    RUN_TEST(test_conta_perdas_no_inicio_meio_e_fim);
    RUN_TEST(test_recusa_entrada_invalida_sem_avancar);
    RUN_TEST(test_conta_todos_os_quadros_quando_nenhum_bloco_chega);
    return UNITY_END();
}
