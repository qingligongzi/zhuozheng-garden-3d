// Build diffuse reflectance cells from the same quantised triangles as the V5 GI bake.
// Coordinates are metres. 1 m XY x 0.5 m Z. No lights baked into these cells.
#include <cstdio>
#include <cmath>
#include <algorithm>
#include <cstdint>
using namespace std;
struct Cell{float r,g,b,w;};
static Cell vox[24][144][144];
static float trees[576][576];
struct P{float x,y,z;};
int main(){
 FILE*f=fopen("triangles.bin","rb"),*g=fopen("groups.txt","r");
 if(!f||!g)return 1;
 int n,j=0;float r,b,k;
 while(fscanf(g,"%d%f%f%f",&n,&r,&k,&b)==4){
   bool plant=(j>=42&&j<=48)||k>1.28*r;
   for(int l=0;l<n;l++){
    int16_t t[9];if(fread(t,2,9,f)!=9)return 2;
    P p[3];float span=0;
    for(int v=0;v<3;v++){
     p[v]={t[v*3]*.0025f+76,t[v*3+1]*.0025f+54,t[v*3+2]*.002f+4};
     span=max({span,abs(p[v].x-p[0].x),abs(p[v].y-p[0].y),abs(p[v].z-p[0].z)});
    }
    int steps=min(240,int(1.7*span));
    for(int h=0;h<=steps;h++)for(int m=0;m<=steps-h;m++){
     float a=(h+.333f)/(steps+1),c=(m+.333f)/(steps+1),d=1-a-c;
     float x=p[0].x*a+p[1].x*c+p[2].x*d,y=p[0].y*a+p[1].y*c+p[2].y*d,z=p[0].z*a+p[1].z*c+p[2].z*d;
     if(x<0||x>=144||y<0||y>=144||z<0||z>=24)continue;
     auto&v=vox[int(z)][int(y)][int(x)];
     float w=plant?.18f:1.f;
     v.r+=r*w;v.g+=k*w;v.b+=b*w;v.w+=w;
     if(z>5&&z<19)trees[int(y*4)][int(x*4)]+=plant?.017f:.04f;
    }
   }
   j++;
 }
 if(fgetc(f)!=EOF)return 3;
 printf("%d groups\n",j);
 FILE*out=fopen("reflectance.bin","wb");
 for(auto &plane:vox)for(auto&row:plane)for(auto v:row){
    for(float c:{v.r,v.g,v.b})fputc(round(255*sqrtf(min(1.f,c/max(.001f,v.w)))),out);
    fputc(round(255*min(1.f,v.w*.17f)),out);
 }
 fwrite(trees,sizeof(trees),1,out);fclose(out);
}
