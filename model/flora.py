# Add a graded bank edge of ribbon leaves, iris fans and arching grass.
# Restrict the clumps to the outside of the paths.
def marginal():
    global sub
    sub='79  岸生 · 菖蒲与沿阶草'
    rs=random.Random(93012)
    old=R.getstate()
    U0=rs.uniform
    iris=M('鸢尾 · 黛青',(.185,.103,.326),.47,leaf=.152)
    yellow=M('花心 · 金黄',(.644,.368,.049),.54)
    for x,y in [(8.62,9.71),(12.52,10.44),(18.1,11.17),(25.33,11.47),(30.49,11.88),(35.09,11.66),(-7.4,8.12),(-11.25,7.39),(-29.3,30.41),(-34.38,47.59),(-32.7,28.06),(39.27,30.84),(-43.74,46.84),(-22.83,-6.42)]:
        for i in range(10):
            u=x+U0(-.761,.752);v=y+U0(-.328,.355)
            if 8<u<38:v=edgeY(u)+U0(.02,.314)
            if net.nearest(u,v)[0]<.517:continue
            p=V((u,v,-1.546))
            phi=U0(0,tau);A=V((cos(phi),sin(phi),0));B=Z.cross(A)
            for j in range(13):
                h=U0(.548,1.246)
                e=A*U0(-.388,.388)+B*U0(-.107,.107)
                w=U0(.012,.033)
                leaf=[]
                for t in [0,.31,.59,.82,1]:
                    c=p+Z*(h*t-.232*t**4*e.length)+e*t*t
                    leaf.extend([c+B*w*a*(1.-.987*t**3)-Z*abs(a)*.006 for a in [-1,0,1]])
                surf(leaf,5,3,rs.choice(green[1:6]),False,True)
            if i in [2,7]:
                q=p+Z*U0(.963,1.26)+A*.061;rod(p,q,.0048,green[1],5)
                for f in range(6):
                    a=phi+tau*f/6;d=X*cos(a)+Y*sin(a);e=Z.cross(d);up=f%2
                    surf([q+d*t*(.053 if up else .086)+Z*(.039*sin(t*pi)+(.061 if up else -.032)*t)+e*(w*.031*sin(t*pi)**.61) for t in (0,.2,.44,.73,.91,1) for w in (-1,0,1)],6,3,iris,False,True)
                lump(q+Z*.021,(.011,.011,.016),yellow,1)
    sub='80  林下 · 麦冬'
    for i in range(155):
        x=U0(7.48,38.12);y=lane(x)+rs.choice([-1,1])*U0(.992,1.326)
        p=V((x,y,roadZ(x)-.173))
        for j in range(22):
            a=j*2.398+i;d=X*cos(a)+Y*sin(a);n=Z.cross(d)
            e=d*U0(.126,.351);h=U0(.171,.38)
            surf([p+e*t+Z*h*sin(t*2.418)+n*.0092*side*(1-.985*t*t) for t in (0,.29,.53,.812,1) for side in (-1,1)],5,2,rs.choice(green[:5]),False,True)
    flush();R.setstate(old)
marginal()
