from flask import Flask, request, jsonify, session
import sqlite3
import os
import re
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.secret_key = os.environ.get('SECRET_KEY', 'portfolio-guide-dev-secret-key-2026')
DB_NAME = "portfolio_guide.db"

# (title, description, majors, skills, icon, commitment, meeting_schedule, how_to_join)
SAMPLE_DATA = [
    ("Competitive Programming Team",
     "Solve complex algorithmic problems under pressure in regional and national contests.",
     "Computer Science, Mathematics",
     "Algorithm Design, Problem-Solving, Teamwork",
     "🔀",
     "3–5 hrs/week (practice + contests)",
     "Tuesdays & Thursdays 6–8 PM · CS Building Lab 110",
     "Attend any practice session — no experience required. Tryouts held at the start of each semester."),

    ("Open Source Development Club",
     "Contribute to global software projects and build a public GitHub portfolio.",
     "Computer Science, Engineering",
     "Git/GitHub, Collaboration, Software Architecture",
     "🌿",
     "2–4 hrs/week",
     "Wednesdays 7–9 PM · Library Maker Space",
     "Join our Discord server and introduce yourself. First project assignment at the next meeting."),

    ("Hackathon Organizers",
     "Plan and host 24-hour innovation events that bring together hundreds of students.",
     "Computer Science, Business, Design",
     "Project Management, Networking, Innovation",
     "💡",
     "5–8 hrs/week (peaks near event dates)",
     "Mondays 5–7 PM · Student Union Room 305",
     "Apply via the leadership application form on our website each September and January."),

    ("Cybersecurity Club",
     "Practice ethical hacking and compete in Capture The Flag (CTF) competitions.",
     "Computer Science",
     "Network Security, Linux, Penetration Testing, Teamwork",
     "🛡️",
     "2–4 hrs/week",
     "Fridays 5–7 PM · CS Building Room 220",
     "Show up to any meeting. Beginners welcome — we run workshops on fundamentals every semester."),

    ("Game Design Workshop",
     "Build interactive experiences from concept to prototype using industry tools.",
     "Computer Science, Art, Writing",
     "Unity/Unreal, Iterative Design, Game Mechanics, Storytelling",
     "🎮",
     "3–5 hrs/week",
     "Saturdays 1–4 PM · Art & Design Studio B",
     "Submit a short project idea (any format) and attend orientation at the start of the term."),

    ("Data Science Association",
     "Work on real-world data analysis projects with industry mentors.",
     "Computer Science, Statistics, Business",
     "Python/R, Machine Learning, Data Visualization, SQL",
     "📊",
     "3–4 hrs/week",
     "Thursdays 6–8 PM · Statistics Building Room 115",
     "Fill out the interest form on our website. Project teams form in the first two weeks of semester."),

    ("Quantitative Finance Society",
     "Develop algorithmic trading models and forecast market trends.",
     "Economics, Computer Science, Mathematics",
     "Financial Modeling, Data Analysis, Python, Statistics",
     "📈",
     "4–6 hrs/week",
     "Tuesdays 7–9 PM · Business School Room 401",
     "Complete the online application and a brief technical screen (math + Python basics) each semester."),

    ("Model United Nations (MUN)",
     "Represent world governments, debate global policy, and sharpen diplomacy skills.",
     "Political Science, International Studies, History, Business",
     "Public Speaking, Research, Negotiation, Policy Writing",
     "🌍",
     "3–5 hrs/week",
     "Sundays 2–5 PM · Political Science Building Room 210",
     "Attend general body meetings. Conference delegates are selected based on position paper submissions."),

    ("Pre-Med Research Society",
     "Assist faculty labs, shadow physicians, and prepare for medical school applications.",
     "Biology, Chemistry, Pre-Medicine, Neuroscience",
     "Lab Techniques, Scientific Writing, Critical Thinking, Patient Care",
     "🩺",
     "4–8 hrs/week (lab dependent)",
     "Wednesdays 5–6 PM (general) + lab hours vary by placement",
     "Attend the semester kick-off meeting and sign up for a faculty lab through our placement program."),

    ("Debate Team",
     "Compete in parliamentary and policy debate at regional and national tournaments.",
     "Political Science, Philosophy, Law, Communication",
     "Argumentation, Research, Public Speaking, Critical Analysis",
     "🎤",
     "5–7 hrs/week",
     "Mondays & Wednesdays 6–8:30 PM · Humanities Hall Room 120",
     "Audition at the start of semester with a 3-minute prepared argument on a topic of your choice."),

    ("Student Investment Fund",
     "Manage a real equity portfolio and present quarterly performance reviews.",
     "Economics, Business, Mathematics, Finance",
     "Equity Research, Financial Analysis, Excel, Presentations",
     "💰",
     "4–6 hrs/week",
     "Tuesdays 6–8 PM + quarterly presentations · Business School",
     "Apply in the first two weeks of semester with a one-page equity pitch. Limited spots per cohort."),

    ("Robotics Team",
     "Design, build, and program robots for FIRST and VEX competitions.",
     "Computer Science, Electrical Engineering, Mechanical Engineering",
     "CAD Design, Embedded Systems, Python/C++, Teamwork",
     "🤖",
     "6–10 hrs/week (build season peaks)",
     "Tuesdays & Saturdays · Engineering Workshop Bay 3",
     "Attend the interest meeting and choose a sub-team: mechanical, electrical, or software."),

    ("Environmental Science Club",
     "Lead sustainability initiatives, conduct field research, and advocate for policy change.",
     "Biology, Environmental Science, Engineering, Chemistry",
     "Field Research, Data Collection, Environmental Policy, Advocacy",
     "🌱",
     "2–3 hrs/week",
     "Mondays 4–6 PM · Environmental Studies Building",
     "Drop in to any meeting or email the president. Field trips are open to all members throughout the year."),

    ("Entrepreneurship & Startup Club",
     "Pitch business ideas, build MVPs, and connect with local startup founders.",
     "Business, Computer Science, Engineering, Design",
     "Lean Startup, Pitching, Market Research, Product Development",
     "🚀",
     "3–5 hrs/week",
     "Thursdays 7–9 PM · Innovation Hub Room 101",
     "Show up to any meeting. Startup teams form organically — bring an idea or join an existing one."),

    ("Psychology Research Lab",
     "Assist graduate researchers in designing and running behavioral studies.",
     "Psychology, Neuroscience, Biology, Statistics",
     "Experimental Design, SPSS/R, Data Collection, IRB Protocols",
     "🧠",
     "5–8 hrs/week",
     "Flexible — coordinated with your supervising grad student",
     "Submit a research interest statement and CV to the lab coordinator. Openings reviewed each semester."),

    ("Music Production Club",
     "Produce original tracks, collaborate on projects, and perform at campus events.",
     "Music, Computer Science, Art",
     "DAW Software, Music Theory, Sound Design, Collaboration",
     "🎧",
     "2–4 hrs/week",
     "Fridays 6–9 PM · Performing Arts Center Studio 2",
     "Attend the first session of semester. No prior production experience required — just curiosity."),

    ("Photography & Visual Arts Society",
     "Shoot campus events, develop a professional portfolio, and exhibit student work.",
     "Art, Design, Communication, Journalism",
     "Photography, Adobe Lightroom/Photoshop, Visual Storytelling, Composition",
     "📷",
     "2–3 hrs/week",
     "Wednesdays 5–7 PM · Arts Center Gallery Room",
     "Email membership@pvas.edu with three sample photos or artwork. Any skill level welcome."),

    ("Creative Writing Society",
     "Workshop original fiction, poetry, and nonfiction with peers and visiting authors.",
     "English, Writing, Journalism, Communication",
     "Storytelling, Editing, Critique, Publishing",
     "✍️",
     "2–3 hrs/week",
     "Thursdays 6–8 PM · English Building Room 305",
     "Attend any workshop session. No submission required — just bring a piece you're working on."),

    ("Engineering Design Team (ASME)",
     "Tackle real engineering challenges through hands-on build projects and competitions.",
     "Mechanical Engineering, Electrical Engineering, Civil Engineering, Computer Science",
     "CAD/CAM, Prototyping, Structural Analysis, Project Management",
     "⚙️",
     "6–10 hrs/week",
     "Mondays & Thursdays · Engineering Design Lab",
     "Fill out the project interest form at the semester's first meeting. Teams selected by project leads."),

    ("Public Health Initiative",
     "Design and run community health campaigns addressing real local health disparities.",
     "Biology, Public Health, Pre-Medicine, Sociology",
     "Epidemiology, Community Outreach, Grant Writing, Data Analysis",
     "🏥",
     "3–5 hrs/week",
     "Sundays 3–5 PM · Public Health Building Room 202",
     "Attend the orientation event and choose a campaign team: nutrition, mental health, or sexual health."),

    ("Philosophy & Ethics Society",
     "Explore moral dilemmas, host Socratic dialogues, and publish a student ethics journal.",
     "Philosophy, Law, Political Science, Psychology",
     "Critical Thinking, Ethical Reasoning, Writing, Debate",
     "🏛️",
     "1–2 hrs/week",
     "Tuesdays 7–9 PM · Humanities Hall Room 305",
     "Walk in to any meeting — no formal application. Journal contributors submit a 500-word piece each term."),

    ("Language Exchange Program",
     "Partner with international students to practice languages and exchange cultures.",
     "Communication, International Studies, Languages, Any Major",
     "Language Fluency, Cross-Cultural Communication, Empathy, Networking",
     "🗣️",
     "1–2 hrs/week",
     "Flexible — sessions arranged between matched partners",
     "Register on the program portal and get matched with a partner who speaks your target language."),

    ("Finance & Investment Banking Prep Club",
     "Practice case interviews, build financial models, and network with Wall Street alumni.",
     "Economics, Business, Mathematics, Computer Science",
     "DCF Modeling, LBO Analysis, Excel, Professional Networking",
     "🏦",
     "4–6 hrs/week",
     "Wednesdays 6–8 PM · Business School Room 215",
     "Submit a resume and attend the speed networking event at the start of each semester."),

    ("Community Service & Volunteering Corps",
     "Organize weekly volunteer projects from food banks to tutoring underserved youth.",
     "Any Major, Sociology, Education, Public Health",
     "Leadership, Empathy, Organization, Community Building",
     "🤝",
     "2–4 hrs/week",
     "Weekly projects vary · check the events calendar on our website",
     "Sign up on our website. No long-term commitment required — volunteer for one project or many."),

    ("Film & Cinematic Arts Club",
     "Write, direct, and produce short films screened at an annual campus festival.",
     "Art, Communication, Writing, Design",
     "Screenwriting, Directing, Video Editing, Cinematography",
     "🎬",
     "4–6 hrs/week (project-dependent)",
     "Saturdays 11 AM–2 PM · Performing Arts Center Film Lab",
     "Pitch a short film idea at the semester's first meeting, or join an existing crew as a crew member."),
]


def get_db():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS likes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            activity_id INTEGER NOT NULL,
            UNIQUE(user_id, activity_id),
            FOREIGN KEY (user_id) REFERENCES users(id),
            FOREIGN KEY (activity_id) REFERENCES activities(id)
        )
    ''')
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT NOT NULL UNIQUE,
            email TEXT NOT NULL UNIQUE,
            password_hash TEXT NOT NULL,
            created_at TEXT DEFAULT (datetime('now'))
        )
    ''')
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS activities (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            description TEXT NOT NULL,
            majors TEXT NOT NULL,
            skills TEXT NOT NULL,
            icon TEXT NOT NULL,
            commitment TEXT NOT NULL,
            meeting_schedule TEXT NOT NULL,
            how_to_join TEXT NOT NULL
        )
    ''')

    cursor.execute("SELECT COUNT(*) FROM activities")
    if cursor.fetchone()[0] != len(SAMPLE_DATA):
        cursor.execute("DELETE FROM activities")
        cursor.executemany(
            "INSERT INTO activities (title, description, majors, skills, icon, commitment, meeting_schedule, how_to_join) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
            SAMPLE_DATA
        )
        conn.commit()
    conn.close()


@app.route('/api/register', methods=['POST'])
def register():
    data = request.get_json() or {}
    username = data.get('username', '').strip()
    email    = data.get('email', '').strip().lower()
    password = data.get('password', '')

    if not username or not email or not password:
        return jsonify({'error': 'All fields are required.'}), 400
    if not re.match(r'^[a-zA-Z0-9_]{3,20}$', username):
        return jsonify({'error': 'Username must be 3–20 characters (letters, numbers, underscores).'}), 400
    if not re.match(r'^[^@\s]+@[^@\s]+\.[^@\s]+$', email):
        return jsonify({'error': 'Invalid email address.'}), 400
    if len(password) < 6:
        return jsonify({'error': 'Password must be at least 6 characters.'}), 400

    conn = get_db()
    try:
        conn.execute(
            'INSERT INTO users (username, email, password_hash) VALUES (?, ?, ?)',
            (username, email, generate_password_hash(password, method='pbkdf2:sha256'))
        )
        conn.commit()
        user = dict(conn.execute('SELECT id, username, email FROM users WHERE username = ?', (username,)).fetchone())
        session['user_id'] = user['id']
        return jsonify(user), 201
    except sqlite3.IntegrityError as e:
        field = 'Username' if 'username' in str(e) else 'Email'
        return jsonify({'error': f'{field} is already taken.'}), 409
    finally:
        conn.close()


@app.route('/api/login', methods=['POST'])
def login():
    data = request.get_json() or {}
    username = data.get('username', '').strip()
    password = data.get('password', '')

    if not username or not password:
        return jsonify({'error': 'Username and password are required.'}), 400

    conn = get_db()
    try:
        row = conn.execute(
            'SELECT * FROM users WHERE username = ?', (username,)
        ).fetchone()
        if not row or not check_password_hash(row['password_hash'], password):
            return jsonify({'error': 'Incorrect username or password.'}), 401
        user = {'id': row['id'], 'username': row['username'], 'email': row['email']}
        session['user_id'] = user['id']
        return jsonify(user)
    finally:
        conn.close()


@app.route('/api/logout', methods=['POST'])
def logout():
    session.pop('user_id', None)
    return jsonify({'ok': True})


@app.route('/api/me', methods=['GET'])
def me():
    user_id = session.get('user_id')
    if not user_id:
        return jsonify({'error': 'Not authenticated.'}), 401
    conn = get_db()
    try:
        row = conn.execute('SELECT id, username, email FROM users WHERE id = ?', (user_id,)).fetchone()
        if not row:
            session.pop('user_id', None)
            return jsonify({'error': 'Not authenticated.'}), 401
        return jsonify(dict(row))
    finally:
        conn.close()


@app.route('/api/likes', methods=['GET'])
def get_likes():
    user_id = session.get('user_id')
    if not user_id:
        return jsonify({'error': 'Not authenticated.'}), 401
    conn = get_db()
    try:
        rows = conn.execute('SELECT activity_id FROM likes WHERE user_id = ?', (user_id,)).fetchall()
        return jsonify([row['activity_id'] for row in rows])
    finally:
        conn.close()


@app.route('/api/likes/<int:activity_id>', methods=['POST'])
def toggle_like(activity_id):
    user_id = session.get('user_id')
    if not user_id:
        return jsonify({'error': 'Not authenticated.'}), 401
    conn = get_db()
    try:
        existing = conn.execute(
            'SELECT id FROM likes WHERE user_id = ? AND activity_id = ?', (user_id, activity_id)
        ).fetchone()
        if existing:
            conn.execute('DELETE FROM likes WHERE user_id = ? AND activity_id = ?', (user_id, activity_id))
            conn.commit()
            return jsonify({'liked': False})
        else:
            conn.execute('INSERT INTO likes (user_id, activity_id) VALUES (?, ?)', (user_id, activity_id))
            conn.commit()
            return jsonify({'liked': True})
    finally:
        conn.close()


@app.route('/api/liked-activities', methods=['GET'])
def liked_activities():
    user_id = session.get('user_id')
    if not user_id:
        return jsonify({'error': 'Not authenticated.'}), 401
    conn = get_db()
    try:
        rows = conn.execute('''
            SELECT a.* FROM activities a
            JOIN likes l ON l.activity_id = a.id
            WHERE l.user_id = ?
        ''', (user_id,)).fetchall()
        return jsonify([dict(row) for row in rows])
    finally:
        conn.close()


@app.route('/api/activities', methods=['GET'])
def get_activities():
    major = request.args.get('major', 'All')
    keyword = request.args.get('search', '').lower()

    conn = get_db()
    try:
        query = "SELECT * FROM activities WHERE 1=1"
        params = []

        if major != 'All':
            query += " AND majors LIKE ?"
            params.append(f"%{major}%")

        if keyword:
            query += " AND (LOWER(title) LIKE ? OR LOWER(description) LIKE ? OR LOWER(skills) LIKE ?)"
            params.extend([f"%{keyword}%", f"%{keyword}%", f"%{keyword}%"])

        rows = conn.execute(query, params).fetchall()
        return jsonify([dict(row) for row in rows])
    finally:
        conn.close()


@app.route('/')
def index():
    return app.send_static_file('index.html')


if __name__ == '__main__':
    init_db()
    app.run(debug=True, port=5000)
