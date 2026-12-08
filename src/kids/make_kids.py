"""V14の子ども素材（通常服）から、CHARAプレイヤー用の素材とmetaを作る。
入力: V14 body_parts/child/<c>/normal（頭・目・口）と、首肩を補正した体（fixb5）
"""
import json,os,sys,numpy as np,cv2
V14=sys.argv[1];FIX=sys.argv[2];OUT=os.path.dirname(os.path.abspath(__file__))
W,H=1024,1536
POSES={'idle':'base','think':'thinking','chest':'chest'}
def place(im,ox):
    c=np.zeros((H,W,4),np.uint8);h,w=im.shape[:2];c[:h,ox:ox+w]=im;return c
def over(a,b):
    A=a.astype(np.float32)/255;B=b.astype(np.float32)/255;aa=A[...,3:];ba=B[...,3:]
    oa=ba+aa*(1-ba);oc=(B[...,:3]*ba+A[...,:3]*aa*(1-ba))/np.maximum(oa,1e-6)
    return (np.dstack([oc,oa])*255+.5).astype(np.uint8)
def bbox(a):
    ys,xs=np.nonzero(a[...,3]>0);return xs.min(),ys.min(),xs.max()+1,ys.max()+1
for c in ['shiori','hazuki']:
    key=c+'_kid';d=f'{V14}/child/{c}/normal';o=f'{OUT}/{key}';os.makedirs(o,exist_ok=True)
    head=cv2.imread(f'{d}/head_base.png',-1);w=head.shape[1];ox=(W-w)//2
    head=place(head,ox)
    bodies={}
    for p,s in POSES.items():
        b=place(cv2.imread(f'{FIX}/child/{c}/normal/body_{s}.png',-1),ox)
        bodies[p]=over(b,head)
    x0=min(bbox(b)[0] for b in bodies.values());y0=min(bbox(b)[1] for b in bodies.values())
    x1=max(bbox(b)[2] for b in bodies.values());y1=max(bbox(b)[3] for b in bodies.values())
    x0,y0=max(0,x0-4),max(0,y0-4);x1,y1=min(W,x1+4),min(H,y1+4)
    crop={'x':int(x0),'y':int(y0),'w':int(x1-x0),'h':int(y1-y0)}
    meta={'bodies':{'kid':{}},'parts':{'eye':{},'mouth':{}},'crop':crop}
    for p,im in bodies.items():
        n=f'body_kid_{p}';cv2.imwrite(f'{o}/{n}.png',im[y0:y1,x0:x1]);meta['bodies']['kid'][p]=n
    # 目・口
    boxes=[]
    for part,st,f in [('eye','half','eyes_half'),('eye','closed','eyes_closed'),('mouth','narrow','mouth_talk_s'),('mouth','open','mouth_talk_l')]:
        im=place(cv2.imread(f'{d}/{f}.png',-1),ox);bx=bbox(im);bx=(bx[0]-2,bx[1]-2,bx[2]+2,bx[3]+2)
        n=f'{part}_{st}';cv2.imwrite(f'{o}/{n}.png',im[bx[1]:bx[3],bx[0]:bx[2]])
        meta['parts'][part][st]=[n,int(bx[0]),int(bx[1]),int(bx[2]-bx[0]),int(bx[3]-bx[1])];boxes.append(bx)
    fx0=min(b[0] for b in boxes)-6;fy0=min(b[1] for b in boxes)-6;fx1=max(b[2] for b in boxes)+6;fy1=max(b[3] for b in boxes)+6
    meta['face']={'x':int(fx0),'y':int(fy0),'w':int(fx1-fx0),'h':int(fy1-fy0)}
    # 表示範囲：頭の上〜太もも。大人より小さく・低く見えるよう上に余白
    ht,hb=bbox(head)[1],bbox(head)[3];hh=hb-ht
    # 3人の身長差（湊1.0・栞.965・葉月.94）に合わせ、足元基準で同じ縮尺にする
    REL={'shiori':.965,'hazuki':.94};sole=bbox(bodies['idle'])[3];eye=float(np.nonzero(place(cv2.imread(f'{d}/eyes_closed.png',-1),ox)[...,3].max(1))[0].mean())
    sc=(sole-eye)/REL[c];vh=sc*.95;vw=vh*740/1110;vy=sole-sc*1.32
    meta['view']={'x':round(float(512-vw/2),1),'y':round(float(vy),1),'w':round(float(vw),1),'h':round(float(vh),1)}
    half=(bbox(head)[2]-bbox(head)[0])/2
    meta['mesh']={'hx':[int(half*.45),int(half*.95)],'hy':[int(ht+hh*.55),int(hb)],'hc':[int(hb-10),int(hb+20)],'ty':[int(hb+5),int(hb+90),int(hb+380),int(hb+700)]}
    meta['expressions']={'base':{'brow':'base','eye':'base','mouth':'none'}}
    meta['visemes']={'a':['open','open','narrow'],'i':['narrow'],'u':['narrow'],'e':['narrow'],'o':['open','narrow'],'x':['open','narrow']}
    meta['order']=['eye','mouth']
    json.dump(meta,open(f'{o}/meta.json','w'),ensure_ascii=False,indent=1)
    print(key,crop,meta['view'],meta['face'])
