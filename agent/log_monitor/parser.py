import re

FAILED_LOGIN_PATTERN = r"Failed password for (\w+) from ([\d.]+)"

def parse_log(line):
    match = re.search(FAILED_LOGIN_PATTERN, line)
    if match:
        user = match.group(1)
        ip = match.group(2)

        return {
            "user": user,
            "ip": ip,
            "status": "failed"
        }

    return None
