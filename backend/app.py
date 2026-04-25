from flask import Flask, request, jsonify
from flask_cors import CORS
import sqlite3
import json
import os
import random
from datetime import datetime, timedelta
from contextlib import contextmanager

app = Flask(__name__)
CORS(app)

DATABASE = 'quiz.db'

@contextmanager
def get_db():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
    finally:
        conn.close()

def migrate_db():
    with get_db() as db:
        cursor = db.cursor()
        
        try:
            cursor.execute("ALTER TABLE wrong_answers ADD COLUMN streak INTEGER DEFAULT 0")
        except sqlite3.OperationalError:
            pass
        
        try:
            cursor.execute("ALTER TABLE wrong_answers ADD COLUMN next_review_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP")
        except sqlite3.OperationalError:
            pass
        
        db.commit()

def init_db():
    with get_db() as db:
        cursor = db.cursor()
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS questions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                type TEXT NOT NULL,
                content TEXT NOT NULL,
                options TEXT,
                answer TEXT NOT NULL,
                explanation TEXT,
                category TEXT,
                is_favorite BOOLEAN DEFAULT 0,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS answers (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                question_id INTEGER NOT NULL,
                user_answer TEXT NOT NULL,
                is_correct BOOLEAN NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (question_id) REFERENCES questions (id)
            )
        ''')
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS wrong_answers (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                question_id INTEGER NOT NULL,
                user_answer TEXT NOT NULL,
                streak INTEGER DEFAULT 0,
                next_review_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (question_id) REFERENCES questions (id)
            )
        ''')
        
        db.commit()
    migrate_db()

def seed_data():
    with get_db() as db:
        cursor = db.cursor()
        cursor.execute('SELECT COUNT(*) FROM questions')
        count = cursor.fetchone()[0]
        
        if count == 0:
            sample_questions = [
                {
                    'type': 'single',
                    'content': 'Python中，以下哪个数据类型是不可变的？',
                    'options': json.dumps(['list', 'dict', 'tuple', 'set']),
                    'answer': '2',
                    'explanation': '在Python中，tuple（元组）是不可变的数据类型，一旦创建就不能修改其元素。而list、dict、set都是可变的数据类型。',
                    'category': 'Python基础'
                },
                {
                    'type': 'single',
                    'content': '以下哪个不是HTTP协议的请求方法？',
                    'options': json.dumps(['GET', 'POST', 'PUT', 'PUSH']),
                    'answer': '3',
                    'explanation': 'HTTP协议的标准请求方法包括GET、POST、PUT、DELETE、HEAD、OPTIONS、PATCH、TRACE、CONNECT等，但不包括PUSH。',
                    'category': '网络协议'
                },
                {
                    'type': 'multiple',
                    'content': '以下哪些是JavaScript的数据类型？',
                    'options': json.dumps(['String', 'Number', 'Boolean', 'Character']),
                    'answer': '0,1,2',
                    'explanation': 'JavaScript的基本数据类型包括String、Number、Boolean、Undefined、Null、Symbol和BigInt。Character不是JavaScript的独立数据类型。',
                    'category': 'JavaScript'
                },
                {
                    'type': 'multiple',
                    'content': '以下哪些是CSS的选择器类型？',
                    'options': json.dumps(['类选择器', 'ID选择器', '标签选择器', '属性选择器']),
                    'answer': '0,1,2,3',
                    'explanation': 'CSS支持多种选择器类型，包括类选择器（.class）、ID选择器（#id）、标签选择器（element）、属性选择器（[attribute]）等。',
                    'category': 'CSS'
                },
                {
                    'type': 'judge',
                    'content': '在Java中，接口可以有构造方法。',
                    'options': None,
                    'answer': 'false',
                    'explanation': '在Java中，接口不能有构造方法。接口是一种完全抽象的类型，只能定义方法签名，不能有实现，也不能有构造方法。',
                    'category': 'Java'
                },
                {
                    'type': 'judge',
                    'content': 'Git是一种集中式版本控制系统。',
                    'options': None,
                    'answer': 'false',
                    'explanation': 'Git是一种分布式版本控制系统，每个开发者都有完整的代码仓库副本。而集中式版本控制系统如SVN则依赖中央服务器。',
                    'category': '版本控制'
                },
                {
                    'type': 'fill',
                    'content': 'HTML5中新增的语义化标签，用于定义页面的页脚部分，这个标签是______。',
                    'options': None,
                    'answer': 'footer',
                    'explanation': 'HTML5新增了多个语义化标签，包括header、nav、main、section、article、aside、footer等。其中footer标签用于定义页面或区块的页脚部分。',
                    'category': 'HTML'
                },
                {
                    'type': 'fill',
                    'content': '在Python中，用于定义匿名函数的关键字是______。',
                    'options': None,
                    'answer': 'lambda',
                    'explanation': '在Python中，lambda关键字用于创建匿名函数。lambda函数可以接受任意数量的参数，但只能有一个表达式。例如：lambda x: x**2 定义了一个计算平方的匿名函数。',
                    'category': 'Python基础'
                },
                {
                    'type': 'single',
                    'content': '以下哪个不是关系型数据库？',
                    'options': json.dumps(['MySQL', 'PostgreSQL', 'MongoDB', 'Oracle']),
                    'answer': '2',
                    'explanation': 'MongoDB是一种NoSQL文档数据库，不是关系型数据库。而MySQL、PostgreSQL、Oracle都是关系型数据库，它们使用表格来存储数据，并通过SQL进行查询。',
                    'category': '数据库'
                },
                {
                    'type': 'judge',
                    'content': '在TCP/IP协议栈中，TCP协议工作在传输层，IP协议工作在网络层。',
                    'options': None,
                    'answer': 'true',
                    'explanation': '在TCP/IP协议栈中，TCP（传输控制协议）工作在传输层，负责可靠的数据传输；IP（网际协议）工作在网络层，负责路由和寻址。',
                    'category': '网络协议'
                }
            ]
            
            for q in sample_questions:
                cursor.execute('''
                    INSERT INTO questions (type, content, options, answer, explanation, category)
                    VALUES (?, ?, ?, ?, ?, ?)
                ''', (q['type'], q['content'], q['options'], q['answer'], q['explanation'], q['category']))
            
            db.commit()

@app.route('/api/questions', methods=['GET'])
def get_questions():
    with get_db() as db:
        cursor = db.cursor()
        
        search = request.args.get('search', '')
        category = request.args.get('category', '')
        
        query = 'SELECT * FROM questions WHERE 1=1'
        params = []
        
        if search:
            query += ' AND (content LIKE ? OR explanation LIKE ?)'
            params.extend(['%' + search + '%', '%' + search + '%'])
        
        if category:
            query += ' AND category = ?'
            params.append(category)
        
        query += ' ORDER BY created_at DESC'
        
        cursor.execute(query, params)
        rows = cursor.fetchall()
        
        questions = []
        for row in rows:
            question = dict(row)
            if question['options']:
                question['options'] = json.loads(question['options'])
            questions.append(question)
        
        return jsonify(questions)

@app.route('/api/questions/<int:question_id>', methods=['GET'])
def get_question(question_id):
    with get_db() as db:
        cursor = db.cursor()
        cursor.execute('SELECT * FROM questions WHERE id = ?', (question_id,))
        row = cursor.fetchone()
        
        if not row:
            return jsonify({'error': '题目不存在'}), 404
        
        question = dict(row)
        if question['options']:
            question['options'] = json.loads(question['options'])
        
        return jsonify(question)

@app.route('/api/questions', methods=['POST'])
def create_question():
    data = request.json
    
    with get_db() as db:
        cursor = db.cursor()
        
        options = json.dumps(data.get('options')) if data.get('options') else None
        
        cursor.execute('''
            INSERT INTO questions (type, content, options, answer, explanation, category)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', (
            data['type'],
            data['content'],
            options,
            data['answer'],
            data.get('explanation', ''),
            data.get('category', '')
        ))
        
        db.commit()
        question_id = cursor.lastrowid
        
        return jsonify({'id': question_id, 'message': '创建成功'}), 201

@app.route('/api/questions/<int:question_id>', methods=['PUT'])
def update_question(question_id):
    data = request.json
    
    with get_db() as db:
        cursor = db.cursor()
        
        cursor.execute('SELECT * FROM questions WHERE id = ?', (question_id,))
        if not cursor.fetchone():
            return jsonify({'error': '题目不存在'}), 404
        
        options = json.dumps(data.get('options')) if data.get('options') else None
        
        cursor.execute('''
            UPDATE questions 
            SET type = ?, content = ?, options = ?, answer = ?, explanation = ?, category = ?, updated_at = CURRENT_TIMESTAMP
            WHERE id = ?
        ''', (
            data['type'],
            data['content'],
            options,
            data['answer'],
            data.get('explanation', ''),
            data.get('category', ''),
            question_id
        ))
        
        db.commit()
        
        return jsonify({'message': '更新成功'})

@app.route('/api/questions/<int:question_id>', methods=['DELETE'])
def delete_question(question_id):
    with get_db() as db:
        cursor = db.cursor()
        
        cursor.execute('SELECT * FROM questions WHERE id = ?', (question_id,))
        if not cursor.fetchone():
            return jsonify({'error': '题目不存在'}), 404
        
        cursor.execute('DELETE FROM wrong_answers WHERE question_id = ?', (question_id,))
        cursor.execute('DELETE FROM answers WHERE question_id = ?', (question_id,))
        cursor.execute('DELETE FROM questions WHERE id = ?', (question_id,))
        
        db.commit()
        
        return jsonify({'message': '删除成功'})

@app.route('/api/questions/<int:question_id>/favorite', methods=['POST'])
def toggle_favorite(question_id):
    with get_db() as db:
        cursor = db.cursor()
        
        cursor.execute('SELECT is_favorite FROM questions WHERE id = ?', (question_id,))
        row = cursor.fetchone()
        
        if not row:
            return jsonify({'error': '题目不存在'}), 404
        
        new_status = not row['is_favorite']
        cursor.execute('UPDATE questions SET is_favorite = ? WHERE id = ?', (new_status, question_id))
        db.commit()
        
        return jsonify({'is_favorite': new_status})

@app.route('/api/categories', methods=['GET'])
def get_categories():
    with get_db() as db:
        cursor = db.cursor()
        cursor.execute('SELECT DISTINCT category FROM questions WHERE category IS NOT NULL AND category != "" ORDER BY category')
        rows = cursor.fetchall()
        
        categories = [row['category'] for row in rows]
        return jsonify(categories)

@app.route('/api/answers', methods=['GET'])
def get_all_answers():
    with get_db() as db:
        cursor = db.cursor()
        cursor.execute('''
            SELECT a.question_id, a.user_answer, a.is_correct, a.created_at,
                   q.type, q.content, q.options, q.answer, q.explanation, q.category
            FROM answers a
            JOIN questions q ON a.question_id = q.id
            ORDER BY a.created_at DESC
        ''')
        rows = cursor.fetchall()
        
        answers = []
        for row in rows:
            answer = dict(row)
            if answer['options']:
                answer['options'] = json.loads(answer['options'])
            answer['is_correct'] = bool(answer['is_correct'])
            answers.append(answer)
        
        return jsonify(answers)

@app.route('/api/answers/<int:question_id>', methods=['GET'])
def get_answer(question_id):
    with get_db() as db:
        cursor = db.cursor()
        cursor.execute('''
            SELECT a.question_id, a.user_answer, a.is_correct, a.created_at,
                   q.type, q.content, q.options, q.answer, q.explanation, q.category
            FROM answers a
            JOIN questions q ON a.question_id = q.id
            WHERE a.question_id = ?
        ''', (question_id,))
        row = cursor.fetchone()
        
        if not row:
            return jsonify({'answered': False})
        
        answer = dict(row)
        if answer['options']:
            answer['options'] = json.loads(answer['options'])
        answer['is_correct'] = bool(answer['is_correct'])
        answer['answered'] = True
        
        return jsonify(answer)

@app.route('/api/quiz/start', methods=['POST'])
def start_quiz():
    data = request.json
    mode = data.get('mode', 'sequential')
    count = data.get('count', 20)
    category = data.get('category', '')
    
    with get_db() as db:
        cursor = db.cursor()
        
        query = 'SELECT id FROM questions WHERE 1=1'
        params = []
        
        if category:
            query += ' AND category = ?'
            params.append(category)
        
        if mode == 'sequential':
            query += ' ORDER BY id'
        else:
            query += ' ORDER BY RANDOM()'
        
        query += ' LIMIT ?'
        params.append(count)
        
        cursor.execute(query, params)
        rows = cursor.fetchall()
        
        question_ids = [row['id'] for row in rows]
        
        return jsonify({
            'question_ids': question_ids,
            'total': len(question_ids)
        })

def check_answer(user_answer, correct_answer, question_type):
    if question_type == 'fill':
        user_answer_clean = user_answer.strip().lower()
        correct_answer_clean = correct_answer.strip().lower()
        return user_answer_clean == correct_answer_clean
    else:
        return user_answer == correct_answer

@app.route('/api/quiz/submit', methods=['POST'])
def submit_answer():
    data = request.json
    question_id = data['question_id']
    user_answer = data['user_answer']
    
    with get_db() as db:
        cursor = db.cursor()
        
        cursor.execute('SELECT type, answer, explanation FROM questions WHERE id = ?', (question_id,))
        row = cursor.fetchone()
        
        if not row:
            return jsonify({'error': '题目不存在'}), 404
        
        question_type = row['type']
        correct_answer = row['answer']
        explanation = row['explanation']
        
        is_correct = check_answer(user_answer, correct_answer, question_type)
        
        cursor.execute('SELECT * FROM answers WHERE question_id = ?', (question_id,))
        existing_answer = cursor.fetchone()
        
        if existing_answer:
            return jsonify({
                'is_correct': bool(existing_answer['is_correct']),
                'correct_answer': correct_answer,
                'explanation': explanation,
                'user_answer': existing_answer['user_answer'],
                'already_submitted': True
            })
        
        cursor.execute('''
            INSERT INTO answers (question_id, user_answer, is_correct)
            VALUES (?, ?, ?)
        ''', (question_id, user_answer, is_correct))
        
        if not is_correct:
            cursor.execute('SELECT * FROM wrong_answers WHERE question_id = ?', (question_id,))
            if not cursor.fetchone():
                cursor.execute('''
                    INSERT INTO wrong_answers (question_id, user_answer)
                    VALUES (?, ?)
                ''', (question_id, user_answer))
        
        db.commit()
        
        return jsonify({
            'is_correct': is_correct,
            'correct_answer': correct_answer,
            'explanation': explanation,
            'already_submitted': False
        })

@app.route('/api/wrong-answers', methods=['GET'])
def get_wrong_answers():
    with get_db() as db:
        cursor = db.cursor()
        cursor.execute('''
            SELECT wa.id, wa.question_id, wa.user_answer, wa.streak, wa.next_review_at, wa.created_at,
                   q.type, q.content, q.options, q.answer, q.explanation, q.category
            FROM wrong_answers wa
            JOIN questions q ON wa.question_id = q.id
            ORDER BY wa.created_at DESC
        ''')
        rows = cursor.fetchall()
        
        wrong_answers = []
        for row in rows:
            wa = dict(row)
            if wa['options']:
                wa['options'] = json.loads(wa['options'])
            wrong_answers.append(wa)
        
        return jsonify(wrong_answers)

@app.route('/api/wrong-answers/review', methods=['GET'])
def get_wrong_answers_for_review():
    with get_db() as db:
        cursor = db.cursor()
        now = datetime.now().isoformat()
        cursor.execute('''
            SELECT wa.id, wa.question_id, wa.user_answer, wa.streak, wa.next_review_at, wa.created_at,
                   q.type, q.content, q.options, q.answer, q.explanation, q.category
            FROM wrong_answers wa
            JOIN questions q ON wa.question_id = q.id
            WHERE wa.next_review_at <= ?
            ORDER BY wa.next_review_at ASC
        ''', (now,))
        rows = cursor.fetchall()
        
        wrong_answers = []
        for row in rows:
            wa = dict(row)
            if wa['options']:
                wa['options'] = json.loads(wa['options'])
            wrong_answers.append(wa)
        
        return jsonify(wrong_answers)

@app.route('/api/wrong-answers/<int:wrong_answer_id>', methods=['DELETE'])
def remove_wrong_answer(wrong_answer_id):
    with get_db() as db:
        cursor = db.cursor()
        cursor.execute('DELETE FROM wrong_answers WHERE id = ?', (wrong_answer_id,))
        db.commit()
        
        return jsonify({'message': '移除成功'})

def get_next_review_interval(streak):
    intervals = {1: 1, 2: 3, 3: 7, 4: 15}
    return intervals.get(streak, 15)

@app.route('/api/wrong-answers/retry', methods=['POST'])
def retry_wrong_answer():
    data = request.json
    wrong_answer_id = data['wrong_answer_id']
    user_answer = data['user_answer']
    
    with get_db() as db:
        cursor = db.cursor()
        
        cursor.execute('''
            SELECT wa.question_id, wa.streak 
            FROM wrong_answers wa 
            WHERE wa.id = ?
        ''', (wrong_answer_id,))
        row = cursor.fetchone()
        
        if not row:
            return jsonify({'error': '错题记录不存在'}), 404
        
        question_id = row['question_id']
        current_streak = row['streak']
        
        cursor.execute('SELECT type, answer, explanation FROM questions WHERE id = ?', (question_id,))
        row = cursor.fetchone()
        
        question_type = row['type']
        correct_answer = row['answer']
        explanation = row['explanation']
        
        is_correct = check_answer(user_answer, correct_answer, question_type)
        
        if not is_correct:
            next_review_at = datetime.now() + timedelta(days=1)
            cursor.execute('''
                UPDATE wrong_answers 
                SET streak = 0, next_review_at = ? 
                WHERE id = ?
            ''', (next_review_at.isoformat(), wrong_answer_id))
            db.commit()
            
            return jsonify({
                'is_correct': False,
                'correct_answer': correct_answer,
                'explanation': explanation,
                'message': '连续正确次数归零了，明天再来试',
                'streak': 0,
                'next_review_at': next_review_at.isoformat()
            })
        else:
            new_streak = current_streak + 1
            
            if new_streak >= 5:
                cursor.execute('DELETE FROM wrong_answers WHERE id = ?', (wrong_answer_id,))
                db.commit()
                return jsonify({
                    'is_correct': True,
                    'correct_answer': correct_answer,
                    'explanation': explanation,
                    'message': '回答正确，已从错题本移除',
                    'streak': new_streak,
                    'next_review_at': None,
                    'removed': True
                })
            else:
                days = get_next_review_interval(new_streak)
                next_review_at = datetime.now() + timedelta(days=days)
                cursor.execute('''
                    UPDATE wrong_answers 
                    SET streak = ?, next_review_at = ? 
                    WHERE id = ?
                ''', (new_streak, next_review_at.isoformat(), wrong_answer_id))
                db.commit()
                
                return jsonify({
                    'is_correct': True,
                    'correct_answer': correct_answer,
                    'explanation': explanation,
                    'message': '回答正确',
                    'streak': new_streak,
                    'next_review_at': next_review_at.isoformat(),
                    'removed': False,
                    'days_until_next_review': days
                })

@app.route('/api/statistics', methods=['GET'])
def get_statistics():
    with get_db() as db:
        cursor = db.cursor()
        
        cursor.execute('SELECT COUNT(*) as total FROM questions')
        total_questions = cursor.fetchone()['total']
        
        cursor.execute('SELECT COUNT(*) as total FROM answers')
        total_answers = cursor.fetchone()['total']
        
        cursor.execute('SELECT COUNT(*) as correct FROM answers WHERE is_correct = 1')
        correct_answers = cursor.fetchone()['correct']
        
        cursor.execute('SELECT COUNT(*) as total FROM wrong_answers')
        wrong_count = cursor.fetchone()['total']
        
        accuracy = 0
        if total_answers > 0:
            accuracy = round((correct_answers / total_answers) * 100, 2)
        
        cursor.execute('''
            SELECT q.category,
                   COUNT(DISTINCT a.id) as total_answers,
                   SUM(CASE WHEN a.is_correct = 0 THEN 1 ELSE 0 END) as wrong_answers
            FROM questions q
            LEFT JOIN answers a ON q.id = a.question_id
            WHERE q.category IS NOT NULL AND q.category != ''
            GROUP BY q.category
            HAVING total_answers > 0
            ORDER BY (wrong_answers * 1.0 / total_answers) DESC
        ''')
        rows = cursor.fetchall()
        
        categories = []
        for row in rows:
            total = row['total_answers']
            wrong = row['wrong_answers']
            error_rate = round((wrong / total) * 100, 2) if total > 0 else 0
            
            categories.append({
                'category': row['category'],
                'total_answers': total,
                'wrong_answers': wrong,
                'error_rate': error_rate
            })
        
        return jsonify({
            'total_questions': total_questions,
            'total_answers': total_answers,
            'accuracy': accuracy,
            'wrong_count': wrong_count,
            'weak_categories': categories
        })

@app.route('/api/export', methods=['GET'])
def export_data():
    with get_db() as db:
        cursor = db.cursor()
        
        cursor.execute('SELECT * FROM questions')
        rows = cursor.fetchall()
        
        questions = []
        for row in rows:
            q = dict(row)
            if q['options']:
                q['options'] = json.loads(q['options'])
            questions.append(q)
        
        export_data = {
            'exported_at': datetime.now().isoformat(),
            'questions': questions
        }
        
        return jsonify(export_data)

@app.route('/api/import', methods=['POST'])
def import_data():
    data = request.json
    
    if 'questions' not in data:
        return jsonify({'error': '无效的数据格式'}), 400
    
    with get_db() as db:
        cursor = db.cursor()
        
        imported_count = 0
        for q in data['questions']:
            options = json.dumps(q.get('options')) if q.get('options') else None
            
            cursor.execute('''
                INSERT INTO questions (type, content, options, answer, explanation, category, is_favorite)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            ''', (
                q['type'],
                q['content'],
                options,
                q['answer'],
                q.get('explanation', ''),
                q.get('category', ''),
                q.get('is_favorite', 0)
            ))
            imported_count += 1
        
        db.commit()
        
        return jsonify({
            'message': '导入成功',
            'imported_count': imported_count
        })

@app.route('/api/clear', methods=['POST'])
def clear_data():
    with get_db() as db:
        cursor = db.cursor()
        
        cursor.execute('DELETE FROM wrong_answers')
        cursor.execute('DELETE FROM answers')
        cursor.execute('DELETE FROM questions')
        
        db.commit()
        
        return jsonify({'message': '数据已清空'})

if __name__ == '__main__':
    init_db()
    seed_data()
    print('数据库初始化完成，示例数据已插入')
    app.run(debug=True, host='0.0.0.0', port=5000)
