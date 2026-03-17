from flask import Flask, render_template, request, jsonify, send_file, session, redirect, url_for, flash
import subprocess
import os
import uuid
from functools import wraps

app = Flask(__name__)
app.secret_key = 'super_secret_internship_key' # Needed for sessions
app.config['UPLOAD_FOLDER'] = 'static/certificates'

# Simple in-memory database for users to make sign in work properly but free for everyone
users_db = {} 

# Login decorator to protect routes
def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user' not in session:
            return redirect(url_for('login', next=request.url))
        return f(*args, **kwargs)
    return decorated_function

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/courses')
def courses():
    return render_template('courses.html')

@app.route('/videos')
def videos():
    return render_template('videos.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']
        if email in users_db and users_db[email]['password'] == password:
            session['user'] = users_db[email]['name']
            session['email'] = email
            return redirect(url_for('index'))
        else:
            flash('Invalid email or password', 'error')
    return render_template('login.html')

@app.route('/signup', methods=['GET', 'POST'])
def signup():
    if request.method == 'POST':
        name = request.form['name']
        email = request.form['email']
        password = request.form['password']
        if email in users_db:
            flash('Email already registered', 'error')
        else:
            users_db[email] = {'name': name, 'password': password}
            session['user'] = name
            session['email'] = email
            return redirect(url_for('index'))
    return render_template('signup.html')

@app.route('/logout')
def logout():
    session.pop('user', None)
    session.pop('email', None)
    return redirect(url_for('index'))

@app.route('/quiz/<course_id>')
@login_required
def course_quiz(course_id):
    # Depending on course_id, we render the quiz
    quizzes = {
        'react': {
            'title': 'React & Web Dev Quiz',
            'questions': [
                {'q': 'What is used to pass data to a component from outside?', 'options': ['setState', 'Render', 'Props', 'PropTypes'], 'ans': 'Props', 'correct': 2},
                {'q': 'React is mainly used for building?', 'options': ['Database', 'User Interface', 'Design Platform', 'Routing'], 'ans': 'User Interface', 'correct': 1},
                {'q': 'What does DOM stand for?', 'options': ['Document Object Model', 'Data Object Model', 'Document Oriented Model', 'Deep Object Model'], 'ans': 'Document Object Model', 'correct': 0}
            ],
            'cert_name': 'Full Stack Web Development'
        },
        'ml': {
            'title': 'Machine Learning Quiz',
            'questions': [
                {'q': 'What is a neural network inspired by?', 'options': ['Human Brain', 'CPU', 'Filesystem', 'Trees'], 'ans': 'Human Brain', 'correct': 0},
                {'q': 'Which library is not typically used for ML in Python?', 'options': ['TensorFlow', 'PyTorch', 'Scikit-Learn', 'Flask'], 'ans': 'Flask', 'correct': 3},
                {'q': 'What does CNN stand for?', 'options': ['Central Node Network', 'Convolutional Neural Network', 'Computer Net Navigation', 'Cost Null Network'], 'ans': 'Convolutional Neural Network', 'correct': 1}
            ],
            'cert_name': 'Machine Learning Engineering'
        },
        'aws': {
            'title': 'Cloud & DevOps Quiz',
            'questions': [
                {'q': 'What is Docker primarily used for?', 'options': ['Database hosting', 'Containerization', 'Web browsing', 'Excel sheets'], 'ans': 'Containerization', 'correct': 1},
                {'q': 'Which AWS service is an object storage?', 'options': ['EC2', 'S3', 'RDS', 'Lambda'], 'ans': 'S3', 'correct': 1},
                {'q': 'What does CI/CD stand for?', 'options': ['Continuous Integration/Deployment', 'Central Input/Data', 'Computer Internal/Drive', 'Cost Increment/Decrement'], 'ans': 'Continuous Integration/Deployment', 'correct': 0}
            ],
            'cert_name': 'Cloud Computing & DevOps'
        },
        'webdesign': {
            'title': 'Web Design & UI/UX Quiz',
            'questions': [
                {'q': 'What is Figma primarily used for?', 'options': ['Database Management', 'UI/UX Design', 'Backend Development', 'Server Hosting'], 'ans': 'UI/UX Design', 'correct': 1},
                {'q': 'What does UI stand for?', 'options': ['Unified Interface', 'User Interaction', 'User Interface', 'Universal Identity'], 'ans': 'User Interface', 'correct': 2},
                {'q': 'Which of these is a CSS framework?', 'options': ['React', 'Node.js', 'Tailwind', 'MongoDB'], 'ans': 'Tailwind', 'correct': 2}
            ],
            'cert_name': 'Web Design Architecture'
        },
        'skilltech': {
            'title': 'Skill Based Technology Quiz',
            'questions': [
                {'q': 'Which command is used to save changes in Git?', 'options': ['git add', 'git commit', 'git push', 'git save'], 'ans': 'git commit', 'correct': 1},
                {'q': 'What tool is commonly used to test APIs?', 'options': ['Figma', 'Docker', 'Postman', 'Notepad'], 'ans': 'Postman', 'correct': 2},
                {'q': 'What is the purpose of Agile?', 'options': ['Iterative Development', 'Database Querying', 'Server Hosting', 'Styling web pages'], 'ans': 'Iterative Development', 'correct': 0}
            ],
            'cert_name': 'Skill Based Technology & Tools'
        }
    }
    
    if course_id not in quizzes:
        return "Quiz not found", 404
        
    quiz_data = quizzes[course_id]
    return render_template('quiz.html', course_id=course_id, quiz=quiz_data)

@app.route('/submit_quiz', methods=['POST'])
@login_required
def submit_quiz():
    try:
        data = request.json
        course_id = data.get('course_id')
        score = int(data.get('score', 0))
        total = int(data.get('total', 1))
        
        passed = (float(score) / float(total)) >= 0.6  # 60% to pass
        
        certificate_url = ""
        if passed:
             cert_id = str(uuid.uuid4())[:8]
             cert_course = course_id.upper()
             if course_id == 'react': cert_course = 'Full Stack Web Development'
             if course_id == 'ml': cert_course = 'Machine Learning Engineering'
             if course_id == 'aws': cert_course = 'Cloud Computing & DevOps'
             if course_id == 'webdesign': cert_course = 'Web Design Architecture'
             if course_id == 'skilltech': cert_course = 'Skill Based Technology & Tools'
             
             certificate_url = f"/certificate?name={session['user']}&id={cert_id}&course={cert_course}"
             
        return jsonify({
            'score': score,
            'passed': passed,
            'certificate_url': certificate_url
        })

    except Exception as e:
         return jsonify({'error': str(e)}), 500

@app.route('/certificate')
def certificate():
    name = request.args.get('name', 'Student')
    cert_id = request.args.get('id', 'N/A')
    course_name = request.args.get('course', 'Computer Science Engineering Mock Evaluation')
    return render_template('certificate.html', name=name, cert_id=cert_id, course_name=course_name)

if __name__ == '__main__':
    app.run(debug=True)
