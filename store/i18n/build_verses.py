#!/usr/bin/env python3
"""구절 본문 데이터(개역한글 / KJV)를 만들어 index.html 의 VERSES 블록에 넣는다.

사용:  python3 store/i18n/build_verses.py <thiagobodruk/bible 저장소 경로>
- 한국어: ko_krv.json = 개역한글판(1961, 저작권 만료·퍼블릭 도메인)
- 영어  : en_kjv.json = King James Version (퍼블릭 도메인)
- 개역개정/새번역 등 대한성서공회 저작권 역본은 쓰지 않는다.
- index.html 에서 WORDS / WORDS_EN 의 구절 표기(예: '창 1:3' / 'Gen 1:3')를 읽어 필요한 구절만 추린다.
"""
import json,re,subprocess,sys,os
BIB=sys.argv[1]
ROOT=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
KO_BOOKS='창 출 레 민 신 수 삿 룻 삼상 삼하 왕상 왕하 대상 대하 스 느 에 욥 시 잠 전 아 사 렘 애 겔 단 호 욜 암 옵 욘 미 나 합 습 학 슥 말 마 막 눅 요 행 롬 고전 고후 갈 엡 빌 골 살전 살후 딤전 딤후 딛 몬 히 약 벧전 벧후 요일 요이 요삼 유 계'.split()
EN_BOOKS=['Gen','Exod','Lev','Num','Deut','Josh','Judg','Ruth','1 Sam','2 Sam','1 Kgs','2 Kgs','1 Chr','2 Chr','Ezra','Neh','Esth','Job','Ps','Prov','Eccl','Song','Isa','Jer','Lam','Ezek','Dan','Hos','Joel','Amos','Obad','Jonah','Mic','Nah','Hab','Zeph','Hag','Zech','Mal','Matt','Mark','Luke','John','Acts','Rom','1 Cor','2 Cor','Gal','Eph','Phil','Col','1 Thess','2 Thess','1 Tim','2 Tim','Titus','Phlm','Heb','Jas','1 Pet','2 Pet','1 John','2 John','3 John','Jude','Rev']
assert len(KO_BOOKS)==66 and len(EN_BOOKS)==66
KO_IDX={b:i for i,b in enumerate(KO_BOOKS)}; EN_IDX={b:i for i,b in enumerate(EN_BOOKS)}
load=lambda f:json.load(open(os.path.join(BIB,'json',f),encoding='utf-8-sig'))
KRV=load('ko_krv.json'); KJV=load('en_kjv.json')
MAXC={'ko':300,'en':450}   # 한 화면에 보여줄 최대 글자 수(영어는 글이 길어 더 넉넉히)
def parse(ref,idx):
    m=re.match(r'^(.+?) (\d+):(\d+)(?:-(\d+))?$',ref); b,c,v1,v2=m.groups()
    return idx[b],int(c),int(v1),int(v2 or v1)
def text(bible,bi,c,v1,v2,cap):
    ch=bible[bi]['chapters'][c-1]; out=[]; n=0; trunc=False
    for v in range(v1,v2+1):
        t=re.sub(r'\s+',' ',ch[v-1]).strip()
        if out and n+len(t)>cap: trunc=True; break
        if not out and len(t)>cap:
            t=t[:cap].rsplit(' ',1)[0]; trunc=True
        out.append(t); n+=len(t)+1
    s=' '.join(out)
    if v1+len(out)-1<v2: trunc=True
    return s+(' …' if trunc else '')
src=open(os.path.join(ROOT,'index.html'),encoding='utf-8').read()
node=r'''
const s=require('fs').readFileSync(process.argv[1],'utf8');const a=s.indexOf('const WORDS = {'),b=s.indexOf('/*WORDS_EN_END*/');
const {WORDS,WORDS_EN}=new Function(s.slice(a,b).replace('/*WORDS_EN_START*/','')+';return {WORDS,WORDS_EN};')();
const m={'인물':'people','장소':'places','사건':'events','비유·물건':'parables','교회 생활':'church','찬양 제목':'hymns','성경 66권':'books','성경 속 동물':'animals','성경 속 음식':'foods','신앙 용어':'terms','성경 속 직업':'jobs','성경 속 숫자':'numbers'};
const out=[];for(const [k,id] of Object.entries(m))WORDS[k].forEach((x,i)=>{if(x[1])out.push([x[1],WORDS_EN[id][i][1]]);});
console.log(JSON.stringify(out));'''
pairs=json.loads(subprocess.check_output(['node','-e',node,os.path.join(ROOT,'index.html')]).decode())
ko={};en={}
for kr,er in pairs:
    pk=parse(kr,KO_IDX); pe=parse(er,EN_IDX)
    assert pk==pe,(kr,er)  # 한/영 구절 표기가 같은 구절을 가리키는지
    ko[kr]=text(KRV,*pk,MAXC['ko']); en[er]=text(KJV,*pe,MAXC['en'])
json.dump({'ko':ko,'en':en},open(os.path.join(ROOT,'store/i18n/verses.json'),'w',encoding='utf-8'),ensure_ascii=False,indent=0)
dump=lambda d:json.dumps(d,ensure_ascii=False,separators=(',',':'))
block='/*VERSES_START*/\nconst VERSES_KO='+dump(ko)+';\nconst VERSES_EN='+dump(en)+';\n/*VERSES_END*/'
if '/*VERSES_START*/' in src:
    src=re.sub(r'/\*VERSES_START\*/.*?/\*VERSES_END\*/',lambda m:block,src,flags=re.S)
else:
    src=src.replace('/*WORDS_EN_END*/','/*WORDS_EN_END*/\n'+block,1)
open(os.path.join(ROOT,'index.html'),'w',encoding='utf-8').write(src)
print('refs',len(ko),len(en),'KO bytes',len(dump(ko).encode()),'EN bytes',len(dump(en).encode()))
