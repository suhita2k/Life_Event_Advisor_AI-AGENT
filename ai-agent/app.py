from flask import Flask, jsonify, request
from config import Config
from models.models import db, login_manager
from routes.auth import auth_bp
from routes.dashboard import dashboard_bp
from routes.events import events_bp
import os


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

    # ---- Chat routes directly in app ----
    from flask_login import login_required, current_user
    from models.models import ChatHistory, FinancialProfile
    from utils.ai_helper import get_ai_response, build_chat_prompt

    @app.route('/chatbot')
    @login_required
    def chatbot_page():
        chats = ChatHistory.query.filter_by(
            user_id=current_user.id
        ).order_by(ChatHistory.created_at.asc()).limit(50).all()
        from flask import render_template
        return render_template('chatbot.html', chats=chats)

    @app.route('/api/chat', methods=['POST'])
    @login_required
    def api_chat():
        try:
            data = request.get_json(force=True, silent=True)
            if not data:
                return jsonify({'response': 'No data received.', 'timestamp': ''})

            message = str(data.get('message', '')).strip()
            if not message:
                return jsonify({'response': 'Empty message.', 'timestamp': ''})

            profile = FinancialProfile.query.filter_by(user_id=current_user.id).first()
            fin = None
            if profile and profile.monthly_income:
                fin = {
                    'income': profile.monthly_income,
                    'expenses': profile.monthly_expenses,
                    'savings': profile.current_savings,
                    'loans': profile.existing_loans
                }

            prompt = build_chat_prompt(current_user.username, message, fin)
            ai_text = get_ai_response(prompt)

            chat = ChatHistory(
                user_id=current_user.id,
                user_message=message,
                ai_response=ai_text
            )
            db.session.add(chat)
            db.session.commit()

            return jsonify({
                'response': ai_text,
                'timestamp': chat.created_at.strftime('%I:%M %p')
            })

        except Exception as e:
            return jsonify({'response': 'Error: ' + str(e), 'timestamp': ''})

    @app.route('/api/chat/clear', methods=['POST'])
    @login_required
    def clear_chat():
        ChatHistory.query.filter_by(user_id=current_user.id).delete()
        db.session.commit()
        return jsonify({'status': 'ok'})

    @app.route('/test-ai')
    def test_ai():
        try:
            result = get_ai_response("Say hello in one sentence")
            return "<h1 style='color:green'>AI WORKING</h1><p>" + result + "</p>"
        except Exception as e:
            return "<h1 style='color:red'>AI ERROR</h1><p>" + str(e) + "</p>"

    return app


# This line is needed for Render's gunicorn
app = create_app()

if __name__ == '__main__':
    app.run(debug=True, port=5000)
