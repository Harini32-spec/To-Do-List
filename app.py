from flask import Flask, render_template, request, redirect
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

app = Flask(__name__)

app.config[
    'SQLALCHEMY_DATABASE_URI'
] = 'postgresql://postgres:Harini%402006@localhost/todo_db'

app.config[
    'SQLALCHEMY_TRACK_MODIFICATIONS'
] = False

db = SQLAlchemy(app)


class Task(db.Model):

    id = db.Column(
        db.Integer,
        primary_key=True
    )

    title = db.Column(
        db.String(100),
        nullable=False
    )

    status = db.Column(
        db.String(20),
        default='Pending'
    )

    priority = db.Column(
        db.String(20),
        default='Medium'
    )

    due_date = db.Column(
        db.Date
    )


with app.app_context():
    db.create_all()


@app.route('/')
def home():

    tasks = Task.query.order_by(
        Task.id.desc()
    ).all()

    completed = Task.query.filter_by(
        status='Completed'
    ).count()

    pending = Task.query.filter_by(
        status='Pending'
    ).count()

    return render_template(
        'index.html',
        tasks=tasks,
        completed=completed,
        pending=pending
    )


@app.route('/add', methods=['POST'])
def add():

    title = request.form['title']

    priority = request.form['priority']

    due = request.form['due_date']

    task = Task(
        title=title,
        priority=priority,
        due_date=datetime.strptime(
            due,
            "%Y-%m-%d"
        )
    )

    db.session.add(task)

    db.session.commit()

    return redirect('/')


@app.route('/delete/<int:id>')
def delete(id):

    task = Task.query.get(id)

    if task:

        db.session.delete(task)

        db.session.commit()

    return redirect('/')


@app.route(
    '/edit/<int:id>',
    methods=['GET', 'POST']
)
def edit(id):

    task = Task.query.get(id)

    if request.method == 'POST':

        task.title = request.form['title']

        task.priority = request.form['priority']

        task.due_date = datetime.strptime(
            request.form['due_date'],
            "%Y-%m-%d"
        )

        db.session.commit()

        return redirect('/')

    return render_template(
        'edit.html',
        task=task
    )


@app.route('/complete/<int:id>')
def complete(id):

    task = Task.query.get(id)

    if task.status == 'Pending':

        task.status = 'Completed'

    else:

        task.status = 'Pending'

    db.session.commit()

    return redirect('/')


@app.route('/search')
def search():

    keyword = request.args.get(
        'q',
        ''
    )

    tasks = Task.query.filter(
        Task.title.ilike(
            f'%{keyword}%'
        )
    ).all()

    return render_template(
        'index.html',
        tasks=tasks,
        completed=0,
        pending=0
    )


if __name__ == '__main__':

    app.run(
        debug=True
    )