#!/usr/bin/env python3
"""
Update dashboard.html with data from all 9 matches including the new Final.
"""

import json, os, re
from collections import defaultdict

FOLDER = '.'
MATCH_FILES = [
    '1512721.json',  # Feb 7  - India vs USA
    '1512736.json',  # Feb 12 - India vs Namibia
    '1512745.json',  # Feb 15 - India vs Pakistan
    '1512754.json',  # Feb 18 - India vs Netherlands
    '1512761.json',  # Feb 22 - South Africa vs India
    '1512766.json',  # Feb 26 - India vs Zimbabwe
    '1512770.json',  # Mar 1  - West Indies vs India
    '1512772.json',  # Mar 5  - England vs India
    '1512773.json',  # Mar 8  - India vs New Zealand (Final)
]

def load_matches():
    matches = []
    for fname in MATCH_FILES:
        path = os.path.join(FOLDER, fname)
        with open(path) as f:
            data = json.load(f)
        data['_filename'] = fname
        matches.append(data)
    return matches

def get_phase(over_num):
    if over_num <= 5: return 'powerplay'
    elif over_num <= 14: return 'middle'
    else: return 'death'

# ── Match summaries ──────────────────────────────────────────────────────────
def extract_match_summaries(matches):
    summaries = []
    for match in matches:
        info = match['info']
        match_id = match['_filename'].replace('.json', '')
        date = info['dates'][0]
        teams = info['teams']
        venue = info.get('venue', '')
        outcome = info.get('outcome', {})
        winner = outcome.get('winner', '')
        margin = outcome.get('by', {})
        margin_str = (f"{margin['runs']} runs" if 'runs' in margin
                      else f"{margin['wickets']} wickets" if 'wickets' in margin else '')
        toss = info.get('toss', {})
        potm = info.get('player_of_match', [''])[0]
        event = info.get('event', {})
        opponent = [t for t in teams if t != 'India'][0]

        india_score = opp_score = india_overs = opp_overs = ''
        for inn in match['innings']:
            total_runs = total_wickets = total_balls = 0
            for ov in inn.get('overs', []):
                for d in ov['deliveries']:
                    total_runs += d['runs']['total']
                    if 'wickets' in d: total_wickets += len(d['wickets'])
                    ex = d.get('extras', {})
                    if 'wides' not in ex and 'noballs' not in ex: total_balls += 1
            overs_str = f"{total_balls//6}.{total_balls%6}"
            if inn['team'] == 'India':
                india_score = f"{total_runs}/{total_wickets}"
                india_overs = overs_str
            else:
                opp_score = f"{total_runs}/{total_wickets}"
                opp_overs = overs_str

        summaries.append({
            'match_id': match_id,
            'date': date,
            'venue': venue,
            'opponent': opponent,
            'toss_winner': toss.get('winner', ''),
            'toss_decision': toss.get('decision', ''),
            'india_batted_first': '1' if match['innings'][0]['team'] == 'India' else '0',
            'india_score': india_score,
            'india_overs': india_overs,
            'opp_score': opp_score,
            'opp_overs': opp_overs,
            'winner': winner,
            'margin': margin_str,
            'india_won': '1' if winner == 'India' else '0',
            'player_of_match': potm,
            'match_number': str(event.get('match_number', '')),
            'stage': event.get('stage', ''),
        })
    return summaries

# ── Batting scorecards ───────────────────────────────────────────────────────
def compute_batting_scorecards(matches):
    scorecards = []
    for match in matches:
        info = match['info']
        match_id = match['_filename'].replace('.json', '')
        date = info['dates'][0]
        teams = info['teams']
        for inn_idx, innings in enumerate(match['innings']):
            bt = innings['team']
            bl = [t for t in teams if t != bt][0]
            inn_num = inn_idx + 1
            stats = defaultdict(lambda: {
                'runs':0,'balls':0,'fours':0,'sixes':0,'dots':0,
                'ones':0,'twos':0,'threes':0,
                'dismissed':False,'dismissal_kind':'','bowler':'','fielder':'',
                'pp_runs':0,'pp_balls':0,'mid_runs':0,'mid_balls':0,
                'death_runs':0,'death_balls':0,
            })
            order, seen = [], set()
            for ov in innings.get('overs', []):
                phase = get_phase(ov['over'])
                for d in ov['deliveries']:
                    bat = d['batter']
                    if bat not in seen: order.append(bat); seen.add(bat)
                    ex = d.get('extras', {})
                    br = d['runs']['batter']
                    stats[bat]['runs'] += br
                    if 'wides' not in ex:
                        stats[bat]['balls'] += 1
                        if br == 0 and d['runs']['total'] == 0: stats[bat]['dots'] += 1
                        if br == 1: stats[bat]['ones'] += 1
                        if br == 2: stats[bat]['twos'] += 1
                        if br == 3: stats[bat]['threes'] += 1
                        if br == 4: stats[bat]['fours'] += 1
                        if br == 6: stats[bat]['sixes'] += 1
                        if phase == 'powerplay':
                            stats[bat]['pp_runs'] += br; stats[bat]['pp_balls'] += 1
                        elif phase == 'middle':
                            stats[bat]['mid_runs'] += br; stats[bat]['mid_balls'] += 1
                        else:
                            stats[bat]['death_runs'] += br; stats[bat]['death_balls'] += 1
                    if 'wickets' in d:
                        for w in d['wickets']:
                            po = w['player_out']
                            stats[po]['dismissed'] = True
                            stats[po]['dismissal_kind'] = w.get('kind', '')
                            stats[po]['bowler'] = d['bowler']
                            fl = w.get('fielders', [])
                            stats[po]['fielder'] = fl[0].get('name','') if fl else ''
            for pos, bat in enumerate(order):
                s = stats[bat]
                sr = round(s['runs']/s['balls']*100, 2) if s['balls'] > 0 else 0
                scorecards.append({
                    'match_id': match_id, 'date': date, 'innings': inn_num,
                    'batting_team': bt, 'bowling_team': bl,
                    'batter': bat, 'batting_position': pos+1,
                    'runs': s['runs'], 'balls': s['balls'],
                    'fours': s['fours'], 'sixes': s['sixes'],
                    'dots': s['dots'], 'ones': s['ones'], 'twos': s['twos'], 'threes': s['threes'],
                    'strike_rate': sr,
                    'dismissed': 1 if s['dismissed'] else 0,
                    'dismissal_kind': s['dismissal_kind'],
                    'dismissed_by_bowler': s['bowler'], 'fielder': s['fielder'],
                    'pp_runs': s['pp_runs'], 'pp_balls': s['pp_balls'],
                    'pp_sr': round(s['pp_runs']/s['pp_balls']*100,2) if s['pp_balls'] > 0 else 0,
                    'middle_runs': s['mid_runs'], 'middle_balls': s['mid_balls'],
                    'middle_sr': round(s['mid_runs']/s['mid_balls']*100,2) if s['mid_balls'] > 0 else 0,
                    'death_runs': s['death_runs'], 'death_balls': s['death_balls'],
                    'death_sr': round(s['death_runs']/s['death_balls']*100,2) if s['death_balls'] > 0 else 0,
                })
    return scorecards

# ── Bowling scorecards ───────────────────────────────────────────────────────
def compute_bowling_scorecards(matches):
    scorecards = []
    for match in matches:
        info = match['info']
        match_id = match['_filename'].replace('.json', '')
        date = info['dates'][0]
        teams = info['teams']
        for inn_idx, innings in enumerate(match['innings']):
            bt = innings['team']
            bl = [t for t in teams if t != bt][0]
            inn_num = inn_idx + 1
            stats = defaultdict(lambda: {
                'balls':0,'runs':0,'wickets':0,'dots':0,'fours':0,'sixes':0,
                'wides':0,'noballs':0,'maidens':0,
                'pp_balls':0,'pp_runs':0,'pp_wkts':0,
                'mid_balls':0,'mid_runs':0,'mid_wkts':0,
                'death_balls':0,'death_runs':0,'death_wkts':0,
            })
            order, seen = [], set()
            for ov in innings.get('overs', []):
                phase = get_phase(ov['over'])
                over_r = defaultdict(int); over_b = defaultdict(int)
                for d in ov['deliveries']:
                    bwl = d['bowler']
                    if bwl not in seen: order.append(bwl); seen.add(bwl)
                    ex = d.get('extras', {})
                    wide = ex.get('wides', 0); nb = ex.get('noballs', 0)
                    legal = wide == 0 and nb == 0
                    rc = d['runs']['batter'] + wide + nb
                    stats[bwl]['runs'] += rc; over_r[bwl] += rc
                    if legal:
                        stats[bwl]['balls'] += 1; over_b[bwl] += 1
                    if wide: stats[bwl]['wides'] += 1
                    if nb: stats[bwl]['noballs'] += 1
                    if d['runs']['total'] == 0: stats[bwl]['dots'] += 1
                    if d['runs']['batter'] == 4: stats[bwl]['fours'] += 1
                    if d['runs']['batter'] == 6: stats[bwl]['sixes'] += 1
                    if 'wickets' in d:
                        for w in d['wickets']:
                            kind = w.get('kind','')
                            if kind not in ('retired hurt','retired not out','run out','obstructing the field'):
                                stats[bwl]['wickets'] += 1
                            if phase == 'powerplay': stats[bwl]['pp_wkts'] += 1
                            elif phase == 'middle': stats[bwl]['mid_wkts'] += 1
                            else: stats[bwl]['death_wkts'] += 1
                    if legal:
                        if phase == 'powerplay':
                            stats[bwl]['pp_balls'] += 1; stats[bwl]['pp_runs'] += rc
                        elif phase == 'middle':
                            stats[bwl]['mid_balls'] += 1; stats[bwl]['mid_runs'] += rc
                        else:
                            stats[bwl]['death_balls'] += 1; stats[bwl]['death_runs'] += rc
                for b, r in over_r.items():
                    if r == 0 and over_b[b] == 6: stats[b]['maidens'] += 1
            for pos, bwl in enumerate(order):
                s = stats[bwl]
                econ = round(s['runs']/(s['balls']/6), 2) if s['balls'] > 0 else 0
                sr = round(s['balls']/s['wickets'], 2) if s['wickets'] > 0 else 0
                avg = round(s['runs']/s['wickets'], 2) if s['wickets'] > 0 else 0
                dot_pct = round(s['dots']/(s['balls']+s['wides']+s['noballs'])*100, 2) if (s['balls']+s['wides']+s['noballs']) > 0 else 0
                scorecards.append({
                    'match_id': match_id, 'date': date, 'innings': inn_num,
                    'batting_team': bt, 'bowling_team': bl,
                    'bowler': bwl, 'bowling_position': pos+1,
                    'overs': f"{s['balls']//6}.{s['balls']%6}",
                    'balls': s['balls'], 'maidens': s['maidens'],
                    'runs_conceded': s['runs'], 'wickets': s['wickets'],
                    'economy': econ, 'bowling_sr': sr, 'bowling_avg': avg,
                    'dots': s['dots'], 'fours_conceded': s['fours'],
                    'sixes_conceded': s['sixes'], 'wides': s['wides'], 'noballs': s['noballs'],
                    'dot_percentage': dot_pct,
                    'pp_overs': f"{s['pp_balls']//6}.{s['pp_balls']%6}",
                    'pp_runs': s['pp_runs'], 'pp_wickets': s['pp_wkts'],
                    'pp_econ': round(s['pp_runs']/(s['pp_balls']/6),2) if s['pp_balls'] > 0 else 0,
                    'middle_overs': f"{s['mid_balls']//6}.{s['mid_balls']%6}",
                    'middle_runs': s['mid_runs'], 'middle_wickets': s['mid_wkts'],
                    'middle_econ': round(s['mid_runs']/(s['mid_balls']/6),2) if s['mid_balls'] > 0 else 0,
                    'death_overs': f"{s['death_balls']//6}.{s['death_balls']%6}",
                    'death_runs': s['death_runs'], 'death_wickets': s['death_wkts'],
                    'death_econ': round(s['death_runs']/(s['death_balls']/6),2) if s['death_balls'] > 0 else 0,
                })
    return scorecards

# ── Partnerships ─────────────────────────────────────────────────────────────
def compute_partnerships(matches):
    partnerships = []
    for match in matches:
        info = match['info']
        match_id = match['_filename'].replace('.json', '')
        date = info['dates'][0]
        teams = info['teams']
        for inn_idx, innings in enumerate(match['innings']):
            bt = innings['team']
            bl = [t for t in teams if t != bt][0]
            inn_num = inn_idx + 1
            current_pair = None; pair_data = []; current_p = {}
            for ov in innings.get('overs', []):
                for d in ov['deliveries']:
                    pair = tuple(sorted([d['batter'], d['non_striker']]))
                    if pair != current_pair:
                        if current_pair is not None: pair_data.append(current_p)
                        current_pair = pair
                        current_p = {
                            'match_id': match_id, 'date': date, 'innings': inn_num,
                            'batting_team': bt, 'bowling_team': bl,
                            'batter1': pair[0], 'batter2': pair[1],
                            'runs': 0, 'balls': 0, 'wicket_fell': 0,
                        }
                    current_p['runs'] += d['runs']['total']
                    ex = d.get('extras', {})
                    if 'wides' not in ex and 'noballs' not in ex: current_p['balls'] += 1
                    if 'wickets' in d: current_p['wicket_fell'] = 1
            if current_pair is not None: pair_data.append(current_p)
            for i, p in enumerate(pair_data):
                p['partnership_number'] = i + 1
                p['run_rate'] = round(p['runs']/(p['balls']/6), 2) if p['balls'] > 0 else 0
                partnerships.append(p)
    return partnerships

# ── Fall of wickets ──────────────────────────────────────────────────────────
def compute_fall_of_wickets(matches):
    fow = []
    for match in matches:
        info = match['info']
        match_id = match['_filename'].replace('.json', '')
        date = info['dates'][0]
        teams = info['teams']
        for inn_idx, innings in enumerate(match['innings']):
            bt = innings['team']
            bl = [t for t in teams if t != bt][0]
            inn_num = inn_idx + 1
            total_runs = total_balls = wicket_num = 0
            for ov in innings.get('overs', []):
                for d in ov['deliveries']:
                    total_runs += d['runs']['total']
                    ex = d.get('extras', {})
                    if 'wides' not in ex and 'noballs' not in ex: total_balls += 1
                    if 'wickets' in d:
                        for w in d['wickets']:
                            wicket_num += 1
                            fow.append({
                                'match_id': match_id, 'date': date,
                                'innings': inn_num, 'batting_team': bt, 'bowling_team': bl,
                                'wicket_number': wicket_num,
                                'player_out': w.get('player_out', ''),
                                'dismissal_kind': w.get('kind', ''),
                                'score_at_wicket': total_runs,
                                'overs_at_wicket': f"{total_balls//6}.{total_balls%6}",
                                'balls_at_wicket': total_balls,
                                'bowler': d['bowler'],
                            })
    return fow

# ── Fielding ─────────────────────────────────────────────────────────────────
def compute_fielding(matches):
    fielding = defaultdict(lambda: {'catches':0,'run_outs':0,'stumpings':0})
    for match in matches:
        for inn in match['innings']:
            for ov in inn.get('overs', []):
                for d in ov['deliveries']:
                    if 'wickets' in d:
                        for w in d['wickets']:
                            kind = w.get('kind', '')
                            for f in w.get('fielders', []):
                                name = f.get('name', '')
                                if not name: continue
                                if kind == 'caught': fielding[name]['catches'] += 1
                                elif kind == 'run out': fielding[name]['run_outs'] += 1
                                elif kind == 'stumped': fielding[name]['stumpings'] += 1
    result = []
    for player, s in fielding.items():
        total = s['catches'] + s['run_outs'] + s['stumpings']
        result.append({'player': player, 'catches': s['catches'],
                       'run_outs': s['run_outs'], 'stumpings': s['stumpings'],
                       'total_dismissals': total})
    return sorted(result, key=lambda x: -x['total_dismissals'])

# ── Aggregate India batting ──────────────────────────────────────────────────
def aggregate_india_batting(batting_sc):
    agg = defaultdict(lambda: {
        'innings':0,'total_runs':0,'total_balls':0,'total_fours':0,'total_sixes':0,
        'total_dots':0,'times_out':0,'highest':0,
        'pp_runs':0,'pp_balls':0,'mid_runs':0,'mid_balls':0,'death_runs':0,'death_balls':0,
    })
    for row in batting_sc:
        if row['batting_team'] != 'India': continue
        b = row['batter']
        agg[b]['innings'] += 1
        agg[b]['total_runs'] += row['runs']
        agg[b]['total_balls'] += row['balls']
        agg[b]['total_fours'] += row['fours']
        agg[b]['total_sixes'] += row['sixes']
        agg[b]['total_dots'] += row['dots']
        if row['dismissed']: agg[b]['times_out'] += 1
        if row['runs'] > agg[b]['highest']: agg[b]['highest'] = row['runs']
        agg[b]['pp_runs'] += row['pp_runs']; agg[b]['pp_balls'] += row['pp_balls']
        agg[b]['mid_runs'] += row['middle_runs']; agg[b]['mid_balls'] += row['middle_balls']
        agg[b]['death_runs'] += row['death_runs']; agg[b]['death_balls'] += row['death_balls']
    result = []
    for batter, s in agg.items():
        result.append({
            'batter': batter,
            'innings': s['innings'],
            'total_runs': s['total_runs'],
            'total_balls': s['total_balls'],
            'total_fours': s['total_fours'],
            'total_sixes': s['total_sixes'],
            'total_dots': s['total_dots'],
            'times_out': s['times_out'],
            'highest': s['highest'],
            'pp_runs': s['pp_runs'], 'pp_balls': s['pp_balls'],
            'mid_runs': s['mid_runs'], 'mid_balls': s['mid_balls'],
            'death_runs': s['death_runs'], 'death_balls': s['death_balls'],
        })
    return sorted(result, key=lambda x: -x['total_runs'])

# ── Aggregate India bowling ──────────────────────────────────────────────────
def aggregate_india_bowling(bowling_sc):
    agg = defaultdict(lambda: {
        'innings':0,'total_balls':0,'total_runs':0,'total_wickets':0,'total_dots':0,
        'total_maidens':0,'total_fours':0,'total_sixes':0,'total_wides':0,'total_noballs':0,
        'pp_runs':0,'pp_wkts':0,'mid_runs':0,'mid_wkts':0,'death_runs':0,'death_wkts':0,
    })
    for row in bowling_sc:
        if row['bowling_team'] != 'India': continue
        b = row['bowler']
        agg[b]['innings'] += 1
        agg[b]['total_balls'] += row['balls']
        agg[b]['total_runs'] += row['runs_conceded']
        agg[b]['total_wickets'] += row['wickets']
        agg[b]['total_dots'] += row['dots']
        agg[b]['total_maidens'] += row['maidens']
        agg[b]['total_fours'] += row['fours_conceded']
        agg[b]['total_sixes'] += row['sixes_conceded']
        agg[b]['total_wides'] += row['wides']
        agg[b]['total_noballs'] += row['noballs']
        agg[b]['pp_runs'] += row['pp_runs']; agg[b]['pp_wkts'] += row['pp_wickets']
        agg[b]['mid_runs'] += row['middle_runs']; agg[b]['mid_wkts'] += row['middle_wickets']
        agg[b]['death_runs'] += row['death_runs']; agg[b]['death_wkts'] += row['death_wickets']
    result = []
    for bowler, s in agg.items():
        result.append({
            'bowler': bowler,
            'innings': s['innings'],
            'total_balls': s['total_balls'],
            'total_runs': s['total_runs'],
            'total_wickets': s['total_wickets'],
            'total_dots': s['total_dots'],
            'total_maidens': s['total_maidens'],
            'total_fours': s['total_fours'],
            'total_sixes': s['total_sixes'],
            'total_wides': s['total_wides'],
            'total_noballs': s['total_noballs'],
            'pp_runs': s['pp_runs'], 'pp_wkts': s['pp_wkts'],
            'mid_runs': s['mid_runs'], 'mid_wkts': s['mid_wkts'],
            'death_runs': s['death_runs'], 'death_wkts': s['death_wkts'],
        })
    return sorted(result, key=lambda x: -x['total_wickets'])

# ── Phase summaries ──────────────────────────────────────────────────────────
def compute_phase_summaries(matches):
    bat_phase = defaultdict(lambda: {'runs':0,'balls':0,'wickets':0,'fours':0,'sixes':0,'dots':0,'extras':0,'wides':0,'noballs':0})
    bowl_phase = defaultdict(lambda: {'runs':0,'balls':0,'wickets':0,'fours':0,'sixes':0,'dots':0,'extras':0,'wides':0,'noballs':0})

    for match in matches:
        teams = match['info']['teams']
        for inn in match['innings']:
            bt = inn['team']
            is_india_bat = (bt == 'India')
            for ov in inn.get('overs', []):
                phase = get_phase(ov['over'])
                target = bat_phase[phase] if is_india_bat else bowl_phase[phase]
                for d in ov['deliveries']:
                    target['runs'] += d['runs']['total']
                    ex = d.get('extras', {})
                    if 'wides' not in ex and 'noballs' not in ex: target['balls'] += 1
                    if 'wides' in ex: target['wides'] += 1
                    if 'noballs' in ex: target['noballs'] += 1
                    target['extras'] += d['runs']['extras']
                    if d['runs']['total'] == 0: target['dots'] += 1
                    if d['runs']['batter'] == 4: target['fours'] += 1
                    if d['runs']['batter'] == 6: target['sixes'] += 1
                    if 'wickets' in d: target['wickets'] += len(d['wickets'])

    def to_list(d):
        result = []
        for phase in ['powerplay', 'middle', 'death']:
            p = d[phase]
            result.append({
                'phase': phase,
                'runs': p['runs'], 'balls': p['balls'], 'wickets': p['wickets'],
                'fours': p['fours'], 'sixes': p['sixes'], 'dots': p['dots'],
                'extras': p['extras'],
            })
        return result
    return to_list(bat_phase), to_list(bowl_phase)

# ── Over-by-over ─────────────────────────────────────────────────────────────
def compute_obo(matches):
    bat_obo = defaultdict(lambda: {'runs':[],'wickets':0,'fours':0,'sixes':0,'dots':[]})
    bowl_obo = defaultdict(lambda: {'runs':[],'wickets':0,'fours':0,'sixes':0,'dots':[]})

    for match in matches:
        teams = match['info']['teams']
        for inn in match['innings']:
            bt = inn['team']
            is_india_bat = (bt == 'India')
            target = bat_obo if is_india_bat else bowl_obo
            for ov in inn.get('overs', []):
                on = ov['over']
                over_runs = over_dots = over_wickets = over_fours = over_sixes = 0
                for d in ov['deliveries']:
                    over_runs += d['runs']['total']
                    if d['runs']['total'] == 0: over_dots += 1
                    if d['runs']['batter'] == 4: over_fours += 1
                    if d['runs']['batter'] == 6: over_sixes += 1
                    if 'wickets' in d: over_wickets += len(d['wickets'])
                target[on]['runs'].append(over_runs)
                target[on]['dots'].append(over_dots)
                target[on]['wickets'] += over_wickets
                target[on]['fours'] += over_fours
                target[on]['sixes'] += over_sixes

    def to_list(d):
        result = []
        for on in range(20):
            if on in d:
                p = d[on]
                n = len(p['runs'])
                result.append({
                    'over_num': on+1,
                    'avg_runs': round(sum(p['runs'])/n, 2) if n > 0 else 0,
                    'total_wickets': p['wickets'],
                    'total_fours': p['fours'],
                    'total_sixes': p['sixes'],
                    'avg_dots': round(sum(p['dots'])/n, 2) if n > 0 else 0,
                })
        return result
    return to_list(bat_obo), to_list(bowl_obo)

# ── Dismissal types ──────────────────────────────────────────────────────────
def compute_dismissal_types(batting_sc):
    counts = defaultdict(int)
    for row in batting_sc:
        if row['batting_team'] == 'India' and row['dismissal_kind']:
            counts[row['dismissal_kind']] += 1
    return [{'dismissal_kind': k, 'count': v}
            for k, v in sorted(counts.items(), key=lambda x: -x[1])]

# ── India match scores ───────────────────────────────────────────────────────
def compute_india_match_scores(matches, batting_sc):
    result = []
    for match in matches:
        match_id = match['_filename'].replace('.json', '')
        date = match['info']['dates'][0]
        teams = match['info']['teams']
        opponent = [t for t in teams if t != 'India'][0]
        total_runs = total_balls = total_wickets = total_fours = total_sixes = 0
        for row in batting_sc:
            if row['match_id'] == match_id and row['batting_team'] == 'India':
                total_runs += row['runs']
                total_balls += row['balls']
                total_fours += row['fours']
                total_sixes += row['sixes']
                if row['dismissed']: total_wickets += 1
        result.append({
            'match_id': match_id, 'date': date, 'opponent': opponent,
            'total_runs': total_runs, 'total_balls': total_balls,
            'total_wickets': total_wickets, 'total_fours': total_fours, 'total_sixes': total_sixes,
        })
    return result

# ── Phase-wise batting by match ───────────────────────────────────────────────
def compute_bat_phases_by_match(matches):
    result = []
    for match in matches:
        match_id = match['_filename'].replace('.json', '')
        date = match['info']['dates'][0]
        teams = match['info']['teams']
        opponent = [t for t in teams if t != 'India'][0]
        phase_data = defaultdict(lambda: {'runs':0,'balls':0,'wickets':0})
        for inn in match['innings']:
            if inn['team'] != 'India': continue
            for ov in inn.get('overs', []):
                phase = get_phase(ov['over'])
                for d in ov['deliveries']:
                    phase_data[phase]['runs'] += d['runs']['total']
                    ex = d.get('extras', {})
                    if 'wides' not in ex and 'noballs' not in ex: phase_data[phase]['balls'] += 1
                    if 'wickets' in d: phase_data[phase]['wickets'] += len(d['wickets'])
        for phase in ['powerplay', 'middle', 'death']:
            p = phase_data[phase]
            result.append({
                'match_id': match_id, 'date': date, 'opponent': opponent,
                'phase': phase, 'runs': p['runs'], 'balls': p['balls'], 'wickets': p['wickets'],
            })
    return result

# ── Main ──────────────────────────────────────────────────────────────────────
def main():
    print("Loading 9 matches...")
    matches = load_matches()
    print(f"Loaded {len(matches)} matches")

    match_summaries = extract_match_summaries(matches)
    batting_sc = compute_batting_scorecards(matches)
    bowling_sc = compute_bowling_scorecards(matches)
    partnerships = compute_partnerships(matches)
    fow = compute_fall_of_wickets(matches)
    fielding = compute_fielding(matches)
    india_batting = aggregate_india_batting(batting_sc)
    india_bowling = aggregate_india_bowling(bowling_sc)
    bat_phases, bowl_phases = compute_phase_summaries(matches)
    bat_obo, bowl_obo = compute_obo(matches)
    dismissal_types = compute_dismissal_types(batting_sc)
    india_match_scores = compute_india_match_scores(matches, batting_sc)
    bat_phases_by_match = compute_bat_phases_by_match(matches)

    # Filter match_batting and match_bowling to India innings only for embedded data
    # (keep all for detail views)
    data = {
        'matches': match_summaries,
        'india_batting': india_batting,
        'india_bowling': india_bowling,
        'india_bat_phases': bat_phases,
        'india_bowl_phases': bowl_phases,
        'india_bat_obo': bat_obo,
        'india_bowl_obo': bowl_obo,
        'fielding': fielding,
        'match_batting': batting_sc,
        'match_bowling': bowling_sc,
        'partnerships': partnerships,
        'fow': fow,
        'dismissal_types': dismissal_types,
        'india_match_scores': india_match_scores,
        'india_bat_phases_by_match': bat_phases_by_match,
    }

    data_json = json.dumps(data, separators=(',', ':'))

    # Read dashboard.html
    html_path = os.path.join(FOLDER, 'dashboard.html')
    with open(html_path) as f:
        html = f.read()

    # Replace DATA object
    new_html = re.sub(
        r'const DATA = \{.*?\};',
        f'const DATA = {data_json};',
        html,
        flags=re.DOTALL
    )

    # Update header text
    new_html = re.sub(
        r'Feb 7 - Mar 5, 2026 &bull; 8 Matches',
        'Feb 7 - Mar 8, 2026 &bull; 9 Matches (incl. Final)',
        new_html
    )

    with open(html_path, 'w') as f:
        f.write(new_html)

    print("dashboard.html updated successfully!")
    print(f"  Matches: {len(match_summaries)}")
    print(f"  India batters: {len(india_batting)}")
    print(f"  India bowlers: {len(india_bowling)}")
    print(f"  Batting rows: {len(batting_sc)}")
    print(f"  Bowling rows: {len(bowling_sc)}")
    print(f"  Partnerships: {len(partnerships)}")
    print(f"  FOW entries: {len(fow)}")
    print(f"  Fielding: {len(fielding)}")

if __name__ == '__main__':
    main()
