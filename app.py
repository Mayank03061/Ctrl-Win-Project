from flask import Flask, render_template, request, redirect
import auth_monitor
import joblib

app = Flask(__name__)

USERS = {
    "admin": "admin123",
    "user": "user123"
}

# Load the scaler
scaler = joblib.load("scaler.save")

# Example usage
sample = [[12, 250, 2,75]]
scaled_sample = scaler.transform(sample)
print(scaled_sample)


def get_client_ip(request):
    if request.headers.get("X-Forwarded-For"):
        # Can contain multiple IPs → take the first
        return request.headers.get("X-Forwarded-For").split(",")[0].strip()
    elif request.headers.get("X-Real-IP"):
        return request.headers.get("X-Real-IP")
    else:
        return request.remote_addr


@app.route("/", methods=["GET"])
def index():
    return render_template("login.html")

@app.route("/login", methods=["POST"])
def login():
    username = request.form["username"]
    password = request.form["password"]
    ip = get_client_ip(request)


    # FAILED LOGIN
    if username not in USERS or USERS[username] != password:

        result = auth_monitor.analyze_login(ip)

        if result and result["is_attack"]:
            
            return render_template("blocked.html")     

        return redirect("/", code=303)


    # SUCCESSFUL LOGIN
    
    auth_monitor.reset_ip(ip)
    return "✅ Login Successful"



if __name__ == "__main__":
    app.run(debug=True)
