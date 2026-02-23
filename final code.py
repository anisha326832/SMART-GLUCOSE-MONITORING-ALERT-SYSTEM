from http.server import BaseHTTPRequestHandler, HTTPServer
import urllib.parse
import datetime

# Global state (acts like React Context)
readings = []
reminders = []

def get_latest_reading():
    return readings[-1] if readings else None

class GlucoGuardHandler(BaseHTTPRequestHandler):

    def do_GET(self):
        page = self.path.strip("/")
        if page == "":
            page = "home"
        self.render_page(page)

    def do_POST(self):
        content_length = int(self.headers['Content-Length'])
        post_data = self.rfile.read(content_length)
        data = urllib.parse.parse_qs(post_data.decode())

        if self.path == "/add-reading":
            value = int(data["glucose"][0])
            status = "normal"
            if value < 70:
                status = "low"
            elif value > 250:
                status = "critical"

            readings.append({
                "value": value,
                "status": status,
                "time": datetime.datetime.now().strftime("%H:%M:%S")
            })

            if status == "critical":
                self.render_page("emergency")
            else:
                self.render_page("home")

        elif self.path == "/add-reminder":
            reminders.append(data["reminder"][0])
            self.render_page("reminders")

    def render_page(self, page):
        self.send_response(200)
        self.send_header("Content-type", "text/html")
        self.end_headers()

        latest = get_latest_reading()

        # Badge styling
        badge = ""
        if latest:
            color = {
                "normal": "#22c55e",
                "low": "#f59e0b",
                "critical": "#ef4444"
            }[latest["status"]]

            badge = f"""
            <span style="background:{color}20;color:{color};
            padding:4px 10px;border-radius:20px;font-size:12px;font-weight:bold;">
            {latest['value']} mg/dL
            </span>
            """

        html = f"""
        <html>
        <head>
        <title>GlucoGuard</title>
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <style>
        body {{
            margin:0;
            font-family:Arial;
            background:#f4f8fb;
        }}
        header {{
            display:flex;
            justify-content:space-between;
            align-items:center;
            padding:12px 20px;
            background:white;
            border-bottom:1px solid #ddd;
        }}
        main {{
            padding:20px;
            margin-bottom:80px;
        }}
        nav {{
            position:fixed;
            bottom:0;
            left:0;
            right:0;
            background:white;
            border-top:1px solid #ddd;
            display:flex;
            justify-content:space-around;
            padding:10px 0;
        }}
        nav a {{
            text-decoration:none;
            color:#555;
            font-size:12px;
        }}
        nav a.active {{
            color:#2563eb;
            font-weight:bold;
        }}
        button {{
            padding:8px 14px;
            background:#2563eb;
            color:white;
            border:none;
            border-radius:6px;
        }}
        .card {{
            background:white;
            padding:15px;
            border-radius:10px;
            box-shadow:0 4px 10px rgba(0,0,0,0.05);
            margin-bottom:15px;
        }}
        </style>
        </head>
        <body>

        <header>
            <h3>💙 GlucoGuard</h3>
            {badge}
        </header>

        <main>
        """

        # HOME TAB
        if page == "home":
            html += """
            <div class="card">
            <h4>Monitor Glucose</h4>
            <form method="POST" action="/add-reading">
            <input type="number" name="glucose" placeholder="Enter glucose level" required>
            <button type="submit">Check Level</button>
            </form>
            </div>
            """

        # EMERGENCY TAB
        elif page == "emergency":
            html += """
            <div class="card">
            <h4 style="color:red;">🚨 Emergency Alert</h4>
            <p>Call 108 immediately.</p>
            <p><a href="https://www.google.com/maps" target="_blank">Find Nearby Hospital</a></p>
            <p>Doctor Contact: +91-9876543210</p>
            </div>
            """

        # REMINDERS
        elif page == "reminders":
            html += """
            <div class="card">
            <h4>📅 Reminders</h4>
            <form method="POST" action="/add-reminder">
            <input type="text" name="reminder" placeholder="Add reminder">
            <button>Add</button>
            </form>
            <ul>
            """
            for r in reminders:
                html += f"<li>{r}</li>"
            html += "</ul></div>"

        # DIET
        elif page == "diet":
            html += "<div class='card'><h4>🥗 Diet Plan</h4>"
            if latest:
                if latest["status"] == "low":
                    html += "<p>Take fast carbs like juice.</p>"
                elif latest["status"] == "critical":
                    html += "<p>Reduce carbs. Drink water.</p>"
                else:
                    html += "<p>Maintain balanced diabetic diet.</p>"
            html += "</div>"

        # SCANNER
        elif page == "scanner":
            html += """
            <div class="card">
            <h4>🍎 Food Scanner</h4>
            <p>Enter food name manually (simulation).</p>
            </div>
            """

        # HISTORY
        elif page == "history":
            html += "<div class='card'><h4>📊 History</h4><ul>"
            for r in readings:
                html += f"<li>{r['time']} - {r['value']} mg/dL ({r['status']})</li>"
            html += "</ul></div>"

        html += "</main>"

        # Bottom Navigation
        tabs = ["home", "emergency", "reminders", "diet", "scanner", "history"]
        html += "<nav>"
        for t in tabs:
            active = "active" if t == page else ""
            html += f'<a href="/{t}" class="{active}">{t.capitalize()}</a>'
        html += "</nav>"

        html += "</body></html>"

        self.wfile.write(html.encode())


server = HTTPServer(("localhost", 8000), GlucoGuardHandler)
print("GlucoGuard running at http://localhost:8000")
server.serve_forever()
