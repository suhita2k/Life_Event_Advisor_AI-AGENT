from flask import Blueprint, render_template, request, jsonify
from flask_login import login_required, current_user
from models.models import db, ChatHistory, FinancialProfile
from utils.ai_helper import get_ai_response, build_chat_prompt
import traceback

chatbot_bp = Blueprint('chatbot', __name__)


@chatbot_bp.route('/chatbot')
@login_required
def chatbot_page():
    print("[CHATBOT] Page loaded for user: " + current_user.username)
    chats = ChatHistory.query.filter_by(
        user_id=current_user.id
    ).order_by(ChatHistory.created_at.asc()).limit(50).all()
    print("[CHATBOT] Found " + str(len(chats)) + " previous chats")
    return render_template('chatbot.html', chats=chats)


@chatbot_bp.route('/api/chat', methods=['POST'])
@login_required
def api_chat():
    print("\n" + "="*50)
    print("[API/CHAT] Request received!")
    print("[API/CHAT] User: " + current_user.username)
    print("[API/CHAT] Method: " + request.method)
    print("[API/CHAT] Content-Type: " + str(request.content_type))

    try:
        # Get raw data first for debugging
        raw_data = request.get_data(as_text=True)
        print("[API/CHAT] Raw body: " + raw_data[:300])

        # Parse JSON
        data = request.get_json(force=True, silent=True)
        if not data:
            print("[API/CHAT] ERROR: Failed to parse JSON")
            return jsonify({
                'response': 'Error: Could not read your message. Please try again.',
                'timestamp': ''
            }), 400

        user_message = str(data.get('message', '')).strip()
        print("[API/CHAT] Message: " + user_message)

        if not user_message:
            print("[API/CHAT] ERROR: Empty message")
            return jsonify({
                'response': 'Please type a message first.',
                'timestamp': ''
            }), 400

        # Get financial context
        profile = FinancialProfile.query.filter_by(user_id=current_user.id).first()
        financial_context = None
        if profile and profile.monthly_income and float(profile.monthly_income) > 0:
            financial_context = {
                'income': profile.monthly_income,
                'expenses': profile.monthly_expenses,
                'savings': profile.current_savings,
                'loans': profile.existing_loans
            }
            print("[API/CHAT] Financial context: " + str(financial_context))
        else:
            print("[API/CHAT] No financial profile set")

        # Build prompt
        prompt = build_chat_prompt(current_user.username, user_message, financial_context)
        print("[API/CHAT] Prompt built (" + str(len(prompt)) + " chars)")

        # Call AI
        print("[API/CHAT] Calling get_ai_response...")
        ai_response = get_ai_response(prompt)
        print("[API/CHAT] Got response (" + str(len(ai_response)) + " chars)")
        print("[API/CHAT] Response preview: " + ai_response[:150])

        # Save to database
        chat_record = ChatHistory(
            user_id=current_user.id,
            user_message=user_message,
            ai_response=ai_response
        )
        db.session.add(chat_record)
        db.session.commit()
        print("[API/CHAT] Saved to database, ID: " + str(chat_record.id))

        timestamp = chat_record.created_at.strftime('%I:%M %p')

        print("[API/CHAT] SUCCESS - Returning response")
        print("="*50 + "\n")

        return jsonify({
            'response': ai_response,
            'timestamp': timestamp
        }), 200

    except Exception as e:
        print("[API/CHAT] CRITICAL ERROR!")
        print("[API/CHAT] " + str(e))
        traceback.print_exc()
        return jsonify({
            'response': 'Server error: ' + str(e),
            'timestamp': ''
        }), 500


@chatbot_bp.route('/api/chat/clear', methods=['POST'])
@login_required
def clear_chat():
    try:
        count = ChatHistory.query.filter_by(user_id=current_user.id).delete()
        db.session.commit()
        print("[CHATBOT] Cleared " + str(count) + " chats")
        return jsonify({'status': 'cleared'})
    except Exception as e:
        print("[CHATBOT] Clear error: " + str(e))
        return jsonify({'error': str(e)}), 500