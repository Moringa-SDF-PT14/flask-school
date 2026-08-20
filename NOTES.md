# API

Application Programming Interface -> A set of rules (contract) on how other programs can interact with the current one.

# 20 Aug

Today we cover the following

## Agenda

1. ORM (Object Relational Mapper)
2. Flask-SQLAlchemy (Introduction & CRUD)
3. Migrations & Seeding
4. Modelling Relationships

### ORM 

ORM (Object Relational Mapper) -> Program that bridges database tables / documents into programming (python, Java, JavaScript, Ruby ...) classes.

#### Why ORMs?

1. Safe (SQL Injection) -> Params are sensitized. The app never has to worry about SQL directly.
2. Database Agnostic -> 
3. DRY (Don't Repeat Yourself) Code ->

#### Examples of ORMs

- JS => Sequel


### Flask Migrate

1. Initialize a migration repository (run ONCE per project)
`flask db init`

2. Generate migration script. (It compares your python models with your db schema and creates script)
`flask db migrate -m "message here"`

3. Apply changes
`flask db upgrade`

