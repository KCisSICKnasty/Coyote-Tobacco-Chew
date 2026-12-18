#include <F4SE/F4SE.h>
#include <array>
#include <filesystem>
#include <string>
#include "water_pickup.h"

namespace Coyote
{
    constexpr std::array runtimes{
        REL::Version{1, 10, 163, 0},
        REL::Version{1, 10, 984, 0},
        REL::Version{1, 11, 221, 0},
        REL::Version{1, 11, 240, 0}
    };

    bool IsTargetRuntime(const REL::Version& version)
    {
        for (const auto& target : runtimes) {
            if (version == target) {
                return true;
            }
        }
        return false;
    }

    std::filesystem::path ConfigPath()
    {
        HMODULE module{};
        const auto address = reinterpret_cast<LPCWSTR>(&ConfigPath);
        if (!GetModuleHandleExW(GET_MODULE_HANDLE_EX_FLAG_FROM_ADDRESS | GET_MODULE_HANDLE_EX_FLAG_UNCHANGED_REFCOUNT, address, &module)) {
            return {};
        }
        std::wstring buffer(32768, L'\0');
        const auto size = GetModuleFileNameW(module, buffer.data(), static_cast<DWORD>(buffer.size()));
        if (!size || size >= buffer.size()) {
            return {};
        }
        buffer.resize(size);
        return std::filesystem::path(buffer).parent_path() / L"coyotetobaccochew.ini";
    }

    void ApplyPoisonDataPort()
    {
        const auto path = ConfigPath();
        if (path.empty() || GetPrivateProfileIntW(L"General", L"Enabled", 1, path.c_str()) != 1) {
            REX::INFO("Coyote Tobacco Chew: all fixes disabled by master switch or configuration path unavailable");
            return;
        }
        if (GetPrivateProfileIntW(L"Fixes", L"PoisonResistanceDataPort", 0, path.c_str()) != 1) {
            REX::INFO("PoisonResistanceDataPort: disabled; experimental source prototype");
            return;
        }
        const auto* values = RE::ActorValue::GetSingleton();
        if (!values || !values->perception || !values->poisonResistance) {
            REX::WARN("PoisonResistanceDataPort: skipped; expected actor values unavailable");
            return;
        }
        constexpr std::array<std::uint32_t, 2> targets{0x0006D2E3, 0x00130DBE};
        for (const auto id : targets) {
            auto* effect = RE::TESForm::GetFormByID<RE::EffectSetting>(id);
            if (!effect) {
                REX::WARN("PoisonResistanceDataPort: {:08X} missing or wrong form type", id);
                continue;
            }
            if (!effect->data.resistVariable) {
                REX::INFO("PoisonResistanceDataPort: {:08X} already corrected", id);
                continue;
            }
            const auto* winner = effect->GetFile(-1);
            if (!winner || _stricmp(winner->filename, "Fallout4.esm") != 0) {
                REX::INFO("PoisonResistanceDataPort: {:08X} overridden; preserving installed fix or custom behavior", id);
                continue;
            }
            if (effect->data.primaryAV != values->perception ||
                effect->data.resistVariable != values->poisonResistance ||
                effect->data.archetype != RE::EffectArchetypes::ArchetypeID::kValueModifier) {
                REX::WARN("PoisonResistanceDataPort: {:08X} unexpected data; unchanged", id);
                continue;
            }
            effect->data.resistVariable = nullptr;
            REX::INFO("PoisonResistanceDataPort: {:08X} resistance reference cleared", id);
        }
    }

    REL::Version loadedRuntime{};

    void OnMessage(F4SE::MessagingInterface::Message* message)
    {
        if (!message) {
            return;
        }
        if (message->type == F4SE::MessagingInterface::kPostLoad) {
            ApplyWaterPickup(loadedRuntime, ConfigPath());
        }
        if (message->type == F4SE::MessagingInterface::kGameDataReady && message->data) {
            ApplyPoisonDataPort();
        }
    }
}

F4SE_PLUGIN_VERSION = []() noexcept {
    F4SE::PluginVersionData data{};
    data.PluginVersion({0, 0, 0, 0});
    data.PluginName("coyotetobaccochew");
    data.AuthorName("kcissicknasty");
    data.UsesAddressLibrary(true);
    data.UsesSigScanning(false);
    data.IsLayoutDependent(true);
    data.HasNoStructUse(false);
    data.CompatibleVersions({{1, 10, 163, 0}, {1, 10, 984, 0}, {1, 11, 221, 0}, {1, 11, 240, 0}});
    return data;
}();

F4SE_EXPORT bool F4SEPlugin_Query(const F4SE::QueryInterface* f4se, F4SE::PluginInfo* info)
{
    if (!f4se || !info) {
        return false;
    }
    info->infoVersion = F4SE::PluginInfo::kVersion;
    info->name = "coyotetobaccochew";
    info->version = 0;
    return !f4se->IsEditor() && Coyote::IsTargetRuntime(f4se->RuntimeVersion());
}

F4SE_PLUGIN_LOAD(const F4SE::LoadInterface* f4se)
{
    if (!f4se || f4se->IsEditor() || !Coyote::IsTargetRuntime(f4se->RuntimeVersion())) {
        return false;
    }
    F4SE::Init(f4se, {.log = true, .logName = "coyotetobaccochew", .trampoline = false, .hook = false});
    Coyote::loadedRuntime = f4se->RuntimeVersion();
    const auto* messaging = F4SE::GetMessagingInterface();
    if (!messaging || !messaging->RegisterListener(Coyote::OnMessage)) {
        REX::ERROR("Coyote initialization failed: messaging unavailable");
        return false;
    }
    REX::INFO("Coyote Tobacco Chew development prototype by kcissicknasty; water-pickup and poison modules are uncompiled development source; ESP-limit expansion is not implemented");
    return true;
}
