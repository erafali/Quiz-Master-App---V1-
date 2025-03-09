from flask import Flask, render_template, request, redirect, url_for,session
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///userdatabase.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['PASSWORD_HASH'] = 'pass123' #what is password hash do? - it is a way to generate a hash value that is used to encrypt the password
app.config['SECRET_KEY'] = 'pass123' #what is secret key do? - in encryption it is a key that is used to encrypt the data
db = SQLAlchemy()
db.init_app(app)



class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    password = db.Column(db.String(120), nullable=False)
    fullname = db.Column(db.String(120), nullable=False)
    qualification = db.Column(db.String(120), nullable=False)
    dob = db.Column(db.DateTime, nullable=False)
    is_active = db.Column(db.Boolean, default=True)
    scores = db.relationship('Score', back_populates='user') 
    #differenc between backref and back_populates means that backref is used for one to many relationship and back_populates is used for many to one relationship




class Subject(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    subject_title = db.Column(db.String(80), nullable=False)
    description = db.Column(db.String(120), nullable=False)
    chapters = db.relationship('Chapter', back_populates='subject')
    
class Chapter(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    chapter_title = db.Column(db.String(80), nullable=False)
    description = db.Column(db.String(120), nullable=False)
    subject_id = db.Column(db.Integer, db.ForeignKey('subject.id'), nullable=False)
    subject = db.relationship('Subject', back_populates='chapters')
    quiz = db.relationship('Quiz', back_populates='chapter')

class Quiz(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    chapter_id = db.Column(db.Integer, db.ForeignKey('chapter.id'), nullable=False)
    date_of_quiz = db.Column(db.DateTime, nullable=False)
    time_of_quiz = db.Column(db.DateTime, nullable=False)
    remarks = db.Column(db.String(120), nullable=False)
    chapter = db.relationship('Chapter', back_populates='quiz')
    scores = db.relationship('Score', back_populates='quizees')
    questions = db.relationship('Question', back_populates='quizes')

class Question(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    quiz_id = db.Column(db.Integer, db.ForeignKey('quiz.id'), nullable=False)
    question_title = db.Column(db.String(80), nullable=False)
    question_statement = db.Column(db.String(120), nullable=False)
    option1 = db.Column(db.String(120), nullable=False)
    option2 = db.Column(db.String(120), nullable=False)
    option3 = db.Column(db.String(120), nullable=False)
    option4 = db.Column(db.String(120), nullable=False)
    correct_option = db.Column(db.String(120), nullable=False)
    quizes = db.relationship('Quiz', back_populates='questions')

class Score(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    quiz_id = db.Column(db.Integer, db.ForeignKey('quiz.id'), nullable=False)
    time_taken = db.Column(db.DateTime, nullable=False)
    total_score = db.Column(db.Integer, nullable=False)
    completed = db.Column(db.Boolean, default=False)
    user = db.relationship('User', back_populates='scores')
    quizees = db.relationship('Quiz', back_populates='scores')


def create_admin():
    admin = User.query.filter_by(username='admin').first()
    if not admin:
        admin = User(username='admin', password=generate_password_hash('admin123'), fullname='admin12', qualification='BS', dob=datetime.strptime('2000-01-01', '%Y-%m-%d').date())
        db.session.add(admin)
        db.session.commit()
    return admin

with app.app_context():
    db.create_all()
    create_admin()


@app.route('/')
def index():
    return render_template('index.html')


@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        print(username, password) #just for testing
        user = User.query.filter_by(username=username).first()
        if user and check_password_hash(user.password, password):
            if user.username == 'admin':
                session['username'] = 'admin'
                return redirect(url_for('admin_dashboard'))
            session['username'] = username #what is session- it is a way to store data in the server
            session['user_id'] = user.id
            return redirect(url_for('user_dashboard'))
        else:
            return render_template('login.html', error='Invalid username or password')
    return render_template('login.html')

@app.route('/admin_dashboard', methods=['GET', 'POST'])
def admin_dashboard():
    if session.get('username') == 'admin':
        return render_template('admin_dashboard.html')
    else:
        return redirect(url_for('login'))

@app.route('/user_dashboard', methods=['GET', 'POST'])
def user_dashboard():
    if session.get('username'):
        return render_template('user_dashboard.html')
    else:
        return redirect(url_for('login'))
@app.route('/signup', methods=['GET', 'POST'])
def signup():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        fullname = request.form['fullname']
        qualification = request.form['qualification']
        dob = request.form['dob']
        user = User(username=username, password=generate_password_hash(password), fullname=fullname, qualification=qualification, dob=datetime.strptime(dob, '%Y-%m-%d').date())
        db.session.add(user)
        db.session.commit()
        return redirect(url_for('login'))
    return render_template('signup.html')





if __name__ == '__main__':
    app.run(debug=True)
