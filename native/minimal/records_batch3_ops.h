#pragma once

#include <cstdint>

extern "C" {
    struct MEMORY_BASIC_INFORMATION {
        void* BaseAddress;
        void* AllocationBase;
        uint32_t AllocationProtect;
        uint16_t PartitionId;
        size_t RegionSize;
        uint32_t State;
        uint32_t Protect;
        uint32_t Type;
    };

    __declspec(dllimport) size_t __stdcall VirtualQuery(
        const void* lpAddress,
        MEMORY_BASIC_INFORMATION* lpBuffer,
        size_t dwLength
    );
}

namespace CoyoteRecords {

enum class OpResult : uint8_t {
    Applied = 0,
    AlreadyChanged = 1,
    SkippedInvalidPtr = 2,
    SkippedDisabled = 3
};

inline bool IsReadableRange(const void* addr, size_t len) noexcept {
    if (!addr || len == 0) {
        return false;
    }
    const uintptr_t start = reinterpret_cast<uintptr_t>(addr);
    if (start < 0x10000ULL) {
        return false;
    }
    MEMORY_BASIC_INFORMATION mbi{};
    if (VirtualQuery(addr, &mbi, sizeof(mbi)) != sizeof(mbi)) {
        return false;
    }
    if (mbi.State != 0x1000U) {
        return false;
    }
    const uint32_t prot = mbi.Protect & 0xFFU;
    const bool readable =
        prot == 0x02U ||
        prot == 0x04U ||
        prot == 0x08U ||
        prot == 0x20U ||
        prot == 0x40U ||
        prot == 0x80U;
    if (!readable) {
        return false;
    }
    const uintptr_t region_end = reinterpret_cast<uintptr_t>(mbi.BaseAddress) + mbi.RegionSize;
    return (start + len) <= region_end;
}

template <typename T>
inline OpResult ApplyGuardedScalar(void* form_base, uint32_t offset, T expected_vanilla, T patched_value) noexcept {
    uint8_t* target_ptr = reinterpret_cast<uint8_t*>(form_base) + offset;
    if (!IsReadableRange(target_ptr, sizeof(T))) {
        return OpResult::SkippedInvalidPtr;
    }
    T* typed_ptr = reinterpret_cast<T*>(target_ptr);
    if (*typed_ptr != expected_vanilla) {
        return OpResult::AlreadyChanged;
    }
    *typed_ptr = patched_value;
    return OpResult::Applied;
}

template <typename T>
inline OpResult ApplyGuardedMaskedFlag(void* form_base, uint32_t offset, T mask, T expected_vanilla_bits, T patched_bits) noexcept {
    uint8_t* target_ptr = reinterpret_cast<uint8_t*>(form_base) + offset;
    if (!IsReadableRange(target_ptr, sizeof(T))) {
        return OpResult::SkippedInvalidPtr;
    }
    T* typed_ptr = reinterpret_cast<T*>(target_ptr);
    const T current = *typed_ptr;
    if ((current & mask) != (expected_vanilla_bits & mask)) {
        return OpResult::AlreadyChanged;
    }
    *typed_ptr = (current & ~mask) | (patched_bits & mask);
    return OpResult::Applied;
}

template <typename T>
inline OpResult ApplyGuardedNestedScalar(void* form_base, uint32_t ptr_offset, uint32_t field_offset, T expected_vanilla, T patched_value) noexcept {
    uint8_t* holder_ptr = reinterpret_cast<uint8_t*>(form_base) + ptr_offset;
    if (!IsReadableRange(holder_ptr, sizeof(void*))) {
        return OpResult::SkippedInvalidPtr;
    }
    uint8_t* sub_struct = *reinterpret_cast<uint8_t**>(holder_ptr);
    if (!sub_struct) {
        return OpResult::SkippedInvalidPtr;
    }
    return ApplyGuardedScalar<T>(sub_struct, field_offset, expected_vanilla, patched_value);
}

template <typename T>
inline OpResult ApplyGuardedNestedMaskedFlag(void* form_base, uint32_t ptr_offset, uint32_t field_offset, T mask, T expected_vanilla_bits, T patched_bits) noexcept {
    uint8_t* holder_ptr = reinterpret_cast<uint8_t*>(form_base) + ptr_offset;
    if (!IsReadableRange(holder_ptr, sizeof(void*))) {
        return OpResult::SkippedInvalidPtr;
    }
    uint8_t* sub_struct = *reinterpret_cast<uint8_t**>(holder_ptr);
    if (!sub_struct) {
        return OpResult::SkippedInvalidPtr;
    }
    return ApplyGuardedMaskedFlag<T>(sub_struct, field_offset, mask, expected_vanilla_bits, patched_bits);
}

inline OpResult ApplyGuardedFloat(void* form_base, uint32_t offset, float expected_vanilla, float patched_value, float epsilon = 1e-6f) noexcept {
    uint8_t* target_ptr = reinterpret_cast<uint8_t*>(form_base) + offset;
    if (!IsReadableRange(target_ptr, sizeof(float))) {
        return OpResult::SkippedInvalidPtr;
    }
    float* typed_ptr = reinterpret_cast<float*>(target_ptr);
    const float diff = (*typed_ptr > expected_vanilla) ? (*typed_ptr - expected_vanilla) : (expected_vanilla - *typed_ptr);
    if (diff > epsilon) {
        return OpResult::AlreadyChanged;
    }
    *typed_ptr = patched_value;
    return OpResult::Applied;
}

}
