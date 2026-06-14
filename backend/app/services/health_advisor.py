def get_aqi_category(aqi: float) -> str:
    if aqi <= 50:   return "Good"
    if aqi <= 100:  return "Moderate"
    if aqi <= 150:  return "Unhealthy for Sensitive Groups"
    if aqi <= 200:  return "Unhealthy"
    if aqi <= 300:  return "Very Unhealthy"
    return "Hazardous"

def get_health_advisory(aqi: float) -> dict:
    category = get_aqi_category(aqi)
    advisories = {
        "Good": {
            "message": "Air quality is good. Enjoy outdoor activities.",
            "color": "#00e400",
            "precautions": [],
        },
        "Moderate": {
            "message": "Air quality is acceptable. Unusually sensitive people should consider reducing prolonged outdoor exertion.",
            "color": "#ffff00",
            "precautions": ["Sensitive individuals limit prolonged outdoor activity"],
        },
        "Unhealthy for Sensitive Groups": {
            "message": "Sensitive groups (children, elderly, asthma patients) should reduce outdoor activity.",
            "color": "#ff7e00",
            "precautions": ["Wear a mask outdoors", "Limit outdoor exercise", "Keep windows closed"],
        },
        "Unhealthy": {
            "message": "Everyone may begin to experience health effects. Sensitive groups at serious risk.",
            "color": "#ff0000",
            "precautions": ["Avoid outdoor activity", "Wear N95 mask", "Use air purifier indoors", "Keep windows shut"],
        },
        "Very Unhealthy": {
            "message": "Health alert: everyone may experience serious health effects.",
            "color": "#8f3f97",
            "precautions": ["Stay indoors", "Wear N95 if going out", "Run air purifier", "Avoid all strenuous outdoor activity"],
        },
        "Hazardous": {
            "message": "Emergency conditions. Entire population likely to be affected.",
            "color": "#7e0023",
            "precautions": ["Do NOT go outside", "Seal windows and doors", "Call doctor if experiencing symptoms", "N95 mandatory if must go out"],
        },
    }
    return {"category": category, **advisories[category]}