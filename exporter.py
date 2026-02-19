import os
import requests
import urllib3
from http.server import HTTPServer, BaseHTTPRequestHandler

urllib3.disable_warnings()

PVE_HOST = os.environ["PVE_HOST"]
PVE_USER = os.environ["PVE_USER"]
PVE_PASSWORD = os.environ["PVE_PASSWORD"]

def get_session():
    session = requests.Session()
    resp = session.post(
        f"https://{PVE_HOST}:8006/api2/json/access/ticket",
        data={"username": PVE_USER, "password": PVE_PASSWORD},
        verify=False
    )
    data = resp.json()["data"]
    session.headers.update({"CSRFPreventionToken": data["CSRFPreventionToken"]})
    session.cookies.set("PVEAuthCookie", data["ticket"])
    return session

def get_metrics():
    session = get_session()
    nodes_resp = session.get(f"https://{PVE_HOST}:8006/api2/json/nodes", verify=False)
    lines = []
    lines.append("# HELP pve_cpu_wait_ratio CPU wait ratio per node")
    lines.append("# TYPE pve_cpu_wait_ratio gauge")
    for node in nodes_resp.json()["data"]:
        name = node["node"]
        status_resp = session.get(f"https://{PVE_HOST}:8006/api2/json/nodes/{name}/status", verify=False)
        wait = status_resp.json()["data"].get("wait", 0)
        lines.append(f'pve_cpu_wait_ratio{{node="{name}"}} {wait}')
    return "\n".join(lines)

class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == "/metrics":
            output = get_metrics()
            self.send_response(200)
            self.send_header("Content-Type", "text/plain")
            self.end_headers()
            self.wfile.write(output.encode())
        else:
            self.send_response(404)
            self.end_headers()

    def log_message(self, format, *args):
        pass

if __name__ == "__main__":
    HTTPServer(("", 9222), Handler).serve_forever()