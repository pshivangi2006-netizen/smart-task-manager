
import os
from flask import Flask, render_template, request, redirect, session
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)

# Secret Key
app.secret_key = os.environ['SECRET_KEY']

# PostgreSQL Connection
database_url = os.environ['DATABASE_URL']

if database_url.startswith("postgres://"):
    database_url = database_url.replace(
        "postgres://", "postgresql://", 1
    )

app.config['SQLALCHEMY_DATABASE_URI'] = database_url
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)


# User Table
class User(db.Model):

    id = db.Column(db.Integer, primary_key=True)

    username = db.Column(
        db.String(100), unique=True, nullable=False
    )

    password = db.Column(db.String(255), nullable=False)


# Task Table
class Task(db.Model):

    id = db.Column(db.Integer, primary_key=True)

    title = db.Column(db.String(200), nullable=False)

    completed = db.Column(db.Boolean, default=False)

    user_id = db.Column(
        db.Integer, db.ForeignKey('user.id')
    )


# Home Page
@app.route('/')
def home():
    return render_template('index.html')


# Register Page
@app.route('/register', methods=['GET', 'POST'])
def register():

    if request.method == 'POST':

        username = request.form['username']
        password = request.form['password']

        existing_user = User.query.filter_by(
            username=username
        ).first()

        if existing_user:
            return "Username already exists"

        new_user = User(
            username=username,
            password=generate_password_hash(password)
        )

        db.session.add(new_user)
        db.session.commit()

        return redirect('/login')

    return render_template('register.html')


# Login Page
@app.route('/login', methods=['GET', 'POST'])
def login():

    if request.method == 'POST':

        username = request.form['username']
        password = request.form['password']

        user = User.query.filter_by(
            username=username
        ).first()

        if user and check_password_hash(
            user.password, password
        ):

            session['user'] = username

            return redirect('/tasks')

        else:

            return "Invalid Username or Password"

    return render_template('login.html')


# Get Current User
def get_current_user():

    if 'user' not in session:
        return None

    return User.query.filter_by(
        username=session['user']
    ).first()


# Task Page
@app.route('/tasks', methods=['GET', 'POST'])
def tasks():

    current_user = get_current_user()

    if not current_user:
        return redirect('/login')

    if request.method == 'POST':

        title = request.form['title']

        new_task = Task(
            title=title,
            completed=False,
            user_id=current_user.id
        )

        db.session.add(new_task)
        db.session.commit()

        return redirect('/tasks')

    all_tasks = Task.query.filter_by(
        user_id=current_user.id
    ).all()

    completed_tasks = Task.query.filter_by(
        user_id=current_user.id,
        completed=True
    ).count()

    pending_tasks = Task.query.filter_by(
        user_id=current_user.id,
        completed=False
    ).count()

    message = request.args.get('message')

    return render_template(
        'tasks.html',
        tasks=all_tasks,
        message=message,
        username=session['user'],
        completed_tasks=completed_tasks,
        pending_tasks=pending_tasks
    )


# Complete Task
@app.route('/complete/<int:id>')
def complete(id):

    current_user = get_current_user()

    if not current_user:
        return redirect('/login')

    task = Task.query.filter_by(
        id=id,
        user_id=current_user.id
    ).first_or_404()

    task.completed = True

    db.session.commit()

    return redirect('/tasks?message=completed')


# Delete Task
@app.route('/delete/<int:id>')
def delete(id):

    current_user = get_current_user()

    if not current_user:
        return redirect('/login')

    task = Task.query.filter_by(
        id=id,
        user_id=current_user.id
    ).first_or_404()

    db.session.delete(task)
    db.session.commit()

    return redirect('/tasks')


# Edit Task
@app.route('/edit/<int:id>', methods=['GET', 'POST'])
def edit(id):

    current_user = get_current_user()

    if not current_user:
        return redirect('/login')

    task = Task.query.filter_by(
        id=id,
        user_id=current_user.id
    ).first_or_404()

    if request.method == 'POST':

        task.title = request.form['title']

        db.session.commit()

        return redirect('/tasks')

    return render_template('edit.html', task=task)


# Logout
@app.route('/logout')
def logout():

    session.pop('user', None)

    return redirect('/login')


# Create Database Tables
with app.app_context():
    db.create_all()


# Run Flask App
if __name__ == '__main__':
    app.run(
        host='0.0.0.0',
        port=int(os.environ.get('PORT', 5000)),
        debug=False
    )
