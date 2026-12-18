#include "radio_policy.h"
#include <cassert>
#include <cstdio>
int main() {
    unsigned count = 0;
    for (unsigned mask=0; mask<16; ++mask) {
        for (unsigned priority=0; priority<8; ++priority) {
            auto d=CoyoteRadio::Evaluate(mask&1,mask&2,mask&4,mask&8,priority,100.0f);
            bool active=(mask&1)&&(mask&2)&&(mask&8)&&priority<=4;
            assert(d.replacePriority==active);
            assert(d.replaceDistance==(active&&bool(mask&4)));
            if (d.replaceDistance) assert(d.distanceSquared==(priority==4?0.0f:10000.0f));
            ++count;
        }
    }
    const float bad[]={-1.0f,std::numeric_limits<float>::infinity(),-std::numeric_limits<float>::infinity(),std::numeric_limits<float>::quiet_NaN(),std::numeric_limits<float>::max()};
    for (float value:bad) {
        for (unsigned priority=0;priority<4;++priority) {
            auto d=CoyoteRadio::Evaluate(true,true,true,true,priority,value);
            assert(d.replacePriority&&!d.replaceDistance);
            ++count;
        }
        auto d=CoyoteRadio::Evaluate(true,true,true,true,4,value);
        assert(d.replaceDistance&&d.distanceSquared==0.0f);
        ++count;
    }
    for(unsigned mask=0;mask<8;++mask) {
        assert(CoyoteRadio::PreventHide(mask&1,mask&2,mask&4)==(mask==7));
        ++count;
    }
    assert(CoyoteRadio::Evaluate(true,true,true,true,0,0).distanceSquared==0);
    std::printf("%u radio policy cases passed\n",count+1);
}
