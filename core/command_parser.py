def parse_command(text):
    text = text.lower()
    if "cek" in text and ("device" in text or "server" in text):
        return "ping"
    elif "semua" in text:
        return "ping_all"
    elif "monitor" in text:
        return "monitor"
    else:
        return None
