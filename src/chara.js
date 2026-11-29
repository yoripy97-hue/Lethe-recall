/* =========================================================
   CHARA：汎用 半Live2D キャラクタープレイヤー
   キャラ・衣装・姿勢・表情・瞬き・口形状をそれぞれ独立した状態として扱う。
   素材（meta）と性格プロファイル（profile）を渡すだけで新キャラを追加できる。
     const p=CHARA.create({meta,url,profile})
     await p.attach(el); p.show(true)
     p.setOutfit('coat'); p.setPose('cross'); p.setExpression('sad')
     p.setSpeaking(true); p.feed('あ'); p.setSpeaking(false)
   ========================================================= */
const CHARA=(()=>{
  const W=1024,H=1536;
  const ease=x=>x<.5?2*x*x:1-Math.pow(-2*x+2,2)/2;
  const rnd=(a,b)=>a+Math.random()*(b-a);
  const ROWS={a:'あかさたなはまやらわがざだばぱぁゃアカサタナハマヤラワガザダバパァャ',i:'いきしちにひみりぎじぢびぴぃイキシチニヒミリギジヂビピィ',u:'うくすつぬふむゆるぐずづぶぷぅゅウクスツヌフムユルグズヅブプゥュ',e:'えけせてねへめれげぜでべぺぇエケセテネヘメレゲゼデベペェ',o:'おこそとのほもよろをごぞどぼぽぉょオコソトノホモヨロヲゴゾドボポォョ'};
  const VOW={};for(const[v,s]of Object.entries(ROWS))for(const c of s)VOW[c]=v;
  const REST=new Set([...'。、！？!?…―─「」『』（）()\n 　んンっッ']);

  /* 性格プロファイルの既定値（キャラごとに上書きする） */
  const DEF={
    blink:{min:2.6,max:6.0,double:.12,half1:55,closed:85,half2:90,open:24},
    expr:{browLerp:110,eyeDelay:90,mouthDelay:150,mouthLerp:60},
    mouth:{hold:[.075,.13],rest:[.09,.16],lerp:45,restChance:.1},
    breath:{per:[3.9,5.0],amp:1.7},
    hair:{amp:3.0,p1:5.3,p2:8.9,p3:6.7},
    pose:{fade:170,lift:0},
    lift:{smile:0,ms:380}
  };
  function merge(a,b){const o=JSON.parse(JSON.stringify(a));for(const k in b||{})o[k]=typeof b[k]==='object'&&!Array.isArray(b[k])?Object.assign(o[k]||{},b[k]):b[k];return o}

  function create({meta,url,profile}){
    const P=merge(DEF,profile),M=meta,V=M.view,C=M.crop,FR=M.face;
    const img={};let cv=null,gl=null,prog=null,U={},nIdx=0,texA=null,texB=null,texF=null,ready=false;
    let outfit=Object.keys(M.bodies)[0],pose='idle',bodyA=null,bodyB=null,mix=1,mixDur=0;
    let active=false,raf=0,last=0,T=0,motion=true,amp=1,lift=0,liftT=-1;
    const fc=document.createElement('canvas');fc.width=FR.w;fc.height=FR.h;const fx=fc.getContext('2d');
    const tmp=document.createElement('canvas');tmp.width=FR.w;tmp.height=FR.h;const tx=tmp.getContext('2d');
    const part={eye:{a:'base',b:null,t:0,d:0},brow:{a:'base',b:null,t:0,d:0},mouth:{a:M.expressions.base.mouth,b:null,t:0,d:0}};
    let expr='base',dirty=true;const q=[];
    const at=(ms,fn)=>q.push({t:T+ms/1000,fn});

    /* ---------- 画像の遅延読み込み ---------- */
    function need(n){if(img[n])return img[n].p;const i=new Image();const p=new Promise(r=>{i.onload=()=>{img[n].ok=true;dirty=true;r()};i.onerror=r});img[n]={i,p,ok:false};i.src=url(n);return p}
    function patch(z,s){const e=M.parts[z]&&M.parts[z][s];if(!e)return null;const I=img[e[0]];if(!I||!I.ok){need(e[0]);return null}return{im:I.i,x:e[1],y:e[2]}}
    function bodyName(o,p){return(M.bodies[o]&&(M.bodies[o][p]||M.bodies[o].idle))||null}
    function preload(){const all=[];for(const z in M.parts)for(const s in M.parts[z])all.push(need(M.parts[z][s][0]));for(const o in M.bodies)for(const p in M.bodies[o])all.push(need(M.bodies[o][p]));for(const k in(M.cuts||{}))all.push(need(M.cuts[k][0]));return Promise.all(all)}

    /* ---------- パーツ状態 ---------- */
    function go(z,s,ms){const Q=part[z];if((Q.b??Q.a)===s&&Q.b==null)return;if(Q.b!=null)Q.a=Q.t>.5?Q.b:Q.a;
      if(!ms){Q.a=s;Q.b=null;Q.t=0}else{Q.b=s;Q.t=0;Q.d=ms}dirty=true}
    function drawP(ctx,z,s,al){const p=patch(z,s);if(!p||al<=0)return;ctx.globalAlpha=al;ctx.drawImage(p.im,p.x-FR.x,p.y-FR.y)}
    function compose(){fx.clearRect(0,0,FR.w,FR.h);
      for(const z of(M.order||['eye','brow','mouth'])){const Q=part[z];
        tx.globalCompositeOperation='source-over';tx.globalAlpha=1;tx.clearRect(0,0,FR.w,FR.h);tx.globalCompositeOperation='lighter';
        if(Q.b==null)drawP(tx,z,Q.a,1);else{const t=ease(Q.t);drawP(tx,z,Q.a,1-t);drawP(tx,z,Q.b,t)}
        tx.globalAlpha=1;tx.globalCompositeOperation='source-over';fx.drawImage(tmp,0,0)}
      /* 顔にかかる手などは、体の絵を優先して顔の差分を抜く */
      const cb=bodyB||bodyA,cu=M.cuts&&cb&&M.cuts[cb];
      if(cu){const I=img[cu[0]];if(I&&I.ok){fx.globalAlpha=1;fx.globalCompositeOperation='destination-out';fx.drawImage(I.i,cu[1]-FR.x,cu[2]-FR.y);fx.globalCompositeOperation='source-over'}else need(cu[0])}
      if(gl){gl.activeTexture(gl.TEXTURE2);gl.bindTexture(gl.TEXTURE_2D,texF);gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA,gl.RGBA,gl.UNSIGNED_BYTE,fc)}
      dirty=false}

    /* ---------- 瞬き ---------- */
    let blinking=false,nextBlink=2,eyeTarget='base';const B=P.blink;
    function blink(swap){if(swap)eyeTarget=swap;if(blinking)return;const bm=(M.expressions[expr]||{}).blink||'full';
      if(bm==='none'){if(swap)go('eye',eyeTarget,B.open);nextBlink=T+rnd(B.min,B.max);return}
      const H=bm==='nohalf'?eyeTarget:'half';blinking=true;
      go('eye',H,0);at(B.half1,()=>go('eye','closed',0));at(B.half1+B.closed,()=>go('eye',H,0));
      at(B.half1+B.closed+B.half2,()=>go('eye',eyeTarget,B.open));at(B.half1+B.closed+B.half2+B.open+10,()=>{blinking=false});
      nextBlink=T+rnd(B.min,B.max);if(Math.random()<B.double)nextBlink=T+.45}
    /* ---------- 表情（眉→目→口） ---------- */
    function setExpression(e,{instant}={}){if(!M.expressions[e])e='base';if(e===expr&&!instant)return;const prev=expr;expr=e;eyeTarget=M.expressions[e].eye;
      const X=M.expressions[e],E=P.expr;
      if(instant){go('brow',X.brow,0);go('eye',X.eye,0);if(!speaking||X.talk===false)go('mouth',X.mouth,0);return}
      go('brow',X.brow,E.browLerp);at(E.eyeDelay,()=>blink(X.eye));at(E.mouthDelay,()=>{if(!speaking||X.talk===false)go('mouth',X.mouth,E.mouthLerp)});
      if(P.lift[e]&&prev!==e)kickLift(P.lift[e])}
    /* ---------- 姿勢（頭部は全姿勢で同一。腕だけを短いディゾルブで切替） ---------- */
    function setPose(p,{instant}={}){const n=bodyName(outfit,p);if(!n)return;pose=p;setBody(n,instant);if(P.pose.lift&&!instant)kickLift(P.pose.lift)}
    function setOutfit(o,{instant=true}={}){if(!M.bodies[o])return;outfit=o;const n=bodyName(o,pose);if(n)setBody(n,instant)}
    function setBody(n,instant){need(n);dirty=true;if(bodyB===n||(bodyA===n&&bodyB==null))return;
      if(instant||!bodyA){bodyA=n;bodyB=null;mix=1;upload('A',n)}else{if(bodyB){bodyA=bodyB;upload('A',bodyA)}bodyB=n;mix=0;mixDur=P.pose.fade;upload('B',n)}}
    function kickLift(px){if(!motion)return;liftT=0;liftAmp=px}let liftAmp=0;
    /* ---------- 口パク ---------- */
    let speaking=false,lastCh='',mouthNext=0,mouthCur='rest';
    function shape(c){if(!c||REST.has(c))return'rest';if(c==='ー')return mouthCur;const L=M.visemes[VOW[c]||'x'];return L[Math.floor(Math.random()*L.length)]}
    function restMouth(){return M.expressions[expr].mouth}
    function setSpeaking(b){speaking=!!b;if(!speaking){mouthCur='rest';go('mouth',restMouth(),P.mouth.lerp+15)}else mouthNext=T}
    function feed(c){lastCh=c}
    function setViseme(v){mouthCur=v||'rest';go('mouth',!v||v==='rest'?restMouth():v,P.mouth.lerp)}
    function mouthTick(){if(!speaking||T<mouthNext)return;if((M.expressions[expr]||{}).talk===false)return;let n=shape(lastCh);
      if(n===mouthCur&&n!=='rest'&&Math.random()<.35){const L=M.visemes.i;n=L[0]}
      if(Math.random()<P.mouth.restChance&&mouthCur!=='rest')n='rest';
      mouthCur=n;go('mouth',n==='rest'?restMouth():n,P.mouth.lerp);mouthNext=T+(n==='rest'?rnd(...P.mouth.rest):rnd(...P.mouth.hold))}
    /* ---------- 呼吸（周期を毎回わずかに変える） ---------- */
    let bPh=Math.random()*6,bPer=rnd(...P.breath.per),breath=0;
    function breathTick(dt){bPh+=dt*2*Math.PI/bPer;if(bPh>2*Math.PI){bPh-=2*Math.PI;bPer=rnd(...P.breath.per)}const s=Math.sin(bPh);breath=s>0?Math.pow(s,.85):-Math.pow(-s,1.15)}

    /* ---------- WebGL ---------- */
    const VS=`attribute vec2 p;uniform float t,br,amp,lift,ha,hp1,hp2,hp3,ba;varying vec2 vb,vf;
    uniform vec4 crop,face,view,ty;uniform vec2 hx,hy,hc;
    float sm(float a,float b,float x){x=clamp((x-a)/(b-a),0.,1.);return x*x*(3.-2.*x);}
    void main(){vec2 q=p;float X=p.x,Y=p.y;
      float outer=sm(hx.x,hx.y,abs(X-512.));float distal=sm(hy.x,hy.y,Y)*(1.-sm(hc.x,hc.y,Y));float side=X>=512.?1.:-1.;
      float a=outer*distal*amp;
      float w=.62*sin(6.2832*t/hp1+Y*.008+side*.8)+.38*sin(6.2832*t/hp2+Y*.013+1.7+side*.3);
      q.x+=ha*a*w;q.y+=.3*ha*a*sin(6.2832*t/hp3+Y*.01+.6);
      float torso=sm(ty.x,ty.y,Y)*(1.-sm(ty.z,ty.w,Y))*amp;
      q.x+=(X-512.)*.0011*ba*torso*br;q.y-=ba*torso*br;
      q.y-=lift;
      vb=(p-crop.xy)/crop.zw;vf=(p-face.xy)/face.zw;
      gl_Position=vec4((q.x-view.x)/view.z*2.-1.,1.-(q.y-view.y)/view.w*2.,0.,1.);}`;
    const FS=`precision mediump float;varying vec2 vb,vf;uniform sampler2D ta,tb,tf;uniform float mx;
    void main(){vec4 b=texture2D(ta,vb);if(mx<1.)b=mix(texture2D(tb,vb),b,mx);
      vec4 o=vec4(0.);if(vf.x>=0.&&vf.y>=0.&&vf.x<=1.&&vf.y<=1.)o=texture2D(tf,vf);
      gl_FragColor=o+b*(1.-o.a);}`;
    function initGL(){gl=cv.getContext('webgl',{premultipliedAlpha:true,alpha:true,antialias:false,preserveDrawingBuffer:true});if(!gl)return false;
      const sh=(t,s)=>{const o=gl.createShader(t);gl.shaderSource(o,s);gl.compileShader(o);if(!gl.getShaderParameter(o,gl.COMPILE_STATUS))throw gl.getShaderInfoLog(o);return o};
      prog=gl.createProgram();gl.attachShader(prog,sh(gl.VERTEX_SHADER,VS));gl.attachShader(prog,sh(gl.FRAGMENT_SHADER,FS));gl.linkProgram(prog);gl.useProgram(prog);
      for(const n of['t','br','amp','lift','ha','hp1','hp2','hp3','ba','crop','face','view','ta','tb','tf','mx','hx','hy','hc','ty'])U[n]=gl.getUniformLocation(prog,n);
      const st=32,x0=C.x,y0=C.y,nx=Math.ceil(C.w/st)+1,ny=Math.ceil(C.h/st)+1,v=[],ix=[];
      for(let j=0;j<ny;j++)for(let i=0;i<nx;i++)v.push(x0+Math.min(i*st,C.w),y0+Math.min(j*st,C.h));
      for(let j=0;j<ny-1;j++)for(let i=0;i<nx-1;i++){const a=j*nx+i;ix.push(a,a+1,a+nx,a+1,a+nx+1,a+nx)}
      gl.bindBuffer(gl.ARRAY_BUFFER,gl.createBuffer());gl.bufferData(gl.ARRAY_BUFFER,new Float32Array(v),gl.STATIC_DRAW);
      gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER,gl.createBuffer());gl.bufferData(gl.ELEMENT_ARRAY_BUFFER,new Uint16Array(ix),gl.STATIC_DRAW);nIdx=ix.length;
      const loc=gl.getAttribLocation(prog,'p');gl.enableVertexAttribArray(loc);gl.vertexAttribPointer(loc,2,gl.FLOAT,false,0,0);
      gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL,true);
      const mk=u=>{const t=gl.createTexture();gl.activeTexture(gl.TEXTURE0+u);gl.bindTexture(gl.TEXTURE_2D,t);for(const[k,v]of[[gl.TEXTURE_MIN_FILTER,gl.LINEAR],[gl.TEXTURE_MAG_FILTER,gl.LINEAR],[gl.TEXTURE_WRAP_S,gl.CLAMP_TO_EDGE],[gl.TEXTURE_WRAP_T,gl.CLAMP_TO_EDGE]])gl.texParameteri(gl.TEXTURE_2D,k,v);
        gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA,1,1,0,gl.RGBA,gl.UNSIGNED_BYTE,new Uint8Array(4));return t};
      texA=mk(0);texB=mk(1);texF=mk(2);gl.uniform1i(U.ta,0);gl.uniform1i(U.tb,1);gl.uniform1i(U.tf,2);
      gl.uniform4f(U.crop,C.x,C.y,C.w,C.h);gl.uniform4f(U.face,FR.x,FR.y,FR.w,FR.h);gl.uniform4f(U.view,V.x,V.y,V.w,V.h);const MS=Object.assign({hx:[105,275],hy:[170,430],hc:[495,560],ty:[505,650,1000,1430]},M.mesh||{});gl.uniform2f(U.hx,...MS.hx);gl.uniform2f(U.hy,...MS.hy);gl.uniform2f(U.hc,...MS.hc);gl.uniform4f(U.ty,...MS.ty);
      cv.addEventListener('webglcontextlost',e=>{e.preventDefault();ready=false});
      cv.addEventListener('webglcontextrestored',()=>{initGL();up.A=up.B='';dirty=true;ready=true});
      return true}
    const up={A:'',B:''};
    function upload(slot,n){if(!gl)return;const I=img[n];if(!I||!I.ok){need(n).then(()=>{if(img[n].ok&&(slot==='A'?bodyA:bodyB)===n)upload(slot,n)});return}
      if(up[slot]===n)return;gl.activeTexture(slot==='A'?gl.TEXTURE0:gl.TEXTURE1);gl.bindTexture(gl.TEXTURE_2D,slot==='A'?texA:texB);
      gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA,gl.RGBA,gl.UNSIGNED_BYTE,I.i);up[slot]=n}
    function size(){const r=cv.getBoundingClientRect();const d=Math.min(window.devicePixelRatio||1,2);
      const w=Math.max(2,Math.min(Math.round(V.w*1.5),Math.round(r.width*d))),h=Math.round(w*V.h/V.w);if(cv.width!==w||cv.height!==h){cv.width=w;cv.height=h}gl.viewport(0,0,cv.width,cv.height)}
    function render(){size();if(up.A!==bodyA&&bodyA)upload('A',bodyA);if(bodyB&&up.B!==bodyB)upload('B',bodyB);if(dirty)compose();
      gl.useProgram(prog);
      const mxv=bodyB?ease(Math.min(1,mix)):1;
      // 補間中は A=旧, B=新。シェーダは mix(B,A,mx) なので 1-進行度 を渡す
      gl.uniform1f(U.mx,bodyB?1-mxv:1);
      gl.uniform1f(U.t,T);gl.uniform1f(U.br,breath);gl.uniform1f(U.amp,amp);gl.uniform1f(U.lift,lift);
      gl.uniform1f(U.ha,P.hair.amp);gl.uniform1f(U.hp1,P.hair.p1);gl.uniform1f(U.hp2,P.hair.p2);gl.uniform1f(U.hp3,P.hair.p3);gl.uniform1f(U.ba,P.breath.amp);
      gl.clearColor(0,0,0,0);gl.clear(gl.COLOR_BUFFER_BIT);gl.drawElements(gl.TRIANGLES,nIdx,gl.UNSIGNED_SHORT,0)}

    /* ---------- 更新 ---------- */
    function update(dt){T+=dt;
      for(let i=q.length-1;i>=0;i--)if(q[i].t<=T){const e=q.splice(i,1)[0];e.fn()}
      for(const z in part){const Q=part[z];if(Q.b!=null){Q.t+=dt*1000/Q.d;dirty=true;if(Q.t>=1){Q.a=Q.b;Q.b=null;Q.t=0}}}
      if(bodyB){if(up.B===bodyB)mix+=dt*1000/mixDur;if(mix>=1){bodyA=bodyB;bodyB=null;mix=1;const t=texA;texA=texB;texB=t;up.A=up.B;up.B='';
          gl.activeTexture(gl.TEXTURE0);gl.bindTexture(gl.TEXTURE_2D,texA);gl.activeTexture(gl.TEXTURE1);gl.bindTexture(gl.TEXTURE_2D,texB)}}
      if(!blinking&&T>=nextBlink)blink();
      mouthTick();
      amp+=((motion?1:0)-amp)*Math.min(1,dt*3);breathTick(dt);
      if(liftT>=0){liftT+=dt*1000/P.lift.ms;const k=Math.min(1,liftT);lift=liftAmp*Math.sin(Math.PI*k)*Math.pow(1-k,.35)*amp;if(k>=1){liftT=-1;lift=0}}}
    function loop(t){raf=0;if(!active||document.hidden)return;const dt=Math.min(.05,(t-(last||t))/1000);last=t;update(dt);if(ready)render();raf=requestAnimationFrame(loop)}
    function kick(){if(!raf&&active&&!document.hidden){last=0;raf=requestAnimationFrame(loop)}}
    document.addEventListener('visibilitychange',kick);

    async function attach(el,cls='shc'){if(cv)return true;await preload();cv=document.createElement('canvas');cv.className=cls;el.appendChild(cv);
      try{if(!initGL()){cv.remove();cv=null;return false}}catch(e){console.warn(e);cv.remove();cv=null;return false}
      if(!bodyA){bodyA=bodyName(outfit,pose)}upload('A',bodyA);ready=true;dirty=true;return true}
    function show(b){active=!!b;if(active){if(nextBlink<T)nextBlink=T+rnd(1,3);kick()}}
    return{attach,show,setOutfit,setPose,setExpression,setSpeaking,feed,setViseme,
      setMotion:b=>{motion=!!b},step:dt=>{update(dt);if(ready)render()},blink:()=>blink(),
      get state(){return{outfit,pose,expr}},get canvas(){return cv},get ok(){return!!cv&&ready},_part:part};
  }
  return{create};
})();
