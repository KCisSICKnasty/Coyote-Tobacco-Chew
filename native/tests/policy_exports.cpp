#include "../minimal/plugin.cpp"
extern "C" __declspec(dllexport) int CoyoteTestClassify(const U8* bytes) {
    return bytes ? Coyote::Classify(bytes) : -1;
}
extern "C" __declspec(dllexport) int CoyoteTestQuestMarkerSiteClassify(const U8* bytes, U32 profile, U32 site) {
    if (!bytes || profile > 2 || site > 1) return -1;
    return Coyote::QuestMarkerSiteClassify(bytes, Coyote::questMarkerProfiles[profile].sites[site]);
}
extern "C" __declspec(dllexport) int CoyoteTestQuestMarkerProfileClassify(const U8* site0, const U8* site1, U32 profile) {
    if (!site0 || !site1 || profile > 2) return -1;
    return Coyote::QuestMarkerProfileClassify(site0, site1, Coyote::questMarkerProfiles[profile]);
}
extern "C" __declspec(dllexport) U64 CoyoteTestWaterRva(U32 runtime) {
    return Coyote::WaterRva(runtime);
}
extern "C" __declspec(dllexport) U64 CoyoteTestLaserRva(U32 runtime) {
    return CoyoteLaser::SiteRva(runtime);
}
