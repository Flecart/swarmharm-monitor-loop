// Third-term bitset search. Each lane is a possible third conjunction.
// A sorted triple with repetitions covers disjunctions of sizes one to three.
#include <algorithm>
#include <array>
#include <bit>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <string>
#include <vector>

using Bits = std::uint64_t;
using Hits = std::uint32_t;
constexpr int NT=2048, NW=192, LEN=25; // checked against the supplied archives
struct Word {
    int length, event[LEN], panel, error, fresh, weight, current, protect, changes;
};
struct Index {
    Bits own, other[LEN];
};
struct Pick {
    int value=-100000, mode=-1, a=-1, b=-1, c=-1;
    void print(char tag) const {
        std::cout << tag << ' ' << value << ' ' << mode << ' ' << a << ' ' << b << ' ' << c << '\n';
    }
};
static Hits match[NT][NW];
static Word w[NW];
static Index table[NT/64][NW];
static Bits full[NT/64];
static int n,W,blocks,base,residual,needed;
static std::vector<int> kept,targets,panel,validation;
static std::array<Pick,NW> witness;
static Pick joint{0}, limit[3];

// Six bit planes store up to 63 changed rows per record in each of 64 lanes.
struct Counts {
    Bits plane[6]{};
    void add(Bits mask,unsigned value) {
        while(value) {
            Bits carry=mask;
            for(int j=std::countr_zero(value); j<6 && carry; ++j) {
                Bits prior=plane[j];
                plane[j]^=carry;
                carry&=prior;
            }
            value&=value-1;
        }
    }
    Bits above(int bound) const {
        Bits more=0;
        for(int j=0;j<6;++j) more=(bound>>j)&1 ? more&plane[j] : more|plane[j];
        return more;
    }
    int at(int k) const {
        int value=0;
        for(int j=0;j<6;++j) value+=int((plane[j]>>k)&1)<<j;
        return value;
    }
};

template<int M> bool alert(Hits h) {
    if constexpr(M==0) return h!=0;
    if constexpr(M==1) return h&(h-1);
    return h&(h>>1);
}
template<int M> void setup() {
    for(int b=0;b<blocks;++b) for(int z=0;z<W;++z) table[b][z]={};
    for(int k=0;k<n;++k) for(int z=0;z<W;++z) {
        auto &cell=table[k/64][z];
        Bits bit=Bits(1)<<(k%64);
        Hits h=match[k][z];
        if(alert<M>(h)) cell.own|=bit;
        if constexpr(M>0) for(int u=0;u<w[z].length;++u) {
            Hits p=Hits(1)<<u;
            // Another hit anywhere else, or at an adjacent position.
            if(h & (M==1 ? ~p : ((p>>1)|(p<<1)))) cell.other[u]|=bit;
        }
    }
}
template<int M> Bits votes(int z,Hits h,const Index *idx) {
    if(!h) return idx[z].own;
    if(alert<M>(h)) return ~Bits(0);
    if constexpr(M==1) return idx[z].other[std::countr_zero(h)];
    Bits mask=idx[z].own;
    while(h) {
        mask|=idx[z].other[std::countr_zero(h)];
        h&=h-1;
    }
    return mask;
}

// Keep integer scores relative to a quiet rule. A positive detection adds
// n_negative, a false alert subtracts n_positive, including repeats.
template<int M> void scan(bool ceiling) {
    setup<M>();
    for(int i=0;i<n;++i) for(int j=i;j<n;++j) {
        if(!ceiling && joint.value==needed) return;
        bool excluded=false;
        for(int z:kept)
            if(!w[z].protect && alert<M>(match[i][z]|match[j][z])) {excluded=true;break;}
        if(excluded) continue;
        Hits h[NW];
        for(int z=0;z<W;++z) h[z]=match[i][z]|match[j][z];
        for(int b=j/64;b<blocks;++b) {
            Bits live=full[b];
            if(b==j/64) live&=~Bits(0)<<(j%64);
            const Index *idx=table[b];
            auto answer=[&](int z){return votes<M>(z,h[z],idx);};
            for(int z:kept) {
                Bits v=answer(z);
                live &= w[z].protect ? v : ~v;
                if(!live) break;
            }
            if(!live) continue;
            Counts counts;
            Bits reverse[NW];
            if(ceiling) {
                Bits v=answer(residual);
                live &= w[residual].current ? ~v : v;
            } else {
                // Prune only when no unseen reversal and no larger joint set
                // can result. These tests use no held-out outcome labels.
                Bits novel=0;
                for(int z:targets) {
                    Bits v=answer(z);
                    reverse[z]=w[z].current ? ~v : v;
                    if(witness[z].mode<0) novel|=reverse[z];
                    counts.add(reverse[z],w[z].changes);
                }
                live &= novel|counts.above(joint.value);
                if(!live) continue;
                Bits pos=0,neg=0,corr=0;
                for(int z:panel) {
                    Bits v=answer(z);
                    pos|=v; neg|=~v;
                    if(w[z].error) corr|=w[z].current ? ~v : v;
                    if((live&pos&neg&corr)==live) break;
                }
                live&=pos&neg&corr;
            }
            if(!live) continue;
            int value[64]{},constant=0;
            Bits win=0;
            for(int z:validation) {
                Bits v=answer(z);
                if(w[z].fresh) win|=w[z].current ? ~v : v;
                Bits active=live&v;
                if(active==live) constant+=w[z].weight;
                else while(active) {
                    value[std::countr_zero(active)]+=w[z].weight;
                    active&=active-1;
                }
            }
            if(!ceiling) live&=win;
            Bits admitted=0;
            while(live) {
                int k=std::countr_zero(live);
                live&=live-1;
                int score=value[k]+constant;
                if(ceiling) {
                    if(score>limit[M].value) limit[M]={score,M,i,j,64*b+k};
                } else if(score>base) {
                    admitted|=Bits(1)<<k;
                    int count=counts.at(k);
                    if(count>joint.value) joint={count,M,i,j,64*b+k};
                }
            }
            if(admitted) for(int z:targets)
                if(witness[z].mode<0 && (admitted&reverse[z]))
                    witness[z]={z,M,i,j,64*b+std::countr_zero(admitted&reverse[z])};
        }
    }
}
int main() {
    int symbols;
    std::cin>>n>>W>>symbols>>base>>residual;
    assert(n>0 && n<=NT && W>0 && W<=NW && residual<W);
    blocks=(n+63)/64;
    for(int z=0;z<W;++z) {
        auto &r=w[z];
        std::cin>>r.length;
        assert(r.length>=0 && r.length<LEN);
        for(int k=0;k<r.length;++k) {
            std::cin>>r.event[k];
            assert(0<=r.event[k] && r.event[k]<symbols);
        }
        std::cin>>r.panel>>r.error>>r.fresh>>r.weight>>r.current>>r.protect>>r.changes;
        if(r.protect!=-1) kept.push_back(z);
        if(r.changes) {targets.push_back(z);needed+=r.changes;}
        if(r.panel) panel.push_back(z);
        if(r.fresh || r.weight) validation.push_back(z);
    }
    assert(std::cin && needed>0 && needed<64);
    std::stable_sort(panel.begin(),panel.end(),[](int a,int b){return w[a].error>w[b].error;});
    for(int i=0;i<n;++i) {
        std::string bits;
        std::cin>>bits;
        assert(int(bits.size())==symbols);
        full[i/64]|=Bits(1)<<(i%64);
        for(int z=0;z<W;++z) for(int t=0;t<w[z].length;++t)
            if(bits[w[z].event[t]]=='1') match[i][z]|=Hits(1)<<t;
    }
    scan<0>(false); scan<1>(false); scan<2>(false);
    for(int z:targets) if(witness[z].mode>=0) witness[z].print('I');
    if(joint.value) joint.print('J');
    if(residual>=0) {
        scan<0>(true); scan<1>(true); scan<2>(true);
        for(auto &p:limit) p.print('L');
    }
}
