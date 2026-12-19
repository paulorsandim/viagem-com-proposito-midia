import json
S='/home/claude/viagem-com-proposito-midia/ferramentas/series/'
L='/tmp/claude-0/-home-claude-viagem-com-proposito-midia/2b7f29ff-8491-5cd5-8043-5b2a15bfb00d/scratchpad/longos/'
TAAG=dict(pill='Experiência TAAG',flag=None,dest='TAAG',dest_sub='VALE A PENA?')
PAR=dict(pill='Paris em 4 dias',flag='fr',dest='PARIS',dest_sub='EM 4 DIAS')
PM=dict(pill='Pontos e Milhas',flag=None,dest='MILHAS',dest_sub='PARA INICIANTES')
OKX=dict(pill='Real em dólar digital',flag=None,dest='OKX',dest_sub='REAL EM DÓLAR DIGITAL')
R='/home/claude/viagem-com-proposito-midia/reels/'
AUD={'checkin':'2026-12-07-taag-sem-check-in','comida':'2026-12-08-taag-comida-de-bordo','luanda':'2026-12-11-taag-escala-luanda','arco':'2026-12-09-paris-21-anos-arco','sena':'2026-12-05-paris-barco-sena','navigo':'2026-12-15-paris-passe-navigo','pm2':'2026-12-04-pm-transferencia-bonus','pm3':'2026-12-12-pm-bonus-alto','pm4':'2026-12-16-pm-cadastro-cartao','okx':'2026-12-13-okx-ordem-limitada'}
SPEED={'navigo':1.12,'pm2':1.12,'pm4':1.12}
JOBS=[('checkin','taagcuts','c4','taag.mov',TAAG),('comida','taagcuts','c2','taag.mov',TAAG),('luanda','taagcuts','c5','taag.mov',TAAG),
      ('arco','pariscuts','pc3','paris.mov',PAR),('sena','pariscuts','pc2','paris.mov',PAR),('navigo','pariscuts','pc5','paris.mov',PAR),
      ('pm2','pm2','pm2f','pm.mp4',PM),('pm3','pm2','pm3','pm.mp4',PM),('pm4','pm2','pm4f','pm.mp4',PM),('okx','pm2','ok3','okx2.mp4',OKX)]
for name,ser,key,lg,extra in JOBS:
    try: segs=json.loads(open('seg_%s.txt'%key).readline())
    except Exception: print('sem segmentos',name); continue
    c=json.load(open(S+ser+'/cuts.json'))[key]
    cards=[[s,e,t,[x]] for s,e,t,x in c.get('sq_cards',[])]
    calls=[[s,e,None,ls] for s,e,ls in (c.get('callouts') or [])]
    calls=[a for a in calls if not any(a[0]<b[1] and b[0]<a[1] for b in cards)]
    labels=sorted(cards+calls)
    blur=[]
    if ser in ('taagcuts','pariscuts'):
        B0,B1=c.get('band',[800,1080])
        for s_,e_,t_,x_ in c.get('sq_cards',[]):
            blur.append([s_,e_+0.3,0,440] if c.get('card_pos')!='bottom' else [s_,e_+0.3,1300,1680])
        if c.get('sq_bottom'):
            for s_,e_,ls in (c.get('callouts') or []): blur.append([s_,e_+0.3,1440 if ser=='taagcuts' else 1580,1800])
    if ser=='pm2' and name!='okx': blur=[[0,c['end'],1540,1920]]
    cfg=dict(name=name,long=L+lg,audio=R+AUD[name]+'-v2-ig.mp4',speed=SPEED.get(name,1.0),segs=segs,end=c['end'],hook=c['hook'],subs=c['subs'],labels=labels,blur=blur,xmin=0,wm={'taagcuts':[30,50,280,290],'pariscuts':[1720,850,1910,1050]}.get(ser),**extra)
    try: cfg.update(json.load(open('ov_%s.json'%name)))
    except Exception: pass
    json.dump(cfg,open('cfg_%s.json'%name,'w'),ensure_ascii=False,indent=1); print('ok',name,len(segs),'segs')
