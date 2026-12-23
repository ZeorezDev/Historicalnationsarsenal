"""Hull length, beam, silhouette height, wheels/side, seats, profile, ring offset, visible barrel, turret width.
Dimensions are art targets in blocks. Dates are conservative game gates, not month-precise factory records."""
rows = """
light
t26 T-26 1933 4.62 2.44 2.33 8 3 rivet .26 1.55 1.46
bt5 BT-5 1933 5.58 2.23 2.25 4 3 fast .44 1.57 1.48
bt7 BT-7 1935 5.66 2.29 2.42 4 3 cone .48 1.59 1.55
bt7m BT-7M 1939 5.66 2.29 2.42 4 3 cone .46 1.59 1.57
t37a T-37A 1933 3.73 1.94 1.84 4 2 float -.23 .48 .91
t38 T-38 1936 3.78 2.33 1.63 4 2 float -.27 .52 .96
t40 T-40 1940 4.11 2.33 1.91 4 2 float -.24 .82 1.13
t50 T-50 1941 5.2 2.47 2.16 6 4 hex .36 1.67 1.58
t60 T-60 1941 4.1 2.3 1.75 4 2 scout -.28 1.32 1.18
t70 T-70 1942 4.29 2.32 2.04 5 2 scout -.23 1.56 1.25
t80 T-80 1943 4.29 2.42 2.18 5 3 scout -.18 1.66 1.46
medium
t28 T-28 1933 7.44 2.87 2.82 12 6 multi .08 1.34 2.08
t34_40 T-34/1940 1940 5.92 3 2.41 5 4 wedge .51 2.15 1.84
t34_41 T-34/1941 1941 5.92 3 2.43 5 4 wedge .52 2.82 1.89
t34_42 T-34/1942 1942 6.1 3 2.45 5 4 cast .5 2.86 1.96
t34_43 T-34/1943 1943 6.1 3 2.6 5 4 hex .51 2.86 2
t34_85 T-34-85 1944 6.1 3 2.72 5 5 cast .44 4.02 2.25
t44 T-44 1944-12 6.07 3.18 2.46 5 4 cast .08 4.04 2.3
t54_47 T-54-1/1947 1948 6.04 3.27 2.4 5 4 dome .02 5.05 2.52
t54_49 T-54-2/1949 1949 6.04 3.27 2.4 5 4 round .02 5.08 2.61
heavy
t35 T-35 1935 9.72 3.2 3.43 8 11 five 0 1.36 2.1
kv1 KV-1 1940 6.75 3.32 2.71 6 5 slab .41 2.82 2.22
kv1s KV-1S 1942-08 6.75 3.25 2.64 6 5 cast .4 2.93 2.18
kv2 KV-2 1940 6.8 3.32 3.65 6 6 tower .21 2.04 2.38
kv85 KV-85 1943-09 6.9 3.25 2.78 6 4 cast .3 4.11 2.46
is1 IS-1 1943-10 6.77 3.07 2.74 6 4 cast .31 4.14 2.44
is2 IS-2 1944 6.77 3.07 2.73 6 4 cast .31 5.15 2.49
is3 IS-3 1945-05 6.9 3.2 2.45 6 4 pike .23 5.14 2.78
is4 IS-4 1947 6.6 3.26 2.48 7 4 round .04 5.21 2.68
spg
su76 SU-76 1943 4.88 2.74 2.2 6 4 rear -.99 3.23 2.37
su76m SU-76M 1943-06 4.88 2.74 2.2 6 4 open -.99 3.23 2.37
su85 SU-85 1943-08 6.1 3 2.45 5 4 box .8 3.91 2.61
su100 SU-100 1944-09 6.1 3 2.25 5 4 box .79 5.02 2.64
su122 SU-122 1942-12 6.1 3 2.32 5 5 box .78 1.86 2.62
su152 SU-152 1943-02 6.75 3.25 2.45 6 5 bunker .85 3.58 2.84
isu122 ISU-122 1944-04 6.77 3.07 2.48 6 5 bunker .8 5.25 2.75
isu152 ISU-152 1943-12 6.77 3.07 2.48 6 5 bunker .8 3.65 2.75
cars
ba6 BA-6 1936 4.9 2.07 2.36 3 4 bonnet -.57 1.56 1.41
ba10 BA-10 1938 4.65 2.07 2.21 3 4 bonnet -.57 1.56 1.46
ba20 BA-20 1936 4.31 1.75 2.13 2 2 bonnet -.52 .53 1.04
ba64 BA-64 1942 3.66 1.69 1.9 2 2 diamond -.38 .58 .91
btr40 BTR-40 1950 5 1.9 2.04 2 10 carrier -.75 .0 1.84
btr152 BTR-152 1950 6.83 2.32 2.36 3 19 carrier -1 .0 2.27
experimental
smk SMK 1939 8.75 3.36 3.35 8 7 dual -.86 2.08 2.13
t100 T-100 1939 8.5 3.4 3.43 8 8 dual -1.12 2.11 2.29
t43 T-43 1943 6.03 3.05 2.58 5 4 hex .2 2.96 2.14
is7 IS-7/Object_260 1948 7.38 3.4 2.49 7 5 pike .05 5.92 2.97
"""
def roster():
    for row in rows.strip().splitlines():
        if ' ' not in row:
            tab=row
            continue
        key,name,date,l,w,h,n,c,shape,z,b,t=row.split()
        l,w,h,z,b,t=map(float,(l,w,h,z,b,t))
        n,c=int(n),int(c)
        car=tab=='cars'
        spg=tab=='spg'
        deck=round(h*({'tower':.49,'five':.61,'dual':.62,'carrier':.91,'pike':.63}.get(shape,.63 if spg else .665)),3)
        half=round(w*.412,3)
        r=.44 if car else round(min(l*.385/(n+.15),deck*.28),3)
        carrier=shape=='carrier'
        tx=round((-.25 if key=='t37a' else .27) if shape in ('float','scout') else 0,3)
        driver_z=round((.05 if carrier else .01)*l if car else l*(.18 if shape in ('rear','open','box','bunker','float','scout') else .257),3)
        seats=[['driver',-.36 if tx>0 else .36,driver_z]]
        if carrier:
            seats.append(['passenger',-.37,driver_z])
            for i in range(c-2):
                seats.append(['passenger',(-1 if i%2 else 1)*w*.27,round(-.39-(i//2)*(l*(.287 if key=='btr40' else .3575)/((c-3)//2)),3)])
        else:
            seats.append(['gunner',round(tx+(.32 if t>1.35 else 0),3),round(z+.12,3)])
            if c>=3: seats.append(['loader',round(tx-.32,3),round(z+.12,3)])
            if c>=4: seats.append(['commander',.23,round(z-.53,3)])
            if c>=5: seats.append(['crew',-.4,driver_z])
            for i in range(c-5):
                seats.append(['crew',.59 if i%2 else -.59,round((.15,-.21,-.30)[i//2]*l,3)])
        yield dict(seats=seats,tx=tx,id='su_'+key,key=key,name=name.replace('_',' '),date=date,L=l,W=w,H=h,N=n,C=c,shape=shape,Z=z,B=b,T=t,D=deck,X=half,R=r,
                   step=round(l*.8/round(l*.8/.162),5),car=car,spg=spg,tab=tab)
if __name__=='__main__':
    import json
    print(json.dumps(list(roster())))
