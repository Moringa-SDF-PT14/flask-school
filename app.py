import requests
from flask import Flask, render_template, request, jsonify, make_response, session
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate

# instantiate a flask app
app = Flask(__name__)

# configure app
# SQLAlchemy
## TODO: Configure creat_all to setup/lookup db in a specific folder
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///app.sqlite3"

# initialize ORM
db = SQLAlchemy(app)

# intialize migrations
migrate = Migrate(app, db)

# Define Schema (Table/Relationships)

class User(db.Model):
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(120), unique=True, nullable=False)
    username = db.Column(db.String(50), unique=True, nullable=False)
    is_active = db.Column(db.Boolean, default=False, nullable=False)

    def to_dict(self):
        return {
            "id": self.id,
            "username": self.username,
            "email": self.email
        }


class Course(db.Model):
    __tablename__ = "courses"

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(120), unique=True, nullable=False)

    def to_dict(self):
        return {
            "id": self.id,
            "title": self.title
        }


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



# --- SQLAlchemy CRUD ---
# TODO: Implement error handling for all views

# 1. Create
@app.route("/api/v2/users", methods=["POST"])
def create_user(): 
    data = request.get_json()

    # retrieve data
    username = data["username"]
    email = data["email"]

    # Instantiate a User object
    new_user = User(username=username, email=email)

    # Perform insert action to db
    db.session.add(new_user)

    # commit transaction
    db.session.commit()

    output = {
        "status": "Success",
        "message": "User created successfully",
        "data": new_user.to_dict()
    }

    return jsonify(output), 201

# View all users
# TODO: View a single user
@app.route("/api/v2/users", methods=["GET"])
def view_users():
    results = db.session.scalars(db.select(User)).all()
    
    output = {
            "status": "Success",
            "message": "Users retrieved successfully",
            "data": [ user.to_dict() for user in results ]
        }

    return jsonify(output), 200

@app.route("/api/v2/users/<int:id>", methods=["PUT", "PATCH"])
def update_user(id):
    # retrieve single entity
    user = db.session.get(User, id)

    if not user:
        return jsonify({ "error": "The user does not exist" }), 404

    data = request.get_json()

    # Update db
    if "email" in data:
        user.email = data["email"]

    if "username" in data:
        user.username = data["username"]

    # commit changes
    db.session.commit()

    return jsonify({
        "message": "Updated user successfully",
        "data": user.to_dict()
    })

@app.route("/api/v2/users/<int:id>", methods=["DELETE"])
def delete_user(id):
    user = db.session.get(User, id)

    if not user:
        return jsonify({ "error": "The user does not exist" }), 404

    db.session.delete(user)
    db.session.commit()

    return jsonify({ "message": "The user has been deleted" }), 200

if __name__ == "__main__":

    # finish last configs
    # with app.app_context():
    #     db.create_all()

    # start flask server
    app.run(debug=True, port=5000)