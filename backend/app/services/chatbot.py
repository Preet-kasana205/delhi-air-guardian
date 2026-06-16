"""
Rule-based intent detection + template responses, grounded in live AQI data.
"""
import re
from sqlalchemy.orm import Session
from app.models.aqi import AQIReading
from app.services.health_advisor import get_health_advisory

# Keyword patterns for intent detection
INTENT_PATTERNS = {
    "ACTIVITY_CHECK": [
        r"\b(run|jog|walk|exercise|outdoor|outside|play|sport)\b",
    ],
    "DANGER_CHECK": [
        r"\b(dangerous|safe|bad|hazardous|severe|harmful)\b",
    ],
    "CHILDREN_ADVICE": [
        r"\b(child|children|kid|kids|baby|infant)\b",
    ],
    "ELDERLY_ADVICE": [
        r"\b(elderly|senior|old age|grandparent)\b",
    ],
    "CURRENT_AQI": [
        r"\b(aqi|air quality|pollution level|how.?s the air)\b",
    ],
    "MASK_ADVICE": [
        r"\b(mask|n95|wear)\b",
    ],
}


def detect_intent(message: str) -> str:
    message = message.lower()
    for intent, patterns in INTENT_PATTERNS.items():
        for pattern in patterns:
            if re.search(pattern, message):
                return intent
    return "GENERAL"


def get_latest_reading(db: Session, station_id: str):
    return (
        db.query(AQIReading)
        .filter(AQIReading.station_id == station_id)
        .order_by(AQIReading.recorded_at.desc())
        .first()
    )


def generate_response(db: Session, message: str, station_id: str) -> dict:
    intent = detect_intent(message)
    reading = get_latest_reading(db, station_id)

    if not reading:
        return {
            "reply": "I don't have current AQI data for this station yet. Please try again shortly.",
            "intent": intent,
            "aqi_value": None,
            "category": None,
        }

    aqi = reading.aqi_value
    advisory = get_health_advisory(aqi)
    category = advisory["category"]

    # Generate reply based on intent
    if intent == "ACTIVITY_CHECK":
        if aqi <= 100:
            reply = f"Yes, it's a reasonable time to be outdoors. Current AQI is {aqi:.0f} ({category}). {advisory['message']}"
        elif aqi <= 200:
            reply = f"You can go out, but with caution. Current AQI is {aqi:.0f} ({category}). {advisory['message']} Consider lighter activity instead of intense exercise."
        else:
            reply = f"It's best to avoid outdoor activity right now. Current AQI is {aqi:.0f} ({category}). {advisory['message']}"

    elif intent == "DANGER_CHECK":
        if aqi <= 100:
            reply = f"No, today's air quality is not dangerous. AQI is {aqi:.0f} ({category}). {advisory['message']}"
        elif aqi <= 200:
            reply = f"It's moderately concerning. AQI is {aqi:.0f} ({category}). {advisory['message']}"
        else:
            reply = f"Yes, today's air quality is at dangerous levels. AQI is {aqi:.0f} ({category}). {advisory['message']}"

    elif intent == "CHILDREN_ADVICE":
        if aqi <= 100:
            reply = f"AQI is {aqi:.0f} ({category}) — generally fine for children, but watch for any signs of irritation in sensitive kids."
        else:
            reply = (
                f"AQI is {aqi:.0f} ({category}). Children should "
                + ("limit outdoor playtime and avoid strenuous activity." if aqi <= 200
                   else "stay indoors as much as possible. If they must go out, use a well-fitted mask.")
            )

    elif intent == "ELDERLY_ADVICE":
        if aqi <= 100:
            reply = f"AQI is {aqi:.0f} ({category}) — generally safe, but elderly individuals with respiratory issues should still monitor symptoms."
        else:
            reply = (
                f"AQI is {aqi:.0f} ({category}). Elderly individuals should "
                + ("reduce time outdoors and avoid exertion." if aqi <= 200
                   else "stay indoors, keep windows closed, and use an air purifier if available.")
            )

    elif intent == "MASK_ADVICE":
        if aqi <= 100:
            reply = f"Not necessary right now. AQI is {aqi:.0f} ({category})."
        elif aqi <= 200:
            reply = f"A mask is recommended for sensitive individuals. AQI is {aqi:.0f} ({category})."
        else:
            reply = f"Yes, wear an N95 mask if going outdoors. AQI is {aqi:.0f} ({category}). {advisory['message']}"

    elif intent == "CURRENT_AQI":
        reply = f"Current AQI is {aqi:.0f} ({category}). {advisory['message']}"

    else:  # GENERAL
        reply = (
            f"Current AQI is {aqi:.0f} ({category}). {advisory['message']} "
            "You can ask me things like 'Can I go for a run today?' or 'Should children wear masks?'"
        )

    return {
        "reply": reply,
        "intent": intent,
        "aqi_value": aqi,
        "category": category,
    }