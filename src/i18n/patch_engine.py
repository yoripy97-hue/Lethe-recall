"""engine3.html に多言語対応を入れる（1回だけ実行）。置換は件数を確認しながら行う。"""
import re,sys
import os;P=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','engine3.html')
h=open(P,encoding='utf8').read()
assert 'LANG' not in h.split('<script>')[1][:2000] and '/*__I18N__*/' not in h, 'already patched'
def rep(a,b,n=1):
    global h
    c=h.count(a)
    assert c==n,(c,n,a[:80])
    h=h.replace(a,b)

# ---- 1. コア（SCRIPT より前） ----
CORE=r'''<script>
/*__I18N__*/
const LANGS=['ja','en','ko'];
let LANG=(()=>{try{const q=new URLSearchParams(location.search).get('lang');if(LANGS.includes(q)){localStorage.setItem('lethe_lang',q);return q}
  const s=localStorage.getItem('lethe_lang');if(LANGS.includes(s))return s}catch(e){}
  const n=((navigator.languages&&navigator.languages[0])||navigator.language||'ja').slice(0,2).toLowerCase();return n==='ja'?'ja':n==='ko'?'ko':'en'})();
const TD=LANG==='ja'?{}:Object.assign({},(I18N[LANG]||{}).ui,(I18N[LANG]||{}).script);
function T(s){if(LANG==='ja'||typeof s!=='string')return s;const v=TD[s];return v===undefined?s:v}
function setLang(l){try{localStorage.setItem('lethe_lang',l)}catch(e){}const u=new URL(location.href);u.searchParams.delete('lang');location.replace(u.toString())}
document.documentElement.lang=LANG;
</script>
'''
rep('<script>\n/*__SCRIPT__*/','''%s<script>\n/*__SCRIPT__*/'''%CORE)

# ---- 2. SCRIPT を翻訳（名前は判定に使うので原文のまま） ----
WALK=r'''
/* 多言語：シナリオの文字列を差し替える（話者名・表情名は原文のまま。表示時に T() で訳す） */
if(LANG!=='ja'){const NK=new Set(['who','name']);
  const tw=(o,key)=>{if(typeof o==='string')return NK.has(key)?o:T(o);
    if(Array.isArray(o))return o.map((v,i)=>key==='q'&&i!==1?v:tw(v,i));
    if(o&&typeof o==='object'){for(const k in o)o[k]=tw(o[k],k);return o}return o};
  for(let i=0;i<SCRIPT.length;i++)SCRIPT[i]=tw(SCRIPT[i],null)}
'''
rep('<script>\nconst $=','<script>'+WALK+'const $=') if '<script>\nconst $=' in h else None
if WALK not in h:
    # 2つ目の <script> の直後に入れる
    i=h.index('/*__SCRIPT__*/');j=h.index('<script>',i)+len('<script>');h=h[:j]+WALK+h[j:]

# ---- 3. 表示位置で T() ----
rep("nm.textContent=name||'';","nm.textContent=T(name)||'';")
rep('<div class="who">${esc(who)}</div>','<div class="who">${esc(T(who))}</div>')
rep("`<div><b>${esc(l.name||'　')}</b>","`<div><b>${esc(T(l.name)||'　')}</b>")
rep("function toast(t){const e=$('toast');e.textContent=t;","function toast(t){const e=$('toast');e.textContent=T(t);")
rep("$('astatus').textContent=S.dark?'不明な接続':'オンライン'}","$('astatus').textContent=T(S.dark?'不明な接続':'オンライン')}")
rep("$('aname').textContent=app==='recall'?'栞（リコール）':S.appName+(S.group?'（3）':'');",
    "$('aname').textContent=app==='recall'?T('栞（リコール）'):T(S.appName)+(S.group?(LANG==='ja'?'（3）':' (3)'):'');")
rep("""t.insertAdjacentHTML('afterbegin','<span class="rd">既読</span>')""","""t.insertAdjacentHTML('afterbegin','<span class="rd">'+T('既読')+'</span>')""")
rep('''class="blink">受信中…</span>''','''class="blink">${T('受信中…')}</span>''')
assert "t.innerHTML=ghost?'<span" in h
h=h.replace("""t.innerHTML=ghost?'<span style="color:#ff8f95;letter-spacing:.2em" class="blink">${T('受信中…')}</span>'""","""t.innerHTML=ghost?`<span style="color:#ff8f95;letter-spacing:.2em" class="blink">${T('受信中…')}</span>`""")
rep('''<span class="tm r"><span class="rd">既読</span>${tstamp()}</span>''','''<span class="tm r"><span class="rd">${T('既読')}</span>${tstamp()}</span>''')
rep('''<span class="tm">送信中</span>''','''<span class="tm">${T('送信中')}</span>''')
rep("$('nTitle').textContent=o.app==='recall'?'Recall':(o.group?'グループ「'+o.name+'」':'メッセージ　'+(o.name||''));",
    "$('nTitle').textContent=o.app==='recall'?'Recall':(o.group?(LANG==='en'?'Group \"'+T(o.name)+'\"':LANG==='ko'?'그룹 「'+T(o.name)+'」':'グループ「'+o.name+'」'):T('メッセージ')+'　'+T(o.name||''));")
rep("$('nSub').textContent=o.app==='recall'?'新着 ── タップして開く':'1件の新着 ── タップして開く';","$('nSub').textContent=T(o.app==='recall'?'新着 ── タップして開く':'1件の新着 ── タップして開く');")
# 選択肢：括弧の種類
rep("op.t.replace(/^「|」$/g,'')","op.t.replace(/^[「“\"]|[」”\"]$/g,'')",3)
rep("op.t.startsWith('（')","/^[（(]/.test(op.t)",2)
# 異常演出
rep("$('aname').textContent=on?'栞（リ̷コ̸ー̵ル）':'栞（リコール）';$('astatus').textContent=on?'──':(S.dark?'不明な接続':'オンライン');",
    "$('aname').textContent=T(on?'栞（リ̷コ̸ー̵ル）':'栞（リコール）');$('astatus').textContent=on?'──':T(S.dark?'不明な接続':'オンライン');")
rep("$('ain').placeholder=on?'■■■■■■':'メッセージを入力…';","$('ain').placeholder=on?'■■■■■■':T('メッセージを入力…');")
rep("$('rwtext').innerHTML='不整合を検出しました<br>記憶を整理しています……';","$('rwtext').innerHTML=T('不整合を検出しました<br>記憶を整理しています……');")
rep("await say('','……前にも、同じ夜を過ごした気がする。\\nあまり踏み込みすぎると、何かに気づかれる。'","await say('',T('……前にも、同じ夜を過ごした気がする。\\nあまり踏み込みすぎると、何かに気づかれる。')")
# 警告画像
rep("src=\"${AA('warn_text.png')}\"","src=\"${AA(LANG==='ja'?'warn_text.png':'warn_text_'+LANG+'.png')}\"")
if "S.log.push({name:'？？？',text})" in h: pass

# ---- 4. 校正ミニゲーム ----
PROOF_X=r'''const PROOF_L={
 en:[{who:'p.42',segs:['My grandmother ','married into ','this port town ',{t:'in the spring of 1963.',key:'y1',m:'1963'}]},
  {who:'p.116',segs:['The lighthouse plaque ','is engraved ',{t:'“Completed 1966.”',key:'y2',m:'1966'}]},
  {who:'p.312',line:'lie',segs:['“That lighthouse, you know, ','went up ',{t:'the year I married in,”',core:1}]},
  {who:'p.313',segs:['Grandmother said, ','looking ','out ','to sea.']}],
 ko:[{who:'p.42',segs:['할머니가 ','이 항구 마을로 ','시집온 것은 ',{t:'1963년 ',key:'y1',m:'1963년'},'봄이었다.']},
  {who:'p.116',segs:['등대 명판에는 ','「준공 ',{t:'1966년」이라고 ',key:'y2',m:'1966년'},'새겨져 있다.']},
  {who:'p.312',line:'lie',segs:['「저 등대는 말이야, ',{t:'내가 시집온 해에 ',core:1},'세워졌단다」']},
  {who:'p.313',segs:['할머니는 ','그렇게 말하며 ','바다 쪽을 ','보았다.']}]};
function proof(){const PROOF=PROOF_L[LANG]||PROOF_JA;'''
rep("const PROOF=[","const PROOF_JA=[")
rep("function proof(){",PROOF_X)
for a in ["G.innerHTML='祖母の話に、どこか食い違うところがある。<br><br><span class=\"pen\">おかしいと思う箇所をタップ</span>して赤を入れる。<br><small style=\"color:#a99\">年号と台詞を見比べてみよう</small>';",
          "G.innerHTML='<span class=\"pen\">ヒント：</span>光っている行の、祖母の台詞を見て。';"]:
    rep(a,a.replace("G.innerHTML='","G.innerHTML=T('").replace("';","');"))
rep("c.dataset.fix='記憶違い？ 要確認';","c.dataset.fix=T('記憶違い？ 要確認');")
m=re.search(r"G\.innerHTML='<span class=\"pen\">鉛筆：</span>.*?<button class=\"pnext\">▸ 続ける</button>';",h);assert m
h=h.replace(m.group(0),m.group(0).replace("G.innerHTML='","G.innerHTML=T('").replace("</button>';","</button>');"))
old="G.innerHTML=`「<span class=\"pen\">${o.t.replace(/[「」と の]/g,'')}</span>」に印を付けた。<br><br>${both>=2?'二つの年号は、三年離れている。<br>この三年と矛盾する台詞が、どこかにあるはずだ。':'この年号と食い違う記述が、どこかにあるはずだ。'}`"
new="G.innerHTML=(LANG==='en'?`Marked “<span class=\"pen\">${o.m}</span>.”`:LANG==='ko'?`「<span class=\"pen\">${o.m}</span>」에 표시를 했다.`:`「<span class=\"pen\">${o.t.replace(/[「」と の]/g,'')}</span>」に印を付けた。`)+'<br><br>'+T(both>=2?'二つの年号は、三年離れている。<br>この三年と矛盾する台詞が、どこかにあるはずだ。':'この年号と食い違う記述が、どこかにあるはずだ。')"
rep(old,new)
rep("if(S.proofMiss===1)G.innerHTML='ここは問題なさそうだ。<br><br><span class=\"pen\">ヒント：</span>年号が二つ出てくる。それぞれ何の年だろう。';",
    "if(S.proofMiss===1)G.innerHTML=T('ここは問題なさそうだ。<br><br><span class=\"pen\">ヒント：</span>年号が二つ出てくる。それぞれ何の年だろう。');")
rep("else if(S.proofMiss===2){G.innerHTML='ここも合っている。<br><br><span class=\"pen\">ヒント：</span>祖母が嫁いだ年と、灯台が建った年。<br>祖母はこの二つを、どう言っている？';",
    "else if(S.proofMiss===2){G.innerHTML=T('ここも合っている。<br><br><span class=\"pen\">ヒント：</span>祖母が嫁いだ年と、灯台が建った年。<br>祖母はこの二つを、どう言っている？');")

# ---- 5. 合言葉 ----
rep("L.innerHTML='<p style=\"color:#8f84a0;font-size:1.3cqw\">まだ何も思い出せない。</p>'","L.innerHTML='<p style=\"color:#8f84a0;font-size:1.3cqw\">'+T('まだ何も思い出せない。')+'</p>'")
rep("$('ain').value=f[0].replace(/^……/,'');","$('ain').value=f[0].replace(/^(……|…|\\.\\.\\.)/,'');")
rep("ain.placeholder='あの一行を、打つ';","ain.placeholder=T('あの一行を、打つ');")
rep("ain.value='';ain.placeholder='メッセージを入力…';","ain.value='';ain.placeholder=T('メッセージを入力…');")
rep("ain.placeholder='メッセージを入力…';","ain.placeholder=T('メッセージを入力…');")  # 終了時
rep("""      const nv=norm(v).replace(/が/g,'は').replace(/にもなつ/,'になつ').replace(/には/,'に');
      if(/むこうぎし.*なつ/.test(nv))""","""      const nv=norm(v).replace(/が/g,'は').replace(/にもなつ/,'になつ').replace(/には/,'に');
      const lv=v.toLowerCase().replace(/[\\s"“”'’.,!?…\\-]/g,'');
      const hitA=LANG==='en'?/otherside|farside|othershore|farbank|otherbank|acrosstheriver/.test(lv):LANG==='ko'?/건너편|맞은편|저편|강건너|건너/.test(lv):/むこうぎし/.test(nv);
      const hitB=LANG==='en'?/summer/.test(lv):LANG==='ko'?/여름/.test(lv):/なつ/.test(nv);
      if(hitA&&hitB&&(LANG!=='ja'||/むこうぎし.*なつ/.test(nv)))""")
rep("const near=/むこうぎし|なつ/.test(nv);await chat('her',near?'近い　でも　何か足りない':(S.passMiss<2?'そんなのだっけ':'もっと短かった気がする　一行だけの'),'konwaku');",
    "const near=hitA||hitB;await chat('her',T(near?'近い　でも　何か足りない':(S.passMiss<2?'そんなのだっけ':'もっと短かった気がする　一行だけの')),'konwaku');")
rep("await chat('inner','十二の夏。スタンドライトの下で、一時間かけて書いた、たった一行。\\n――思い出せないなら、記憶をたどればいい。');",
    "await chat('inner',T('十二の夏。スタンドライトの下で、一時間かけて書いた、たった一行。\\n――思い出せないなら、記憶をたどればいい。'));")

# ---- 6. 章扉・エンディング ----
rep("$('cGo').textContent=end?'次の章へ（製品版）':'はじめる';","$('cGo').textContent=T(end?'次の章へ（製品版）':'はじめる');")
rep("$('cStat').innerHTML=end?`監視ゲージ ${S.gauge}%　／　巻き戻し ${S.rewinds}回　／　赤入れの迷い ${S.proofMiss}回　／　合言葉の誤答 ${S.passMiss}回`:'';",
    "$('cStat').innerHTML=end?statLine('　／　'):'';")
m=re.search(r"const sub='『LETHE;RECALL』体験版の感想',body=`.*?`;",h,re.S);assert m
h=h.replace(m.group(0),"const sub=FB[LANG].sub,body=FB[LANG].body+statLine(' ／ ');")
rep("$('cFbCopy').textContent='コピーしました'","$('cFbCopy').textContent=T('コピーしました')")
rep("$('cFbCopy').textContent='選択しました'","$('cFbCopy').textContent=T('選択しました')")
rep("$('cFbCopy').textContent='アドレスをコピー'","$('cFbCopy').textContent=T('アドレスをコピー')")
FBDEF=r'''
function statLine(sep){const g=S.gauge,r=S.rewinds,p=S.proofMiss,m=S.passMiss;
  if(LANG==='en')return `Watch gauge ${g}%${sep}Rewinds: ${r}${sep}Proofing misses: ${p}${sep}Passphrase misses: ${m}`;
  if(LANG==='ko')return `감시 게이지 ${g}%${sep}되감기 ${r}회${sep}교정 헤맴 ${p}회${sep}암호 오답 ${m}회`;
  return `監視ゲージ ${g}%${sep}巻き戻し ${r}回${sep}赤入れの迷い ${p}回${sep}合言葉の誤答 ${m}回`}
const FB={ja:{sub:'『LETHE;RECALL』体験版の感想',body:'■ 良かったところ\n\n\n■ 気になったところ・改善してほしいところ\n\n\n■ プレイした環境（スマホ／PC、ブラウザ）\n\n\n――――\n記録：'},
 en:{sub:'LETHE;RECALL demo feedback',body:'■ What you liked\n\n\n■ What bothered you / what could be improved\n\n\n■ How you played (phone / PC, browser)\n\n\n――――\nLanguage: English\nStats: '},
 ko:{sub:'『LETHE;RECALL』 체험판 감상',body:'■ 좋았던 점\n\n\n■ 신경 쓰인 점・개선했으면 하는 점\n\n\n■ 플레이 환경(스마트폰／PC, 브라우저)\n\n\n――――\n언어: 한국어\n기록: '}};
'''
rep("function chapterCard(o,end){",FBDEF+"function chapterCard(o,end){")

# ---- 7. セーブ／設定／タイトル ----
rep("$('slSub').textContent=mode==='save'?'セーブする枠を選んでください':'ロードするデータを選んでください';","$('slSub').textContent=T(mode==='save'?'セーブする枠を選んでください':'ロードするデータを選んでください');")
rep("b.querySelector('.ch').textContent='もう一度押すと上書きします'","b.querySelector('.ch').textContent=T('もう一度押すと上書きします')")
rep("b.textContent='もう一度押すと削除';later(()=>{delete b.dataset.arm;b.textContent='セーブデータを全て削除'},2500);return}","b.textContent=T('もう一度押すと削除');later(()=>{delete b.dataset.arm;b.textContent=T('セーブデータを全て削除')},2500);return}")
rep("b.textContent='削除しました';","b.textContent=T('削除しました');")
rep("b.innerHTML=`<span>${it[1]}</span>`;","b.innerHTML=`<span>${T(it[1])}</span>`;")
# リコール初回設定
rep("await type($('rsName'),'渡瀬　湊',140);","await type($('rsName'),T('渡瀬　湊'),140);")
rep("await type($('rsBirth'),'●●●●年 ●●月 ●●日',55);","await type($('rsBirth'),T('●●●●年 ●●月 ●●日'),55);")
rep("ok.textContent='故人が登録した情報と照合しています…';","ok.textContent=T('故人が登録した情報と照合しています…');")
rep("ok.textContent='✓　故人が登録した情報と一致しました';","ok.textContent=T('✓　故人が登録した情報と一致しました');")
rep("note.textContent='人格モデルを構成しています…';","note.textContent=T('人格モデルを構成しています…');")
# シーン選択の章名
rep("ch=(o.chapter.no==='Prologue'?'プロローグ':o.chapter.no==='Chapter 00'?'序章':'第'+(+o.chapter.no.replace(/\\D/g,''))+'章')+'「'+o.chapter.title+'」';",
    "ch=chLabel(o.chapter.no)+(LANG==='en'?' — '+o.chapter.title:'「'+o.chapter.title+'」');")
rep("function sceneList(){","function chLabel(no){const n=+no.replace(/\\D/g,'');if(LANG==='en')return no==='Prologue'?'Prologue':'Chapter '+n;if(LANG==='ko')return no==='Prologue'?'프롤로그':no==='Chapter 00'?'서장':'제'+n+'장';return no==='Prologue'?'プロローグ':no==='Chapter 00'?'序章':'第'+n+'章'}\nfunction sceneList(){")
# OP（合成版）
rep("typeTo(q('.chat b'),'…帰ったら　卵焼き作って',1300)","typeTo(q('.chat b'),T('…帰ったら　卵焼き作って'),1300)")
rep("ln.innerHTML=[...'向こう岸にも、夏はある。'].map(","ln.innerHTML=[...T('向こう岸にも、夏はある。')].map(")

# ---- 8. 文字送り・改ページ ----
rep("function charDelay(ch,base){if('。！？'.includes(ch))return base*9;if('、'.includes(ch))return base*4.5;",
    "function charDelay(ch,base){if('。！？'.includes(ch))return base*9;if('、'.includes(ch))return base*4.5;if(LANG!=='ja'){if('.!?'.includes(ch))return base*7;if(','.includes(ch))return base*3.5}")
rep("const sub=p.split(/(?<=[、，])/);","const sub=p.split(LANG==='ja'?/(?<=[、，])/:/(?<=[,、，])(?=\\s)/);")
rep("else{let a='';for(const ch of p){if(!fits(a+ch)){out.push(a);a=''}a+=ch}cur=a}",
    "else{let a='';for(const ch of (LANG==='ja'?[...p]:p.split(/(?<=\\s)/))){if(a&&!fits(a+ch)){out.push(a);a=''}a+=ch}cur=a}")
rep("return pack(text.split(/(?<=[。！？!?」』…])(?=[^」』。、])/));",
    "if(LANG!=='ja')return pack(text.split(/(?<=[.!?…”」』])(?=\\s)/)).map(s=>s.trim()).filter(Boolean);\n  return pack(text.split(/(?<=[。！？!?」』…])(?=[^」』。、])/));")

# ---- 9. 静的テキストを起動時に訳す＋言語切替UI ----
rep('''    <div class="row"><label>データ</label>''','''    <div class="row"><label>言語 / Language</label><div class="seg" id="langSeg"><button data-l="ja">日本語</button><button data-l="en">English</button><button data-l="ko">한국어</button></div></div>
    <div class="row"><label>データ</label>''')
rep('''    <div id="tnote" class="sans">体験版 ／ プロローグ〜第1章</div>''','''    <div id="tnote" class="sans">体験版 ／ プロローグ〜第1章</div>
    <div id="tlang" class="sans"><button data-l="ja">日本語</button><i>·</i><button data-l="en">English</button><i>·</i><button data-l="ko">한국어</button></div>''')
CSS='''#tlang{position:absolute;right:2cqw;top:1.6cqw;font-size:1.05cqw;color:rgba(233,223,240,.55);z-index:3;display:flex;gap:.6cqw;align-items:center}
#tlang button{padding:.3cqw .4cqw;letter-spacing:.08em;color:inherit}#tlang button.on{color:#fff;border-bottom:1px solid rgba(255,255,255,.6)}#tlang i{font-style:normal;opacity:.5}
html[lang=en] body{font-family:"Iowan Old Style","Palatino Linotype",Palatino,Georgia,"Times New Roman",serif}
html[lang=en] .sans{font-family:"Helvetica Neue",Helvetica,Arial,sans-serif}
html[lang=ko] body{font-family:"Noto Serif KR","Nanum Myeongjo","AppleMyungjo","Batang",serif;word-break:keep-all}
html[lang=ko] .sans{font-family:"Apple SD Gothic Neo","Noto Sans KR","Malgun Gothic",sans-serif}
html[lang=en] #title .hot i{display:none}
html:not([lang=ja]) #text{letter-spacing:.01em}
'''
rep('</style>\n</head>',CSS+'</style>\n</head>')
BOOT=r'''
  /* 多言語：静的テキスト・言語切替 */
  if(LANG!=='ja'){document.title=LANG==='en'?'LETHE;RECALL — Demo':'LETHE;RECALL — 체험판';
    if(LANG==='ko'&&!document.getElementById('krfont')){const l=document.createElement('link');l.id='krfont';l.rel='stylesheet';l.href='https://fonts.googleapis.com/css2?family=Noto+Serif+KR:wght@400;600&display=swap';document.head.appendChild(l)}
    const tw=document.createTreeWalker(document.body,NodeFilter.SHOW_TEXT);const ns=[];while(tw.nextNode())ns.push(tw.currentNode);
    ns.forEach(n=>{const t=n.nodeValue.trim();if(t&&TD[t]!==undefined)n.nodeValue=n.nodeValue.replace(t,TD[t])});
    document.querySelectorAll('[placeholder]').forEach(e=>{const v=TD[e.placeholder];if(v!==undefined)e.placeholder=v})}
  document.querySelectorAll('[data-l]').forEach(b=>{b.classList.toggle('on',b.dataset.l===LANG);b.onclick=e=>{e.stopPropagation();if(b.dataset.l!==LANG)setLang(b.dataset.l)}});
'''
rep("(function boot(){\n  liveInit();","(function boot(){\n  liveInit();"+BOOT)
open(P,'w',encoding='utf8').write(h)
print('ok',len(h))
