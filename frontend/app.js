const API_BASE = 'http://localhost:8000/api';
let userId = localStorage.getItem('news_phone') || '';

// DOM Elements
const articlesContainer = document.getElementById('articles-container');
const topicsContainer = document.getElementById('topics-container');
const saveBtn = document.getElementById('save-topics-btn');
const refreshBtn = document.getElementById('refresh-btn');
const statusMsg = document.getElementById('status-msg');
const phoneInput = document.getElementById('phone-input');

const AVAILABLE_TOPICS = ["AI", "Finance", "Crypto", "Startups", "Politics", "Sports", "Technology"];

// Initialize
async function init() {
    if (userId) {
        phoneInput.value = userId;
    }
    renderTopics();
    if (userId) {
        await fetchFeed();
    } else {
        articlesContainer.innerHTML = '<div style="text-align:center; padding: 3rem; color:var(--text-secondary)">Please enter your WhatsApp number and preferences to view your feed.</div>';
    }
}

function renderTopics() {
    // For simplicity, we just check predefined defaults or pull from an endpoint.
    // Assuming defaults:
    const userTopics = ["AI", "Technology", "Startups"];
    
    topicsContainer.innerHTML = '';
    
    AVAILABLE_TOPICS.forEach(topic => {
        const label = document.createElement('label');
        label.className = 'topic-label';
        
        const checkbox = document.createElement('input');
        checkbox.type = 'checkbox';
        checkbox.value = topic;
        if(userTopics.includes(topic)) checkbox.checked = true;
        
        const span = document.createElement('span');
        span.textContent = topic;
        
        label.appendChild(checkbox);
        label.appendChild(span);
        topicsContainer.appendChild(label);
    });
}

saveBtn.addEventListener('click', async () => {
    const phone = phoneInput.value.trim();
    if (!phone) {
        statusMsg.textContent = "Please enter a valid WhatsApp number.";
        statusMsg.style.color = "#ef4444";
        return;
    }
    
    userId = phone;
    localStorage.setItem('news_phone', userId);
    
    const checkboxes = topicsContainer.querySelectorAll('input:checked');
    const selectedTopics = Array.from(checkboxes).map(cb => cb.value);
    
    try {
        saveBtn.textContent = "Updating...";
        saveBtn.disabled = true;
        
        const res = await fetch(`${API_BASE}/subscribe`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                phone_number: userId,
                topics: selectedTopics
            })
        });
        
        if (res.ok) {
            statusMsg.textContent = "Interests updated! Loading feed...";
            statusMsg.style.color = "var(--gradient-3)";
            setTimeout(() => { statusMsg.textContent = ""; }, 3000);
            await fetchFeed(); // Refresh feed based on new topics
        } else {
            throw new Error();
        }
    } catch (err) {
        statusMsg.textContent = "Error updating interests.";
        statusMsg.style.color = "#ef4444";
    } finally {
        saveBtn.textContent = "Update Interests";
        saveBtn.disabled = false;
    }
});

refreshBtn.addEventListener('click', fetchFeed);

async function fetchFeed() {
    if (!userId) return;
    
    articlesContainer.innerHTML = '<div class="loader"></div>';
    
    try {
        const res = await fetch(`${API_BASE}/feed/${encodeURIComponent(userId)}`);
        const data = await res.json();
        
        if (data.length === 0) {
            articlesContainer.innerHTML = `
                <div style="text-align:center; padding: 3rem; color:var(--text-secondary)">
                    No articles found for your interests today. Check back later!
                </div>
            `;
            return;
        }
        
        renderArticles(data);
    } catch (err) {
        articlesContainer.innerHTML = `
            <div style="text-align:center; padding: 3rem; color:#ef4444">
                Failed to load feed. Ensure backend is running.
            </div>
        `;
    }
}

function renderArticles(articles) {
    articlesContainer.innerHTML = '';
    
    articles.forEach((article, index) => {
        const date = new Date(article.published_at).toLocaleDateString(undefined, {
            month: 'short', day: 'numeric', year: 'numeric'
        });
        
        const topic = article.classification_topic || 'General';
        const impact = article.impact || 'Medium';
        
        const summaryHtml = article.summary && article.summary.length 
            ? `<ul class="article-summary">
                 ${article.summary.slice(0,3).map(pt => `<li>${pt}</li>`).join('')}
               </ul>`
            : `<p style="color:var(--text-secondary); margin-bottom: 1.5rem">No summary available.</p>`;
            
        const card = document.createElement('div');
        card.className = 'article-card';
        card.style.animationDelay = `${index * 0.1}s`;
        
        card.innerHTML = `
            <div class="article-meta">
                <span>${topic}</span>
                <span class="impact">Impact: ${impact}</span>
            </div>
            <h3><a href="${article.url}" target="_blank" rel="noopener noreferrer">${article.title}</a></h3>
            ${summaryHtml}
            <div class="article-footer">
                <span>Score: ${article.final_score ? article.final_score.toFixed(1) : 'N/A'}</span>
                <span>${date}</span>
                <a href="${article.url}" target="_blank" style="color:var(--accent);text-decoration:none">Read origin →</a>
            </div>
        `;
        
        articlesContainer.appendChild(card);
    });
}

// Start
init();
