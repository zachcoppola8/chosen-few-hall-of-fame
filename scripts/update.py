import json, urllib.request, zipfile, sys, pathlib, collections, statistics, datetime, time
ROOT=pathlib.Path(__file__).resolve().parents[1]
config=json.loads((ROOT/'config.json').read_text()); archive=ROOT/'data'/'league.json'
old=json.loads(archive.read_text()) if archive.exists() else {'seasons':{}}
z=zipfile.ZipFile(sys.argv[1]) if len(sys.argv)>1 else None

def fetch(path,filename):
    if z: return json.loads(z.read(filename+'.json'))
    for i in range(3):
        try:
            with urllib.request.urlopen('https://api.sleeper.app/v1/'+path,timeout=40) as r: return json.load(r)
        except Exception:
            if i==2: raise
            time.sleep(2**i)

# Player name lookup is optional: a failed lookup never prevents statistics refresh.
try:
    players=fetch('players/nfl','nfl_players')
except Exception as exc:
    print(f'Player directory unavailable: {exc}')
    players={}
def player_name(pid):
    p=players.get(str(pid),{})
    return p.get('full_name') or ' '.join(filter(None,[p.get('first_name'),p.get('last_name')])).strip() or str(pid)

def collect(id):
    def get(endpoint=''):
        return fetch('league/'+id+('/'+endpoint if endpoint else ''),id+'_'+(endpoint.replace('/','_week') if endpoint else 'league'))
    league=get(); settings=league['settings']; season=league['season']; users={u['user_id']:u for u in get('users')}; rosters=get('rosters'); managers=[]
    for r in rosters:
        rid=r['roster_id']; u=users.get(r['owner_id'],{}); s=r['settings']; names=config['founding_names'] if id==config['league_ids'][0] else {}
        managers.append(dict(id=rid,name=names.get(str(rid),u.get('display_name',f'Team {rid}')),team=(u.get('metadata') or {}).get('team_name',f'Team {rid}').strip(),potential=s.get('ppts',0)+s.get('ppts_decimal',0)/100,official=[s.get('wins',0),s.get('losses',0),s.get('ties',0)]))
    final=min(18,int(settings.get('last_scored_leg') or 0)); start=int(settings.get('playoff_week_start') or 15); games=[]; tx=[]; weeks=[]; starter_totals=collections.defaultdict(dict); player_weeks={}
    for w in range(1,final+1):
        rows=get(f'matchups/{w}'); groups=collections.defaultdict(list)
        for r in rows:
            if r.get('matchup_id') is not None: groups[r['matchup_id']].append(r)
        scores={str(r['roster_id']):r['custom_points'] if r.get('custom_points') is not None else r['points'] for r in rows}
        if w<start and (len(scores)!=len(managers) or len(groups)*2!=len(managers)): raise ValueError(f'Incomplete regular week {w}')
        weeks.append(dict(week=w,scores=scores))
        # Keep only fantasy scoring and lineup status, never full account/player metadata.
        player_weeks[str(w)]=[]
        for row in rows:
            starters={str(pid):pts for pid,pts in zip(row.get('starters') or [],row.get('starters_points') or []) if pid and str(pid)!='0' and pts is not None}
            pts=row.get('players_points')
            if not isinstance(pts,dict): continue
            player_weeks[str(w)].append(dict(roster=row['roster_id'],players=[
                dict(id=str(pid),name=player_name(pid),points=p,starter=str(pid) in starters)
                for pid,p in {**pts,**starters}.items() if p is not None and str(pid)!='0']))

        # Only regular-season production counts in the season MVP.
        if w<start:
            for row in rows:
                for pid, pts in zip(row.get('starters') or [],row.get('starters_points') or []):
                    if not pid or str(pid)=='0' or pts is None: continue
                    pid=str(pid)
                    entry=starter_totals[row['roster_id']].setdefault(pid,{'player':player_name(pid),'points':0,'starts':0})
                    entry['points']+=pts; entry['starts']+=1
        for pair in groups.values():
            if len(pair)!=2: raise ValueError(f'Invalid matchup week {w}')
            a,b=[r['roster_id'] for r in pair]; games.append(dict(week=w,a=a,b=b,sa=scores[str(a)],sb=scores[str(b)],phase='regular' if w<start else 'postseason'))
        for t in get(f'transactions/{w}'):
            if t['status']=='complete': tx.append(dict(id=t['transaction_id'],week=w,type=t['type'],rosters=t.get('roster_ids',[]),adds=t.get('adds'),drops=t.get('drops'),picks=t.get('draft_picks',[])))
    tx=list({t['id']:t for t in tx}.values()); drafts=[]
    for d in get('drafts'):
        did=d['draft_id']
        for p in fetch('draft/'+did+'/picks','draft_'+did+'_picks'):
            m=p.get('metadata') or {}; drafts.append(dict(draft=did,pick=p['pick_no'],round=p['round'],roster=p.get('roster_id'),player=(' '.join([m.get('first_name',''),m.get('last_name','')])).strip() or p.get('player_id')))
    bracket=get('winners_bracket'); champion=next((b.get('w') for b in bracket if b.get('p')==1),None)
    # Future fixtures are schedule only. Never include live/provisional scores.
    fixtures={}
    last_regular=start-1
    future_weeks=list(range(final+1,last_regular+1)) if final<last_regular else ([final+1] if final<min(18,start+2) and not champion else [])
    for w in future_weeks:
        try:
            rows=get(f'matchups/{w}'); groups=collections.defaultdict(list)
            for row in rows:
                if row.get('matchup_id') is not None: groups[row['matchup_id']].append(row['roster_id'])
            pairs=[dict(a=v[0],b=v[1],phase='regular' if w<start else 'postseason') for v in groups.values() if len(v)==2]
            if w>=start:
                # Winners bracket placement games are not championship eliminations.
                for p in pairs:
                    b=next((b for b in bracket if b.get('r')==w-start+1 and {b.get('t1'),b.get('t2')}=={p['a'],p['b']}),None)
                    p['stakes']='Championship bracket' if b and b.get('p') in (None,1) else 'Placement / consolation'
            if pairs: fixtures[str(w)]=pairs
        except Exception as exc:
            print(f'Optional schedule for week {w} unavailable: {exc}')
    for m in managers:
        rid=m['id']; own=[(g['sa'],g['sb']) if g['a']==rid else (g['sb'],g['sa']) for g in games if g['phase']=='regular' and rid in (g['a'],g['b'])]; vals=[a for a,b in own]; wins=sum(a>b for a,b in own); losses=sum(a<b for a,b in own); ties=len(own)-wins-losses
        if [wins,losses,ties]!=m['official']: raise ValueError(f'Standings mismatch {rid}: {wins,losses,ties} vs {m["official"]}')
        ap=at=0
        for w in weeks:
            if w['week']>=start: continue
            scores=w['scores']; a=scores[str(rid)]; ap+=sum(a>b for k,b in scores.items() if k!=str(rid)); at+=sum(a==b for k,b in scores.items() if k!=str(rid))
        streaks={'W':0,'L':0}; last=''; run=0
        for a,b in own:
            k='W' if a>b else 'L' if a<b else 'T'; run=run+1 if k==last else 1; last=k
            if k in streaks: streaks[k]=max(streaks[k],run)
        expected=(ap+at/2)/max(1,len(managers)-1); pf=round(sum(vals),2)
        m.update(wins=wins,losses=losses,ties=ties,pf=pf,pa=round(sum(b for a,b in own),2),ppg=round(statistics.mean(vals),2) if vals else 0,high=max(vals,default=0),low=min(vals,default=0),sd=round(statistics.pstdev(vals),2) if vals else 0,allplay=ap,allplay_ties=at,expected=round(expected,2),luck=round(wins+ties/2-expected,2),efficiency=round(100*pf/m['potential'],2) if m['potential'] else None,streaks=streaks,close=[sum(0<a-b<=5 for a,b in own),sum(0<b-a<=5 for a,b in own)],transactions=dict(collections.Counter(t['type'] for t in tx if rid in t['rosters'])))
    extras={}
    for rid, entries in starter_totals.items():
        extras[str(rid)]=sorted([dict(player_id=pid,player=e['player'],points=round(e['points'],2),starts=e['starts']) for pid,e in entries.items()],key=lambda e:-e['points'])
    player_ids={pid for t in tx for field in ('adds','drops') for pid in (t.get(field) or {})}
    # Do not put the full NFL directory or Sleeper account metadata in the public archive.
    player_names={pid:player_name(pid) for pid in player_ids}
    return season,dict(starter_totals=extras,player_names=player_names,player_weeks=player_weeks,fixtures=fixtures,playoff_teams=settings.get('playoff_teams'),playoff_seed_type=settings.get('playoff_seed_type'),playoff_round_type=settings.get('playoff_round_type'),id=id,final_week=final,playoff_start=start,managers=managers,games=games,transactions=tx,drafts=drafts,bracket=bracket,champion=champion)
for id in config['league_ids']:
    season,data=collect(id)
    if season in old['seasons'] and old['seasons'][season]['final_week']>data['final_week']: raise ValueError('Refusing to replace newer archive')
    old['seasons'][season]=data
old['updated']=datetime.datetime.now(datetime.timezone.utc).isoformat(); old['source']='Uploaded Sleeper snapshot' if z else 'Sleeper API'; tmp=archive.with_suffix('.tmp'); tmp.write_text(json.dumps(old,indent=2)); tmp.replace(archive)
print([(s,len(d['games'])) for s,d in old['seasons'].items()])
