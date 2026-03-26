import os
import requests
from dotenv import load_dotenv

load_dotenv(override=True)

API_KEY = os.getenv('AI_API_KEY', '')
API_URL = os.getenv('AI_API_URL', 'https://api.groq.com/openai/v1/chat/completions')
MODEL_NAME = os.getenv('AI_MODEL_NAME', 'llama-3.1-8b-instant')

if API_KEY and len(API_KEY) > 10:
    print("[AI] Key loaded: " + API_KEY[:8] + "..." + API_KEY[-4:])
else:
    print("[AI] WARNING: No API key!")


def get_ai_response(prompt, system_prompt=None):
    if not API_KEY or len(API_KEY) < 10:
        return generate_fallback_response(prompt)

    if system_prompt is None:
        system_prompt = (
            "You are a friendly financial advisor called Life Event Advisor. "
            "Give practical financial advice in simple English. "
            "Be supportive. Use bullet points. Use Indian Rupee (Rs.). "
            "Keep answers concise but helpful."
        )

    headers = {
        "Authorization": "Bearer " + API_KEY,
        "Content-Type": "application/json"
    }
    body = {
        "model": MODEL_NAME,
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": prompt}
        ],
        "max_tokens": 1024,
        "temperature": 0.7
    }

    try:
        print("[AI] Calling API...")
        resp = requests.post(API_URL, headers=headers, json=body, timeout=30)
        print("[AI] Status: " + str(resp.status_code))

        if resp.status_code != 200:
            print("[AI] Error: " + resp.text[:200])
            return "AI Error (Status " + str(resp.status_code) + ")\n" + generate_fallback_response(prompt)

        data = resp.json()
        if "choices" in data and len(data["choices"]) > 0:
            result = data["choices"][0]["message"]["content"]
            print("[AI] OK! " + str(len(result)) + " chars")
            return result

        return generate_fallback_response(prompt)

    except Exception as e:
        print("[AI] Error: " + str(e))
        return generate_fallback_response(prompt)


def build_chat_prompt(user_name, question, financial_context=None):
    ctx = ""
    if financial_context:
        ctx = (
            "\nFinances: Income Rs." + str(financial_context.get('income', 0))
            + ", Expenses Rs." + str(financial_context.get('expenses', 0))
            + ", Savings Rs." + str(financial_context.get('savings', 0))
            + ", Loans Rs." + str(financial_context.get('loans', 0)) + "\n"
        )
    return "User: " + str(user_name) + ctx + "\nQuestion: " + str(question) + "\nGive helpful financial advice."


def build_analysis_prompt(user_name, event_type, event_name, data):
    return (
        "Analyze financial plan for " + str(user_name) + ":\n"
        "Event: " + str(event_name) + "\n"
        "Income: Rs." + str(data.get('monthly_income', 0)) + "\n"
        "Expenses: Rs." + str(data.get('monthly_expenses', 0)) + "\n"
        "Savings: Rs." + str(data.get('current_savings', 0)) + "\n"
        "Loans: Rs." + str(data.get('existing_loans', 0)) + "\n"
        "Target: Rs." + str(data.get('target_amount', 0)) + "\n"
        "Timeline: " + str(data.get('timeline_months', 0)) + " months\n"
        "Health Score: " + str(data.get('financial_health_score', 0)) + "/100\n"
        "Provide: Summary, Advice, Savings Strategy, Risk Warnings, Next Steps."
    )


def generate_fallback_response(prompt=""):
    p = prompt.lower() if prompt else ""
    if any(w in p for w in ['house', 'home', 'afford']):
        return "**Home Buying Tips**\n- EMI below 40% of income\n- Save 20% down payment\n- Build 6-month emergency fund\n- Compare loan rates"
    elif any(w in p for w in ['marriage', 'wedding']):
        return "**Marriage Tips**\n- Save 12-24 months early\n- Make detailed budget\n- Avoid wedding loans\n- Keep 10-15% buffer"
    elif any(w in p for w in ['child', 'baby']):
        return "**Child Planning**\n- Budget Rs.50K-2L for delivery\n- Plan extra Rs.10-20K/month\n- Get family insurance\n- Start education SIP"
    elif any(w in p for w in ['save', 'invest', 'money']):
        return "**Savings Tips**\n- Follow 50/30/20 rule\n- Start SIP even Rs.500/month\n- Emergency fund first\n- Options: PPF, Index Funds, NPS"
    else:
        return "**Financial Tips**\n- Track expenses\n- Save 20% of income\n- Build emergency fund\n- Avoid high-interest debt\n- Start SIP investing\n\nAsk about home, marriage, education, retirement!"