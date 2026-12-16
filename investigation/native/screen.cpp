// Independent first-decision check, one game and contract at a time.
#include "screen.hpp"
#include <cstdint>
#include <fstream>
#include <iostream>
#include <string>

struct Raw {
    std::int32_t game, kind, pts, code;
    std::int64_t t,kick;
    double p;
};
static_assert(sizeof(Raw)==40);

static void emit(const Raw&r,const std::vector<confirm::Update>& tape) {
    for(int age:{5,60,120,900}) {
        auto out=confirm::search(tape,r.kick-900000,age*1000LL);
        for (int j=0;j<2;++j) {
            const auto& k=out[j];
            if (k.time<0) continue;
            std::cout << r.game << ' ' << r.kind << ' ' << r.pts << ' ' << age << ' ' << j << ' '
                      << k.time << ' ' << k.left << ' ' << k.right << ' ' << k.first << ' '
                      << k.spare << '\n';
        }
    }
}

int main(int argc,char** argv) {
    const uint16_t probe = 1;
    if (*reinterpret_cast<const unsigned char*>(&probe) != 1) return 4;
    if(argc==2 && std::string(argv[1])=="--selftest") {
        confirm::selftest();
        return 0;
    }
    if(argc!=2) return 2;
    std::ifstream in(argv[1],std::ios::binary);
    if(!in) return 3;
    std::vector<confirm::Update> tape;
    Raw prev{},r{};
    while(in.read(reinterpret_cast<char*>(&r),sizeof(r))) {
        if(!tape.empty() && std::tie(r.game,r.kind,r.pts)!=std::tie(prev.game,prev.kind,prev.pts)) {
            emit(prev,tape);
            tape.clear();
        }
        assert(tape.empty() || (r.t>=tape.back().t && r.kick==prev.kick));
        tape.push_back({r.t,r.code,r.p});
        prev=r;
    }
    if(!in.eof() || in.gcount()!=0) return 5;
    if(!tape.empty()) emit(prev,tape);
    return 0;
}
