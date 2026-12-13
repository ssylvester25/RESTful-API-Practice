# Credits: DaveGrayTeachesCode

# Explanation: importing Flask libraries to handle the different HTTP requests
from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_restful import Resource, Api, reqparse, fields, marshal_with, abort

# Setting up the web application and the database
app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///database.db'
db = SQLAlchemy(app) 
api = Api(app)

# Setting up the user's request formatting 
class UserModel(db.Model):
    id = db.Column(db.Integer, primary_key=True) # The user will have a key associated with them as their User ID
    name = db.Column(db.String(80), unique=True, nullable=False) # The user's name will be stored, and it cannot be a repeat of another user's and it cannot be empty
    email = db.Column(db.String(80), unique=True, nullable=False) # The user's email will be stored, and it cannot be a repeat of another user's and it cannot be empty

    def __repr__(self):
        return f"User(name = {self.name}, email = {self.email})"

# Parsing through the requests to separate the arguments
user_args = reqparse.RequestParser()
# Adding the arguments so that each input could be checked 
user_args.add_argument('name', type=str, required=True, help="Name cannot be blank") # Sets up requirements for the argument - the name is required
user_args.add_argument('email', type=str, required=True, help="Email cannot be blank") # Sets up requirements for the argument - the email is required

# Setting up the structure of the user's request and data inputted 
userFields = {
    'id':fields.Integer,
    'name':fields.String,
    'email':fields.String,
}

# Class that contains all of the information of the users 
class Users(Resource):
    @marshal_with(userFields)
    # The GET Request to produce all of the databases' users
    def get(self):
        users = UserModel.query.all() # Get all of the users using the UserModel class
        return users

    # The POST Request to create a new resource 
    @marshal_with(userFields)
    def post(self):
        args = user_args.parse_args() # Separate the user's arguments
        user = UserModel(name=args["name"], email=args["email"])
        db.session.add(user) # Add the user's name and email into the database
        db.session.commit() # Commit the changes into the database, updating it in the process
        users = UserModel.query.all() # return all of the users
        return users, 201 # 201 - New resource had been created

# Getting a specific user from the database
class User(Resource):
    # Getting (GET Request) user information for a specific user
    @marshal_with(userFields)
    def get(self, id):
        user = UserModel.query.filter_by(id=id).first() # Go through the database and find the user with the associated id
        if not user:
            abort(404, "User not found") # If the user was not found, then return a 404 (Resource does not exist)
        return user

    # Updating (PATCH Request) user information
    @marshal_with(userFields)
    def patch(self, id):
        args = user_args.parse_args()
        user = UserModel.query.filter_by(id=id).first()
        if not user:
            abort(404, "User not found")
        user.name = args["name"] # Update the name with the changes for that argument
        user.email = args["email"] # Update the email with the changes for that argument
        db.session.commit() # Submit the changes for the database
        return user

    # Deleting (DELETE Request) user information
    @marshal_with(userFields)
    def delete(self, id):
        user = UserModel.query.filter_by(id=id).first()
        if not user:
            abort(404, "User not found")
        db.session.delete(user) # Delete the user that is associated with the id
        db.session.commit()
        users = UserModel.query.all() # Return all of the users in the database
        return users

# Creating endpoints for the API to access
api.add_resource(Users, '/api/users/')
api.add_resource(User, '/api/users/<int:id>')

@app.route('/')
def home():
    return '<h1>Flask REST API<h1>'

if __name__ == '__main__':
    app.run(debug=True)

