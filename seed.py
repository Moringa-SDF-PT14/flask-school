from app import app, db, User, Profile, Post, Tag

with app.app_context():
    print("Clearing existing data ... ")
    User.query.delete()
    print("Existing data cleared.")

    print("Seeding fresh data, please wait.")
    u1 = User(username="User_01", email="user01@gmail.com")
    u2 = User(username="User_02", email="user02@gmail.com")
    u3 = User(username="User_03", email="user03@yahoo.com")
    u4 = User(username="User_04", email="user04@hotmail.com")

    p1 = Profile(bio="User number one", user_id=1)
    p2 = Profile(bio="User namba TWO", user_id=2)
    p3 = Profile(bio="User numero ThrEE", user_id=3)
    p4 = Profile(bio="User number 4", user_id=4)

    tag1 = Tag(name="programming")

    post1 = Post(title="JS and Mystries alike", user_id=1)
    post1.tags.append(tag1)
    post2 = Post(title="Python wueeeh", user_id=1)
    post2.tags.append(tag1)

    db.session.add_all([u1, u2, u3, u4, tag1])
    db.session.commit()

    db.session.add_all([p1, p2, p3, p4, post1, post2])
    db.session.commit()

    print("Data seeding complete.")