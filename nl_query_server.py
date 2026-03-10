import os
import sqlite3
import re
from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
import requests
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)
# Enable CORS so the local dashboard.html can send requests
CORS(app)

@app.route('/')
def index():
    return send_from_directory('.', 'dashboard.html')

@app.route('/<path:path>')
def serve_static(path):
    return send_from_directory('.', path)

DB_PATH = 'india_t20wc2026.db'

# Schema definition to guide the Gemini model
SCHEMA_PROMPT = """You are a SQLite SQL expert.
Convert the user's natural language request into a valid SQLite SQL query for this database.
Return ONLY the raw SQL query, do not include any markdown formatting like ```sql or ```.

Database Schema for insights into the T20 World Cup 2026 matches of India:
1. deliveries (match_id, inning, over, ball, batter, non_striker, bowler, runs_batter, runs_extras, runs_total, wickets_player_out, wickets_kind, etc.)
2. match_summaries (match_id, date, venue, opponent, toss_winner, toss_decision, india_batted_first, india_score, india_overs, opp_score, opp_overs, winner, margin, india_won, player_of_match, match_number, stage)
3. batting_scorecards (match_id, date, innings, batting_team, bowling_team, batter, batting_position, runs, balls, fours, sixes, dots, ones, twos, threes, strike_rate, dismissed, dismissal_kind, dismissed_by_bowler, fielder, pp_runs, pp_balls, pp_sr, middle_runs, middle_balls, middle_sr, death_runs, death_balls, death_sr)
4. bowling_scorecards (match_id, date, innings, batting_team, bowling_team, bowler, bowling_position, overs, balls, maidens, runs_conceded, wickets, economy, bowling_sr, bowling_avg, dots, fours_conceded, sixes_conceded, wides, noballs, dot_percentage, pp_overs, pp_runs, pp_wickets, pp_econ, middle_overs, middle_runs, middle_wickets, middle_econ, death_overs, death_runs, death_wickets, death_econ)
5. partnerships (match_id, date, innings, batting_team, bowling_team, batter1, batter2, runs, balls, wicket_fell, partnership_number, run_rate)
6. over_by_over (match_id, date, innings, batting_team, bowling_team, over_num, phase, bowler, runs, wickets, balls, dots, fours, sixes, extras, cumulative_runs, cumulative_wickets, run_rate)
7. phase_summary (match_id, date, opponent, innings, batting_team, bowling_team, phase, is_india_batting, runs, balls, wickets, run_rate, dots, dot_percentage, fours, sixes, boundary_percentage, extras)
8. fielding (player, catches, run_outs, stumpings, total_dismissals)
9. fall_of_wickets (match_id, date, innings, batting_team, bowling_team, wicket_number, player_out, dismissal_kind, score_at_wicket, overs_at_wicket, balls_at_wicket, bowler)
"""

@app.route('/api/query', methods=['POST'])
def query_db():
    data = request.json
    nl_query = data.get('query')
    
    if not nl_query:
        return jsonify({'error': 'No query provided'}), 400
        
    api_key = os.environ.get('GEMINI_API_KEY')
    if not api_key:
        return jsonify({'error': 'GEMINI_API_KEY environment variable is not set. Please start the server with GEMINI_API_KEY=your_key python nl_query_server.py'}), 500
        
    try:
        # Use direct REST API to interact with the models directly without version mismatches in SDKs
        # Uses the model specifically requested by user: gemini-3.1-flash-lite-preview
        url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-3.1-flash-lite-preview:generateContent?key={api_key}"
        
        prompt = SCHEMA_PROMPT + "\n\nUser Request: " + nl_query
        
        payload = {
            "contents": [{"parts": [{"text": prompt}]}],
            "generationConfig": {"temperature": 0.0}
        }
        
        resp = requests.post(url, json=payload)
        resp_data = resp.json()
        
        if 'error' in resp_data:
            return jsonify({'error': f"Gemini API Error: {resp_data['error']['message']}"}), 500
            
        sql_query = resp_data['candidates'][0]['content']['parts'][0]['text'].strip()
        
        # Clean up Markdown format if the model accidentally includes it
        if sql_query.startswith("```"):
            sql_query = re.sub(r"^```(sql)?\n?", "", sql_query)
            sql_query = re.sub(r"\n?```$", "", sql_query)
            
        # Execute query against local database
        conn = sqlite3.connect(DB_PATH)
        conn.row_factory = sqlite3.Row
        cur = conn.cursor()
        
        try:
            cur.execute(sql_query)
            rows = [dict(row) for row in cur.fetchall()]
            conn.close()
            return jsonify({
                'sql': sql_query,
                'results': rows
            })
        except sqlite3.Error as e:
            conn.close()
            return jsonify({
                'error': f'Database error executing the generated SQL: {str(e)}',
                'sql': sql_query
            }), 400
            
    except Exception as e:
        import traceback
        return jsonify({'error': f"Server error: {str(e)}\n{traceback.format_exc()}"}), 500

@app.route('/api/generate_image', methods=['POST'])
def generate_image():
    data = request.json
    original_query = data.get('query')
    sql_results = data.get('results')
    orientation = data.get('orientation', 'square') # square, portrait, landscape
    # Aspect ratios mapping for Gemini 3.1 Flash Image
    aspect_ratio_map = {
        'square': '1:1',
        'landscape': '16:9',
        'portrait': '9:16'
    }
    aspect_ratio = aspect_ratio_map.get(orientation, '1:1')
    
    if not original_query or not sql_results:
        return jsonify({'error': 'Missing query or results context for image generation.'}), 400
        
    api_key = os.environ.get('GEMINI_API_KEY')
    if not api_key:
        return jsonify({'error': 'GEMINI_API_KEY environment variable is not set.'}), 500
        
    try:
        # Construct the detailed prompt
        image_prompt = (
            f"A vibrant color, premium, modern cricket-themed infographic. "
            f"It must feature professional player caricatures, dynamic bar charts, and a dark mode glassmorphism aesthetic. "
            f"The image must visibly include a bottom watermark reading '@rkjat'. "
            f"The aspect ratio and orientation of this image MUST be exactly {orientation} ({aspect_ratio}). "
            f"Context of the data shown: {original_query}. "
            f"Data insights: {str(sql_results)[:200]}..."
        )
        
        # Uses the model specifically requested by user: gemini-3.1-flash-image-preview
        url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-3.1-flash-image-preview:generateContent?key={api_key}"
        
        payload = {
            "contents": [
                {
                   "parts": [{"text": image_prompt}]
                }
            ],
            "generationConfig": {
                "temperature": 0.7 
            }
        }
        
        resp = requests.post(url, json=payload)
        
        try:
            resp_data = resp.json()
        except Exception as json_e:
            return jsonify({'error': f"Gemini Image API Error (HTTP {resp.status_code}): Invalid JSON response. Body: {resp.text}"}), 500
        
        if 'error' in resp_data:
            return jsonify({'error': f"Gemini Image API Error: {resp_data['error']['message']}"}), 500
            
        # The API returns a base64 encoded string in resp_data['candidates'][0]['content']['parts'][0]['inlineData']['data']
        if 'candidates' in resp_data and len(resp_data['candidates']) > 0:
            try:
                b64_image = resp_data['candidates'][0]['content']['parts'][0]['inlineData']['data']
                mimetype = resp_data['candidates'][0]['content']['parts'][0]['inlineData']['mimeType']
                return jsonify({
                    'image_data': f"data:{mimetype};base64,{b64_image}",
                    'prompt_used': image_prompt
                })
            except KeyError:
                 return jsonify({'error': 'Image data not found in the API response format.'}), 500
        else:
            return jsonify({'error': 'No candidate returned from the API.'}), 500
            
    except Exception as e:
        import traceback
        return jsonify({'error': f"Server error generating image: {str(e)}\n{traceback.format_exc()}"}), 500

if __name__ == '__main__':
    print("Starting NL Query Server on http://localhost:5000")
    print("Ensure you have GEMINI_API_KEY set in your environment variables.")
    app.run(port=5000, debug=True)
