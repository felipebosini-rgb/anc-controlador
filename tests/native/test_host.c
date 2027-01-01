#include "unity.h"
#include <float.h>
#include <limits.h>
#include <stdint.h>

void setUp(void) {}
void tearDown(void) {}

static void test_host_can_represent_audio_samples(void) {
    TEST_ASSERT_EQUAL_INT(8, CHAR_BIT);
    TEST_ASSERT_EQUAL_UINT(4, sizeof(int32_t));
    TEST_ASSERT_GREATER_OR_EQUAL_INT(24, FLT_MANT_DIG);
    TEST_ASSERT_EQUAL_INT32(-8388608, (int32_t)(float)-8388608);
    TEST_ASSERT_EQUAL_INT32(8388607, (int32_t)(float)8388607);
}

int main(void) {
    UNITY_BEGIN();
    RUN_TEST(test_host_can_represent_audio_samples);
    return UNITY_END();
}
