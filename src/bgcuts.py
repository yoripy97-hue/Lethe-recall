"""シナリオに場面内の背景切替（cut）を差し込む。本文には手を加えない"""
CUTS=[("{n:'向こう岸には、小さな神社がある。'}","shrine"),("{n:'なぜ栞がそこまでして向こう岸へ渡りたがったのか","river"),
      ("{n:'駅前の古本屋街を三軒ほど回った。'}","bookstore"),("{n:'昼過ぎに、川沿いの土手へ出ると","river"),
      ("{n:'僕の記憶では、葉月は最初から花屋だった。","secret"),("{n:'ポケットの中で、スマホが震えた。'}","dusk"),
      ("{n:'奥の作業台は、三人で来た日曜と同じだった。","shop")]
def apply(s):
    for anchor,k in CUTS:
        i=s.find(anchor);assert i>=0,anchor
        s=s[:i]+"{cut:'%s'},\n"%k+s[i:]
    # 第1章の花屋は店先（商店街）から始める
    j=s.find("{n:'葉月は、店の前で年配の女性と話していた。'}");k=s.rfind("{bg:'shop'}",0,j);assert k>=0
    s=s[:k]+"{bg:'street'}"+s[k+len("{bg:'shop'}"):]
    # ---- 第2弾背景・一枚絵 ----
    def ins(anchor,text,after=False):
        nonlocal s
        i=s.find(anchor);assert i>=0,anchor
        if after:
            j=s.find('\n',i)+1;s=s[:j]+text+s[j:]
        else: s=s[:i]+text+s[i:]
    def bgrep(anchor,new):
        nonlocal s
        j=s.find(anchor);k=s.rfind("{bg:'",0,j);e=s.find('}',k)+1;assert j>=0 and k>=0
        s=s[:k]+"{bg:'%s'}"%new+s[e:]
    # 序章　増水した川：一枚絵
    ins("{n:'気づいたときには、僕はもう水の中にいた。'}","{focus:'none'},\n{cam:{z:1.05,x:0,y:0,dur:0}},\n{cut:'cg_river'},\n{hidebox:1},\n{cam:{z:1.0,dur:7000,ease:'out'}},\n{wait:2200},\n",after=True)
    ins("{amb:{river:.45,cicada:.3},fade:2500,muffle:0}","{cut:'river'},\n")
    # 序章　その夜の子ども部屋
    bgrep("{n:'その夜、生まれて初めて、小説というものを書こうとした。'}","kid_night")
    # 序章　レテ本社 → 駅 → 定食屋
    bgrep("{n:'栞の勤める会社は、川の下流の再開発地区にある。'}","lethe")
    ins("{n:'その日は、栞の仕事が終わるのを駅で待っていた。","{cut:'station'},\n")
    ins("{n:'駅前の定食屋で、栞はいつものように","{cut:'diner'},\n")
    # 第1章　斎場
    ins("{n:'葬式のことは、ほとんど覚えていない。","{cut:'saijo'},\n{env:{rain:0}},\n")
    ins("{n:'喪服は、まだクローゼットの扉に掛けたままになっている。'}","{cut:'night'},\n")
    ins("{n:'中身は知っている。葬儀のあと、斎場の控室で","{cut:'saijo'},\n")
    ins("{amb:{rain:.55,room:.2},fade:2000},\n{env:{rain:.7,dust:0}},\n{n:'その夜、雨が降っていた。'}","{cut:'night'},\n")
    # 第1章　過去ログ：見送りのホーム（アプリの背面）
    ins("{inner:'栞が町を出た日だった。'}","{abgimg:'platform'},\n")
    ins("{inner:'それから、指を上に向けて履歴を戻そうとした。","{abgimg:null},\n")
    # 第1章　帰りの電車
    ins("{n:'帰りの電車で、葉月はずっと窓の外を見ていた。'}","{cut:'train'},\n")
    # ---- 開始直後は暗転のまま章扉を出し、章扉が明けてから部屋を見せる ----
    assert s.startswith("const SCRIPT=[\n{bg:'night'}")
    s=s.replace("const SCRIPT=[\n{bg:'night'}","const SCRIPT=[\n{fade:{to:'black',dur:0}},{bg:'night'}",1)
    o="{label:'ch1'},{closeApp:1},{bg:'night'},{fade:{to:'none',dur:0}},"
    assert o in s
    s=s.replace(o,"{label:'ch1'},{closeApp:1},{fade:{to:'black',dur:0}},{bg:'night'},",1)
    # ---- シーン選択用の目印 ----
    import re as _re
    s=_re.sub(r"^// ---- (.+)$",lambda m:"{sec:'%s'},\n"%m.group(1).replace("　"," ")+m.group(0),s,flags=_re.M)
    # ---- 場面と背景のずれの修正 ----
    # 序章二：会社を出て栞の部屋へ向かうまでは商店街、部屋に着いてから栞の部屋
    j=s.find("途中のスーパーで卵と豆腐");k=s.rfind("{bg:'sroom'}",0,j);assert k>=0
    s=s[:k]+"{bg:'street'}"+s[k+len("{bg:'sroom'}"):]
    c=s.find("{closeApp:1}",j);s=s[:c]+"{closeApp:1},\n{cut:'sroom'}"+s[c+len("{closeApp:1}"):]
    # 序章六：土曜の朝のメッセージは昼の部屋で
    ins("{notify:{app:'msg',name:'栞',clock:'09:12'","{cut:'room'},\n{env:{dust:.3,light:.4}},\n")
    # 序章六：古本屋から始め、土手は昼の川、帰り道で夕暮れ
    j=s.find("{cut:'bookstore'},\n{n:'駅前の古本屋街");k=s.rfind("{bg:'dusk'}",0,j);assert k>=0
    s=s[:k]+"{bg:'bookstore'}"+s[k+len("{bg:'dusk'}"):]
    ins("{n:'帰り道、栞が僕の手を取った。'}","{cut:'dusk'},\n")
    # 序章ラスト：翌朝はカーテン越しの朝の部屋
    ins("{n:'翌朝、カーテン越しの光の中で、スマホが鳴っていた。","{cut:'room_am'},\n")
    # 第1章十一：迎えに来た葉月は湊の部屋の玄関、土手へ出てから夕暮れ
    j=s.find("{n:'約束の土曜日、葉月は本当に迎えに来た。'}");k=s.rfind("{bg:'dusk'}",0,j);assert k>=0 and j-k<600
    s=s[:k]+"{bg:'room'}"+s[k+len("{bg:'dusk'}"):]
    ins("{n:'川沿いの土手を、二人で歩いた。'}","{cut:'dusk'},\n")
    # 第1章一：リコール初回起動は初期設定を挟んでから栞が現れる
    old="{inner:'アプリを開くと、真っ白なチャット画面が出た。誰の名前も表示されていない。入力中を示す表示も出ない。ただ白い画面が、十秒ほどそのままだった。'}"
    assert old in s
    s=s.replace(old,"{rsetup:1},\n{inner:'画面の中に、栞がいた。何も言わない。入力中を示す表示も出ない。そのまま、十秒ほどが過ぎた。'}")
    # ---- 間延びした切り替えの修正：リコールを閉じてすぐ開き直す場面は、開いたまま日付だけ進める ----
    o1="{closeApp:1},\n{sec:'四 何でもない夜'},\n// ---- 四　何でもない夜\n{n:'眠れない夜が、まだ時々あった。'},\n{notify:{app:'recall',clock:'01:12',sep:'数日後'}},"
    assert o1 in s,'o1'
    s=s.replace(o1,"{sec:'四 何でもない夜'},\n// ---- 四　何でもない夜\n{openApp:{app:'recall',clock:'01:12',sep:'数日後'}},\n{inner:'眠れない夜が、まだ時々あった。'},")
    o2="{closeApp:1},\n{sec:'五 プリンと要旨'},\n// ---- 五　プリンと要旨\n{notify:{app:'recall',clock:'22:15',sep:'火曜日'}},"
    assert o2 in s,'o2'
    s=s.replace(o2,"{sec:'五 プリンと要旨'},\n// ---- 五　プリンと要旨\n{openApp:{app:'recall',clock:'22:15',sep:'火曜日'}},")
    # ---- 第1章の警告シーン ----
    o="{ghost:'επ▓νεγ░ρα▒ή　μ▓ή░ης',mode:'bleed'},\n{ghost:'■■■■ ■■■ ■■■■■',mode:'redact'},\n{ghost:'私を　信じないで',mode:'center'},"
    assert o in s,'warn'
    s=s.replace(o,"{warn:'「私」を信じないで'},")
    s=s.replace("{se:'thud'},","{se:'thud_dark'},")
    o="{se:'splash'},\n";assert s.count(o)==1;s=s.replace(o,"")
    o="{n:'その瞬間、栞の体が横に傾いた。'}";assert o in s;s=s.replace(o,"{se:'thud_slip'},\n"+o,1)
    o="{n:'気づいたときには、僕はもう水の中にいた。'}";assert o in s;s=s.replace(o,"{se:'splash'},\n"+o,1)
    # ---- 生活音（録音素材） ----
    def pre(anchor,ops,after=False):
        nonlocal s
        i=s.find(anchor);assert i>=0,anchor;assert s.find(anchor,i+1)<0,('dup',anchor)
        ls=s.rfind('\n',0,i)+1;le=s.find('\n',i)+1
        txt=''.join(o+',\n' for o in ops)
        s=s[:le]+txt+s[le:] if after else s[:ls]+txt+s[ls:]
    W=lambda ms:"{wait:%d}"%ms
    E=lambda n,v=None:"{se:'%s'%s}"%(n,'' if v is None else ',vol:%s'%v)
    pre("枕元で、スマホが一度だけ震えた。'}",[E('vibe')])
    pre("会社を出たところで、スマホが震えた。'}",[E('vibe')])
    o="{cut:'sroom'},\n{se:'door'},";assert o in s;s=s.replace(o,"{cut:'sroom'},",1)
    pre("{n:'インターホンを二回押しても",[E('intercom'),W(1300),E('intercom'),W(900)])
    pre("{n:'インターホンを二回押しても",[E('knob'),W(350),E('door_open_q')],after=True)
    pre("{n:'冷蔵庫には、本当にマヨネーズしか",[E('fridge_open')])
    pre("{n:'冷蔵庫には、本当にマヨネーズしか",[E('fridge_close',.8)],after=True)
    pre("{n:'豆腐の味噌汁と、甘い卵焼き。'}",[E('dish')])
    pre("{n:'葉月だった。片手に小さな紙袋",[E('steps',.7)])
    pre("{n:'葉月は紙袋から押し花の栞を",[E('bag')])
    pre("勝手に鍋から味噌汁をよそい始める",[E('ladle')])
    pre("{n:'帰り際、玄関で靴を履いていると",[E('shoes')])
    pre("{n:'笑ってごまかして、ドアを閉めた。'}",[E('door_close')])
    pre("{n:'栞は箸を置いた。'}",[E('chop')])
    pre("車は静かに走り去った。",[E('car_away',.8)],after=True)
    pre("電話の向こうで、紙をめくる音がした。",[E('page',.7)])
    pre("ぱらぱらとページをめくり",[E('page_old')])
    pre("枕元のスマホが一度だけ震えた。'}",[E('vibe')])
    pre("冷蔵庫には卵が三つだけ残っていた。",[E('fridge_open')])
    pre("{n:'土曜の昼、インターホンが三回鳴った。'}",[E('intercom'),W(1100),E('intercom'),W(1100),E('intercom'),W(700)])
    pre("{n:'出ないでいると、枕元のスマホが震えた。'}",[E('vibe')])
    o="{se:'door'},\n{n:'観念して、鍵を開けた。'}";assert o in s;s=s.replace(o,"{se:'key'},\n{n:'観念して、鍵を開けた。'}",1)
    pre("{n:'ドアを開けるなり、葉月はそう言った。",[E('door_open')])
    pre("紙袋から新しい花を取り出して生け始めた",[E('wrap')])
    pre("{n:'片付けは二時間ほどで終わった。帰り際、葉月は玄関で靴を履きながら",[E('shoes')])
    pre("{n:'ドアが閉まった。'},\n{n:'部屋には、わすれなぐさ",[E('door_close')])
    pre("{inner:'その夜、部屋の明かりを消してから",[E('switch')])
    pre("鍵を差し込む手が、一度だけ止まった。",[E('key')])
    pre("{n:'ドアを開けると、栞の匂いがした。'}",[E('door_open_q')])
    pre("{n:'葉月は窓を開けた。",[E('window')])
    pre("{n:'本棚の本を一冊ずつ抜いていく。",[E('box')])
    pre("また本を詰め始めた。",[E('box')])
    pre("{inner:'スマホが震えた。'}",[E('vibe')])
    return s
