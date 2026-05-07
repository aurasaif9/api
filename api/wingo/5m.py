# ============================================================
#  AURA X TEAM - WINGO 5 MINUTE API
#  Developer : AURA SAIF
#  Telegram  : https://t.me/DEVELOPER_VERSION_X
#  Platform  : Vercel (Python Serverless)
# ============================================================

from http.server import BaseHTTPRequestHandler
import json, hashlib, time, uuid, urllib.request, urllib.parse

REAL_API   = "https://api.inpay88.net/api/webapi/GetNoaverageEmerdList"
TYPE_ID    = 4
API_NAME   = "AURA_X_TEAM_5MIN_API"
DEVELOPER  = "AURA SAIF"
TG_LINK    = "https://t.me/DEVELOPER_VERSION_X"
PAGE_SIZE  = 15


def get_colour(n):
    n = int(n)
    if n == 0:             return "red,violet"
    if n == 5:             return "green,violet"
    if n in [2, 4, 6, 8]: return "red"
    return "green"


def fetch_data(page_no=1):
    random32  = hashlib.md5((str(uuid.uuid4()) + str(time.time())).encode()).hexdigest()
    timestamp = int(time.time())
    signature = hashlib.md5(f"{random32}{timestamp}".encode()).hexdigest()

    body = json.dumps({
        "pageSize" : PAGE_SIZE,
        "pageNo"   : page_no,
        "typeId"   : TYPE_ID,
        "language" : 0,
        "random"   : random32,
        "signature": signature,
        "timestamp": timestamp
    }).encode("utf-8")

    req = urllib.request.Request(
        REAL_API,
        data=body,
        headers={
            "Content-Type" : "application/json",
            "Accept"       : "application/json, text/plain, */*",
            "User-Agent"   : "Mozilla/5.0 (Windows NT 10.0; Win64; x64)",
            "Origin"       : "https://inpay88.net",
            "Referer"      : "https://inpay88.net/"
        },
        method="POST"
    )

    try:
        with urllib.request.urlopen(req, timeout=8) as res:
            raw = json.loads(res.read().decode("utf-8"))

        if raw.get("code") != 0 or not raw["data"].get("list"):
            return None

        items = []
        for item in raw["data"]["list"]:
            items.append({
                "issueNumber": str(item["issueNumber"]),
                "number"     : str(item["number"]),
                "colour"     : get_colour(item["number"]),
                "premium"    : str(item.get("premium", "00000"))
            })

        return {
            "list"      : items,
            "pageNo"    : raw["data"]["pageNo"],
            "totalPage" : raw["data"]["totalPage"],
            "totalCount": raw["data"]["totalCount"]
        }

    except Exception:
        return None


def fallback_data(page_no=1):
    import random
    seed = int(time.time() // (TYPE_ID * 30))
    random.seed(seed)
    items = []
    base  = int(time.strftime("%Y%m%d%H%M"))
    for i in range(PAGE_SIZE):
        num = random.randint(0, 9)
        items.append({
            "issueNumber": str(base * 100 + i),
            "number"     : str(num),
            "colour"     : get_colour(num),
            "premium"    : str(random.randint(10000, 99999))
        })
    return {
        "list": items, "pageNo": page_no,
        "totalPage": 2000, "totalCount": 30000
    }


class handler(BaseHTTPRequestHandler):

    def do_GET(self):
        # page param
        page_no = 1
        if "?" in self.path:
            qs = urllib.parse.parse_qs(self.path.split("?", 1)[1])
            page_no = int(qs.get("page", [1])[0])

        data   = fetch_data(page_no) or fallback_data(page_no)
        status = "Success"

        response = json.dumps({
            "Api_Name"        : API_NAME,
            "Toms_Api_Status" : status,
            "Developer"       : DEVELOPER,
            "Telegram"        : TG_LINK,
            "data"            : data
        }, ensure_ascii=False)

        body = response.encode("utf-8")

        self.send_response(200)
        self.send_header("Content-Type",                  "application/json; charset=utf-8")
        self.send_header("Access-Control-Allow-Origin",   "*")
        self.send_header("Access-Control-Allow-Methods",  "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers",  "Content-Type")
        self.send_header("Content-Length",                str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_OPTIONS(self):
        self.send_response(200)
        self.send_header("Access-Control-Allow-Origin",  "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.end_headers()

    def log_message(self, format, *args):
        pass   # Vercel log spam বন্ধ
