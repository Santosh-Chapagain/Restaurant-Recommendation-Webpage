from flask import Flask, render_template, request, jsonify
from util import recommend_restaurants


app = Flask(
    __name__,
    template_folder="templates",
    static_folder="static",
)


@app.route("/", methods=["GET"])
def index():
    return render_template("index.html")


@app.route("/recommend", methods=["POST"])
def recommend():
    data = request.get_json(force=True) or {}
    dishes = (data.get("dishes") or "").strip()
    location = (data.get("location") or "").strip()
    try:
        budget_min = int(float(data.get("budget_min", 0) or 0))
    except Exception:
        budget_min = 0
    try:
        budget_max = int(float(data.get("budget_max", 0) or 0))
    except Exception:
        budget_max = 0

    results = recommend_restaurants(
        dishes=dishes, location=location, budget_min=budget_min, budget_max=budget_max, top_n=3
    )

    return jsonify({"results": results})


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=True)
