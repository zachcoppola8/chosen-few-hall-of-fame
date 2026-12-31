"""Generate public-safe weekly editorial packets, historical rivalry metrics and a manifest.
No external network calls, no AI-generated claims, no modification of league/manual archives.
"""
import collections, itertools, json, pathlib, random, statistics, sys
ROOT=pathlib.Path(__file__).resolve().parents[1]
D=ROOT/'data'
def read(p, default=None):
    return json.loads(p.read_text(encoding='utf-8')) if p.exists() else default
def write(p, value):
    p.parent.mkdir(parents=True,exist_ok=True)
    content=value if isinstance(value,str) else json.dumps(value,ensure_ascii=False,indent=2)+'\n'
    if not p.exists() or p.read_text(encoding='utf-8')!=content:
        tmp=p.with_suffix(p.suffix+'.tmp'); tmp.write_text(content,encoding='utf-8'); tmp.replace(p)
def rd(x): return round(x,2)
def winner(g): return g['a'] if g['sa']>g['sb'] else g['b'] if g['sb']>g['sa'] else None
def margin(g): return rd(abs(g['sa']-g['sb']))
def key(a,b): return tuple(sorted((a,b)))
def label(a,b,names): return f"{names[a]} vs {names[b]}"
def ordered(gs): return sorted(gs,key=lambda g:(g.get('season',''),g['week']))
def group_pairs(gs):
    p=collections.defaultdict(list)
    for g in ordered(gs): p[key(g['a'],g['b'])].append(g)
    return p
def stakes(g, data):
    if g['phase']=='regular': return 'Regular season'
    if data.get('playoff_round_type')!=0: return 'Postseason (round format unverified)'
    r=g['week']-data['playoff_start']+1
    b=next((x for x in data.get('bracket',[]) if x.get('r')==r and {x.get('t1'),x.get('t2')}=={g['a'],g['b']}),None)
    if b and b.get('p')==1: return 'Championship'
    if b and b.get('p') is None: return 'Championship elimination'
    return 'Placement / consolation or unverified postseason'
def identity(year,rid,notes):
    return str(notes.get('identities',{}).get(str(year),{}).get(str(rid),f'{year}:{rid}'))
def history_for(db,year,cutoff,notes):
    """Cross-season joins only by explicitly mapped identities, never roster number alone."""
    current=db['seasons'][year]; ids={identity(year,m['id'],notes):m['id'] for m in current['managers']}
    if len(ids)!=len(current['managers']): raise ValueError('Duplicate rivalry identity in '+year)
    rows=[]
    for y,d in sorted(db['seasons'].items()):
        if y>year: continue
        for g in d['games']:
            if y==year and g['week']>cutoff: continue
            a=ids.get(identity(y,g['a'],notes)); b=ids.get(identity(y,g['b'],notes))
            if a is None or b is None or a==b: continue
            rows.append({**g,'a':a,'b':b,'season':y,'stakes':stakes(g,d)})
    return ordered(rows)
def rivalry(a,b,gs,names):
    w=sum(winner(g)==a for g in gs); l=sum(winner(g)==b for g in gs); t=len(gs)-w-l
    close=sum(margin(g)<=10 for g in gs); narrow=min(gs,key=margin,default=None); big=max(gs,key=margin,default=None)
    stakes_games=sum(g['stakes'] in ['Championship','Championship elimination'] for g in gs)
    latest=winner(gs[-1]) if gs else None; streak=0
    for g in reversed(gs):
        if latest is None or winner(g)!=latest: break
        streak+=1
    # Intensity is a transparent editorial index, not a probability.
    experience=min(30,6*len(gs)); balance=round(25*(1-abs(w-l)/len(gs))) if gs else 0
    closeness=round(25*close/len(gs)) if gs else 0
    playoffs=min(20,10*stakes_games); score=experience+balance+closeness+playoffs
    kind='Legendary rivalry' if score>=85 else 'Bitter rivals' if score>=65 else 'Building rivalry' if score>=35 else 'Ordinary matchup'
    dominance=f'{names[latest]} leads the current streak ({streak})' if latest else 'No active winning streak'
    if len(gs)>=2 and max(w,l)/len(gs)>=.8: dominance=f'{names[a if w>l else b]} dominates the series ({max(w,l)} of {len(gs)})'
    return dict(a=a,b=b,names=[names[a],names[b]],record=[w,l,t],meetings=len(gs),intensity=score,classification=kind,dominance=dominance,close_games=close,championship_bracket_meetings=stakes_games,streak=streak,streak_manager=latest,closest=narrow,largest=big,last=gs[-1] if gs else None,history=gs)
def standings(data,week):
    ms={m['id']:{'id':m['id'],'name':m['name'],'wins':0,'losses':0,'ties':0,'pf':0.,'pa':0.,'scores':[],'opponents':[]} for m in data['managers']}
    for g in ordered(data['games']):
        if g['week']>week or g['phase']!='regular': continue
        for a,b,sa,sb in [(g['a'],g['b'],g['sa'],g['sb']),(g['b'],g['a'],g['sb'],g['sa'])]:
            m=ms[a]; m['wins']+=sa>sb; m['losses']+=sa<sb; m['ties']+=sa==sb; m['pf']+=sa; m['pa']+=sb; m['scores'].append(sa); m['opponents'].append(b)
    for m in ms.values():
        m['pf']=rd(m['pf']); m['pa']=rd(m['pa']); m['ppg']=rd(statistics.mean(m['scores'])) if m['scores'] else None
    return ms
def ranks(ms):
    return sorted(ms,key=lambda i:(ms[i]['wins']+ms[i]['ties']/2,ms[i]['pf'],-i),reverse=True)
def power(ms):
    # 60% scoring percentile, 40% win-rate percentile; average ranks for ties.
    def percentile(v,vals): return (sum(x<v for x in vals)+(sum(x==v for x in vals)-1)/2)/max(1,len(vals)-1)
    pf=[m['ppg'] or 0 for m in ms.values()]; wr=[m['wins']+m['ties']/2 for m in ms.values()]
    result={i:rd(100*(.6*percentile(m['ppg'] or 0,pf)+.4*percentile(m['wins']+m['ties']/2,wr))) for i,m in ms.items()}
    return sorted(ms,key=lambda i:(result[i],ms[i]['pf'],-i),reverse=True),result
def fixtures(data,week):
    if week>18:return []
    old=[{k:g[k] for k in ['a','b','phase']}|{'stakes':stakes(g,data)} for g in data['games'] if g['week']==week]
    return old or data.get('fixtures',{}).get(str(week),[])
def odds(data,ms,week,seed):
    # Only standard points-for tiebreak and one-week head-to-head schedules are modeled.
    slots=data.get('playoff_teams'); end=data['playoff_start']-1
    if not isinstance(slots,int) or not 0<slots<=len(ms): return {},'Unavailable: playoff berth count not collected'
    if week>=end:
        actual={b.get(k) for b in data.get('bracket',[]) for k in ['t1','t2']}
        actual.discard(None)
        if len(actual)==slots: return {i:100. if i in actual else 0. for i in ms},'Confirmed championship bracket qualification'
        return {},'Unavailable: official bracket incomplete'
    if data.get('playoff_seed_type')!=0: return {},'Unavailable: unverified seeding rules'
    if week<2: return {},'Unavailable: fewer than two scored weeks'
    remain=[]
    for w in range(week+1,end+1):
        pairs=fixtures(data,w)
        if sorted([i for p in pairs for i in (p['a'],p['b'])])!=sorted(ms): return {},'Unavailable: complete future regular-season schedule not collected'
        remain.extend(pairs)
    rng=random.Random(seed); count=collections.Counter(); runs=2000
    for _ in range(runs):
        win={i:m['wins']+m['ties']/2 for i,m in ms.items()}; pf={i:m['pf'] for i,m in ms.items()}
        for g in remain:
            a,b=g['a'],g['b']; sa=rng.choice(ms[a]['scores']); sb=rng.choice(ms[b]['scores'])
            pf[a]+=sa; pf[b]+=sb; win[a]+=1 if sa>sb else .5 if sa==sb else 0; win[b]+=1 if sb>sa else .5 if sa==sb else 0
        count.update(sorted(ms,key=lambda i:(win[i],pf[i],-i),reverse=True)[:slots])
    return {i:rd(100*count[i]/runs) for i in ms},'Estimated berth probability: 2,000 empirical score-resampling simulations; standard wins/PF tiebreak; not Sleeper odds'
def championship_status(data, rid, week):
    """Bracket qualification is not a probability of winning the title.
    Historical packets must never expose results from after their cutoff.
    """
    if week < data['playoff_start'] - 1:
        return 'Qualification pending'
    bracket = data.get('bracket', [])
    slots = {b.get(k) for b in bracket for k in ('t1', 't2') if isinstance(b.get(k), int)}
    ids = {m['id'] for m in data['managers']}
    def valid(b):
        w,l = b.get('w'),b.get('l')
        if w not in ids or l not in ids or w == l or {w,l} != {b.get('t1'),b.get('t2')}:
            return False
        if data.get('playoff_round_type') != 0:
            return week == data['final_week']
        if not isinstance(b.get('r'), int):
            return False
        gw = data['playoff_start'] + b['r'] - 1
        return gw <= week and any(g['week'] == gw and g['phase'] != 'regular' and
            {g['a'],g['b']} == {w,l} and winner(g) == w for g in data['games'])
    final = next((b for b in bracket if b.get('p') == 1 and valid(b) and b.get('w') == data.get('champion')), None)
    if final and final['w'] == rid: return 'Champion'
    if final and final['l'] == rid: return 'Runner-up'
    if any(b.get('p') in (None,1) and b.get('l') == rid and valid(b) for b in bracket):
        return 'Eliminated'
    if rid in slots:
        if final: return 'Qualified / season complete'
        if week < data['final_week'] and data.get('playoff_round_type') != 0:
            return 'Qualified / historical contention unavailable'
        if week == data['final_week'] and data.get('champion'):
            return 'Qualified / result unverified'
        return 'Qualified / in contention'
    if len(slots) == data.get('playoff_teams') and slots:
        return 'Did not qualify'
    return 'Qualification pending'
def game_text(g,names):
    return f"{names[g['a']]} {g['sa']:.2f} – {g['sb']:.2f} {names[g['b']]}"
def feed_stories(hist,names):
    stories=[]
    def add(title,text): stories.append({'title':title,'text':text})
    if hist:
        g=min(hist,key=margin); add('The Heartbreakers',f"{g['season']} Week {g['week']}: {game_text(g,names)}. Margin {margin(g):.2f}.")
        g=max(hist,key=margin); add('The biggest statement',f"{g['season']} Week {g['week']}: {game_text(g,names)}. Margin {margin(g):.2f}.")
    for k,h in group_pairs(hist).items():
        a,b=k; r=rivalry(a,b,h,names)
        if r['meetings']>=2 and r['streak']>=2: add('The Boogeyman',f"{label(a,b,names)} — {names[r['streak_manager']]} has won {r['streak']} consecutive meetings.")
        if len(h)>=2 and winner(h[-1]) and winner(h[-2]) and winner(h[-1])!=winner(h[-2]): add('Revenge delivered',f"{names[winner(h[-1])]} reversed their prior result against {names[winner(h[-2])]} in {h[-1]['season']} Week {h[-1]['week']}.")
        for g in h:
            if g['stakes']=='Championship elimination' and winner(g): add('Unfinished business',f"{g['season']} Week {g['week']}: {names[winner(g)]} eliminated {names[g['b'] if winner(g)==g['a'] else g['a']]} from the championship bracket.")
            if g['stakes']=='Championship': add('Championship history',f"{g['season']} Week {g['week']}: {game_text(g,names)}.")
    return stories
def make_packet(db,year,data,week,notes,previous):
    names={m['id']:m['name'] for m in data['managers']}; ms=standings(data,week); sr=ranks(ms); pr,score=power(ms)
    hist=history_for(db,year,week,notes); grouped=group_pairs(hist)
    rivalries=[rivalry(a,b,grouped.get((a,b),[]),names) for a,b in itertools.combinations(sorted(names),2)]
    rivalries.sort(key=lambda r:(-r['intensity'],-r['meetings'],r['a'],r['b']))
    next_games=[]
    # A packet for a past week is reconstructed, not passed off as a saved contemporaneous prediction.
    for g in fixtures(data,week+1):
        r=rivalry(g['a'],g['b'],grouped.get(key(g['a'],g['b']),[]),names)
        reasons=[]
        if r['meetings']: reasons.append(f"Prior series: {r['record'][0]}–{r['record'][1]}"+(f"–{r['record'][2]}" if r['record'][2] else '')+f" ({names[g['a']]} perspective).")
        if r['closest']: reasons.append(f"Closest prior meeting: {margin(r['closest']):.2f} points.")
        if r['streak']: reasons.append(f"{names[r['streak_manager']]} has won the last {r['streak']} meeting(s); {names[g['b'] if r['streak_manager']==g['a'] else g['a']]} has a chance for revenge.")
        if g.get('stakes') in ('Championship bracket','Championship','Championship elimination'): reasons.append('Championship bracket implications.')
        elif g['phase']=='regular' and abs(sr.index(g['a'])-sr.index(g['b']))<=2: reasons.append('Nearby in the regular-season standings.')
        priority=r['intensity']+(30 if g.get('stakes') in ('Championship bracket','Championship','Championship elimination') else 0)+(8 if g['phase']=='regular' and abs(sr.index(g['a'])-sr.index(g['b']))<=2 else 0)
        next_games.append({**g,'rivalry':r,'priority':priority,'reasons':reasons})
    next_games.sort(key=lambda x:(-x['priority'],x['a'],x['b']))
    override=notes.get('featured_games',{}).get(f'{year}-W{week+1:02d}')
    if isinstance(override,list) and len(override)==2:
        picked=next((n for n in next_games if key(n['a'],n['b'])==key(*override)),None)
        if picked: next_games.remove(picked); next_games.insert(0,picked); picked['reasons'].insert(0,'Commissioner-selected featured matchup.')
    probs,method=odds(data,ms,week,f'{year}:{week}:v1')
    prev_rank={r['id']:r['rank'] for r in (previous or {}).get('rankings',[])}
    prev_prob={r['id']:r['playoff_odds'] for r in (previous or {}).get('rankings',[])}
    ranking=[]
    for j,i in enumerate(pr,1):
        m=ms[i]; opp=m['opponents']
        opp_ppg=[ms[o]['ppg'] for o in opp if ms[o]['ppg'] is not None]
        ranking.append({k:v for k,v in m.items() if k not in ('scores','opponents')}|dict(rank=j,standings_rank=sr.index(i)+1,power_score=score[i],rank_change=prev_rank[i]-j if i in prev_rank else None,playoff_odds=probs.get(i),odds_change=rd(probs[i]-prev_prob[i]) if i in probs and prev_prob.get(i) is not None else None,sos=rd(statistics.mean(opp_ppg)) if opp_ppg else None,championship_status=championship_status(data,i,week)))
    scored=[g for g in data['games'] if g['week']==week]
    p_rows=data.get('player_weeks',{}).get(str(week),[]); players=[{**p,'manager':names[r['roster']],'roster':r['roster']} for r in p_rows for p in r['players']]
    tx=[{**t,'participants':[names.get(i,str(i)) for i in t.get('rosters',[])],**{f:{data.get('player_names',{}).get(pid,pid):names.get(i,str(i)) for pid,i in (t.get(f) or {}).items()} for f in ('adds','drops')}} for t in data.get('transactions',[]) if t['week']==week]
    notes_week=[n for n in notes.get('storylines',[]) if str(n.get('season'))==year and (n.get('week') is None or n.get('week')<=week)]
    highlights=[]
    results=[(g['a'],g['sa']) for g in scored]+[(g['b'],g['sb']) for g in scored]
    if results:
        max_score=max(v for _,v in results); highlights.append('Highest matchup score: '+', '.join(names[i] for i,v in results if v==max_score)+f' ({max_score:.2f}).')
        g=min(scored,key=margin); highlights.append(f'Closest game: {game_text(g,names)} ({margin(g):.2f} margin).')
        g=max(scored,key=margin); highlights.append(f'Largest margin: {game_text(g,names)} ({margin(g):.2f}).')
    old=[g for g in data['games'] if g['week']<week and g['phase']=='regular']
    reg=[g for g in scored if g['phase']=='regular']
    if reg:
        record=max(max(g['sa'],g['sb']) for g in reg)
        if old and record>max(max(g['sa'],g['sb']) for g in old): highlights.append(f'New regular-season scoring record: {record:.2f}.')
    stories=feed_stories(hist,names)
    return dict(schema=1,season=year,week=week,source=db.get('source'),edition_status='Latest finalized edition' if week==data['final_week'] else 'Reconstructed historical edition',source_updated=db.get('updated'),identity_scope='Verified mapped identities across seasons only; otherwise season-specific',next_week=week+1,rankings=ranking,odds_method=method,results=[{**g,'a_name':names[g['a']],'b_name':names[g['b']],'margin':margin(g),'winner':names.get(winner(g),'Tie'),'stakes':stakes(g,data)} for g in scored],featured=next_games[0] if next_games else None,upcoming=next_games,highlights=highlights,top_starters=sorted([p for p in players if p['starter']],key=lambda p:-p['points'])[:10],top_bench=sorted([p for p in players if not p['starter']],key=lambda p:-p['points'])[:10],player_data_available=bool(p_rows),transactions=tx,stories=stories,commissioner_notes=notes_week,rivalries=rivalries)
def md(packet):
    p=packet; out=[f"# The Chosen Few Times — {p['season']} Week {p['week']} editorial packet",p['edition_status'],f"Source: {p.get('source') or 'Sleeper archive'}; archive timestamp: {p.get('source_updated') or 'unknown'}.",p['identity_scope'],'Use only recorded results; probabilities are model estimates; commissioner notes are supplied separately. Write the newspaper in ChatGPT; include Stock Market, Rivalry Watch, Playoff Odds Movement, League Classifieds, and strength of schedule. Classifieds are satire, not factual league events.','## Finalized matchups']
    for g in p['results']: out.append(f"- {g['a_name']} {g['sa']:.2f} – {g['sb']:.2f} {g['b_name']} | {g['stakes']} | Winner: {g['winner']} | Margin {g['margin']:.2f}")
    if not p['results']: out.append('- No head-to-head games in this finalized week.')
    out+=['## Headlines and weekly award candidates']+['- '+s for s in p['highlights']]
    out+=['## Power rankings / Stock Market / playoff odds','Power index = 60% scoring percentile + 40% win-total percentile among managers; SOS = average season PPG of regular-season opponents played (repeated opponents count). Rank movement compares the previous finalized week.',p['odds_method'],'Playoff berth percentage measures qualification, not championship-winning probability. Championship status is separately determined from verified bracket results available at the packet cutoff.','| Rank | Manager | Record | PF | Power index | Rank change | Playoff berth % | Change (pp) | SOS PPG |','|---:|---|---|---:|---:|---:|---:|---:|---:|']
    def f(x,sign=False): return '—' if x is None else f'{x:+g}' if sign else f'{x:g}'
    for r in p['rankings']: out.append(f"| {r['rank']} | {r['name']} | {r['wins']}-{r['losses']}-{r['ties']} | {r['pf']:.2f} | {r['power_score']:.2f} | {f(r['rank_change'],True)} | {f(r['playoff_odds'])} | {f(r['odds_change'],True)} | {f(r['sos'])} |")
    out+=['## Championship bracket status']
    if any('championship_status' in r for r in p['rankings']):
        out += [f"- {r['name']}: {r.get('championship_status','Not captured')}" for r in p['rankings']]
    else:
        out.append('Championship status was not recorded in this captured packet. Do not infer it from berth percentages.')
    out+=['## Rivalry Game of the Week and Rivalry Watch',f"Upcoming week {p['next_week']} — matchups are schedule only, not live scores."]
    for j,g in enumerate(p['upcoming']):
        r=g['rivalry']; out.append(f"- {'FEATURED: ' if j==0 else ''}{r['names'][0]} vs {r['names'][1]} ({g.get('stakes',g['phase'])}); intensity {r['intensity']}/100; {r['classification']}. "+' '.join(g['reasons']))
    if not p['upcoming']: out.append('- No confirmed upcoming fixtures available. Do not invent a matchup.')
    out+=['## Historical storylines']+['- '+s['title']+': '+s['text'] for s in p['stories']]
    out+=['## Player-level standouts'] 
    if not p['player_data_available']: out.append('Player scoring unavailable for this archived week; refresh the collector to backfill.')
    for title,k in [('Starting lineup leaders','top_starters'),('Bench scoring leaders','top_bench')]:
        out.append('### '+title)
        out += [f"- {r['name']} ({r['manager']}): {r['points']:.2f}" for r in p[k]]
    out+=['## Completed transactions']
    for t in p['transactions']:
        out.append(f"- {t['type']} | {', '.join(t['participants'])} | Adds: {json.dumps(t['adds'],ensure_ascii=False)} | Drops: {json.dumps(t['drops'],ensure_ascii=False)} | Picks: {json.dumps(t.get('picks',[]),ensure_ascii=False)}")
    if not p['transactions']: out.append('- No completed transactions recorded in this week.')
    out+=['## Commissioner notes and context']
    for n in p['commissioner_notes']: out.append(f"- {n.get('title','Note')}: {n.get('text','')}")
    if not p['commissioner_notes']: out.append('- No commissioner notes recorded. Add league news, quotes, jokes or context in ChatGPT.')
    return '\n\n'.join(out)+'\n'
def generate():
    db=read(D/'league.json'); notes=read(D/'rivalry_notes.json',{})
    if not db or not db.get('seasons'): raise ValueError('No league archive')
    manifest={'schema':1,'seasons':{},'latest_season':None}
    for year,data in sorted(db['seasons'].items()):
        previous=None; entries=[]; latest=None
        if not str(year).isdigit(): raise ValueError('Invalid season key')
        for week in range(1,data['final_week']+1):
            path=D/'newspaper'/year/f'week-{week:02d}.json'
            saved=read(path,{})
            # Preserve an actual as-of-week snapshot after the season advances.
            # Reconstructed packets may be rebuilt as more complete data arrives.
            if week<data['final_week'] and saved.get('edition_status') in ('Latest finalized edition','Captured at the time') and saved.get('schema')==1:
                p={**saved,'edition_status':'Captured at the time'}
                write(path,p); write(path.with_suffix('.md'),md(p))
                # Preserve original timestamp and facts, label its capture status accurately.
            else:
                p=make_packet(db,year,data,week,notes,previous)
                write(path,p)
                write(path.with_suffix('.md'),md(p))
            if not path.with_suffix('.md').exists(): write(path.with_suffix('.md'),md(p))
            entries.append({'week':week,'json':f'data/newspaper/{year}/week-{week:02d}.json','markdown':f'data/newspaper/{year}/week-{week:02d}.md','status':p['edition_status']})
            previous=p; latest=p
        if latest:
            manifest['seasons'][year]={'latest':latest,'editions':entries}
            manifest['latest_season']=year
    if manifest['latest_season']:
        latest=manifest['seasons'][manifest['latest_season']]['latest']; write(D/'newspaper'/'latest.json',latest); write(D/'newspaper'/'latest.md',md(latest))
    write(D/'media.json',manifest)
    print('Generated media packets:',[(y,len(d['editions'])) for y,d in manifest['seasons'].items()])
if __name__=='__main__': generate()
