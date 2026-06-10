from flask import Flask, jsonify, request, render_template
from flask_cors import CORS

app = Flask(__name__)
CORS(app)

# État initial du jeu de Songo
game_state = {
    "board": [7] * 14,
    "scores": [0, 0],
    "tour": 0,
    "message": "Le Joueur 1 commence !"
}

# CETTE ROUTE VA ENVOYER LE JEU DANS TON NAVIGATEUR
@app.route('/')
def home():
    return render_template('index.html')

@app.route('/api/state', methods=['GET'])
def get_state():
    return jsonify(game_state)

@app.route('/api/play', methods=['POST'])
def play():
    data = request.json
    pit = int(data.get('pit'))
    player = int(data.get('player'))
    
    if player != game_state["tour"]:
        return jsonify({"error": "Ce n'est pas votre tour !"}), 400
        
    board = game_state["board"]
    seeds = board[pit]
    
    if seeds == 0:
        return jsonify({"error": "La case est vide !"}), 400

    board[pit] = 0
    current = pit
    while seeds > 0:
        current = (current + 1) % 14
        if current == pit:
            current = (current + 1) % 14
        board[current] += 1
        seeds -= 1

    captured = 0
    while True:
        in_adversary_camp = (game_state["tour"] == 0 and 7 <= current <= 13) or \
                             (game_state["tour"] == 1 and 0 <= current <= 6)
                             
        if in_adversary_camp and (board[current] in [2, 3, 4]):
            captured += board[current]
            board[current] = 0
            current = (current - 1 + 14) % 14
        else:
            break

    game_state["scores"][game_state["tour"]] += captured
    game_state["tour"] = 1 - game_state["tour"]
    game_state["message"] = f"Au tour du Joueur {game_state['tour'] + 1}"
    
    return jsonify(game_state)

@app.route('/api/reset', methods=['POST'])
def reset():
    global game_state
    game_state = {
        "board": [7] * 14,
        "scores": [0, 0],
        "tour": 0,
        "message": "Partie réinitialisée. Joueur 1 commence !"
    }
    return jsonify(game_state)

if __name__ == '__main__':
    app.run(port=5000, debug=True)