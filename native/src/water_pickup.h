#pragma once
#include <F4SE/F4SE.h>
#include <array>
#include <cstddef>
#include <cstdint>
#include <cstring>
#include <filesystem>

namespace Coyote
{
    inline void ApplyWaterPickup(const REL::Version& runtime, const std::filesystem::path& config)
    {
        if (config.empty() || GetPrivateProfileIntW(L"General", L"Enabled", 1, config.c_str()) != 1 ||
            GetPrivateProfileIntW(L"Fixes", L"InWaterPickup", 0, config.c_str()) != 1) {
            REX::INFO("InWaterPickup: disabled");
            return;
        }
        if (GetModuleHandleW(L"InWaterPickupFix.dll")) {
            REX::INFO("InWaterPickup: skipped; standalone InWaterPickupFix.dll present");
            return;
        }
        if (runtime != REL::Version{1, 11, 240, 0}) {
            REX::WARN("InWaterPickup: skipped; patch-site bytes verified only for 1.11.240.0");
            return;
        }
        constexpr std::size_t rva = 0x00C81052;
        constexpr std::array<std::uint8_t, 24> expected{
            0x0F, 0x85, 0xBD, 0x00, 0x00, 0x00, 0x8B, 0x43,
            0x10, 0xC1, 0xE8, 0x17, 0xA8, 0x01, 0x0F, 0x85,
            0xAF, 0x00, 0x00, 0x00, 0xD1, 0xE9, 0xF6, 0xC1
        };
        auto* base = reinterpret_cast<std::uint8_t*>(GetModuleHandleW(nullptr));
        if (!base) {
            REX::WARN("InWaterPickup: skipped; executable unavailable");
            return;
        }
        const auto* dos = reinterpret_cast<const IMAGE_DOS_HEADER*>(base);
        if (dos->e_magic != IMAGE_DOS_SIGNATURE || dos->e_lfanew <= 0 || dos->e_lfanew > 0x100000) {
            REX::WARN("InWaterPickup: skipped; invalid executable header");
            return;
        }
        const auto* nt = reinterpret_cast<const IMAGE_NT_HEADERS64*>(base + dos->e_lfanew);
        if (nt->Signature != IMAGE_NT_SIGNATURE || nt->OptionalHeader.Magic != IMAGE_NT_OPTIONAL_HDR64_MAGIC ||
            nt->FileHeader.Machine != IMAGE_FILE_MACHINE_AMD64 || nt->OptionalHeader.SizeOfImage < rva + expected.size()) {
            REX::WARN("InWaterPickup: skipped; unexpected executable image");
            return;
        }
        bool executableSection = false;
        const auto* sections = IMAGE_FIRST_SECTION(nt);
        for (unsigned i = 0; i < nt->FileHeader.NumberOfSections; ++i) {
            const auto start = static_cast<std::size_t>(sections[i].VirtualAddress);
            const auto size = static_cast<std::size_t>(sections[i].Misc.VirtualSize);
            if (start <= rva && size >= expected.size() && rva - start <= size - expected.size() &&
                (sections[i].Characteristics & IMAGE_SCN_MEM_EXECUTE) != 0) {
                executableSection = true;
                break;
            }
        }
        auto* site = base + rva;
        MEMORY_BASIC_INFORMATION memory{};
        if (!executableSection || !VirtualQuery(site, &memory, sizeof(memory)) || memory.State != MEM_COMMIT ||
            memory.AllocationBase != base || (memory.Protect & (PAGE_GUARD | PAGE_NOACCESS)) != 0 ||
            (memory.Protect & (PAGE_EXECUTE_READ | PAGE_EXECUTE_READWRITE | PAGE_EXECUTE_WRITECOPY)) == 0 ||
            reinterpret_cast<std::uintptr_t>(site) + expected.size() > reinterpret_cast<std::uintptr_t>(memory.BaseAddress) + memory.RegionSize) {
            REX::WARN("InWaterPickup: skipped; patch site is not readable executable image memory");
            return;
        }
        auto patched = expected;
        patched[2] = patched[3] = patched[4] = patched[5] = 0;
        if (std::memcmp(site, patched.data(), patched.size()) == 0) {
            REX::INFO("InWaterPickup: already fixed");
            return;
        }
        if (std::memcmp(site, expected.data(), expected.size()) != 0) {
            REX::WARN("InWaterPickup: skipped; unknown or conflicting instruction bytes");
            return;
        }
        DWORD oldProtection{};
        if (!VirtualProtect(site + 2, sizeof(std::uint32_t), PAGE_EXECUTE_READWRITE, &oldProtection)) {
            REX::ERROR("InWaterPickup: skipped; page protection change failed");
            return;
        }
        if (std::memcmp(site, expected.data(), expected.size()) != 0) {
            DWORD ignored{};
            const auto restored = VirtualProtect(site + 2, sizeof(std::uint32_t), oldProtection, &ignored);
            REX::WARN("InWaterPickup: skipped; bytes changed before write; protection restored={}", restored != 0);
            return;
        }
        const std::uint32_t displacement = 0;
        std::memcpy(site + 2, &displacement, sizeof(displacement));
        const auto flushed = FlushInstructionCache(GetCurrentProcess(), site, 6);
        DWORD ignored{};
        const auto restored = VirtualProtect(site + 2, sizeof(std::uint32_t), oldProtection, &ignored);
        if (!flushed || !restored) {
            REX::ERROR("InWaterPickup: patch written but cache flush={} and page protection restore={}; validation failed", flushed != 0, restored != 0);
            return;
        }
        REX::INFO("InWaterPickup: applied guarded 1.11.240 patch; original fix by psydel");
    }
}
