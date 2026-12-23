"""Generate a native Illustrator MCP drawing plan, without opening Illustrator."""
import argparse, json, math
from pathlib import Path
from math import pi, cos, sin, radians, tan

def build(c):
    if not isinstance(c.get('source'),str) or not c['source'].strip() or type(c.get('example')) is not bool:
        raise ValueError('Provide source and boolean example.')
    def check(v):
        if type(v) not in (float,int) or not math.isfinite(v): raise ValueError('Finite numeric value required')
        return v
    def number(k): return check(c[k])
    n=c['segments']
    if type(n)!=int or not 4<=n<=240: raise ValueError('segments must be an integer from 4 to 240')
    s=number('scale')
    a,b,t,g,u=[number(k)*s for k in ['magnet_inner_radius_mm','magnet_outer_radius_mm','back_iron_mm','air_gap_mm','conductor_mm']]
    R=b+t
    if not (s>0 and t>0 and g>0 and u>0 and 0<a-g-u<a<b and 18<=R<=200):
        raise ValueError('Check radial order and positive thicknesses. Scale outer radius to 18..200 mm on paper.')
    gap=radians(number('segment_gap_deg'))
    if not 0<=gap<2*pi/n: raise ValueError('Invalid seam width')
    mid=(a+b)/2
    half=pi/n-gap/2
    fs=number('font_pt')
    if not 6<=fs<=12: raise ValueError('This layout supports 6..12 pt')
    font=c['font']
    theta=[number('first_center_deg')+360*i/n for i in range(n)]
    m=c['magnetization']
    if m is None: angles=[]
    elif set(m)=={'global_deg'} and isinstance(m['global_deg'],list) and len(m['global_deg'])==n:
        angles=[check(x)%360 for x in m['global_deg']]
    elif set(m)=={'signed_order','phase_deg'}:
        p=m['signed_order']
        if type(p)!=int or not p or n<=2*abs(p): raise ValueError('Check signed order and angular sampling')
        angles=[((p+1)*x+check(m['phase_deg']))%360 for x in theta]
    else: raise ValueError('Use null, one global angle per segment, or explicit signed_order and phase_deg')
    length=min((b-a)*.65,1.30*mid*sin(half))
    if angles and length<2.0: raise ValueError('Increase paper scale or use a detail view for readable arrows')
    cx=cy=R+5
    import re
    policy=json.loads((Path(__file__).resolve().parents[1]/'assets'/'palette.json').read_text('utf8'))
    colors=policy['structure'].copy()
    overrides=c.get('colors',{})
    if not isinstance(overrides,dict) or set(overrides)-set(colors) or any(not isinstance(v,str) or not re.fullmatch('#[0-9a-fA-F]{6}',v) for v in overrides.values()):
        raise ValueError('Unknown material or invalid #RRGGBB')
    colors.update(overrides)
    ink=colors['outline']
    black=policy['qualitative']['annotation_black']
    ops=[]
    def add(op,name,layer,**kwargs): ops.append(dict(op=op,name=name,layer=layer,**kwargs))
    def pt(r,phi,k=0): return [cx+r*(cos(phi)-k*sin(phi)),cy-r*(sin(phi)+k*cos(phi))]
    def disk(name,r,fill):
        add('ellipse',name,'01 Structure',x=cx-r,y=cy-r,width=2*r,height=2*r,fill=fill,stroke=ink,strokeWidth=.48)
    disk('Back-iron',R,colors['back_iron'])
    disk('Inner-face',b,'#FFFFFF')
    disk('Conductor',a-g,colors['conductor'])
    disk('Bore',a-g-u,'#FFFFFF')
    for i,v in enumerate(theta):
        h=radians(v)
        lo,hi=h-half,h+half
        k=4*tan(half/2)/3
        nodes=[{'anchor':pt(b,lo),'right':pt(b,lo,k)},{'anchor':pt(b,hi),'left':pt(b,hi,-k)},
               {'anchor':pt(a,hi),'right':pt(a,hi,-k)},{'anchor':pt(a,lo),'left':pt(a,lo,k)}]
        add('bezier',f'PM-{i+1:03}','02 Magnets',nodes=nodes,closed=True,stroke=ink,strokeWidth=.45,fill=colors['magnet'])
        if angles:
            x,y=pt(mid,h)
            alpha=radians(angles[i])
            ends=[[x+v*length*cos(alpha),y-v*length*sin(alpha)] for v in [-.5,.5]]
            add('arrow',f'M-{i+1:03}','03 Magnetization',points=ends,stroke=colors['arrow'],strokeWidth=.75,headSize=min(4.0,length*.95))
    label_x=cx+R+10
    pitch=360/n
    def closest(deg,offset):
        start=theta[0]+offset*pitch
        return start+round((deg-start)/pitch)*pitch
    leaders=[(R-t/2,50,'Back iron'), (b-.08*(b-a),closest(24,0),'Magnet segment'),
             (a-g/2,closest(-14,.5),'Air gap'),(a-g-u/2,closest(-49,.5),'Conductor')]
    for i,(r,deg,label) in enumerate(leaders):
        x,y=pt(r,radians(deg))
        elbow=pt(R+1.4,radians(deg))
        h=elbow[1]
        if i and h-prev<fs*.45: h=prev+fs*.45
        prev=h
        if h>2*cy-fs*.25: raise ValueError('Increase scale for labels')
        add('path','Lead-'+str(i),'04 Leaders',points=[[x,y],elbow,[label_x-1.8,h]],fill=None,stroke=ink,strokeWidth=.48)
        add('ellipse','Dot-'+str(i),'04 Leaders',x=x-.42,y=y-.42,width=.84,height=.84,fill=ink,stroke=None)
        add('text','Label-'+str(i),'05 Labels',text=label,x=label_x,y=h-fs*.184,fontName=font,fontSize=fs,fill=black)
    if angles:
        add('arrow','M-key','05 Labels',points=[[cx-5,cy],[cx+1,cy]],stroke=colors['arrow'],strokeWidth=.8,headSize=3.6)
        add('text','M-symbol','05 Labels',text='M',x=cx+2.5,y=cy-fs*.19,fontName=font,fontSize=fs,fill=black)
        if a-g-u < 7: raise ValueError('Increase paper scale to fit arrow key')
    return {'create':{'width':label_x+fs*2.65+5,'height':2*cy,'unit':'mm','title':'Segmented ring'+(' - example' if c['example'] else '')},
            'operations':ops,'parameters':dict(c,colors=colors),'angles_ccw_deg':[{'name':f'PM-{i+1:03}','center':v%360,'M':angles[i] if angles else None} for i,v in enumerate(theta)]}

if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('spec',type=Path);ap.add_argument('plan',type=Path)
    args=ap.parse_args()
    result=build(json.loads(args.spec.read_text(encoding='utf-8-sig')))
    with args.plan.open('x',encoding='utf-8') as fp: json.dump(result,fp,ensure_ascii=False,indent=2,allow_nan=False)
    print(len(result['operations']),'operations',result['create'])
