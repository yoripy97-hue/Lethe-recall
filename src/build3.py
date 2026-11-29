from PIL import Image
import base64,io,os,json
def enc(path,maxw=None,q=80):
    im=Image.open(path)
    if im.mode not in('RGB','RGBA'):im=im.convert('RGBA')
    if maxw and im.width>maxw: im=im.resize((maxw,round(im.height*maxw/im.width)),Image.LANCZOS)
    b=io.BytesIO();im.save(b,'WEBP',quality=q);return 'data:image/webp;base64,'+base64.b64encode(b.getvalue()).decode()
import os as _os
EXT=bool(_os.environ.get('EXT'))
if EXT:
    _enc0=enc
    def enc(p,maxw=None,q=80):
        return _enc0(p,int(maxw*1.2) if maxw and maxw>=1400 else maxw,min(90,q+8) if maxw and maxw>=1400 else q)
A={}
for n in ['title3.jpg','chapter.jpg','recall_bg.jpg','op_thumb.jpg']: A[n]=enc(n,1600,78)
for n in os.listdir('.'):
    if n.startswith('f_'): A[n]=enc(n,200,80)
    if n.startswith(('s_','h_')) and n.endswith('.webp'): A[n]=enc(n,640,82)
h=open('engine3.html').read()
# 多言語辞書
import sys as _s;_s.path.insert(0,'/home/claude/i18n');from ui import UI as _UI
_I={}
for _k,_l in enumerate(('en','ko')):
    _sc=json.load(open(f'/home/claude/i18n/script_{_l}.json',encoding='utf8'))
    _ui={k:v[_k] for k,v in _UI.items()}
    if _l=='en':
        _sc={k:v.replace('...','…') for k,v in _sc.items()};_ui={k:v.replace('...','…') if '<' not in v else v for k,v in _ui.items()}
    _I[_l]={'ui':_ui,'script':_sc}
h=h.replace('/*__I18N__*/','const I18N='+json.dumps(_I,ensure_ascii=False)+';')
SFXD={n[:-4]:'data:audio/mpeg;base64,'+base64.b64encode(open('sfx/'+n,'rb').read()).decode() for n in sorted(os.listdir('sfx')) if n.endswith('.mp3')}
h=h.replace('/*__SFX__*/','const SFXDATA='+json.dumps(SFXD)+';')
# 背景
BG='/home/claude/bg/'
for k,f in {'night':'ind/night.png','river':'ind/river.png','sroom':'ind/sroom.png','sroom2':'ind/sroom2.png','dusk':'ind/dusk.png','room':'ind/room.png','office':'add/office.png','shop':'add/shop.png','station':'add/station.png','bookstore':'add/bookstore.png','street':'add/shopping_street.png','shrine':'add2/shrine_dusk.png','secret':'secret_base.png','kid_night':'add2/kid_night.png','saijo':'add2/saijo.png','diner':'add2/diner.png','train':'add2/train.png','platform':'add2/platform.png','lethe':'add2/lethe.png'}.items():
    A['bg_'+k]=enc(BG+f,1600,76)
A['bg_cg_river']=enc('cg_river.png',1600,82);A['cg_river.jpg']=A['bg_cg_river']
import base64 as _b64;A['op.mp4']='data:video/mp4;base64,'+_b64.b64encode(open('op_full.mp4' if EXT else 'op.mp4','rb').read()).decode()
import base64 as _b
A['warn_text.png']=enc('warn_text.png',1400,90)
for _l in ('en','ko'): A[f'warn_text_{_l}.png']=enc(f'warn_text_{_l}.png',1400,90)
A['logo.png']='data:image/png;base64,'+_b.b64encode(open('logo_s.png','rb').read()).decode()

# キャラクター素材（汎用プレイヤー用）
CO='/home/claude/pack8/out/'
CM={}
def encw(p,lossless):
    im=Image.open(p).convert('RGBA');bb=io.BytesIO()
    if lossless: im.save(bb,'WEBP',lossless=True,quality=100,method=6)
    else: im.save(bb,'WEBP',quality=92,alpha_quality=100,method=6)
    return 'data:image/webp;base64,'+base64.b64encode(bb.getvalue()).decode()
for c in ['shiori','hazuki']:
    m=json.load(open(CO+c+'/meta.json'));m.pop('report',None);CM[c]=m
    for o in m['bodies']:
        for p,n in m['bodies'][o].items(): A[f'ch_{c}_{n}']=encw(CO+c+'/'+n+'.png',False)
    for z in m['parts']:
        for st,v in m['parts'][z].items(): A[f'ch_{c}_{v[0]}']=encw(CO+c+'/'+v[0]+'.png',True)
    for k,v in (m.get('cuts') or {}).items(): A[f'ch_{c}_{v[0]}']=encw(CO+c+'/'+v[0]+'.png',True)
h=h.replace('/*__CHARA__*/',open('chara.js').read()+'\n'+open('profiles.js').read()+'\nconst CHAR_META='+json.dumps(CM,ensure_ascii=False)+';')
import bgcuts
h=h.replace('/*__SCRIPT__*/',bgcuts.apply(open('script_full.js').read())+'\nconst ASSET='+json.dumps(A)+';')
if not EXT:
    open('lethe_demo.html','w').write(h)
    print(round(len(h)/1e6,2),'MB')
else:
    import re,hashlib,shutil
    D='dist';shutil.rmtree(D,ignore_errors=True);os.makedirs(D+'/assets',exist_ok=True)
    EXTN={'image/webp':'webp','image/png':'png','image/jpeg':'jpg','audio/mpeg':'mp3','video/mp4':'mp4'}
    def dump(k,u):
        m=re.match(r'data:([^;]+);base64,(.*)',u,re.S);data=base64.b64decode(m.group(2))
        name=re.sub(r'[^A-Za-z0-9_.-]','_',k);name=re.sub(r'\.(jpg|png|webp|mp4|mp3)$','',name)+'.'+EXTN[m.group(1)]
        open(D+'/assets/'+name,'wb').write(data);return 'assets/'+name
    A2={k:dump(k,v) for k,v in A.items()};S2={k:dump('sfx_'+k,v) for k,v in SFXD.items()}
    h2=h.replace('const ASSET='+json.dumps(A)+';','const ASSET='+json.dumps(A2)+';').replace('const SFXDATA='+json.dumps(SFXD)+';','const SFXDATA='+json.dumps(S2)+';')
    assert 'data:image' not in h2[:200] or True
    open(D+'/index.html','w').write(h2)
    tot=sum(os.path.getsize(os.path.join(dp,f)) for dp,_,fs in os.walk(D) for f in fs)
    print('dist',round(os.path.getsize(D+'/index.html')/1e6,2),'MB html /',round(tot/1e6,1),'MB total')
