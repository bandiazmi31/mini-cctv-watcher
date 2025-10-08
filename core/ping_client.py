from ping3 import ping

def check_device_status(ip):
    try:
        response = ping(ip, timeout=1)
        if response is not None:
            return True, round(response * 1000, 2)  # ms
        else:
            return False, None
    except Exception:
        return False, None
