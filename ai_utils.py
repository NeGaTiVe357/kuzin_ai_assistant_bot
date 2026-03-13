from config import client
from memory import ensure_user_history, remember_message, get_user_key, user_histories
from safety import detect_medical_risk, get_safe_medical_response
from logger_utils import write_log


def get_ai_response(user_id: int, user_message: str) -> str:
    risk_type = detect_medical_risk(user_message)

    if risk_type is not None:
        write_log("SAFETY_TRIGGER", user_id, f"risk_type={risk_type}; text={user_message}")
        return get_safe_medical_response(risk_type)

    ensure_user_history(user_id)
    remember_message(user_id, "user", user_message)

    user_key = get_user_key(user_id)

    completion = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=user_histories[user_key],
        temperature=0.5,
        max_completion_tokens=900
    )

    assistant_reply = completion.choices[0].message.content
    remember_message(user_id, "assistant", assistant_reply)

    write_log("AI_RESPONSE", user_id, f"text={user_message[:120]}")
    return assistant_reply