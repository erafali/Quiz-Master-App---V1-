from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin

db=SQLAlchemy()

class Admin(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    password = db.Column(db.String(120), nullable=False)
    users = db.relationship('User', backref='admin', cascade='all, delete')

class User(db.Model, UserMixin):
    user_id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    password = db.Column(db.String(120), nullable=False)
    fullname = db.Column(db.String(120), nullable=False)
    qualification = db.Column(db.String(120), nullable=False)
    dob = db.Column(db.DateTime, nullable=False)
    admin_id = db.Column(db.Integer, db.ForeignKey('admin.id'), nullable=True)
    # is_active = db.Column(db.Boolean, default=True)
    # scores = db.relationship('Score', back_populates='user') 
    scores = db.relationship('Score', backref='user', cascade='all, delete')
    def get_id(self):
        return str(self.user_id) 


class Subject(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    subject_title = db.Column(db.String(80), nullable=False)
    description = db.Column(db.String(120), nullable=False)
    # chapters = db.relationship('Chapter', back_populates='subject')
    chapters = db.relationship('Chapter', backref='subject', cascade='all, delete')
    
class Chapter(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    chapter_title = db.Column(db.String(80), nullable=False)
    description = db.Column(db.String(120), nullable=False)
    subject_id = db.Column(db.Integer, db.ForeignKey('subject.id'), nullable=False)
    # subject = db.relationship('Subject', back_populates='chapters')
    # quiz = db.relationship('Quiz', back_populates='chapter')
    quiz = db.relationship('Quiz', backref='chapter', cascade='all, delete')

class Quiz(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(80), nullable=False)
    chapter_id = db.Column(db.Integer, db.ForeignKey('chapter.id'), nullable=False)
    date_of_quiz = db.Column(db.DateTime, nullable=False)
    time_of_quiz = db.Column(db.DateTime, nullable=False)
    remarks = db.Column(db.String(120), nullable=False)
    # chapter = db.relationship('Chapter', back_populates='quiz')
    # scores = db.relationship('Score', back_populates='quizees')
    # questions = db.relationship('Question', back_populates='quizes')
    questions = db.relationship('Question', backref='quiz', cascade='all, delete')
    score = db.relationship('Score', backref='quiz', cascade='all, delete')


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
    # quizes = db.relationship('Quiz', back_populates='questions')

class Score(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.user_id'), nullable=False)
    quiz_id = db.Column(db.Integer, db.ForeignKey('quiz.id'), nullable=False)
    time_taken = db.Column(db.DateTime, nullable=False)
    total_score = db.Column(db.Integer, nullable=False)
    # completed = db.Column(db.Boolean, default=False)
    # user = db.relationship('User', back_populates='scores')
    # quizees = db.relationship('Quiz', back_populates='scores')
    # quizes = db.relationship('Quiz', backref='score')
   