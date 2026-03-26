from flask import Flask, jsonify, request, session
from config import Config
from models.models import db, login_manager
from routes.auth import auth_bp
from routes.dashboard import dashboard_bp
from routes.events import events_bp

# We will NOT use the chatbot blueprint
# Instead we add chat routes directly to the app


def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    db.init_app(app)
    login_manager.init_app(app)

    app.register_blueprint(auth_bp)
    app.register_blueprint(dashboard_bp)
    app.register_blueprint(events_bp)

    with app.app_context():
        db.create_all()

    # ============================================
    # CHAT ROUTES DIRECTLY IN APP (NO BLUEPRINT)
    # This eliminates blueprint registration issues
    # ============================================

    from flask_login import login_required, current_user
    from models.models import ChatHistory, FinancialProfile
    from utils.ai_helper import get_ai_response, build_chat_prompt

    @app.route('/chatbot')
    @login_required
    def chatbot_page():
        print("[CHAT PAGE] Loading for user: " + current_user.username)
        chats = ChatHistory.query.filter_by(
            user_id=current_user.id
        ).order_by(ChatHistory.created_at.asc()).limit(50).all()
        from flask import render_template
        return render_template('chatbot.html', chats=chats)

    @app.route('/api/chat', methods=['POST'])
    @login_required
    def api_chat():
        print("\n" + "=" * 50)
        print("[API CHAT] HIT! Method: " + request.method)
        print("[API CHAT] User: " + current_user.username)

        try:
            raw = request.get_data(as_text=True)
            print("[API CHAT] Raw body: " + str(raw)[:300])

            data = request.get_json(force=True, silent=True)
            if not data:
                print("[API CHAT] JSON parse failed!")
                return jsonify({
                    'response': 'Could not read message.',
                    'timestamp': ''
                })

            message = str(data.get('message', '')).strip()
            print("[API CHAT] Message: " + message)

            if not message:
                return jsonify({
                    'response': 'Empty message.',
                    'timestamp': ''
                })

            # Get financial context
            profile = FinancialProfile.query.filter_by(
                user_id=current_user.id).first()
            fin = None
            if profile and profile.monthly_income:
                fin = {
                    'income': profile.monthly_income,
                    'expenses': profile.monthly_expenses,
                    'savings': profile.current_savings,
                    'loans': profile.existing_loans
                }

            prompt = build_chat_prompt(current_user.username, message, fin)
            print("[API CHAT] Getting AI response...")

            ai_text = get_ai_response(prompt)
            print("[API CHAT] AI responded: " + ai_text[:100])

            # Save
            chat = ChatHistory(
                user_id=current_user.id,
                user_message=message,
                ai_response=ai_text
            )
            db.session.add(chat)
            db.session.commit()

            ts = chat.created_at.strftime('%I:%M %p')
            print("[API CHAT] SUCCESS! Returning response.")
            print("=" * 50)

            return jsonify({
                'response': ai_text,
                'timestamp': ts
            })

        except Exception as e:
            print("[API CHAT] ERROR: " + str(e))
            import traceback
            traceback.print_exc()
            return jsonify({
                'response': 'Error: ' + str(e),
                'timestamp': ''
            })

    @app.route('/api/chat/clear', methods=['POST'])
    @login_required
    def clear_chat():
        ChatHistory.query.filter_by(user_id=current_user.id).delete()
        db.session.commit()
        return jsonify({'status': 'ok'})

    # Simple test route (no login needed)
    @app.route('/test-ai')
    def test_ai():
        try:
            result = get_ai_response("Say hello in one sentence")
            return "<h1 style='color:green'>AI WORKING</h1><p>" + result + "</p>"
        except Exception as e:
            return "<h1 style='color:red'>AI ERROR</h1><p>" + str(e) + "</p>"

    # Test chat without login (for debugging)
    @app.route('/test-chat-page')
    def test_chat_page():
        return '''<!DOCTYPE html>
<html>
<head><title>Chat Test</title></head>
<body style="font-family:Arial; max-width:600px; margin:40px auto; padding:20px;">
<h2>Direct Chat Test (No Login Required)</h2>
<p>Type a message and click Send. Check if you get a response.</p>
<input type="text" id="testMsg" value="How to save money?" style="width:70%; padding:10px; font-size:16px;">
<button onclick="testSend()" style="padding:10px 20px; font-size:16px; cursor:pointer;">Send</button>
<div id="testStatus" style="margin-top:10px; color:blue;"></div>
<div id="testResult" style="margin-top:20px; padding:20px; background:#f0f0f0; border-radius:8px; white-space:pre-wrap; display:none;"></div>
<script>
function testSend() {
    var msg = document.getElementById("testMsg").value;
    var status = document.getElementById("testStatus");
    var result = document.getElementById("testResult");
    status.textContent = "Sending request...";
    result.style.display = "none";

    var xhr = new XMLHttpRequest();
    xhr.open("POST", "/api/chat");
    xhr.setRequestHeader("Content-Type", "application/json");
    xhr.onload = function() {
        status.textContent = "Status: " + xhr.status;
        result.style.display = "block";
        result.textContent = "Status: " + xhr.status + "\\nResponse:\\n" + xhr.responseText;
    };
    xhr.onerror = function() {
        status.textContent = "Network Error!";
        result.style.display = "block";
        result.textContent = "Network error - could not connect";
    };
    xhr.send(JSON.stringify({message: msg}));
}
</script>
</body>
</html>'''

    print("[APP] All routes ready!")
    return app


if __name__ == '__main__':
    app = create_app()
    app.run(debug=True, port=5000)