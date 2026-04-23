from flask import Flask, request, jsonify, render_template_string
import sqlite3
import os

app = Flask(__name__)
DB_NAME = "portfolio_guide.db"

def init_db():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS activities (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            description TEXT NOT NULL,
            majors TEXT NOT NULL,
            skills TEXT NOT NULL,
            icon TEXT NOT NULL
        )
    ''')
    
    cursor.execute("SELECT COUNT(*) FROM activities")
    if cursor.fetchone()[0] == 0:
        sample_data = [
            ("Competitive Programming Team", "Solve complex algorithmic problems under pressure.", "Computer Science, Mathematics", "Algorithm Design, Problem-Solving, Teamwork", "🔀"),
            ("Open Source Development Club", "Contribute to global software projects.", "Computer Science, Engineering", "Git/GitHub, Collaboration, Software Architecture", "🌿"),
            ("Hackathon Organizers", "Plan and host a 24-hour innovation event.", "Computer Science, Business, Design", "Project Management, Networking, Innovation", "💡"),
            ("Cybersecurity Club", "Ethical hacking, CTF competitions.", "Computer Science", "Network Security, Linux, Teamwork", "🛡️"),
            ("Game Design Workshop", "Build interactive experiences from concept to prototype.", "Computer Science, Art, Writing", "Unity/Unreal, Iterative Design, Game Mechanics", "🎮"),
            ("Data Science Association", "Work on real-world data analysis projects.", "Computer Science, Statistics, Business", "Python/R, Machine Learning, Data Visualization", "📊"),
            ("Quantitative Finance Society", "Develop algorithmic trading models and forecast market trends.", "Economics, Computer Science, Mathematics", "Financial Modeling, Data Analysis, Python", "📈")
        ]
        cursor.executemany('''
            INSERT INTO activities (title, description, majors, skills, icon)
            VALUES (?, ?, ?, ?, ?)
        ''', sample_data)
        conn.commit()
    conn.close()

@app.route('/api/activities', methods=['GET'])
def get_activities():
    major = request.args.get('major', 'All')
    keyword = request.args.get('search', '').lower()
    
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    
    query = "SELECT * FROM activities WHERE 1=1"
    params = []
    
    if major != 'All':
        query += " AND majors LIKE ?"
        params.append(f"%{major}%")
        
    if keyword:
        query += " AND (LOWER(title) LIKE ? OR LOWER(description) LIKE ? OR LOWER(skills) LIKE ?)"
        params.extend([f"%{keyword}%", f"%{keyword}%", f"%{keyword}%"])
        
    cursor.execute(query, params)
    rows = cursor.fetchall()
    conn.close()
    
    activities = [dict(row) for row in rows]
    return jsonify(activities)

@app.route('/')
def index():
    return app.send_static_file('index.html')

if __name__ == '__main__':
    init_db()
    app.run(debug=True, port=5000)
