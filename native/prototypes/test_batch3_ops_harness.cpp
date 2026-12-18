#include "../minimal/records_batch3_ops.h"
#include <cstdint>

extern "C" int _fltused = 0;

extern "C" {

__declspec(dllexport) uint8_t __stdcall TestNestedScalarU32(
    void* form_base,
    uint32_t ptr_offset,
    uint32_t field_offset,
    uint32_t expected_vanilla,
    uint32_t patched_value
) {
    return static_cast<uint8_t>(
        CoyoteRecords::ApplyGuardedNestedScalar<uint32_t>(
            form_base,
            ptr_offset,
            field_offset,
            expected_vanilla,
            patched_value
        )
    );
}

__declspec(dllexport) uint8_t __stdcall TestNestedMaskedFlagU16(
    void* form_base,
    uint32_t ptr_offset,
    uint32_t field_offset,
    uint16_t mask,
    uint16_t expected_vanilla_bits,
    uint16_t patched_bits
) {
    return static_cast<uint8_t>(
        CoyoteRecords::ApplyGuardedNestedMaskedFlag<uint16_t>(
            form_base,
            ptr_offset,
            field_offset,
            mask,
            expected_vanilla_bits,
            patched_bits
        )
    );
}

__declspec(dllexport) uint8_t __stdcall TestGuardedFloat(
    void* form_base,
    uint32_t offset,
    float expected_vanilla,
    float patched_value,
    float epsilon
) {
    return static_cast<uint8_t>(
        CoyoteRecords::ApplyGuardedFloat(
            form_base,
            offset,
            expected_vanilla,
            patched_value,
            epsilon
        )
    );
}

}
