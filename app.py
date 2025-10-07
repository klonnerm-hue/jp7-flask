from flask import Flask, request, jsonify
from flask_cors import CORS

app = Flask(__name__)
CORS(app, resources={r"/api/*": {"origins": "*"}})  # lokal offen

def density(sex, age, s7):
    if sex.upper() == "M":
        return 1.112 - 0.00043499*s7 + 0.00000055*(s7**2) - 0.00028826*age
    return 1.097 - 0.00046971*s7 + 0.00000056*(s7**2) - 0.00012828*age

def classify(sex, age, bf):
    m = [(30,[13,17,24]),(40,[15,18,25]),(50,[16,19,26]),(60,[18,20,27]),(1e9,[19,21,28])]
    w = [(30,[20,24,31]),(40,[21,25,32]),(50,[22,26,33]),(60,[23,27,34]),(1e9,[24,28,35])]
    bands = m if sex.upper()=="M" else w
    for limit,(a,b,c) in bands:
        if age < limit:
            return "Athletisch" if bf<=a else "Fit" if bf<=b else "Durchschnittlich" if bf<=c else "Übergewichtig"
    return "Übergewichtig"

@app.post("/api/jp7")
def jp7():
    d = request.get_json()
    sex = d["sex"]; age = float(d["age"])
    vals = [d["chest"],d["midax"],d["triceps"],d["subscap"],d["abdomen"],d["suprailiac"],d["thigh"]]
    vals = [float(str(x).replace(",", ".")) for x in vals]  # Komma→Punkt
    s7 = sum(vals)
    dens = density(sex, age, s7)
    bf = 495/dens - 450
    return jsonify({
        "sum7": round(s7,1),
        "density": round(dens,3),
        "bodyfat": round(bf,1),
        "category": classify(sex, age, bf)
    })

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=8000, debug=True)
