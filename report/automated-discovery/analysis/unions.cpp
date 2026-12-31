// Exact post hoc counterfactual search over one, two or three conjunctions.
// No held-out labels are inputs. Columns are masks of matched positions, one per episode.
#include <cstdint>
#include <cstdlib>
#include <iostream>
#include <vector>
#include <bit>
#include <array>
#include <algorithm>
#include <stdexcept>
using namespace std;
using U=uint64_t;
using Bits=uint32_t;
struct Output{ U panel=0, test=0; };
template<int B> using Val=array<U,B>;
int n,P,V,T;
U target,prior,keep,testPrior;
U vy[5]={},vp[5]={},fresh[5]={};
vector<vector<Bits>> terms;
U seen=0;
int maximum=0;
U lowmask(int bits){return bits==64?~U(0):(U(1)<<bits)-1;}
template<int M> inline bool hit(Bits x){
    if constexpr(M==0)return x;
    if constexpr(M==1)return x&(x-1);
    return x&(x>>1);
}
template<int M,int B> void search(){
    const U all=lowmask(P),test=lowmask(T);
    const U neg=keep&~prior;
    int posCount=0,negCount=0,base=0;
    for(int b=0;b<B;b++)posCount+=popcount(vy[b]);
    negCount=V-posCount;
    for(int b=0;b<B;b++)base+=negCount*popcount(vp[b]&vy[b])-posCount*popcount(vp[b]&~vy[b]);
    // Adding a term never removes an alert. Drop any term already violating an
    // earlier negative, or already positive on every discovery example.
    vector<int> idx;
    for(int i=0;i<n;i++){
        U p=0;
        for(int j=0;j<P;j++)p|=U(hit<M>(terms[i][j]))<<j;
        if(!(p&neg) && p!=all)idx.push_back(i);
    }
    const int N=idx.size();
    vector<Output> o(size_t(N)*N);
    vector<Val<B>> v(size_t(N)*N);
    for(int i=0;i<N;i++)for(int j=i;j<N;j++){
        const auto &a=terms[idx[i]], &b=terms[idx[j]];
        Output &q=o[i*N+j];Val<B> &r=v[i*N+j];
        for(int k=0;k<P;k++)q.panel|=U(hit<M>(a[k]|b[k]))<<k;
        if((q.panel&neg)||q.panel==all)continue;
        for(int k=0;k<T;k++)q.test|=U(hit<M>(a[P+k]|b[P+k]))<<k;
        for(int k=0;k<V;k++)r[k/64]|=U(hit<M>(a[P+T+k]|b[P+T+k]))<<(k%64);
    }
    U evaluated=0,scored=0;
    const U errors=prior^target;
    auto evaluate=[&](int i,int j,int k,int a,int b,int c){
        // An alert needs at most two matching positions. Thus a three-term
        // rule's outputs are the OR of the three two-term outputs, even if
        // different terms cover the two matched positions.
        U p=o[a].panel|o[b].panel|o[c].panel;
        if((p&keep)!=(prior&keep)||p==all||!p||!((p^prior)&errors))return;
        U rev=(testPrior^(o[a].test|o[b].test|o[c].test))&test;
        int nrev=popcount(rev);
        // Only skip when neither the union nor the per-record maximum could improve.
        if(!(rev&~seen)&&nrev<=maximum)return;
        evaluated++;
        int val=0;U freshWin=0;
        for(int x=0;x<B;x++){
            U z=v[a][x]|v[b][x]|v[c][x];
            val+=negCount*popcount(z&vy[x])-posCount*popcount(z&~vy[x]);
            freshWin|=fresh[x]&(vp[x]^vy[x])&(vp[x]^z);
        }
        if(!freshWin||val<=base)return;
        scored++;
        seen|=rev;
        maximum=max(maximum,nrev);
        cout<<"W "<<M<<" "<<idx[i]<<" "<<idx[j]<<" "<<idx[k]<<" "<<rev<<" "<<val-base<<"\n";
    };
    for(int i=0;i<N;i++){
        int id=i*N+i;
        evaluate(i,i,i,id,id,id);
    }
    for(int i=0;i<N;i++)for(int j=i+1;j<N;j++){
        int id=i*N+j;
        evaluate(i,j,j,id,id,id);
    }
    for(int i=0;i<N;i++){
        int u=i*N;
        for(int j=i+1;j<N;j++){
            int t=j*N;
            if((o[u+j].panel&neg)||o[u+j].panel==all)continue;
            for(int k=j+1;k<N;k++)evaluate(i,j,k,u+j,u+k,t+k);
        }
    }
    cout<<"M "<<M<<" "<<N<<" "<<evaluated<<" "<<scored<<"\n"<<flush;
}
template<int B>void modes(){search<0,B>();search<1,B>();search<2,B>();}
int main(){
    ios::sync_with_stdio(false);cin.tie(nullptr);
    if(!(cin>>n>>P>>V>>T)||P<1||P>64||V<1||V>320||T<1||T>64||n<1||n>2500)throw runtime_error("shape");
    if(!(cin>>target>>prior>>keep>>testPrior))throw runtime_error("panel");
    const int block=(V+63)/64;
    for(int b=0;b<block;b++)if(!(cin>>vy[b]>>vp[b]>>fresh[b]))throw runtime_error("validation");
    terms.assign(n,vector<Bits>(P+V+T));
    for(auto &t:terms)for(auto &h:t)if(!(cin>>h))throw runtime_error("term");
    switch(block){case 1:modes<1>();break;case 2:modes<2>();break;case 3:modes<3>();break;
        case 4:modes<4>();break;case 5:modes<5>();break;}
    cout<<"R "<<seen<<" "<<maximum<<"\n";
}
