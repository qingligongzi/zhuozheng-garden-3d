#include <cmath>
#include <cstdint>
#include <cstdio>
#include <vector>
#include <algorithm>
using namespace std;
struct v{float x,y,z; float dot(v b){return x*b.x+y*b.y+z*b.z;}};
struct tri{v a,b,c;};
constexpr int W=2048,W2=W*W,N=320,M=96,Nv=N*N*M;
vector<tri> ts;vector<float> depth(W2,-80);vector<unsigned char> light(Nv*2,0);
// Diffuse interreflection at 25 cm resolution. Each occupied cell has a
// material-average albedo. A Fibonacci sphere integrates incoming radiance
// using the first surface hit and its neighbouring visibility probes.
void gather(){
 const int B=N/2,H=M/2,Count=B*B*H;
 vector<v> cells(Count),emission(Count);
 vector<int> density(Count);
 auto cell=[](v p){return v{(p.x+76)*1.111111f,(p.y+54)*1.111111f,(p.z+2)*4};};
 auto sub=[](v a,v b){return v{a.x-b.x,a.y-b.y,a.z-b.z};};
 auto length=[](v a){return sqrtf(a.dot(a));};
 auto index=[](int x,int y,int z){return (z*B+y)*B+x;};
 FILE *file=fopen("groups.txt","r");
 int count;size_t k=0;v color;
 while(fscanf(file,"%d%f%f%f",&count,&color.x,&color.y,&color.z)==4){
 for(int t=0;t<count;t++){
 auto tr=ts[k++];v a=cell(tr.a),b=cell(tr.b),c=cell(tr.c);
 v ab=sub(b,a),ac=sub(c,a);int steps=1+int(max(length(ab),length(ac))*1.45f);
 for(int y=0;y<=steps;++y)for(int x=0;x<=steps-y;++x){
 float p=x/(float)steps,q=y/(float)steps;
 int i=int(a.x+ab.x*p+ac.x*q),j=int(a.y+ab.y*p+ac.y*q),l=int(a.z+ab.z*p+ac.z*q);
 if(i<0||j<0||l<0||i>=B||j>=B||l>=H)continue;
 int m=index(i,j,l);v &f=cells[m];f.x+=color.x;f.y+=color.y;f.z+=color.z;density[m]++;
 }
 }}
 fclose(file);
 if(k!=ts.size()){fprintf(stderr,"Group mismatch\n");exit(2);}
 for(int l=0;l<H;l++)for(int j=0;j<B;j++)for(int i=0;i<B;i++){
 int m=index(i,j,l);if(!density[m])continue;
 float sky=0,sun=0;int n=0;
 for(int z=max(0,l*2-1);z<min(M,l*2+3);z++)
 for(int y=max(0,j*2-1);y<min(N,j*2+3);y++)
 for(int x=max(0,i*2-1);x<min(N,i*2+3);x++){
 int s=((z*N+y)*N+x)*2;sky+=light[s]/192.f;sun+=light[s+1]/240.f;n++;}
 float a=(.061f+sky*1.68f/n)/density[m],b=(sun*1.63f/n)/density[m];
 auto c=cells[m];emission[m]={c.x*(a*.869f+b),c.y*(a*.934f+b*.86f),c.z*(a+b*.73f)};
 }
 constexpr int samples=56;vector<v> dirs(samples);vector<unsigned char> output(Count*4);
 for(int i=0;i<samples;i++){float z=(i+.5f)*2.f/samples-1,r=sqrtf(1-z*z);dirs[i]={r*cosf(i*2.399963f),r*sinf(i*2.399963f),z};}
 for(int z=0;z<H;z++)for(int y=0;y<B;y++)for(int x=0;x<B;x++){
 v sum={};float contact=0;
 for(auto d:dirs){
 for(int t=1;t<=23;t++){
 float dist=t+.32f;
 int a=floorf(x+.5f+d.x*dist*.7f),b=floorf(y+.5f+d.y*dist*.7f),c=floorf(z+.5f+d.z*dist*1.35f);
 if(a<0||a>=B||b<0||b>=B||c<0||c>=H)break;
 int n=index(a,b,c);if(!density[n])continue;
 float w=1/(1+.0039f*t*t);auto e=emission[n];
 sum.x+=e.x*w;sum.y+=e.y*w;sum.z+=e.z*w;
 contact+=1/(1+.19f*t*t);break;
 }}
 int m=index(x,y,z)*4;
 auto enc=[](float s){return (uint8_t)min(255.f,roundf(255*sqrtf(s/samples)));};
 output[m]=enc(sum.x);output[m+1]=enc(sum.y);output[m+2]=enc(sum.z);
 output[m+3]=roundf(contact*255/samples);
 }
 file=fopen("bounce.bin","wb");fwrite(output.data(),1,output.size(),file);fclose(file);
}

int main(){
 FILE *f=fopen("triangles.bin","rb");short a[9];while(fread(a,sizeof(a),1,f)){ts.push_back({{a[0]*.0025f,a[1]*.0025f,a[2]*.001f},{a[3]*.0025f,a[4]*.0025f,a[5]*.001f},{a[6]*.0025f,a[7]*.0025f,a[8]*.001f}});}fclose(f);
 for(int it=0;it<80;it++){
 bool sun=it>=64;
 float z=sun?.4534f+.024f*sinf(it*1.98f):(it+.5f)/64.f;
 float r=sqrtf(1-z*z),ang=sun?4.14f+.046f*cosf(it*1.57f):2.39996323f*it;
 float x=r*cosf(ang),y=r*sinf(ang);
 v d={x,y,z},u={-sinf(ang),cosf(ang),0},l={-z*cosf(ang),-z*sinf(ang),r};float scale=W/192.f;
 auto proj=[&](v p){p.x+=4;p.y-=18;return v{p.dot(u)*scale+W*.5f,p.dot(l)*scale+W*.5f,p.dot(d)};};
 fill(depth.begin(),depth.end(),-80.f);
 for(auto &t:ts){
 v A=proj(t.a),B=proj(t.b),C=proj(t.c);
 int minx=max(0,(int)ceilf(min({A.x,B.x,C.x}))),maxx=min(W-1,(int)floorf(max({A.x,B.x,C.x})));
 int miny=max(0,(int)ceilf(min({A.y,B.y,C.y}))),maxy=min(W-1,(int)floorf(max({A.y,B.y,C.y})));
 if(minx>maxx||miny>maxy)continue;
 float ux=B.x-A.x,uy=B.y-A.y,vx=C.x-A.x,vy=C.y-A.y,D=ux*vy-uy*vx;
 if(fabsf(D)<.00001f)continue;
 float inv=1/D;
 for(int j=miny;j<=maxy;j++)for(int i=minx;i<=maxx;i++){
 float a=((i-A.x)*vy-(j-A.y)*vx)*inv;
 float b=((j-A.y)*ux-(i-A.x)*uy)*inv;
 if(a<0||b<0||a+b>1)continue;
 auto &old=depth[j*W+i];old=max(old,A.z+a*(B.z-A.z)+b*(C.z-A.z));
 }}
 for(int k=0;k<M;k++)for(int j=0;j<N;j++)for(int i=0;i<N;i++){
 v p=proj({(i+.5f)*.45f-76,(j+.5f)*.45f-54,(k+.5f)*.125f-2});
 int I=int(p.x+.5f),J=int(p.y+.5f);
 if(I<0||I>=W||J<0||J>=W||depth[J*W+I]<p.z+.023f)light[((k*N+j)*N+i)*2+sun]+=sun?15:3;
 }
 if(it%5==4){printf("%d\n",it+1);fflush(stdout);}
 }
 f=fopen("light.bin","wb");fwrite(light.data(),1,light.size(),f);fclose(f);
 gather();
}
