document.addEventListener('DOMContentLoaded', () => {
    const grid = document.getElementById('activities-grid');
    const majorSelect = document.getElementById('major-select');
    const searchInput = document.getElementById('search-input');

    async function fetchActivities() {
        const major = majorSelect.value;
        const search = searchInput.value;
        
        try {
            const response = await fetch(`/api/activities?major=${major}&search=${search}`);
            const data = await response.json();
            renderCards(data);
        } catch (error) {
            console.error("Error fetching activities:", error);
        }
    }

    function renderCards(activities) {
        grid.innerHTML = ''; 
        
        activities.forEach(act => {
            const majors = act.majors.split(',').map(m => m.trim());
            const skills = act.skills.split(',').map(s => s.trim());
            
            const card = document.createElement('div');
            card.className = 'card';
            
            let majorsHtml = majors.map(m => `<span class="tag major">${m}</span>`).join('');
            let skillsHtml = skills.map(s => `<span class="tag skill">${s}</span>`).join('');

            card.innerHTML = `
                <div class="card-header">
                    <div class="card-icon">${act.icon}</div>
                    <div class="card-title">
                        <h3>${act.title}</h3>
                        ${majorsHtml}
                    </div>
                </div>
                <p>${act.description}</p>
                <div class="skills-container">
                    ${skillsHtml}
                </div>
                <button class="learn-more" style="margin-top: 15px;">Learn More</button>
            `;
            grid.appendChild(card);
        });
    }

    majorSelect.addEventListener('change', fetchActivities);
    searchInput.addEventListener('input', fetchActivities);

    fetchActivities();
});