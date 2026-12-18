#pragma once
#include <cmath>
#include <cstdint>
#include <limits>
namespace CoyoteRadio {
struct Decision {
    bool replaceDistance;
    bool replacePriority;
    float distanceSquared;
    std::uint32_t priority;
};
inline Decision Evaluate(bool enabled, bool radio, bool listening, bool itemValid, std::uint32_t requestedPriority, float maximumDistance) {
    Decision result{};
    if (!enabled || !radio || !itemValid || requestedPriority > 4) return result;
    result.replacePriority = true;
    result.priority = requestedPriority;
    if (!listening) return result;
    if (requestedPriority == 4) {
        result.replaceDistance = true;
        return result;
    }
    if (!std::isfinite(maximumDistance) || maximumDistance < 0.0f || maximumDistance > std::sqrt(std::numeric_limits<float>::max())) return result;
    result.distanceSquared = maximumDistance * maximumDistance;
    if (!std::isfinite(result.distanceSquared)) return result;
    result.replaceDistance = true;
    return result;
}
inline bool PreventHide(bool enabled, bool requested, bool validEvent) {
    return enabled && requested && validEvent;
}
}
