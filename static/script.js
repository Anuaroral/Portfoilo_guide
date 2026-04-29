document.addEventListener('DOMContentLoaded', () => {

    // ── State ─────────────────────────────────────────────────────────────────
    let likedIds  = new Set();
    let likedView = false;

    // ── DOM refs ──────────────────────────────────────────────────────────────
    const grid         = document.getElementById('activities-grid');
    const majorSelect  = document.getElementById('major-select');
    const searchInput  = document.getElementById('search-input');
    const countBadge   = document.getElementById('activity-count');
    const emptyState   = document.getElementById('empty-state');
    const emptyMsg     = document.getElementById('empty-msg');
    const sectionTitle = document.getElementById('section-title');
    const likedBanner  = document.getElementById('liked-banner');
    const likedBack    = document.getElementById('liked-back');
    const navHome      = document.getElementById('nav-home');
    const navLiked     = document.getElementById('nav-liked');
    const navAbout     = document.getElementById('nav-about');
    const heroSection  = document.querySelector('.hero');

    // ── Activity Detail Modal ─────────────────────────────────────────────────
    const overlay     = document.getElementById('modal-overlay');
    const modalClose  = document.getElementById('modal-close');
    const modalIcon   = document.getElementById('modal-icon');
    const modalTitle  = document.getElementById('modal-title');
    const modalMajors = document.getElementById('modal-majors');
    const modalDesc   = document.getElementById('modal-description');
    const modalCommit = document.getElementById('modal-commitment');
    const modalSched  = document.getElementById('modal-schedule');
    const modalSkills = document.getElementById('modal-skills');
    const modalJoin   = document.getElementById('modal-join');

    function openModal(act) {
        modalIcon.textContent   = act.icon;
        modalTitle.textContent  = act.title;
        modalDesc.textContent   = act.description;
        modalCommit.textContent = act.commitment;
        modalSched.textContent  = act.meeting_schedule;
        modalJoin.textContent   = act.how_to_join;
        modalMajors.innerHTML = act.majors.split(',').map(m => `<span class="tag major">${m.trim()}</span>`).join('');
        modalSkills.innerHTML = act.skills.split(',').map(s => `<span class="tag skill">${s.trim()}</span>`).join('');
        overlay.classList.add('open');
        document.body.style.overflow = 'hidden';
        modalClose.focus();
    }

    function closeModal() {
        overlay.classList.remove('open');
        document.body.style.overflow = '';
    }

    modalClose.addEventListener('click', closeModal);
    overlay.addEventListener('click', e => { if (e.target === overlay) closeModal(); });

    // ── Likes ─────────────────────────────────────────────────────────────────
    async function loadLikes() {
        try {
            const res = await fetch('/api/likes');
            if (res.ok) likedIds = new Set(await res.json());
            else likedIds = new Set();
        } catch { likedIds = new Set(); }
    }

    async function toggleLike(activityId, btn) {
        if (!currentUser) { openAuthModal('login'); return; }
        try {
            const res  = await fetch(`/api/likes/${activityId}`, { method: 'POST' });
            const data = await res.json();
            if (res.ok) {
                if (data.liked) { likedIds.add(activityId); btn.classList.add('liked'); }
                else            { likedIds.delete(activityId); btn.classList.remove('liked'); }
                if (likedView) showLikedView();
            }
        } catch { console.error('Like toggle failed'); }
    }

    // ── Activities ────────────────────────────────────────────────────────────
    async function fetchActivities() {
        const params = new URLSearchParams({ major: majorSelect.value, search: searchInput.value });
        try {
            const res  = await fetch(`/api/activities?${params}`);
            renderCards(await res.json());
        } catch (err) { console.error('Error fetching activities:', err); }
    }

    async function showLikedView() {
        likedView = true;
        heroSection.style.display = 'none';
        sectionTitle.textContent  = 'YOUR LIKED ACTIVITIES';
        likedBanner.style.display = 'flex';
        navLiked.classList.add('active');
        navHome.classList.remove('active');

        if (!currentUser) { openAuthModal('login'); return; }
        try {
            const res  = await fetch('/api/liked-activities');
            const data = await res.json();
            renderCards(data, true);
        } catch (err) { console.error('Error fetching liked activities:', err); }
    }

    function showAllView() {
        likedView = false;
        heroSection.style.display = '';
        sectionTitle.textContent  = 'EXPLORE EXTRACURRICULAR OPPORTUNITIES';
        likedBanner.style.display = 'none';
        navHome.classList.add('active');
        navLiked.classList.remove('active');
        fetchActivities();
    }

    function renderCards(activities, isLikedView = false) {
        grid.innerHTML = '';
        countBadge.textContent = `${activities.length} ${activities.length === 1 ? 'activity' : 'activities'}`;

        if (activities.length === 0) {
            emptyState.style.display = 'block';
            emptyMsg.textContent = isLikedView
                ? "You haven't liked any activities yet. Browse and click ♥ to save them."
                : 'No activities found. Try a different major or keyword.';
            return;
        }
        emptyState.style.display = 'none';

        activities.forEach(act => {
            const isLiked = likedIds.has(act.id);
            const card = document.createElement('div');
            card.className = 'card';
            card.innerHTML = `
                <button class="like-btn ${isLiked ? 'liked' : ''}" aria-label="Like activity">♥</button>
                <div class="card-header">
                    <div class="card-icon">${act.icon}</div>
                    <div class="card-title">
                        <h3>${act.title}</h3>
                        ${act.majors.split(',').map(m => `<span class="tag major">${m.trim()}</span>`).join('')}
                    </div>
                </div>
                <p>${act.description}</p>
                <div class="skills-container">
                    ${act.skills.split(',').map(s => `<span class="tag skill">${s.trim()}</span>`).join('')}
                </div>
                <button class="learn-more">Learn More</button>
            `;
            const likeBtn = card.querySelector('.like-btn');
            likeBtn.addEventListener('click', () => toggleLike(act.id, likeBtn));
            card.querySelector('.learn-more').addEventListener('click', () => openModal(act));
            grid.appendChild(card);
        });
    }

    majorSelect.addEventListener('change', fetchActivities);
    searchInput.addEventListener('input',  fetchActivities);

    navHome.addEventListener('click', e => { e.preventDefault(); showAllView(); });
    navLiked.addEventListener('click', e => { e.preventDefault(); showLikedView(); });
    navAbout.addEventListener('click', e => {
        e.preventDefault();
        document.getElementById('about').scrollIntoView({ behavior: 'smooth' });
    });
    likedBack.addEventListener('click', () => showAllView());

    // ── Auth ──────────────────────────────────────────────────────────────────
    const authOverlay   = document.getElementById('auth-overlay');
    const authClose     = document.getElementById('auth-modal-close');
    const tabLogin      = document.getElementById('tab-login');
    const tabRegister   = document.getElementById('tab-register');
    const loginForm     = document.getElementById('login-form');
    const registerForm  = document.getElementById('register-form');
    const loginError    = document.getElementById('login-error');
    const registerError = document.getElementById('register-error');
    const authNav       = document.getElementById('auth-nav');

    let currentUser = null;

    document.getElementById('switch-to-register').addEventListener('click', e => { e.preventDefault(); switchTab('register'); });
    document.getElementById('switch-to-login').addEventListener('click',    e => { e.preventDefault(); switchTab('login'); });
    tabLogin.addEventListener('click',    () => switchTab('login'));
    tabRegister.addEventListener('click', () => switchTab('register'));
    authClose.addEventListener('click', closeAuthModal);
    authOverlay.addEventListener('click', e => { if (e.target === authOverlay) closeAuthModal(); });

    document.addEventListener('keydown', e => {
        if (e.key !== 'Escape') return;
        if (overlay.classList.contains('open'))     closeModal();
        if (authOverlay.classList.contains('open')) closeAuthModal();
    });

    function switchTab(tab) {
        const isLogin = tab === 'login';
        tabLogin.classList.toggle('active', isLogin);
        tabRegister.classList.toggle('active', !isLogin);
        loginForm.style.display    = isLogin ? 'block' : 'none';
        registerForm.style.display = isLogin ? 'none'  : 'block';
    }

    function openAuthModal(tab = 'login') {
        switchTab(tab);
        loginError.textContent = '';
        registerError.textContent = '';
        loginForm.reset();
        registerForm.reset();
        authOverlay.classList.add('open');
        document.body.style.overflow = 'hidden';
    }

    function closeAuthModal() {
        authOverlay.classList.remove('open');
        document.body.style.overflow = '';
    }

    function updateAuthNav(user) {
        currentUser = user;
        authNav.innerHTML = '';
        if (user) {
            const greeting = document.createElement('span');
            greeting.className   = 'user-greeting';
            greeting.textContent = `Hi, ${user.username}!`;

            const logoutBtn = document.createElement('button');
            logoutBtn.className   = 'btn-ghost';
            logoutBtn.textContent = 'Log Out';
            logoutBtn.addEventListener('click', doLogout);

            authNav.appendChild(greeting);
            authNav.appendChild(logoutBtn);
        } else {
            const loginBtn = document.createElement('button');
            loginBtn.className   = 'btn-ghost';
            loginBtn.textContent = 'Log In';
            loginBtn.addEventListener('click', () => openAuthModal('login'));

            const signupBtn = document.createElement('button');
            signupBtn.className   = 'btn-primary';
            signupBtn.textContent = 'Sign Up';
            signupBtn.addEventListener('click', () => openAuthModal('register'));

            authNav.appendChild(loginBtn);
            authNav.appendChild(signupBtn);
        }
    }

    async function checkAuth() {
        try {
            const res = await fetch('/api/me');
            if (res.ok) {
                const user = await res.json();
                updateAuthNav(user);
                await loadLikes();
            } else {
                updateAuthNav(null);
            }
        } catch { updateAuthNav(null); }
        fetchActivities();
    }

    async function doLogout() {
        await fetch('/api/logout', { method: 'POST' });
        likedIds = new Set();
        updateAuthNav(null);
        if (likedView) showAllView();
        else fetchActivities();
    }

    loginForm.addEventListener('submit', async e => {
        e.preventDefault();
        loginError.textContent = '';
        const btn = loginForm.querySelector('.btn-auth');
        btn.disabled = true; btn.textContent = 'Logging in…';
        try {
            const res  = await fetch('/api/login', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({
                    username: document.getElementById('login-username').value.trim(),
                    password: document.getElementById('login-password').value,
                }),
            });
            const data = await res.json();
            if (res.ok) {
                updateAuthNav(data);
                await loadLikes();
                closeAuthModal();
                if (likedView) showLikedView();
                else fetchActivities();
            } else { loginError.textContent = data.error || 'Login failed.'; }
        } catch { loginError.textContent = 'Network error. Please try again.'; }
        btn.disabled = false; btn.textContent = 'Log In';
    });

    registerForm.addEventListener('submit', async e => {
        e.preventDefault();
        registerError.textContent = '';
        const password = document.getElementById('reg-password').value;
        if (password !== document.getElementById('reg-confirm').value) {
            registerError.textContent = 'Passwords do not match.';
            return;
        }
        const btn = registerForm.querySelector('.btn-auth');
        btn.disabled = true; btn.textContent = 'Creating account…';
        try {
            const res  = await fetch('/api/register', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({
                    username: document.getElementById('reg-username').value.trim(),
                    email:    document.getElementById('reg-email').value.trim(),
                    password,
                }),
            });
            const data = await res.json();
            if (res.ok) {
                updateAuthNav(data);
                await loadLikes();
                closeAuthModal();
                fetchActivities();
            } else { registerError.textContent = data.error || 'Registration failed.'; }
        } catch { registerError.textContent = 'Network error. Please try again.'; }
        btn.disabled = false; btn.textContent = 'Create Account';
    });

    checkAuth();

    // ── Hamburger menu ────────────────────────────────────────────────────────
    const hamburger = document.getElementById('hamburger');
    const headerEl  = document.querySelector('header');

    hamburger.addEventListener('click', () => {
        const open = headerEl.classList.toggle('menu-open');
        hamburger.textContent = open ? '✕' : '☰';
    });

    // Close menu when any nav link is tapped
    document.querySelectorAll('nav a').forEach(a => {
        a.addEventListener('click', () => {
            headerEl.classList.remove('menu-open');
            hamburger.textContent = '☰';
        });
    });
});
