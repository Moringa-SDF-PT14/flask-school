import requests
from flask import Flask, render_template, request, jsonify, make_response, session
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
from sqlalchemy import or_, and_, CheckConstraint
from sqlalchemy_serializer import SerializerMixin
from sqlalchemy.orm import validates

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
            "email": self.email,
            "bio": self.profile.bio,
            "posts": [ post.to_dict() for post in self.posts ]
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


class Profile(db.Model):
    __tablename__ = "profiles"

    id = db.Column(db.Integer, primary_key=True)
    bio = db.Column(db.Text)

    # Definition at DB level
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), unique=True, nullable=False)

    # Definition at ORM level (1:1)
    user = db.relationship("User", backref=db.backref("profile", uselist=False))

    def to_dict(self):
        return {
            "user": self.user.to_dict(),
            "bio": self.bio
        }

class Post(db.Model):
    __tablename__ = "posts"

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.Text)

    # Definition at DB level
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), unique=False, nullable=False)

    # Definition at ORM level (1:M)
    user = db.relationship("User", backref=db.backref("posts", uselist=True, lazy=True))

    def to_dict(self):
        return {
            "id": self.id,
            "title": self.title,
        }

post_tags = db.Table(
    "post_tags",
    db.Column("post_id", db.Integer, db.ForeignKey("posts.id"), primary_key=True),
    db.Column("tag_id", db.Integer, db.ForeignKey("tags.id"), primary_key=True),
)

class Tag(db.Model):
    __tablename__ = "tags"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(50), nullable=False, unique=True)

    # M:M Relationship
    posts = db.relationship("Post", secondary=post_tags, backref=db.backref("tags", lazy=True))

    def to_dict(self):
        return {
            "id": self.id,
            "name": self.name,
            "posts": [ post.to_dict()  for post in self.posts]
        }


class Owner(db.Model, SerializerMixin):
    __tablename__ = "owners"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(200), nullable=False)

    # 1:M relationship
    pets = db.relationship("Pet", backref="owner")

    # stop pets from serializing its owner reference
    serialize_rules = ("-pets.owner",)


class Pet(db.Model, SerializerMixin):

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(200), nullable=False) # DB Constraint
    species = db.Column(db.String(200), nullable=False)
    owner_id = db.Column(db.Integer, db.ForeignKey("owners.id"))

    serialize_rules = ("-owner.pets",)

    #TODO: Add and migrate a numerical value for this table
    __table_args__ = (
        CheckConstraint("id > 0", name="minimum_id_check"),
    )

    @validates("name", "species")
    def validate_name(self, key, value):
        isString = isinstance(value, str)
        strippedValue = value.strip()
        if not value or not isString or len(strippedValue) == 0:
            raise ValueError(f"{key} can not be empty")
        if len(strippedValue) < 3:
            raise ValueError(f"{key} can not be less than three characters")
        return value
    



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


@app.route("/api/v3/queries/<string:username>/<string:email>")
def advanced_queries(username, email):

    # Exact matching
    q1 = db.select(User).where(User.username == username)
    out1 = db.session.scalars(q1).first()
    clean_out1 = None
    if out1:
        clean_out1 = out1.to_dict()


    # Partial Matching (LIKE)
    q2 = db.select(User).where(User.email.like(f"%{email}%"))
    # SELECT * FROM users WHERE email LIKE '%email%'
    out2 = db.session.scalars(q2).all()
    clean_out2 = [ user.to_dict()  for user in out2 ]

    # Sorting & Ordering
    q3 = db.select(User).order_by(User.username.asc())
    out3 = db.session.scalars(q3).all()
    clean_out3 = [ user.to_dict()  for user in out3 ]

    # Pagination
    q4 = db.select(User).offset(2).limit(1)
    out4 = db.session.scalars(q4).all()
    clean_out4 = [ user.to_dict()  for user in out4 ]

    # Combine conditions (AND/OR)
    q5 = db.select(User).where(
        and_(User.email.like("%@gmail.com"), User.username.like("%_01"))
    )
    out5 = db.session.scalars(q5).all()
    clean_out5 = [ user.to_dict()  for user in out5 ]


    output = {
        "q1" : {
            "query": f"Find exact match for `{username}`",
            "result": clean_out1
        },
        "q2": {
            "query": f"Find match for user emails ending in {email}",
            "result": clean_out2
        },
        "q3" : {
            "query": "Find all users sorted by username in descending order",
            "result": clean_out3
        },
        "q4": {
            "query": "Find 1 item after the first 2",
            "result": clean_out4
        },
        "q5": {
            "query": "Find item where email ends in `@gmail.com` and userame ends in `_01`",
            "result": clean_out5
        }
    }


    return jsonify(output), 200

@app.route("/api/v3/relationships/<int:id>")
def relationships(id):
    q1 = User.query.get(id)
    # output = db.session.scalar(q1)
    out = None

    q2 = Tag.query.get(1)


    if q1:
        out = q1.to_dict()

    return jsonify({
        "message": "Success",
        "data": q2.to_dict()
    }), 200

@app.route("/api/v4/serialization")
def serialization():
    pets = Pet.query.all()
    pets_json = [ pet.to_dict(only=("owner",  "name")) for pet in pets ]

    output = {
        "data": pets_json,
        "message": "retrieved pets success" 
    }

    return jsonify(output), 200


if __name__ == "__main__":

    # finish last configs
    # with app.app_context():
    #     db.create_all()

    # start flask server
    app.run(debug=True, port=5000)