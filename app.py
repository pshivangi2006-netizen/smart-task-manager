from flask import Flask, render_template, request, redirect, session
from flask_sqlalchemy import SQLAlchemy

app = Flask(__name__)

app.secret_key = 'secret123'

# PostgreSQL Connection
app.config['SQLALCHEMY_DATABASE_URI'] = 'postgresql://postgres:123@localhost/taskmanager'

db = SQLAlchemy(app)


# User Table
class User(db.Model):

    id = db.Column(db.Integer, primary_key=True)

    username = db.Column(db.String(100), unique=True, nullable=False)

    password = db.Column(db.String(100), nullable=False)


# Task Table
class Task(db.Model):

    id = db.Column(db.Integer, primary_key=True)

    title = db.Column(db.String(200), nullable=False)

    completed = db.Column(db.Boolean, default=False)

    user_id = db.Column(db.Integer, db.ForeignKey('user.id'))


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

        new_user = User(
            username=username,
            password=password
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
            username=username,
            password=password
        ).first()

        if user:

            session['user'] = username

            return redirect('/tasks')

        else:

            return "Invalid Username or Password"

    return render_template('login.html')


# Task Page
@app.route('/tasks', methods=['GET', 'POST'])
def tasks():

    if 'user' not in session:

        return redirect('/login')

    current_user = User.query.filter_by(
        username=session['user']
    ).first()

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

    task = Task.query.get(id)

    task.completed = True

    db.session.commit()

    return redirect('/tasks?message=completed')


# Delete Task
@app.route('/delete/<int:id>')
def delete(id):

    task = Task.query.get(id)

    db.session.delete(task)

    db.session.commit()

    return redirect('/tasks')


# Edit Task
@app.route('/edit/<int:id>', methods=['GET', 'POST'])
def edit(id):

    task = Task.query.get(id)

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
    app.run(debug=True)