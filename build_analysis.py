#!/usr/bin/env python3
"""
ICC Men's T20 World Cup 2026 - India Cricket Analysis
Comprehensive data extraction, SQLite database creation, and analytics.
"""

import json
import os
import sqlite3
import csv
from collections import defaultdict
from datetime import datetime

FOLDER = '.'
MATCH_FILES = [
    '1512721.json',  # Feb 7 - India vs USA
    '1512736.json',  # Feb 12 - India vs Namibia
    '1512745.json',  # Feb 15 - India vs Pakistan
    '1512754.json',  # Feb 18 - India vs Netherlands
    '1512761.json',  # Feb 22 - South Africa vs India
    '1512766.json',  # Feb 26 - India vs Zimbabwe
    '1512770.json',  # Mar 1 - West Indies vs India
    '1512772.json',  # Mar 5 - England vs India
    '1512773.json',  # Mar 8 - India vs New Zealand (Final)
]

DB_PATH = os.path.join(FOLDER, 'india_t20wc2026.db')

def load_matches():
    matches = []
    for fname in MATCH_FILES:
        with open(os.path.join(FOLDER, fname)) as f:
            data = json.load(f)
        data['_filename'] = fname
        matches.append(data)
    return matches

def get_phase(over_num):
    """Classify over into phase: powerplay (0-5), middle (6-14), death (15-19)"""
    if over_num <= 5:
        return 'powerplay'
    elif over_num <= 14:
        return 'middle'
    else:
        return 'death'

def is_dot_ball(delivery):
    return delivery['runs']['total'] == 0 and 'wickets' not in delivery

def is_boundary(delivery):
    return delivery['runs']['batter'] in (4, 6)

def is_legal_delivery(delivery):
    extras = delivery.get('extras', {})
    return 'wides' not in extras and 'noballs' not in extras

def extract_all_deliveries(matches):
    """Extract every delivery into a flat list of dicts."""
    deliveries = []
    for match in matches:
        info = match['info']
        match_id = match['_filename'].replace('.json', '')
        date = info['dates'][0]
        teams = info['teams']
        venue = info.get('venue', '')
        event = info.get('event', {})
        outcome = info.get('outcome', {})
        winner = outcome.get('winner', '')
        toss_winner = info.get('toss', {}).get('winner', '')
        toss_decision = info.get('toss', {}).get('decision', '')
        potm = info.get('player_of_match', [''])[0]

        for inn_idx, innings in enumerate(match['innings']):
            batting_team = innings['team']
            bowling_team = [t for t in teams if t != batting_team][0] if len(teams) == 2 else ''
            inn_num = inn_idx + 1
            target = innings.get('target', {}).get('runs', None)

            for over_data in innings.get('overs', []):
                over_num = over_data['over']
                phase = get_phase(over_num)
                ball_in_over = 0

                for d in over_data['deliveries']:
                    ball_in_over += 1
                    extras = d.get('extras', {})
                    wide = extras.get('wides', 0)
                    noball = extras.get('noballs', 0)
                    bye = extras.get('byes', 0)
                    legbye = extras.get('legbyes', 0)
                    penalty = extras.get('penalty', 0)
                    legal = 1 if (wide == 0 and noball == 0) else 0

                    wicket_kind = ''
                    player_out = ''
                    fielder = ''
                    if 'wickets' in d:
                        w = d['wickets'][0]
                        wicket_kind = w.get('kind', '')
                        player_out = w.get('player_out', '')
                        fielders = w.get('fielders', [])
                        fielder = fielders[0].get('name', '') if fielders else ''

                    row = {
                        'match_id': match_id,
                        'date': date,
                        'venue': venue,
                        'batting_team': batting_team,
                        'bowling_team': bowling_team,
                        'innings': inn_num,
                        'over_num': over_num,
                        'ball_in_over': ball_in_over,
                        'phase': phase,
                        'batter': d['batter'],
                        'bowler': d['bowler'],
                        'non_striker': d['non_striker'],
                        'batter_runs': d['runs']['batter'],
                        'extras_runs': d['runs']['extras'],
                        'total_runs': d['runs']['total'],
                        'wide': wide,
                        'noball': noball,
                        'bye': bye,
                        'legbye': legbye,
                        'penalty': penalty,
                        'is_legal': legal,
                        'is_wicket': 1 if 'wickets' in d else 0,
                        'wicket_kind': wicket_kind,
                        'player_out': player_out,
                        'fielder': fielder,
                        'is_four': 1 if d['runs']['batter'] == 4 else 0,
                        'is_six': 1 if d['runs']['batter'] == 6 else 0,
                        'is_dot': 1 if d['runs']['total'] == 0 else 0,
                        'winner': winner,
                        'toss_winner': toss_winner,
                        'toss_decision': toss_decision,
                        'potm': potm,
                        'target': target if target else 0,
                    }
                    deliveries.append(row)
    return deliveries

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
        margin_str = ''
        if 'runs' in margin:
            margin_str = f"{margin['runs']} runs"
        elif 'wickets' in margin:
            margin_str = f"{margin['wickets']} wickets"
        toss_winner = info.get('toss', {}).get('winner', '')
        toss_decision = info.get('toss', {}).get('decision', '')
        potm = info.get('player_of_match', [''])[0]
        event = info.get('event', {})
        match_number = event.get('match_number', '')
        stage = event.get('stage', '')

        # Compute team totals
        india_score = ''
        india_wickets = 0
        india_overs = 0
        opp_score = ''
        opp_wickets = 0
        opp_overs = 0
        opponent = [t for t in teams if t != 'India'][0]

        for inn in match['innings']:
            total_runs = 0
            total_wickets = 0
            total_balls = 0
            for ov in inn.get('overs', []):
                for d in ov['deliveries']:
                    total_runs += d['runs']['total']
                    if 'wickets' in d:
                        total_wickets += len(d['wickets'])
                    extras = d.get('extras', {})
                    if 'wides' not in extras and 'noballs' not in extras:
                        total_balls += 1
            overs_str = f"{total_balls // 6}.{total_balls % 6}"

            if inn['team'] == 'India':
                india_score = f"{total_runs}/{total_wickets}"
                india_overs = overs_str
            else:
                opp_score = f"{total_runs}/{total_wickets}"
                opp_overs = overs_str

        india_batted_first = match['innings'][0]['team'] == 'India'
        india_won = winner == 'India'

        summaries.append({
            'match_id': match_id,
            'date': date,
            'venue': venue,
            'opponent': opponent,
            'toss_winner': toss_winner,
            'toss_decision': toss_decision,
            'india_batted_first': 1 if india_batted_first else 0,
            'india_score': india_score,
            'india_overs': india_overs,
            'opp_score': opp_score,
            'opp_overs': opp_overs,
            'winner': winner,
            'margin': margin_str,
            'india_won': 1 if india_won else 0,
            'player_of_match': potm,
            'match_number': match_number,
            'stage': stage,
        })
    return summaries

def compute_batting_scorecards(matches):
    """Compute batting scorecards for every innings."""
    scorecards = []
    for match in matches:
        info = match['info']
        match_id = match['_filename'].replace('.json', '')
        date = info['dates'][0]
        teams = info['teams']

        for inn_idx, innings in enumerate(match['innings']):
            batting_team = innings['team']
            bowling_team = [t for t in teams if t != batting_team][0]
            inn_num = inn_idx + 1

            batter_stats = defaultdict(lambda: {
                'runs': 0, 'balls': 0, 'fours': 0, 'sixes': 0, 'dots': 0,
                'ones': 0, 'twos': 0, 'threes': 0,
                'dismissed': False, 'dismissal_kind': '', 'bowler': '', 'fielder': '',
                'pp_runs': 0, 'pp_balls': 0, 'mid_runs': 0, 'mid_balls': 0,
                'death_runs': 0, 'death_balls': 0,
            })

            batting_order = []
            seen = set()

            for ov in innings.get('overs', []):
                over_num = ov['over']
                phase = get_phase(over_num)
                for d in ov['deliveries']:
                    batter = d['batter']
                    if batter not in seen:
                        batting_order.append(batter)
                        seen.add(batter)

                    extras = d.get('extras', {})
                    legal = 'wides' not in extras and 'noballs' not in extras
                    wide = 'wides' in extras

                    if not wide:  # batter faced this ball (noballs count as faced)
                        batter_stats[batter]['balls'] += 1 if legal else 1  # noballs are faced
                        # Actually for noballs, batter faces but it's not a legal delivery
                        # Let's count balls faced properly
                    if wide:
                        pass  # wides not faced by batter
                    else:
                        # batter faced this
                        if legal or 'noballs' in extras:
                            pass  # already counted above for noballs

                    batter_runs = d['runs']['batter']
                    batter_stats[batter]['runs'] += batter_runs

                    if not wide:
                        if batter_runs == 0 and d['runs']['total'] == 0:
                            batter_stats[batter]['dots'] += 1
                        if batter_runs == 1:
                            batter_stats[batter]['ones'] += 1
                        if batter_runs == 2:
                            batter_stats[batter]['twos'] += 1
                        if batter_runs == 3:
                            batter_stats[batter]['threes'] += 1
                        if batter_runs == 4:
                            batter_stats[batter]['fours'] += 1
                        if batter_runs == 6:
                            batter_stats[batter]['sixes'] += 1

                        # Phase-wise
                        if phase == 'powerplay':
                            batter_stats[batter]['pp_runs'] += batter_runs
                            batter_stats[batter]['pp_balls'] += 1
                        elif phase == 'middle':
                            batter_stats[batter]['mid_runs'] += batter_runs
                            batter_stats[batter]['mid_balls'] += 1
                        else:
                            batter_stats[batter]['death_runs'] += batter_runs
                            batter_stats[batter]['death_balls'] += 1

                    if 'wickets' in d:
                        for w in d['wickets']:
                            po = w['player_out']
                            batter_stats[po]['dismissed'] = True
                            batter_stats[po]['dismissal_kind'] = w.get('kind', '')
                            batter_stats[po]['bowler'] = d['bowler']
                            fielders = w.get('fielders', [])
                            batter_stats[po]['fielder'] = fielders[0].get('name', '') if fielders else ''

            # Fix balls faced: recalculate properly
            # Reset and recount
            for b in batter_stats:
                batter_stats[b]['balls'] = 0
                batter_stats[b]['pp_balls'] = 0
                batter_stats[b]['mid_balls'] = 0
                batter_stats[b]['death_balls'] = 0

            for ov in innings.get('overs', []):
                over_num = ov['over']
                phase = get_phase(over_num)
                for d in ov['deliveries']:
                    batter = d['batter']
                    extras = d.get('extras', {})
                    if 'wides' not in extras:
                        batter_stats[batter]['balls'] += 1
                        if phase == 'powerplay':
                            batter_stats[batter]['pp_balls'] += 1
                        elif phase == 'middle':
                            batter_stats[batter]['mid_balls'] += 1
                        else:
                            batter_stats[batter]['death_balls'] += 1

            for pos, batter in enumerate(batting_order):
                s = batter_stats[batter]
                sr = (s['runs'] / s['balls'] * 100) if s['balls'] > 0 else 0
                scorecards.append({
                    'match_id': match_id,
                    'date': date,
                    'innings': inn_num,
                    'batting_team': batting_team,
                    'bowling_team': bowling_team,
                    'batter': batter,
                    'batting_position': pos + 1,
                    'runs': s['runs'],
                    'balls': s['balls'],
                    'fours': s['fours'],
                    'sixes': s['sixes'],
                    'dots': s['dots'],
                    'ones': s['ones'],
                    'twos': s['twos'],
                    'threes': s['threes'],
                    'strike_rate': round(sr, 2),
                    'dismissed': 1 if s['dismissed'] else 0,
                    'dismissal_kind': s['dismissal_kind'],
                    'dismissed_by_bowler': s['bowler'],
                    'fielder': s['fielder'],
                    'pp_runs': s['pp_runs'],
                    'pp_balls': s['pp_balls'],
                    'pp_sr': round(s['pp_runs'] / s['pp_balls'] * 100, 2) if s['pp_balls'] > 0 else 0,
                    'middle_runs': s['mid_runs'],
                    'middle_balls': s['mid_balls'],
                    'middle_sr': round(s['mid_runs'] / s['mid_balls'] * 100, 2) if s['mid_balls'] > 0 else 0,
                    'death_runs': s['death_runs'],
                    'death_balls': s['death_balls'],
                    'death_sr': round(s['death_runs'] / s['death_balls'] * 100, 2) if s['death_balls'] > 0 else 0,
                })
    return scorecards

def compute_bowling_scorecards(matches):
    """Compute bowling figures for every innings."""
    scorecards = []
    for match in matches:
        info = match['info']
        match_id = match['_filename'].replace('.json', '')
        date = info['dates'][0]
        teams = info['teams']

        for inn_idx, innings in enumerate(match['innings']):
            batting_team = innings['team']
            bowling_team = [t for t in teams if t != batting_team][0]
            inn_num = inn_idx + 1

            bowler_stats = defaultdict(lambda: {
                'balls': 0, 'runs': 0, 'wickets': 0, 'dots': 0,
                'fours': 0, 'sixes': 0, 'wides': 0, 'noballs': 0,
                'extras': 0, 'maidens': 0,
                'pp_balls': 0, 'pp_runs': 0, 'pp_wkts': 0,
                'mid_balls': 0, 'mid_runs': 0, 'mid_wkts': 0,
                'death_balls': 0, 'death_runs': 0, 'death_wkts': 0,
                'overs_bowled': set(),
            })
            bowling_order = []
            seen = set()

            for ov in innings.get('overs', []):
                over_num = ov['over']
                phase = get_phase(over_num)
                over_runs_by_bowler = defaultdict(int)
                over_balls_by_bowler = defaultdict(int)

                for d in ov['deliveries']:
                    bowler = d['bowler']
                    if bowler not in seen:
                        bowling_order.append(bowler)
                        seen.add(bowler)

                    bowler_stats[bowler]['overs_bowled'].add(over_num)

                    extras = d.get('extras', {})
                    wide = extras.get('wides', 0)
                    nb = extras.get('noballs', 0)
                    bye = extras.get('byes', 0)
                    legbye = extras.get('legbyes', 0)
                    legal = wide == 0 and nb == 0

                    # Runs conceded: batter runs + wides + noballs (byes/legbyes not conceded)
                    runs_conceded = d['runs']['batter'] + wide + nb
                    bowler_stats[bowler]['runs'] += runs_conceded
                    over_runs_by_bowler[bowler] += runs_conceded

                    if legal:
                        bowler_stats[bowler]['balls'] += 1
                        over_balls_by_bowler[bowler] += 1
                    if wide:
                        bowler_stats[bowler]['wides'] += 1
                    if nb:
                        bowler_stats[bowler]['noballs'] += 1
                    bowler_stats[bowler]['extras'] += wide + nb

                    if d['runs']['total'] == 0:
                        bowler_stats[bowler]['dots'] += 1
                    if d['runs']['batter'] == 4:
                        bowler_stats[bowler]['fours'] += 1
                    if d['runs']['batter'] == 6:
                        bowler_stats[bowler]['sixes'] += 1

                    if 'wickets' in d:
                        for w in d['wickets']:
                            kind = w.get('kind', '')
                            if kind not in ('retired hurt', 'retired not out', 'run out', 'obstructing the field'):
                                bowler_stats[bowler]['wickets'] += 1
                            if phase == 'powerplay':
                                bowler_stats[bowler]['pp_wkts'] += 1
                            elif phase == 'middle':
                                bowler_stats[bowler]['mid_wkts'] += 1
                            else:
                                bowler_stats[bowler]['death_wkts'] += 1

                    if legal:
                        if phase == 'powerplay':
                            bowler_stats[bowler]['pp_balls'] += 1
                            bowler_stats[bowler]['pp_runs'] += runs_conceded
                        elif phase == 'middle':
                            bowler_stats[bowler]['mid_balls'] += 1
                            bowler_stats[bowler]['mid_runs'] += runs_conceded
                        else:
                            bowler_stats[bowler]['death_balls'] += 1
                            bowler_stats[bowler]['death_runs'] += runs_conceded

                # Check maidens
                for b, r in over_runs_by_bowler.items():
                    if r == 0 and over_balls_by_bowler[b] == 6:
                        bowler_stats[b]['maidens'] += 1

            for pos, bowler in enumerate(bowling_order):
                s = bowler_stats[bowler]
                overs_str = f"{s['balls'] // 6}.{s['balls'] % 6}"
                econ = (s['runs'] / (s['balls'] / 6)) if s['balls'] > 0 else 0
                sr = (s['balls'] / s['wickets']) if s['wickets'] > 0 else 0
                avg = (s['runs'] / s['wickets']) if s['wickets'] > 0 else 0

                scorecards.append({
                    'match_id': match_id,
                    'date': date,
                    'innings': inn_num,
                    'batting_team': batting_team,
                    'bowling_team': bowling_team,
                    'bowler': bowler,
                    'bowling_position': pos + 1,
                    'overs': overs_str,
                    'balls': s['balls'],
                    'maidens': s['maidens'],
                    'runs_conceded': s['runs'],
                    'wickets': s['wickets'],
                    'economy': round(econ, 2),
                    'bowling_sr': round(sr, 2),
                    'bowling_avg': round(avg, 2),
                    'dots': s['dots'],
                    'fours_conceded': s['fours'],
                    'sixes_conceded': s['sixes'],
                    'wides': s['wides'],
                    'noballs': s['noballs'],
                    'dot_percentage': round(s['dots'] / (s['balls'] + s['wides'] + s['noballs']) * 100, 2) if (s['balls'] + s['wides'] + s['noballs']) > 0 else 0,
                    'pp_overs': f"{s['pp_balls'] // 6}.{s['pp_balls'] % 6}",
                    'pp_runs': s['pp_runs'],
                    'pp_wickets': s['pp_wkts'],
                    'pp_econ': round(s['pp_runs'] / (s['pp_balls'] / 6), 2) if s['pp_balls'] > 0 else 0,
                    'middle_overs': f"{s['mid_balls'] // 6}.{s['mid_balls'] % 6}",
                    'middle_runs': s['mid_runs'],
                    'middle_wickets': s['mid_wkts'],
                    'middle_econ': round(s['mid_runs'] / (s['mid_balls'] / 6), 2) if s['mid_balls'] > 0 else 0,
                    'death_overs': f"{s['death_balls'] // 6}.{s['death_balls'] % 6}",
                    'death_runs': s['death_runs'],
                    'death_wickets': s['death_wkts'],
                    'death_econ': round(s['death_runs'] / (s['death_balls'] / 6), 2) if s['death_balls'] > 0 else 0,
                })
    return scorecards

def compute_partnerships(matches):
    """Compute batting partnerships."""
    partnerships = []
    for match in matches:
        info = match['info']
        match_id = match['_filename'].replace('.json', '')
        date = info['dates'][0]
        teams = info['teams']

        for inn_idx, innings in enumerate(match['innings']):
            batting_team = innings['team']
            bowling_team = [t for t in teams if t != batting_team][0]
            inn_num = inn_idx + 1

            current_pair = None
            pair_data = []

            for ov in innings.get('overs', []):
                over_num = ov['over']
                for d in ov['deliveries']:
                    pair = tuple(sorted([d['batter'], d['non_striker']]))
                    if pair != current_pair:
                        if current_pair is not None:
                            pair_data.append(current_partnership)
                        current_pair = pair
                        current_partnership = {
                            'match_id': match_id,
                            'date': date,
                            'innings': inn_num,
                            'batting_team': batting_team,
                            'bowling_team': bowling_team,
                            'batter1': pair[0],
                            'batter2': pair[1],
                            'runs': 0,
                            'balls': 0,
                            'wicket_fell': 0,
                        }

                    current_partnership['runs'] += d['runs']['total']
                    extras = d.get('extras', {})
                    if 'wides' not in extras and 'noballs' not in extras:
                        current_partnership['balls'] += 1

                    if 'wickets' in d:
                        current_partnership['wicket_fell'] = 1

            if current_pair is not None:
                pair_data.append(current_partnership)

            for i, p in enumerate(pair_data):
                p['partnership_number'] = i + 1
                p['run_rate'] = round(p['runs'] / (p['balls'] / 6), 2) if p['balls'] > 0 else 0
                partnerships.append(p)

    return partnerships

def compute_over_by_over(matches):
    """Compute over-by-over summary for each innings."""
    obo = []
    for match in matches:
        info = match['info']
        match_id = match['_filename'].replace('.json', '')
        date = info['dates'][0]
        teams = info['teams']

        for inn_idx, innings in enumerate(match['innings']):
            batting_team = innings['team']
            bowling_team = [t for t in teams if t != batting_team][0]
            inn_num = inn_idx + 1
            cumulative_runs = 0
            cumulative_wickets = 0

            for ov in innings.get('overs', []):
                over_num = ov['over']
                phase = get_phase(over_num)
                over_runs = 0
                over_wickets = 0
                over_balls = 0
                over_dots = 0
                over_fours = 0
                over_sixes = 0
                over_extras = 0
                bowlers = set()

                for d in ov['deliveries']:
                    bowlers.add(d['bowler'])
                    over_runs += d['runs']['total']
                    extras = d.get('extras', {})
                    over_extras += d['runs']['extras']
                    if 'wides' not in extras and 'noballs' not in extras:
                        over_balls += 1
                    if d['runs']['total'] == 0:
                        over_dots += 1
                    if d['runs']['batter'] == 4:
                        over_fours += 1
                    if d['runs']['batter'] == 6:
                        over_sixes += 1
                    if 'wickets' in d:
                        over_wickets += len(d['wickets'])

                cumulative_runs += over_runs
                cumulative_wickets += over_wickets

                obo.append({
                    'match_id': match_id,
                    'date': date,
                    'innings': inn_num,
                    'batting_team': batting_team,
                    'bowling_team': bowling_team,
                    'over_num': over_num + 1,  # Display as 1-indexed
                    'phase': phase,
                    'bowler': ', '.join(bowlers),
                    'runs': over_runs,
                    'wickets': over_wickets,
                    'balls': over_balls,
                    'dots': over_dots,
                    'fours': over_fours,
                    'sixes': over_sixes,
                    'extras': over_extras,
                    'cumulative_runs': cumulative_runs,
                    'cumulative_wickets': cumulative_wickets,
                    'run_rate': round(cumulative_runs / (over_num + 1), 2),
                })
    return obo

def compute_phase_summary(matches):
    """Aggregate phase-wise performance for India batting and bowling."""
    phases = []
    for match in matches:
        info = match['info']
        match_id = match['_filename'].replace('.json', '')
        date = info['dates'][0]
        teams = info['teams']
        opponent = [t for t in teams if t != 'India'][0]

        for inn_idx, innings in enumerate(match['innings']):
            batting_team = innings['team']
            bowling_team = [t for t in teams if t != batting_team][0]
            inn_num = inn_idx + 1

            phase_data = defaultdict(lambda: {
                'runs': 0, 'balls': 0, 'wickets': 0, 'dots': 0,
                'fours': 0, 'sixes': 0, 'extras': 0, 'wides': 0, 'noballs': 0,
            })

            for ov in innings.get('overs', []):
                over_num = ov['over']
                phase = get_phase(over_num)
                for d in ov['deliveries']:
                    p = phase_data[phase]
                    p['runs'] += d['runs']['total']
                    extras = d.get('extras', {})
                    if 'wides' not in extras and 'noballs' not in extras:
                        p['balls'] += 1
                    if 'wides' in extras:
                        p['wides'] += 1
                    if 'noballs' in extras:
                        p['noballs'] += 1
                    p['extras'] += d['runs']['extras']
                    if d['runs']['total'] == 0:
                        p['dots'] += 1
                    if d['runs']['batter'] == 4:
                        p['fours'] += 1
                    if d['runs']['batter'] == 6:
                        p['sixes'] += 1
                    if 'wickets' in d:
                        p['wickets'] += len(d['wickets'])

            for phase_name in ['powerplay', 'middle', 'death']:
                p = phase_data[phase_name]
                rr = round(p['runs'] / (p['balls'] / 6), 2) if p['balls'] > 0 else 0
                dot_pct = round(p['dots'] / (p['balls'] + p['wides'] + p['noballs']) * 100, 2) if (p['balls'] + p['wides'] + p['noballs']) > 0 else 0
                boundary_pct = round((p['fours'] + p['sixes']) / (p['balls'] + p['wides'] + p['noballs']) * 100, 2) if (p['balls'] + p['wides'] + p['noballs']) > 0 else 0

                is_india_batting = batting_team == 'India'
                phases.append({
                    'match_id': match_id,
                    'date': date,
                    'opponent': opponent,
                    'innings': inn_num,
                    'batting_team': batting_team,
                    'bowling_team': bowling_team,
                    'phase': phase_name,
                    'is_india_batting': 1 if is_india_batting else 0,
                    'runs': p['runs'],
                    'balls': p['balls'],
                    'wickets': p['wickets'],
                    'run_rate': rr,
                    'dots': p['dots'],
                    'dot_percentage': dot_pct,
                    'fours': p['fours'],
                    'sixes': p['sixes'],
                    'boundary_percentage': boundary_pct,
                    'extras': p['extras'],
                })
    return phases

def compute_fielding(matches):
    """Extract fielding contributions."""
    fielding = defaultdict(lambda: {'catches': 0, 'run_outs': 0, 'stumpings': 0})
    for match in matches:
        for inn in match['innings']:
            for ov in inn.get('overs', []):
                for d in ov['deliveries']:
                    if 'wickets' in d:
                        for w in d['wickets']:
                            kind = w.get('kind', '')
                            fielders = w.get('fielders', [])
                            for f in fielders:
                                name = f.get('name', '')
                                if not name:
                                    continue
                                if kind == 'caught':
                                    fielding[name]['catches'] += 1
                                elif kind == 'run out':
                                    fielding[name]['run_outs'] += 1
                                elif kind == 'stumped':
                                    fielding[name]['stumpings'] += 1

    result = []
    for player, stats in fielding.items():
        total = stats['catches'] + stats['run_outs'] + stats['stumpings']
        result.append({
            'player': player,
            'catches': stats['catches'],
            'run_outs': stats['run_outs'],
            'stumpings': stats['stumpings'],
            'total_dismissals': total,
        })
    return sorted(result, key=lambda x: -x['total_dismissals'])

def compute_fall_of_wickets(matches):
    """Track fall of wickets for each innings."""
    fow = []
    for match in matches:
        info = match['info']
        match_id = match['_filename'].replace('.json', '')
        date = info['dates'][0]
        teams = info['teams']

        for inn_idx, innings in enumerate(match['innings']):
            batting_team = innings['team']
            bowling_team = [t for t in teams if t != batting_team][0]
            inn_num = inn_idx + 1
            total_runs = 0
            total_balls = 0
            wicket_num = 0

            for ov in innings.get('overs', []):
                over_num = ov['over']
                for d in ov['deliveries']:
                    total_runs += d['runs']['total']
                    extras = d.get('extras', {})
                    if 'wides' not in extras and 'noballs' not in extras:
                        total_balls += 1

                    if 'wickets' in d:
                        for w in d['wickets']:
                            wicket_num += 1
                            overs_str = f"{total_balls // 6}.{total_balls % 6}"
                            fow.append({
                                'match_id': match_id,
                                'date': date,
                                'innings': inn_num,
                                'batting_team': batting_team,
                                'bowling_team': bowling_team,
                                'wicket_number': wicket_num,
                                'player_out': w.get('player_out', ''),
                                'dismissal_kind': w.get('kind', ''),
                                'score_at_wicket': total_runs,
                                'overs_at_wicket': overs_str,
                                'balls_at_wicket': total_balls,
                                'bowler': d['bowler'],
                            })
    return fow

def create_database(deliveries, match_summaries, batting_sc, bowling_sc,
                    partnerships, obo, phases, fielding, fow):
    """Create SQLite database with all tables."""
    if os.path.exists(DB_PATH):
        os.remove(DB_PATH)

    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()

    # 1. Deliveries table
    if deliveries:
        cols = list(deliveries[0].keys())
        col_defs = ', '.join([f'"{col}" TEXT' for col in cols])
        c.execute(f'CREATE TABLE deliveries ({col_defs})')
        placeholders = ', '.join(['?' for _ in cols])
        for row in deliveries:
            c.execute(f'INSERT INTO deliveries VALUES ({placeholders})',
                      [str(row[col]) for col in cols])

    # 2. Match summaries
    if match_summaries:
        cols = list(match_summaries[0].keys())
        col_defs = ', '.join([f'"{col}" TEXT' for col in cols])
        c.execute(f'CREATE TABLE match_summaries ({col_defs})')
        placeholders = ', '.join(['?' for _ in cols])
        for row in match_summaries:
            c.execute(f'INSERT INTO match_summaries VALUES ({placeholders})',
                      [str(row[col]) for col in cols])

    # 3. Batting scorecards
    if batting_sc:
        cols = list(batting_sc[0].keys())
        col_defs = ', '.join([f'"{col}" TEXT' for col in cols])
        c.execute(f'CREATE TABLE batting_scorecards ({col_defs})')
        placeholders = ', '.join(['?' for _ in cols])
        for row in batting_sc:
            c.execute(f'INSERT INTO batting_scorecards VALUES ({placeholders})',
                      [str(row[col]) for col in cols])

    # 4. Bowling scorecards
    if bowling_sc:
        cols = list(bowling_sc[0].keys())
        col_defs = ', '.join([f'"{col}" TEXT' for col in cols])
        c.execute(f'CREATE TABLE bowling_scorecards ({col_defs})')
        placeholders = ', '.join(['?' for _ in cols])
        for row in bowling_sc:
            c.execute(f'INSERT INTO bowling_scorecards VALUES ({placeholders})',
                      [str(row[col]) for col in cols])

    # 5. Partnerships
    if partnerships:
        cols = list(partnerships[0].keys())
        col_defs = ', '.join([f'"{col}" TEXT' for col in cols])
        c.execute(f'CREATE TABLE partnerships ({col_defs})')
        placeholders = ', '.join(['?' for _ in cols])
        for row in partnerships:
            c.execute(f'INSERT INTO partnerships VALUES ({placeholders})',
                      [str(row[col]) for col in cols])

    # 6. Over by over
    if obo:
        cols = list(obo[0].keys())
        col_defs = ', '.join([f'"{col}" TEXT' for col in cols])
        c.execute(f'CREATE TABLE over_by_over ({col_defs})')
        placeholders = ', '.join(['?' for _ in cols])
        for row in obo:
            c.execute(f'INSERT INTO over_by_over VALUES ({placeholders})',
                      [str(row[col]) for col in cols])

    # 7. Phase summary
    if phases:
        cols = list(phases[0].keys())
        col_defs = ', '.join([f'"{col}" TEXT' for col in cols])
        c.execute(f'CREATE TABLE phase_summary ({col_defs})')
        placeholders = ', '.join(['?' for _ in cols])
        for row in phases:
            c.execute(f'INSERT INTO phase_summary VALUES ({placeholders})',
                      [str(row[col]) for col in cols])

    # 8. Fielding
    if fielding:
        cols = list(fielding[0].keys())
        col_defs = ', '.join([f'"{col}" TEXT' for col in cols])
        c.execute(f'CREATE TABLE fielding ({col_defs})')
        placeholders = ', '.join(['?' for _ in cols])
        for row in fielding:
            c.execute(f'INSERT INTO fielding VALUES ({placeholders})',
                      [str(row[col]) for col in cols])

    # 9. Fall of wickets
    if fow:
        cols = list(fow[0].keys())
        col_defs = ', '.join([f'"{col}" TEXT' for col in cols])
        c.execute(f'CREATE TABLE fall_of_wickets ({col_defs})')
        placeholders = ', '.join(['?' for _ in cols])
        for row in fow:
            c.execute(f'INSERT INTO fall_of_wickets VALUES ({placeholders})',
                      [str(row[col]) for col in cols])

    conn.commit()
    conn.close()
    print(f"Database created at: {DB_PATH}")

def export_csv(data, filename):
    if not data:
        return
    path = os.path.join(FOLDER, filename)
    with open(path, 'w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=data[0].keys())
        writer.writeheader()
        writer.writerows(data)
    print(f"Exported: {path}")

def export_json(data, filename):
    path = os.path.join(FOLDER, filename)
    with open(path, 'w') as f:
        json.dump(data, f, indent=2)
    print(f"Exported: {path}")


if __name__ == '__main__':
    print("Loading matches...")
    matches = load_matches()
    print(f"Loaded {len(matches)} matches")

    print("\nExtracting deliveries...")
    deliveries = extract_all_deliveries(matches)
    print(f"Total deliveries: {len(deliveries)}")

    print("\nComputing match summaries...")
    match_summaries = extract_match_summaries(matches)

    print("\nComputing batting scorecards...")
    batting_sc = compute_batting_scorecards(matches)

    print("\nComputing bowling scorecards...")
    bowling_sc = compute_bowling_scorecards(matches)

    print("\nComputing partnerships...")
    partnerships = compute_partnerships(matches)

    print("\nComputing over-by-over...")
    obo = compute_over_by_over(matches)

    print("\nComputing phase summaries...")
    phases = compute_phase_summary(matches)

    print("\nComputing fielding stats...")
    fielding = compute_fielding(matches)

    print("\nComputing fall of wickets...")
    fow = compute_fall_of_wickets(matches)

    print("\n--- Creating SQLite Database ---")
    create_database(deliveries, match_summaries, batting_sc, bowling_sc,
                    partnerships, obo, phases, fielding, fow)

    print("\n--- Exporting CSVs ---")
    export_csv(deliveries, 'deliveries.csv')
    export_csv(match_summaries, 'match_summaries.csv')
    export_csv(batting_sc, 'batting_scorecards.csv')
    export_csv(bowling_sc, 'bowling_scorecards.csv')
    export_csv(partnerships, 'partnerships.csv')
    export_csv(obo, 'over_by_over.csv')
    export_csv(phases, 'phase_summary.csv')
    export_csv(fielding, 'fielding.csv')
    export_csv(fow, 'fall_of_wickets.csv')

    print("\n--- Exporting JSON ---")
    export_json(match_summaries, 'match_summaries_export.json')
    export_json(batting_sc, 'batting_scorecards_export.json')
    export_json(bowling_sc, 'bowling_scorecards_export.json')

    print("\n=== DONE ===")
