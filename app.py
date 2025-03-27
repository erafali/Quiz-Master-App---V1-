from flask import Flask, render_template, request, redirect, url_for
from flask_login import LoginManager, login_user, login_required, logout_user, current_user
from datetime import datetime
from models import db,User, Score, Quiz, Chapter, Subject, Question,Admin

import matplotlib
import matplotlib.pyplot as plt


import seaborn as sns
import os
matplotlib.use('Agg')



app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///erafdatabase.db'

app.config['CHART_FOLDER'] = os.path.join('static','eraf_plots')
os.makedirs(app.config['CHART_FOLDER'], exist_ok=True)

app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['SECRET_KEY'] = 'ERAF_secret_key_is a secret'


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
    
    if not admin:
        admin = Admin(username='eraf@iitm.ac.in', password='eraf7896')
        db.session.add(admin)
        db.session.commit()
    return render_template('mainpage.html') 

@app.route('/admin')
def admin_dashboard():
    return render_template('admin_dashboard.html')


@app.route('/admin_profile')
def admin_profile():
    admin = Admin.query.filter_by(username='eraf@iitm.ac.in').first()
    return render_template('admin_eraf_profile.html', admin=admin)

@app.route('/login', methods=['GET', 'POST'])
def login():
    error = None  

    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')

        if not username or not password:
            error = "Please enter both username and password."
            return render_template('login.html', error=error)

        
        admin = Admin.query.filter_by(username=username).first()
        if admin:
            if admin.password == password:  
                return redirect(url_for('admin_dashboard'))
            else:
                error = "Invalid admin credentials."

       
        else:
            user = User.query.filter_by(username=username).first()
            if user:
                if user.password == password: 
                    login_user(user)
                    return redirect(url_for('user_dashboard'))
                else:
                    error = "Invalid username or password."
            else:
                error = "Username not found. Please sign up."

    return render_template('login.html', error=error)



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
    quizzes=Quiz.query.all()
    chapters=Chapter.query.all()
    subjects=Subject.query.all()
   
    return render_template('eraf_quiz_page.html',quizzes=quizzes,chapters=chapters,subjects=subjects)

@app.route("/add_quiz", methods=['GET', 'POST'])
def add_new_quiz():
    chapters=Chapter.query.all()
    if request.method == 'POST':
        quiz_title = request.form['quiz_title']
        chapter_id = request.form['chapter_id']
        date_of_quiz = request.form['date_of_quiz']
        time_of_quiz = request.form['time_of_quiz']
        date_time_of_quiz = datetime.strptime(f"{date_of_quiz} {time_of_quiz}", "%Y-%m-%d %H:%M")
        remarks = request.form['remarks']

        chapter = Chapter.query.get(chapter_id)
        if chapter is None:
            return "Error: Chapter does not exist", 400

        quiz = Quiz(title=quiz_title, chapter_id=chapter_id, date_of_quiz=date_time_of_quiz, time_of_quiz=date_time_of_quiz, remarks=remarks)
        db.session.add(quiz)
        db.session.commit()
        return redirect(url_for('eraf_quiz'))
    return render_template('add_new_quiz.html', chapters=chapters)

@app.route("/edit_quiz/<int:quiz_id>", methods=['GET', 'POST'])
def edit_eraf_quiz(quiz_id):
    quiz = Quiz.query.get(quiz_id)
    chpaters=Chapter.query.all()
    if request.method == 'POST':
        quiz.title = request.form['quiz_title']
        quiz.chapter_id = request.form['chapter_id']

        date_of_quiz = request.form['date_of_quiz']
        time_of_quiz = request.form['time_of_quiz']
        
        date_time_of_quiz = datetime.strptime(f"{date_of_quiz} {time_of_quiz}", "%Y-%m-%d %H:%M")
        quiz.date_of_quiz = date_time_of_quiz
        quiz.time_of_quiz = date_time_of_quiz
        quiz.remarks = request.form['remarks']
        db.session.commit()
        return redirect(url_for('eraf_quiz'))
    return render_template('edit_same_quiz.html', quiz=quiz, chapters=chpaters)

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
    quizzes = Quiz.query.all() 
    user_scores = Score.query.filter_by(user_id=current_user.user_id).all()
    attempted_quizzes = {score.quiz_id: score.total_score for score in user_scores}
    return render_template('user_dashboard.html', quizzes=quizzes, attempted_quizzes=attempted_quizzes)


@app.route('/start_quiz/<int:quiz_id>', methods=['GET'])
def start_eraf_quiz(quiz_id):
    quiz = Quiz.query.get(quiz_id)
    questions = Question.query.filter_by(quiz_id=quiz_id).all()
    if questions == []:
        return render_template("eraf_error.html", message="No questions available for this quiz.")
    time_of_quiz = quiz.time_of_quiz  
    hours = time_of_quiz.hour
    minutes = time_of_quiz.minute
    time = (hours * 3600) + (minutes * 60) # Convert hours and minutes to seconds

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

@app.route('/user_scores/<int:user_id>')
@login_required  
def user_scores(user_id):
    if current_user.user_id != user_id:
        return redirect(url_for('user_dashboard')) 
    userr = current_user.user_id
    subject_wise_quiz_attempts = {subject.subject_title: 0 for subject in Subject.query.all()}
    scores_data = []  
    quiz_attempts = Score.query.filter_by(user_id=userr).all()

    for attempt in quiz_attempts:
        subject_title = attempt.quiz.chapter.subject.subject_title
        subject_wise_quiz_attempts[subject_title] += 1
        date_of_attempt = attempt.time_taken.strftime('%Y-%m-%d')
        time_of_attempt = attempt.time_taken.strftime('%H:%M:%S')
        scores_data.append({
            "subject": subject_title,
            "quiz_title": attempt.quiz.title,
            "score": attempt.total_score,
            "date": date_of_attempt,
            "time": time_of_attempt
        })
    plt.figure(figsize=(8, 5))
    plt.bar(subject_wise_quiz_attempts.keys(), subject_wise_quiz_attempts.values(), color=['#007bff', '#28a745', '#dc3545'])
    plt.xlabel('Subjects')
    plt.ylabel('Number of Quizzes Attempted')
    plt.title('Quiz Attempts by Subject')
    plt.xticks(rotation=45) # Rotate x-axis labels
    plt.tight_layout()
    bar_chart_path = os.path.join(app.config['CHART_FOLDER'], 'subject_wise_quiz_attempts.png')
    plt.savefig(bar_chart_path)
    plt.close()

    return render_template(
        'eraf_user_score.html', 
        scores_data=scores_data, 
        total_attempts=len(quiz_attempts), 
        bar_chart_url=url_for('static', filename='eraf_plots/subject_wise_quiz_attempts.png')
    )
@app.route('/user_profile')
@login_required
def eraf_user_profile():
    return render_template('eraf_user_profile.html')


###############search feature by Eraf################
@app.route('/search_subject', methods=['GET'])
def search():
    query = request.args.get('query', '').strip()  
    if query:
        subjects = Subject.query.filter(Subject.subject_title.ilike(f"%{query}%")).all()

    elif query == '':
        return redirect(url_for('eraf_subject'))
    else:
        subjects = Subject.query.all() 
    
    return render_template('eraf_subject_page.html', subjects=subjects)

@app.route('/search_quiz', methods=['GET'])
def search_quiz():
    query = request.args.get('query', '').strip()  

    if query:
        quizzes = Quiz.query.filter(Quiz.title.ilike(f"%{query}%")).all()

    elif query == '':
        return redirect(url_for('eraf_quiz'))
    else:
        quizzes = Quiz.query.all() 
   

    return render_template('eraf_quiz_page.html', quizzes=quizzes)


##############search feature at user side ###############
@app.route('/search', methods=['GET'])
def eraf_search_user_dashboard():
    search_query = request.args.get('query', '').lower()
    quizzes = Quiz.query.all()

    if search_query:
        filtered_quizzes = [quiz for quiz in quizzes if search_query in quiz.title.lower() or search_query in quiz.chapter.subject.subject_title.lower()]
    elif search_query == '':
        return redirect('/user')
    else:
        filtered_quizzes = quizzes

    return render_template('user_dashboard.html', quizzes=filtered_quizzes)


###################manage user by eraf####################
@app.route('/manage_users')
def eraf_manage_users():
    users = User.query.all()
    return render_template('eraf_manage_users.html', users=users)

@app.route('/search_user', methods=['GET'])
def search_user():
    query = request.args.get('query', '').strip()  
    if query:
        users = User.query.filter(User.username.ilike(f"{query}%")).all()
    elif query == '':
        return redirect(url_for('eraf_manage_users'))
    else:
        users = User.query.all() 
    return render_template('eraf_manage_users.html', users=users)



@app.route('/user_summary')
def user_summary():
    subjects = Subject.query.all()

    subject_wise_attempts = {}
    for subject in subjects:
        attempts = (
            db.session.query(Score.user_id)
            .join(Quiz, Quiz.id == Score.quiz_id)
            .join(Chapter, Chapter.id == Quiz.chapter_id)
            .filter(Chapter.subject_id == subject.id)
            .count()
        )
        subject_wise_attempts[subject.subject_title] = attempts

    # print(subject_wise_attempts)
    subjects_wise_top_scorers = {}
    for subject in subjects:
        top_scorers = (
            db.session.query(db.func.max(Score.total_score))
            .join(Quiz, Quiz.id == Score.quiz_id)
            .join(Chapter, Chapter.id == Quiz.chapter_id)
            .filter(Chapter.subject_id == subject.id)
            .all()
        )
        subjects_wise_top_scorers[subject.subject_title] = top_scorers[0][0]

    print(subjects_wise_top_scorers)
    
    pie_labels =[]
    pie_values = []

    for subject, attempts in subject_wise_attempts.items():
        if attempts > 0:
            pie_labels.append(subject)
            pie_values.append(attempts)
    
    bar_labels = []
    bar_values = []

    for subject, top_scorer in subjects_wise_top_scorers.items():
        if top_scorer is not None:
            bar_labels.append(subject)
            bar_values.append(top_scorer)


    plt.figure(figsize=(6, 4))
    sns.barplot(x=bar_labels, y=bar_values)
    plt.xlabel('Subject')
    plt.ylabel('Top Scorer')
    plt.title('Top Scorers by Subject')
    bar_chart_path = os.path.join(app.config['CHART_FOLDER'], 'bar_chart.png')
    plt.savefig(bar_chart_path)
    plt.close()

    plt.figure(figsize=(6, 4))
    plt.pie(pie_values, labels=pie_labels, autopct='%1.1f%%')
    plt.axis('equal')
    plt.title('Subject Wise User Attempts')
    pie_chart_path = os.path.join(app.config['CHART_FOLDER'], 'pie_chart.png')
    plt.savefig(pie_chart_path)
    plt.close()

    bar_chart_url = url_for('static', filename='eraf_plots/bar_chart.png')
    pie_chart_url = url_for('static', filename='eraf_plots/pie_chart.png')

    return render_template('eraf_user_summary.html', bar_chart_url=bar_chart_url, pie_chart_url=pie_chart_url)



if __name__ == '__main__':
    app.run(debug=True)






