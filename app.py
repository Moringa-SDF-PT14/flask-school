import requests
from flask import Flask, render_template, request, jsonify, make_response, session

# instantiate a flask app
app = Flask(__name__)

# secret key for hashing
app.secret_key = "value here ..."

# mock database
mock_db = [
    { "id": 1, "title": "Intro to React" },
    { "id": 2, "title": "Intro to Flask" }
]

# define a route
@app.route("/")
def home():
    # send back a simple message
    return render_template("index.html", message="This is a value from python", user="Ian", phone="123456789")

@app.route("/user/<int:id>")
def get_user_profile(id):
    return f"<p>This user {id} has been found</p>"

# TODO: Handle cases for missing IDs
@app.route("/api/v1/courses/<int:id>", methods=["GET"])
def get_course(id):
    output = {
        "message": "Course found",
        "data": mock_db[id - 1]
    }
    return jsonify(output), 200

@app.route("/api/v1/courses/<int:id>", methods=["DELETE"])
def delete_course(id):
    del mock_db[id - 1]
    output = {
        "message": f"Deleted course with Id: {id}"
    }
    return jsonify(output), 200

@app.route("/api/v1/courses/<int:id>", methods=["PUT", "PATCH"])
def update_course(id):
    data = request.get_json()
    if not data or "title" not in data:
        output = { "error": "Bad request", "message" : "Title is required" }
        return jsonify(output), 422

    updated_course = {
        "id": id,
        "title": data["title"]
    }

    mock_db.append(updated_course)
    output = { "message": "Course updated", "data": updated_course }
    return jsonify(output), 200

@app.route("/api/v1/courses", methods=["GET", "POST"])
def handle_courses():
    # handle post
    if request.method == "POST":
        data = request.get_json()

        if not data or "title" not in data:
            output = { "error": "Bad request", "message" : "Title is required" }
            return jsonify(output), 422

        new_course = {
            "id": len(mock_db) + 1,
            "title": data["title"]
        }

        mock_db.append(new_course)
        output = { "message": "Course created", "data": new_course }
        return jsonify(output), 201

    output = { "data": mock_db }
    return jsonify(output), 200

# TODO: Check on how to retrieve query parameters


## Cookies
@app.route("/api/v1/theme", methods=["POST"])
def switch_theme():
    data = request.get_json()
    theme = data.get("theme", "light")


    response = make_response(jsonify({"message": f"Theme switched to {theme}"}))
    response.set_cookie("user_theme", theme, max_age=60*60*24*7, httponly=True)
    return response, 200

@app.route("/api/v1/theme", methods=["GET"])
def view_theme():
    saved_theme = request.cookies.get("user_theme", "light")
    output = {
        "message":"Retrieved theme from server cookie",
        "data": saved_theme
    }
    return jsonify(output), 200


@app.route("/api/v1/login", methods=["POST"])
def login():
    data = request.get_json()
    username = data.get("username")

    # store cookie in session object
    session["user"] = username
    return jsonify({ "message": "Logged in successfully" }), 200

@app.route("/api/v1/dashboard", methods=["GET"])
def dashboard_home():
    current_user = session.get("user")
    if not current_user:
        return jsonify({"error": "User not found"}), 401

    return jsonify({ "message": "User found", "data": current_user }), 200

@app.route("/api/v1/menu", methods=["GET"])
def todays_lunch():
    """
    Fetch a random meal from [themealdb.com] and display some of its data
    """
    try:
        meal_response = requests.get(
            "http://www.themealdb.com/api/json/v1/1/random.php",
            timeout=5
        )
        meal_response.raise_for_status()

        meals_data = meal_response.json()

        meal = meals_data.get("meals")[0]

        meal_output = {
            "id": meal["idMeal"],
            "name": meal["strMeal"],
            "description": meal["strInstructions"],
            "youtube_link": meal["strYoutube"],
            "thumbnail": meal["strMealThumb"]
        }

        return jsonify({ "message": "Here is the meal for lunch today", "data": meal_output }), 200

    except requests.exceptions.HTTPError as http_err:
        return jsonify({ "error": http_err }), 400
    except requests.exceptions.Timeout:
        return jsonify({"error": "The mealdb service did not respond in time"}), 500

if __name__ == "__main__":
    # start flask server
    app.run(debug=True, port=5000)