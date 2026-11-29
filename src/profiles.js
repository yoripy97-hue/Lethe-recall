/* 性格に応じた動作プロファイル（同じ設定を流用しない） */
const CHARA_PROFILES={
  // 栞：知的で静か。瞬きは間隔が長くゆっくり、表情は控えめに移り、体は跳ねない
  shiori:{blink:{min:2.8,max:6.4,double:.08,half1:55,closed:90,half2:95,open:26},
          expr:{browLerp:120,eyeDelay:100,mouthDelay:170,mouthLerp:60},
          mouth:{hold:[.085,.14],rest:[.1,.18],lerp:50,restChance:.12},
          breath:{per:[4.2,5.2],amp:1.5},hair:{amp:2.6,p1:5.6,p2:9.3,p3:7.1},
          pose:{fade:200,lift:0},lift:{ms:380}},
  // 葉月：柔らかく人懐っこい。瞬きは軽く速め、反応が少し早い。笑う瞬間と仕草の切替でごく小さく弾む
  hazuki:{blink:{min:2.0,max:4.8,double:.2,half1:45,closed:70,half2:75,open:22},
          expr:{browLerp:90,eyeDelay:70,mouthDelay:110,mouthLerp:50},
          mouth:{hold:[.065,.11],rest:[.08,.14],lerp:40,restChance:.08},
          breath:{per:[3.3,4.3],amp:2.0},hair:{amp:3.4,p1:4.4,p2:7.2,p3:5.6},
          pose:{fade:150,lift:2.5},lift:{smile:4,ms:420}}
};
