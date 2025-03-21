from flask import Flask, render_template, request, redirect, url_for
from flask_login import LoginManager, login_user, login_required, logout_user, current_user
from datetime import datetime, timedelta
from models import db,User, Score, Quiz, Chapter, Subject, Question,Admin


import matplotlib.pyplot as plt
import io
import base64


app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///erafdatabase.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['SECRET_KEY'] = 'your_secret_key'
# app.config['PASSWORD_HASH'] = 'pass123' #what is password hash do? - it is a way to generate a hash value that is used to encrypt the password
# app.config['SECRET_KEY'] = 'pass123' #what is secret key do? - in encryption it is a key that is used to encrypt the data
# db = SQLAlchemy()
# db.init_app(app)

db.init_app(app)

login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = "login"

@login_manager.user_loader
def load_user(user_id):    
    return User.query.get(int(user_id))

with app.app_context():
    db.create_all()
@app.route('/')
def index():
    admin=Admin.query.filter_by(username='eraf@iitm.ac.in').first()
    # print(admin)
    if not admin:
        admin = Admin(username='eraf@iitm.ac.in', password='eraf7896')
        db.session.add(admin)
        db.session.commit()
    return render_template('mainpage.html') 

@app.route('/admin')
def admin_dashboard():
    return render_template('admin_dashboard.html')



@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']

        #user = User.query.filter_by(username=username).first()
        if username and password:
            admin = Admin.query.filter_by(username=username).first()
            # print(admin)
            if admin:
                if admin.username == username and admin.password == password:
                # session['username'] = 'admin'
                    return redirect(url_for('admin_dashboard'))
                else:
                    return "Invalid Username and password"
            # admin_password = Admin.query.filter_by(password=password).first()
            # print(admin_password)
            user = User.query.filter_by(username=username).first() 
            if user:
                if user.username == username and user.password == password:
                    login_user(user)
                    return redirect(url_for('user_dashboard'))
                else:
                    return "Invalid Username and password , Need to signup"
                 
            # user_password = User.query.filter_by(password=password).first()
            # print(user_password)
            
            # session['username'] = username #what is session- it is a way to store data in the server
            # session['user_id'] = user.id

            else:
                return 'Username and password not found, you need to signup'
    
    return render_template('login.html')


@app.route('/signup', methods=['GET', 'POST'])
def signuppage():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        fullname = request.form['fullname']
        qualification = request.form['qualification']
        dob = request.form['dob']
        user = User(username=username, password=password, fullname=fullname, qualification=qualification, dob=datetime.strptime(dob, '%Y-%m-%d').date())
        db.session.add(user)
        db.session.commit()
        login_user(user)
        return redirect(url_for('login'))
    return render_template('signup.html')

@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('index'))

########################### route for subject by Eraf#######################################

@app.route('/subject', methods=['GET', 'POST'])
def eraf_subject():
    subjects = Subject.query.all()
    # just for testing 
    # for subject in subjects:
    #     print(subject.subject_title)
    #     print(subject.description)
    # just for testing
    return render_template('eraf_subject_page.html', subjects=subjects)

@app.route('/add_subject', methods=['GET', 'POST'])
def add_new_subject():
    if request.method == 'POST':
        subject_title = request.form['subject_title']
        description = request.form['description']
        subject = Subject(subject_title=subject_title, description=description)
        db.session.add(subject)
        db.session.commit()
        return redirect(url_for('eraf_subject'))
    return render_template('add_new_subject.html')

@app.route('/edit_subject/<int:subject_id>', methods=['GET', 'POST'])
def edit_eraf_subject(subject_id):
    subject = Subject.query.get(subject_id)
    if request.method == 'POST':
        subject.subject_title = request.form['subject_title']
        subject.description = request.form['description']
        db.session.commit()
        return redirect(url_for('eraf_subject'))
    return render_template('edit_same_subject.html', subject=subject)

@app.route('/delete_subject/<int:subject_id>')
def delete_eraf_subject(subject_id):
    subject = Subject.query.get(subject_id)
    db.session.delete(subject)
    db.session.commit()
    return redirect(url_for('eraf_subject'))


###########chapter page by Eraf####################
@app.route('/add_chapter/<int:subject_id>', methods=['GET', 'POST'])
def add_new_chapter(subject_id):
    subjects = Subject.query.get(subject_id)
    # print(subjects)
    if request.method == 'POST':
        chapter_title = request.form['chapter_title']
        description = request.form['description']
        chapter = Chapter(chapter_title=chapter_title, description=description, subject_id=subjects.id)
        db.session.add(chapter)
        db.session.commit()
        return redirect(url_for('eraf_subject'))
    return render_template('add_new_chapter.html', subjects=subjects)

@app.route('/edit_chapter/<int:chapter_id>', methods=['GET', 'POST'])
def edit_eraf_chapter(chapter_id):
    chapter = Chapter.query.get(chapter_id)
    if request.method == 'POST':
        chapter.chapter_title = request.form['chapter_title']
        chapter.description = request.form['description']
        db.session.commit()
        return redirect(url_for('eraf_subject'))
    return render_template('edit_same_chapter.html', chapter=chapter)

@app.route('/delete_chapter/<int:chapter_id>')
def delete_eraf_chapter(chapter_id):    
    chapter = Chapter.query.get(chapter_id)
    db.session.delete(chapter)    
    db.session.commit()
    return redirect(url_for('eraf_subject'))

############quiz page by Eraf####################
@app.route("/quiz", methods=['GET', 'POST'])
def eraf_quiz():
    quizes=Quiz.query.all()
    # print(quiz)
    chapters=Chapter.query.all()
    subjects=Subject.query.all()
    # print(chapter)
    # for chapter in chapters:    just for testing
    #     print(chapter.id,chapter.chapter_title,chapter.quiz)
    return render_template('eraf_quiz_page.html',quizes=quizes,chapters=chapters,subjects=subjects)

@app.route("/add_quiz/<int:chapter_id>", methods=['GET', 'POST'])
def add_new_quiz(chapter_id):
    chapters = Chapter.query.get(chapter_id)
    if request.method == 'POST':
        quiz_title = request.form['quiz_title']
        date_of_quiz = request.form['date_of_quiz']
        time_of_quiz = request.form['time_of_quiz']
        date_time_of_quiz = datetime.strptime(f"{date_of_quiz} {time_of_quiz}", "%Y-%m-%d %H:%M")
        remarks = request.form['remarks']
        quiz = Quiz(title=quiz_title, date_of_quiz=date_time_of_quiz, time_of_quiz=date_time_of_quiz, remarks=remarks, chapter_id=chapters.id)
        db.session.add(quiz)
        db.session.commit()
        return redirect(url_for('eraf_quiz'))
    return render_template('add_new_quiz.html', chapters=chapters)

@app.route("/edit_quiz/<int:quiz_id>", methods=['GET', 'POST'])
def edit_eraf_quiz(quiz_id):
    quiz = Quiz.query.get(quiz_id)
    if request.method == 'POST':
        quiz.title = request.form['quiz_title']
        date_of_quiz = request.form['date_of_quiz']
        time_of_quiz = request.form['time_of_quiz']
        date_time_of_quiz = datetime.strptime(f"{date_of_quiz} {time_of_quiz}", "%Y-%m-%d %H:%M")
        quiz.date_of_quiz = date_time_of_quiz
        quiz.time_of_quiz = date_time_of_quiz
        quiz.remarks = request.form['remarks']
        db.session.commit()
        return redirect(url_for('eraf_quiz'))
    return render_template('edit_same_quiz.html', quiz=quiz)

@app.route("/delete_quiz/<int:quiz_id>")
def delete_eraf_quiz(quiz_id):
    quiz = Quiz.query.get(quiz_id)
    db.session.delete(quiz)
    db.session.commit()
    return redirect(url_for('eraf_quiz'))
############quiz view page by Eraf####################
#############question page by Eraf####################
@app.route('/view_quiz/<int:quiz_id>', methods=['GET', 'POST'])
def view_eraf_quiz(quiz_id):
    quiz = Quiz.query.get(quiz_id)
    return render_template('view_same_quiz.html', quiz=quiz)

@app.route('/add_question/<int:quiz_id>', methods=['GET', 'POST'])
def add_new_question(quiz_id):
    quiz = Quiz.query.get(quiz_id)
    if request.method == 'POST':
        question_title = request.form.get('question_title')
        question_statement = request.form.get('question_statement')
        option1 = request.form.get('option1')
        option2 = request.form.get('option2')
        option3 = request.form.get('option3')
        option4 = request.form.get('option4')
        correct_option = request.form.get('correct_option')
        new_question = Question(
            quiz_id=quiz_id,
            question_title=question_title,
            question_statement=question_statement,
            option1=option1,
            option2=option2,
            option3=option3,
            option4=option4,
            correct_option=correct_option)
        db.session.add(new_question)
        db.session.commit()
        return redirect(url_for('view_eraf_quiz', quiz_id=quiz_id))
    return render_template('add_new_question.html', quiz=quiz)

@app.route('/edit_question/<int:question_id>', methods=['GET', 'POST'])
def edit_eraf_question(question_id):
    question = Question.query.get(question_id)
    if request.method == 'POST':
        question.question_title = request.form.get('question_title')
        question.question_statement = request.form.get('question_statement')
        question.option1 = request.form.get('option1')
        question.option2 = request.form.get('option2')
        question.option3 = request.form.get('option3')
        question.option4 = request.form.get('option4')
        question.correct_option = request.form.get('correct_option')
        db.session.commit()
        return redirect(url_for('view_eraf_quiz', quiz_id=question.quiz_id))
    return render_template('edit_same_question.html', question=question)

@app.route('/delete_question/<int:question_id>')
def delete_eraf_question(question_id):
    question = Question.query.get(question_id)
    db.session.delete(question)
    db.session.commit()
    return redirect(url_for('view_eraf_quiz', quiz_id=question.quiz_id))


##########user dashboard by Eraf####################
@app.route('/user')
@login_required
def user_dashboard():
    quizzes = Quiz.query.all()  # Fetch all quizzes

    # Fetch user's attempted quizzes from the Score table
    user_scores = Score.query.filter_by(user_id=current_user.user_id).all()
    
    # Convert scores into a dictionary {quiz_id: score}
    attempted_quizzes = {score.quiz_id: score.total_score for score in user_scores}
    
    # print(current_user.user_id)

    return render_template('user_dashboard.html', quizzes=quizzes, attempted_quizzes=attempted_quizzes)


@app.route('/start_quiz/<int:quiz_id>', methods=['GET'])
def start_eraf_quiz(quiz_id):
    quiz = Quiz.query.get(quiz_id)
    questions = Question.query.filter_by(quiz_id=quiz_id).all()

    # Fetch time_of_quiz from the database
    time_of_quiz = quiz.time_of_quiz  # Assuming it's stored as a datetime object
    # print(time_of_quiz)
    # Extract hours and minutes
    hours = time_of_quiz.hour
    minutes = time_of_quiz.minute
    # print(hours, minutes)
    # Convert to total seconds
    time = (hours * 3600) + (minutes * 60)

    # print(f"Quiz Time: {hours} hours, {minutes} minutes ({time} seconds)")

    return render_template('eraf_start_quiz.html', quiz=quiz, questions=questions, time=time)

@app.route('/submit_quiz/<int:quiz_id>', methods=['POST'])
@login_required
def submit_eraf_quiz(quiz_id):
    quiz = Quiz.query.get(quiz_id)
    questions = Question.query.filter_by(quiz_id=quiz_id).all()
    total_score = 0
    for question in questions:
        user_answer = request.form.get(f'q{question.id}')
        if user_answer == question.correct_option:
            total_score += 1
    total_score = int((total_score / len(questions)) * 100)
    score = Score(user_id=current_user.user_id, quiz_id=quiz_id, time_taken=datetime.now(), total_score=total_score)
    db.session.add(score)
    db.session.commit()
    return render_template('eraf_submit_quiz.html', quiz=quiz, total_score=total_score ,total_questions=len(questions)) 

#########score of particular user#######

# Route to display a user's scores with its old scores
@app.route('/user_scores/<int:user_id>')
@login_required  # If using authentication
def user_scores(user_id):
    if current_user.user_id != user_id:
        return redirect(url_for('user_dashboard')) 

    scores = Score.query.filter_by(user_id=user_id).all()

    if not scores:
        return redirect(url_for('user_dashboard'))
    
    

    # durations = []
    # for score in scores:
    #     quiz = Quiz.query.get(score.quiz_id)  # Get the quiz separately
    #     duration = score.time_taken - quiz.time_of_quiz  # Calculate duration
    #     durations.append(duration)
    # print(durations)
    # Extract quiz titles and scores for chart
    quiz_titles = [score.quiz.title for score in scores]
    total_scores = [score.total_score for score in scores]

    # Generate Summary Chart
    img = io.BytesIO()
    plt.figure(figsize=(6, 4))
    plt.bar(quiz_titles, total_scores, color='skyblue')
    plt.xlabel('Quiz Title')
    plt.ylabel('Score')
    plt.title('Quiz Performance Summary')
    plt.xticks(rotation=45, ha='right')
    plt.tight_layout()
    plt.savefig(img, format='png')
    img.seek(0)
    chart_url = base64.b64encode(img.getvalue()).decode()

    return render_template('eraf_user_score.html', scores=scores, chart_url=chart_url)


@app.route('/user_profile')
@login_required
def eraf_user_profile():
    return render_template('eraf_user_profile.html')

if __name__ == '__main__':
    app.run(debug=True)
