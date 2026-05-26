import sys
import os

# 将项目根目录加入 Python 路径，使得直接运行脚本时也能导入 ai_interview 包
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from flask import Flask, request, jsonify, render_template, session
import sqlite3
from datetime import datetime
import json

app = Flask(__name__)

# 导入config
import ai_interview.config as config_module
app.config.from_object(config_module.Config)
app.secret_key = 'ai_interview_secret_key_2024'

def get_db():
    conn = sqlite3.connect(app.config['DATABASE'])
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db()
    cursor = conn.cursor()
    cursor.executescript('''
        CREATE TABLE IF NOT EXISTS job_descriptions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            company TEXT,
            requirements TEXT,
            responsibilities TEXT,
            created_time DATETIME DEFAULT CURRENT_TIMESTAMP
        );

        CREATE TABLE IF NOT EXISTS interviews (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            jd_id INTEGER REFERENCES job_descriptions(id),
            status TEXT DEFAULT 'pending',
            questions TEXT,
            current_question_index INTEGER DEFAULT 0,
            answers TEXT,
            score REAL,
            feedback TEXT,
            started_at DATETIME,
            ended_at DATETIME
        );

        CREATE TABLE IF NOT EXISTS interview_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            interview_id INTEGER REFERENCES interviews(id),
            question TEXT,
            answer TEXT,
            score REAL,
            suggestions TEXT,
            timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
        );

        CREATE TABLE IF NOT EXISTS resume_analysis (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            content TEXT,
            target_job TEXT,
            score REAL,
            analysis_result TEXT,
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP
        );

        CREATE TABLE IF NOT EXISTS career_plans (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            skills TEXT,
            experience TEXT,
            goals TEXT,
            plan_result TEXT,
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP
        );

        CREATE TABLE IF NOT EXISTS question_practices (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            question_id TEXT,
            category TEXT,
            practiced_at DATETIME DEFAULT CURRENT_TIMESTAMP
        );
    ''')
    conn.commit()
    conn.close()

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/interview')
def interview_page():
    return render_template('interview.html')

# ============ 简历分析 API ============
@app.route('/api/resume/analyze', methods=['POST'])
def analyze_resume():
    # 检查是否有文件上传
    if 'file' in request.files:
        file = request.files['file']
        target_job = request.form.get('target_job', '')

        if not file or not file.filename:
            return jsonify({'error': 'No file provided'}), 400

        # 读取文件内容
        file_content = file.read()
        file_name = file.filename

        from ai_interview.services.resume_agent import ResumeAgent
        agent = ResumeAgent()
        result = agent.analyze_resume(file_content, target_job, file_name)

        # 保存分析记录
        conn = get_db()
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO resume_analysis (content, target_job, score, analysis_result)
            VALUES (?, ?, ?, ?)
        ''', (file_name, target_job, result.get('score', 0), json.dumps(result)))
        conn.commit()
        conn.close()

        return jsonify({'success': True, 'result': result})

    # 普通文本模式
    data = request.json
    resume_content = data.get('content', '')
    target_job = data.get('target_job', '')

    if not resume_content:
        return jsonify({'error': 'Resume content is required'}), 400

    from ai_interview.services.resume_agent import ResumeAgent
    agent = ResumeAgent()
    result = agent.analyze_resume(resume_content, target_job)

    # 保存分析记录
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute('''
        INSERT INTO resume_analysis (content, target_job, score, analysis_result)
        VALUES (?, ?, ?, ?)
    ''', (resume_content, target_job, result.get('score', 0), json.dumps(result)))
    conn.commit()
    conn.close()

    return jsonify({'success': True, 'result': result})

# ============ 职业规划 API ============
@app.route('/api/career/plan', methods=['POST'])
def plan_career():
    data = request.json
    skills = data.get('skills', '')
    experience = data.get('experience', '')
    goals = data.get('goals', '')

    from ai_interview.services.career_agent import CareerAgent
    agent = CareerAgent()
    result = agent.plan_career(skills, experience, goals)

    # 保存规划记录
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute('''
        INSERT INTO career_plans (skills, experience, goals, plan_result)
        VALUES (?, ?, ?, ?)
    ''', (skills, experience, goals, json.dumps(result)))
    conn.commit()
    conn.close()

    return jsonify({'success': True, 'result': result})

# ============ JD解析 API ============
@app.route('/api/jd/parse', methods=['POST'])
def parse_jd():
    data = request.json
    jd_content = data.get('content', '')

    if not jd_content:
        return jsonify({'error': 'JD content is required'}), 400

    from ai_interview.services.jd_agent import JDAgent
    agent = JDAgent()
    result = agent.parse_jd(jd_content)

    return jsonify({'success': True, 'result': result})

# ============ 题库练习 API ============
@app.route('/api/questions/positions', methods=['GET'])
def get_positions():
    """获取所有职位"""
    from ai_interview.services.question_bank_agent import QuestionBankAgent
    agent = QuestionBankAgent()
    positions = agent.get_job_positions()
    stats = agent.get_job_position_stats()
    return jsonify({'success': True, 'positions': positions, 'stats': stats})

@app.route('/api/questions', methods=['GET'])
def get_questions():
    category = request.args.get('category')
    job_position = request.args.get('job_position')
    difficulty = request.args.get('difficulty')
    limit = int(request.args.get('limit', 10))

    from ai_interview.services.question_bank_agent import QuestionBankAgent
    agent = QuestionBankAgent()

    questions = agent.get_questions(category=category, job_position=job_position, difficulty=difficulty, limit=limit)

    return jsonify({'success': True, 'questions': questions})

@app.route('/api/questions/categories', methods=['GET'])
def get_categories():
    from ai_interview.services.question_bank_agent import QuestionBankAgent
    agent = QuestionBankAgent()
    categories = agent.get_categories()
    return jsonify({'success': True, 'categories': categories})

@app.route('/api/questions/random', methods=['GET'])
def get_random_questions():
    count = int(request.args.get('count', 5))

    from ai_interview.services.question_bank_agent import QuestionBankAgent
    agent = QuestionBankAgent()
    questions = agent.get_random_questions(count)

    return jsonify({'success': True, 'questions': questions})

@app.route('/api/questions/<question_id>/answer', methods=['GET'])
def get_question_answer(question_id):
    from ai_interview.services.question_bank_agent import QuestionBankAgent
    agent = QuestionBankAgent()
    answer = agent.get_answer(question_id)

    if not answer:
        return jsonify({'error': 'Question not found'}), 404

    return jsonify({'success': True, 'answer': answer})

@app.route('/api/questions/generate', methods=['POST'])
def generate_custom_questions():
    """根据用户自定义职位生成题库"""
    data = request.json
    job_title = data.get('job_title', '')
    requirements = data.get('requirements', '')
    responsibilities = data.get('responsibilities', '')
    count = int(data.get('count', 5))

    if not job_title:
        return jsonify({'error': 'job_title is required'}), 400

    from ai_interview.services.interview_agent import InterviewAgent
    agent = InterviewAgent()
    questions = agent.generate_job_custom_questions(job_title, requirements, responsibilities, count)

    if not questions:
        return jsonify({'error': 'Failed to generate questions'}), 500

    return jsonify({'success': True, 'questions': questions})

# ============ 面试记录 API ============
@app.route('/api/history', methods=['GET'])
def get_interview_history():
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute('''
        SELECT i.*, jd.title as job_title, jd.company
        FROM interviews i
        LEFT JOIN job_descriptions jd ON i.jd_id = jd.id
        WHERE i.status = 'completed'
        ORDER BY i.ended_at DESC
        LIMIT 50
    ''')
    interviews = [dict(row) for row in cursor.fetchall()]
    conn.close()

    return jsonify({'success': True, 'history': interviews})

@app.route('/api/interview/list', methods=['GET'])
def get_all_interviews():
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute('''
        SELECT i.*, jd.title as job_title, jd.company
        FROM interviews i
        LEFT JOIN job_descriptions jd ON i.jd_id = jd.id
        ORDER BY i.started_at DESC
        LIMIT 50
    ''')
    interviews = [dict(row) for row in cursor.fetchall()]
    conn.close()

    return jsonify({'success': True, 'interviews': interviews})

# ============ 以下是原有API ============
@app.route('/api/job-description', methods=['POST'])
def create_job_description():
    data = request.json
    title = data.get('title', '')
    company = data.get('company', '')
    requirements = data.get('requirements', '')
    responsibilities = data.get('responsibilities', '')

    if not title:
        return jsonify({'error': 'Job title is required'}), 400

    conn = get_db()
    cursor = conn.cursor()
    cursor.execute('''
        INSERT INTO job_descriptions (title, company, requirements, responsibilities)
        VALUES (?, ?, ?, ?)
    ''', (title, company, requirements, responsibilities))
    jd_id = cursor.lastrowid
    conn.commit()
    conn.close()

    return jsonify({'success': True, 'jd_id': jd_id}), 200

@app.route('/api/interview/start', methods=['POST'])
def start_interview():
    data = request.json
    jd_id = data.get('jd_id')

    if not jd_id:
        return jsonify({'error': 'jd_id is required'}), 400

    conn = get_db()
    cursor = conn.cursor()

    cursor.execute('SELECT * FROM job_descriptions WHERE id = ?', (jd_id,))
    jd = cursor.fetchone()

    if not jd:
        conn.close()
        return jsonify({'error': 'Job Description not found'}), 404

    from ai_interview.services.interview_agent import InterviewAgent
    agent = InterviewAgent()
    questions = agent.generate_questions(
        job_title=jd['title'],
        requirements=jd['requirements'] or '',
        responsibilities=jd['responsibilities'] or ''
    )

    cursor.execute('''
        INSERT INTO interviews (jd_id, status, questions, started_at)
        VALUES (?, ?, ?, ?)
    ''', (jd_id, 'in_progress', json.dumps(questions), datetime.now().isoformat()))
    interview_id = cursor.lastrowid
    conn.commit()
    conn.close()

    session['interview_id'] = interview_id

    return jsonify({
        'success': True,
        'interview_id': interview_id,
        'questions_count': len(questions),
        'first_question': questions[0] if questions else None
    }), 200

@app.route('/api/interview/<int:interview_id>/question', methods=['GET'])
def get_current_question(interview_id):
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM interviews WHERE id = ?', (interview_id,))
    interview = cursor.fetchone()

    if not interview:
        conn.close()
        return jsonify({'error': 'Interview not found'}), 404

    questions = json.loads(interview['questions']) if interview['questions'] else []
    current_index = interview['current_question_index'] or 0

    if current_index >= len(questions):
        conn.close()
        return jsonify({
            'success': True,
            'status': 'completed',
            'message': 'All questions answered'
        })

    question = questions[current_index]
    conn.close()

    return jsonify({
        'success': True,
        'question': question,
        'current_index': current_index,
        'total_questions': len(questions),
        'progress': f"{current_index + 1}/{len(questions)}"
    })

@app.route('/api/interview/<int:interview_id>/answer', methods=['POST'])
def submit_answer(interview_id):
    data = request.json
    answer = data.get('answer', '')

    if not answer:
        return jsonify({'error': 'Answer is required'}), 400

    conn = get_db()
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM interviews WHERE id = ?', (interview_id,))
    interview = cursor.fetchone()

    if not interview:
        conn.close()
        return jsonify({'error': 'Interview not found'}), 404

    questions = json.loads(interview['questions']) if interview['questions'] else []
    current_index = interview['current_question_index'] or 0

    if current_index >= len(questions):
        conn.close()
        return jsonify({'success': True, 'status': 'completed', 'message': 'Interview finished'})

    from ai_interview.services.interview_agent import InterviewAgent
    agent = InterviewAgent()
    question = questions[current_index]

    evaluation = agent.evaluate_answer(
        question=question,
        answer=answer
    )

    cursor.execute('''
        INSERT INTO interview_history (interview_id, question, answer, score, suggestions)
        VALUES (?, ?, ?, ?, ?)
    ''', (interview_id, question, answer, evaluation['score'], json.dumps(evaluation['suggestions'])))

    cursor.execute('''
        UPDATE interviews
        SET current_question_index = ?
        WHERE id = ?
    ''', (current_index + 1, interview_id))

    conn.commit()
    conn.close()

    return jsonify({
        'success': True,
        'evaluation': evaluation,
        'next_question': questions[current_index + 1] if current_index + 1 < len(questions) else None,
        'is_complete': current_index + 1 >= len(questions)
    })

@app.route('/api/interview/<int:interview_id>/finish', methods=['POST'])
def finish_interview(interview_id):
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM interviews WHERE id = ?', (interview_id,))
    interview = cursor.fetchone()

    if not interview:
        conn.close()
        return jsonify({'error': 'Interview not found'}), 404

    cursor.execute('SELECT * FROM interview_history WHERE interview_id = ? ORDER BY timestamp', (interview_id,))
    history = [dict(row) for row in cursor.fetchall()]

    from ai_interview.services.interview_agent import InterviewAgent
    agent = InterviewAgent()
    final_report = agent.generate_final_report(interview_id, history)

    cursor.execute('''
        UPDATE interviews
        SET status = 'completed',
            score = ?,
            feedback = ?,
            ended_at = ?
        WHERE id = ?
    ''', (final_report['total_score'], final_report['feedback'], datetime.now().isoformat(), interview_id))

    conn.commit()
    conn.close()

    return jsonify({'success': True, 'report': final_report})

@app.route('/api/interview/<int:interview_id>/report', methods=['GET'])
def get_interview_report(interview_id):
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM interviews WHERE id = ?', (interview_id,))
    interview = cursor.fetchone()

    if not interview:
        conn.close()
        return jsonify({'error': 'Interview not found'}), 404

    cursor.execute('SELECT * FROM interview_history WHERE interview_id = ? ORDER BY timestamp', (interview_id,))
    history = [dict(row) for row in cursor.fetchall()]

    conn.close()

    return jsonify({
        'success': True,
        'interview': dict(interview),
        'history': history,
        'score': interview['score'],
        'feedback': interview['feedback']
    })

@app.route('/api/job-descriptions', methods=['GET'])
def get_job_descriptions():
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM job_descriptions ORDER BY created_time DESC')
    jds = [dict(row) for row in cursor.fetchall()]
    conn.close()
    return jsonify({'success': True, 'job_descriptions': jds})

if __name__ == '__main__':
    init_db()
    app.run(debug=True, host='0.0.0.0', port=5000)