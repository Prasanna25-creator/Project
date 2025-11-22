# app.py
from flask import Flask, request, session, render_template_string, jsonify, redirect, url_for
import random
import re
from datetime import datetime, timedelta

# ========== Configuration ==========
SECRET_KEY = "change_this_to_a_random_secret"
SESSION_TIMEOUT_MIN = 60  # minutes for demo

app = Flask(__name__)
app.secret_key = SECRET_KEY

# ========== Simple LIESS Implementation ==========
class LiessAssistant:
    def __init__(self, profile):
        """
        profile: dict with keys 'name', 'age', 'parental_mode' (bool), 'history' (list)
        """
        self.profile = profile

    def listen(self, text):
        # normalize
        text_clean = text.strip().lower()
        return text_clean

    def interpret(self, text):
        # very simple intent classifier using keywords
        if any(w in text for w in ["game", "play", "playtime", "let's play", "i want to play"]):
            return {"intent": "game", "sub": None}
        if any(w in text for w in ["quiz", "question", "learn", "teach me", "learn about"]):
            return {"intent": "quiz", "sub": None}
        if any(w in text for w in ["hurt", "pain", "bleed", "emergency", "can't breathe", "help me now"]):
            return {"intent": "emergency", "sub": None}
        if any(w in text for w in ["i'm sad", "sad", "i feel bad", "upset", "cry"]):
            return {"intent": "comfort", "sub": None}
        if re.search(r"\b(hi|hello|hey|good morning|good night)\b", text):
            return {"intent": "greeting", "sub": None}
        # math question-ish
        if re.search(r"\b(what is|how many|solve|calculate|add|subtract|multiply|divide)\b", text):
            return {"intent": "math", "sub": None}
        # default fallback = chat/ask
        return {"intent": "chat", "sub": None}

    def empathize(self, intent):
        # produce a short empathetic opener depending on profile and intent
        name = self.profile.get("name") or "friend"
        age = self.profile.get("age") or 7
        if intent == "comfort":
            return f"I'm here with you, {name}. It's okay to feel sad — do you want to tell me what happened?"
        if intent == "emergency":
            return f"If this is an emergency, please call a grown-up or emergency services right now. I'm worried about you, {name}."
        if intent == "greeting":
            return f"Hi {name}! 😊 What would you like to do — play a game, learn something, or ask me a question?"
        if intent == "game":
            return f"Yay! Let's play a game. What kind would you like — a guessing game or memory game?"
        if intent == "quiz":
            return f"Great — I have some fun quiz questions that will help you learn. Ready?"
        if intent == "math":
            return f"Let's solve it together! Tell me the math problem and I'll help step by step."
        return f"Okay {name}, I'll try to help. Tell me more!"

    def safeguard(self, text):
        # basic filter of dangerous words; in real product add robust moderation + parental escalation
        blocked = ["suicid", "kill", "weapon", "gun", "bomb", "drugs"]
        for b in blocked:
            if b in text:
                return False, "I can't help with that. If you are in danger, please contact a trusted adult or emergency services."
        return True, None

    def support(self, intent, text):
        # Decide response + action
        if intent == "greeting":
            return {"type":"message", "text": self.empathize(intent)}
        if intent == "comfort":
            return {"type":"message", "text": self.empathize(intent)}
        if intent == "emergency":
            return {"type":"message", "text": self.empathize(intent)}
        if intent == "game":
            # ask client to pick; front-end provides choices
            return {"type":"choose_game", "text": self.empathize(intent)}
        if intent == "quiz":
            return {"type":"start_quiz", "text": self.empathize(intent)}
        if intent == "math":
            # try to evaluate a simple math using safe eval
            expr = re.sub(r"[^0-9\.\+\-\*\/\(\) ]", "", text)
            try:
                # very small sandboxed eval using Python's eval with allowed chars only
                result = eval(expr, {"__builtins__": {}})
                return {"type":"message", "text": f"I think the answer is: {result}. Want to see how I got it?"}
            except Exception:
                return {"type":"message", "text": "I couldn't parse that math problem — can you rewrite it like: 2+3 or (5*4)/2 ?"}
        # fallback chat
        return {"type":"message", "text": "That's interesting! Tell me a bit more or choose 'quiz' or 'game' from the buttons."}

    def handle(self, text):
        text_clean = self.listen(text)
        ok, reason = self.safeguard(text_clean)
        if not ok:
            return {"safe": False, "reply": reason, "action": "blocked"}
        intent_info = self.interpret(text_clean)
        action = self.support(intent_info["intent"], text_clean)
        return {"safe": True, "intent": intent_info["intent"], "reply": action}

# ========== Simple quizzes and games data ==========
SAMPLE_QUIZZES = [
    {"id":1, "q":"What color do you get when you mix red and blue?", "options":["Green","Purple","Orange"], "answer":1, "explain":"Red + Blue = Purple."},
    {"id":2, "q":"How many legs does a spider have?", "options":["6","8","10"], "answer":1, "explain":"Spiders have 8 legs."},
]

# memory game simplified: pairs of emojis
MEMORY_PAIRS = ["🐶","🐱","🐸","🐵"]  # duplicated to make pairs in frontend

# ========== Helpers ==========
def get_profile():
    profile = session.get("profile")
    if not profile:
        # default demo profile
        profile = {"name":"Buddy", "age":7, "parental_mode":True, "history":[]}
        session["profile"] = profile
    return profile

def touch_session():
    session.permanent = True
    app.permanent_session_lifetime = timedelta(minutes=SESSION_TIMEOUT_MIN)

# ========== Routes and APIs ==========
INDEX_HTML = """
<!doctype html>
<html>
<head>
  <meta charset="utf-8">
  <title>LIESS Kid Assistant</title>
  <style>
    body { font-family: Arial, sans-serif; max-width:900px; margin: 20px auto; }
    .chat { border:1px solid #ddd; padding:10px; height:380px; overflow:auto; background:#fafafa; }
    .user { text-align:right; margin:6px; }
    .bot { text-align:left; margin:6px; }
    .controls { margin-top:10px; display:flex; gap:8px;}
    button { padding:8px 12px; border-radius:8px; border:1px solid #ccc; cursor:pointer; }
    input[type=text] { flex:1; padding:8px; border-radius:8px; border:1px solid #ccc; }
    .kid { font-weight:bold; color: #2a7; }
    .admin { color:#888; font-size:0.9em; }
    .card { display:inline-block; padding:10px; margin:6px; border:1px solid #ddd; border-radius:8px; background:#fff; }
  </style>
</head>
<body>
  <h1>LIESS — Child Assistant (demo)</h1>
  <div class="admin">Parental mode: {{ 'ON' if profile.parental_mode else 'OFF' }} • Name: {{ profile.name }} • Age: {{ profile.age }}</div>
  <div id="chat" class="chat"></div>

  <div class="controls">
    <input id="msg" type="text" placeholder="Say something (e.g., 'Let's play', 'quiz', 'I'm sad', '2+3')" />
    <button onclick="send()">Send</button>
    <button onclick="startQuiz()">Start Quiz</button>
    <button onclick="startGame('guess')">Guessing Game</button>
    <button onclick="startGame('memory')">Memory Game</button>
  </div>

<script>
const chat = document.getElementById('chat');
function addMsg(who, text){
  const el = document.createElement('div');
  el.className = who === 'user' ? 'user' : 'bot';
  el.innerHTML = `<div class="card"><strong>${who==='user'?'You':'Assistant'}</strong><div>${text}</div></div>`;
  chat.appendChild(el);
  chat.scrollTop = chat.scrollHeight;
}

async function send(){
  const msg = document.getElementById('msg').value;
  if(!msg) return;
  addMsg('user', msg);
  document.getElementById('msg').value = '';
  const res = await fetch('/api/chat', {method:'POST', headers:{'Content-Type':'application/json'}, body: JSON.stringify({text:msg})});
  const j = await res.json();
  handleAssistantResponse(j);
}

function handleAssistantResponse(payload){
  if(!payload.safe){
    addMsg('assistant', payload.reply);
    return;
  }
  const action = payload.reply;
  if(action.type === 'message'){
    addMsg('assistant', action.text);
  } else if(action.type === 'choose_game'){
    addMsg('assistant', action.text + "<br><button onclick=\"startGame('guess')\">Guessing</button> <button onclick=\"startGame('memory')\">Memory</button>");
  } else if(action.type === 'start_quiz'){
    addMsg('assistant', action.text + " <button onclick='startQuiz()'>Yes!</button>");
  }
}

async function startQuiz(){
  const res = await fetch('/api/quiz/start', {method:'POST'});
  const j = await res.json();
  // show first question
  showQuizQuestion(j);
}

function showQuizQuestion(data){
  if(data.finished){
    addMsg('assistant', "Quiz finished! Score: " + data.score + "/" + data.total);
    return;
  }
  let html = `<div><strong>Q:</strong> ${data.q.q} <br/>`;
  data.q.options.forEach((opt, idx)=>{
    html += `<button onclick="answerQuiz(${data.q.id}, ${idx})">${opt}</button> `;
  });
  html += `</div>`;
  addMsg('assistant', html);
}

async function answerQuiz(qid, choice){
  const res = await fetch('/api/quiz/answer', {method:'POST', headers:{'Content-Type':'application/json'}, body: JSON.stringify({qid:qid, choice:choice})});
  const j = await res.json();
  if(j.correct){
    addMsg('assistant', "✅ Correct! " + (j.explain||""));
  } else {
    addMsg('assistant', "❌ Not quite. " + (j.explain||""));
  }
  if(j.next){
    showQuizQuestion(j.next);
  } else {
    addMsg('assistant', "Quiz over. Your score: " + j.score + "/" + j.total);
  }
}

async function startGame(kind){
  const res = await fetch('/api/game/start', {method:'POST', headers:{'Content-Type':'application/json'}, body: JSON.stringify({kind:kind})});
  const j = await res.json();
  if(j.kind === 'guess'){
    addMsg('assistant', `I picked a number between 1 and ${j.max}. Try to guess! <input id="gnum" type="number" min="1" max="${j.max}"> <button onclick="guess()">Guess</button>`);
    sessionStorage.setItem('guess_id', j.game_id);
  } else if(j.kind === 'memory'){
    // show cards (simplified)
    let html = "Memory cards: click to reveal.<br>";
    j.cards.forEach((c, idx)=>{
      html += `<button onclick="reveal(${idx})" id="card-${idx}">❓</button> `;
    });
    addMsg('assistant', html);
    sessionStorage.setItem('memory_state', JSON.stringify({cards:j.cards, revealed:[]}));
  }
}

async function guess(){
  const val = Number(document.getElementById('gnum').value);
  const game_id = sessionStorage.getItem('guess_id');
  const res = await fetch('/api/game/guess', {method:'POST', headers:{'Content-Type':'application/json'}, body: JSON.stringify({game_id:game_id, guess:val})});
  const j = await res.json();
  addMsg('assistant', j.message);
  if(j.finished){
    sessionStorage.removeItem('guess_id');
  }
}

function reveal(i){
  const st = JSON.parse(sessionStorage.getItem('memory_state'));
  if(!st) return;
  const cards = st.cards;
  // reveal locally then ask server to check match
  document.getElementById('card-'+i).innerText = cards[i];
  st.revealed.push(i);
  if(st.revealed.length === 2){
    // check match
    fetch('/api/game/memory_check', {method:'POST', headers:{'Content-Type':'application/json'}, body: JSON.stringify({revealed:st.revealed, cards:cards})})
      .then(r=>r.json()).then(j=>{
        addMsg('assistant', j.message);
        if(j.match){
          // keep shown
        } else {
          // flip back after short delay
          setTimeout(()=> {
            st.revealed.forEach(idx => { document.getElementById('card-'+idx).innerText = '❓'; });
          }, 800);
        }
        st.revealed = [];
        sessionStorage.setItem('memory_state', JSON.stringify(st));
      });
  } else {
    sessionStorage.setItem('memory_state', JSON.stringify(st));
  }
}
</script>
</body>
</html>
"""

@app.route('/')
def index():
    touch_session()
    profile = get_profile()
    return render_template_string(INDEX_HTML, profile=type('P', (), profile))

@app.route('/api/chat', methods=['POST'])
def api_chat():
    touch_session()
    data = request.get_json() or {}
    text = data.get('text','')
    profile = get_profile()
    assistant = LiessAssistant(profile)
    out = assistant.handle(text)
    # store history
    profile['history'].append({"time":datetime.utcnow().isoformat(), "input":text, "out": out})
    session['profile'] = profile
    return jsonify(out)

# ===== QUIZ APIS =====
@app.route('/api/quiz/start', methods=['POST'])
def quiz_start():
    touch_session()
    session['quiz_index'] = 0
    session['quiz_score'] = 0
    # shuffle copy
    session['quiz_list'] = SAMPLE_QUIZZES.copy()
    random.shuffle(session['quiz_list'])
    return _quiz_next()

@app.route('/api/quiz/answer', methods=['POST'])
def quiz_answer():
    touch_session()
    data = request.get_json() or {}
    qid = data.get('qid')
    choice = int(data.get('choice', -1))
    qlist = session.get('quiz_list', SAMPLE_QUIZZES)
    idx = session.get('quiz_index', 0)
    # find current
    if idx >= len(qlist):
        return jsonify({"finished":True, "score": session.get('quiz_score',0), "total": len(qlist)})
    q = qlist[idx]
    correct = (choice == q['answer'])
    if correct:
        session['quiz_score'] = session.get('quiz_score',0) + 1
    session['quiz_index'] = idx + 1
    # prepare next
    next_payload = _quiz_next()  # returns a Flask response object; extract data
    # build response
    next_data = next_payload.get_json()
    resp = {"correct": correct, "explain": q.get('explain',''), "score": session.get('quiz_score',0), "total": len(qlist)}
    if not next_data.get('finished'):
        resp['next'] = next_data
    else:
        resp['next'] = None
        resp['finished'] = True
    return jsonify(resp)

def _quiz_next():
    qlist = session.get('quiz_list', SAMPLE_QUIZZES)
    idx = session.get('quiz_index', 0)
    if idx >= len(qlist):
        return jsonify({"finished": True, "score": session.get('quiz_score',0), "total": len(qlist)})
    q = qlist[idx]
    return jsonify({"finished": False, "q": {"id": q['id'], "q": q['q'], "options": q['options']}})

# ===== GAMES =====
@app.route('/api/game/start', methods=['POST'])
def game_start():
    touch_session()
    data = request.get_json() or {}
    kind = data.get('kind','guess')
    if kind == 'guess':
        maxn = 10
        target = random.randint(1, maxn)
        game_id = str(random.randint(100000,999999))
        session['guess_game'] = {"id": game_id, "target": target, "tries": 0, "max": maxn}
        return jsonify({"kind":"guess", "game_id":game_id, "max": maxn})
    elif kind == 'memory':
        # build shuffled cards
        cards = MEMORY_PAIRS * 2
        random.shuffle(cards)
        # do not store full answer on client in prod; for demo we will return cards (the front) but keep checks server side naive
        session['memory_cards'] = cards
        session['memory_found'] = []
        gid = str(random.randint(100000,999999))
        session['memory_id'] = gid
        return jsonify({"kind":"memory", "game_id":gid, "cards": cards})
    else:
        return jsonify({"error":"unknown game"}), 400

@app.route('/api/game/guess', methods=['POST'])
def game_guess():
    touch_session()
    data = request.get_json() or {}
    game_id = data.get('game_id')
    guess = int(data.get('guess', -1))
    g = session.get('guess_game')
    if not g or g.get('id') != game_id:
        return jsonify({"message":"No active guessing game found.", "finished": True})
    g['tries'] += 1
    if guess == g['target']:
        msg = f"Great! You guessed it in {g['tries']} tries. I picked {g['target']}."
        session.pop('guess_game', None)
        return jsonify({"message":msg, "finished": True})
    elif guess < g['target']:
        return jsonify({"message":"Too low — try a bigger number!", "finished": False})
    else:
        return jsonify({"message":"Too high — try a smaller number!", "finished": False})

@app.route('/api/game/memory_check', methods=['POST'])
def memory_check():
    touch_session()
    data = request.get_json() or {}
    revealed = data.get('revealed', [])
    cards = data.get('cards')
    if not cards:
        cards = session.get('memory_cards', [])
    if len(revealed) != 2:
        return jsonify({"match": False, "message":"Pick two cards."})
    i,j = revealed
    match = (cards[i] == cards[j])
    if match:
        # mark found
        found = session.get('memory_found', [])
        found.append(cards[i])
        session['memory_found'] = found
        # finished?
        all_pairs = len(cards)//2
        if len(found) >= all_pairs:
            return jsonify({"match": True, "message":"You found all pairs! 🎉"})
        return jsonify({"match": True, "message":"Nice! That's a match."})
    else:
        return jsonify({"match": False, "message":"Not a match — try again!"})

# ===== Simple admin endpoints to set profile (for testing) =====
@app.route('/set_profile', methods=['POST'])
def set_profile():
    touch_session()
    data = request.form or {}
    profile = get_profile()
    profile['name'] = data.get('name', profile['name'])
    try:
        profile['age'] = int(data.get('age', profile['age']))
    except:
        pass
    pm = data.get('parental_mode')
    if pm is not None:
        profile['parental_mode'] = pm.lower() in ('1','true','yes','on')
    session['profile'] = profile
    return redirect(url_for('index'))

# ===== run =====
if __name__ == "__main__":
    print("Starting LIESS demo assistant on http://127.0.0.1:5000")
    app.run(debug=True)
