document.addEventListener('DOMContentLoaded', () => {
    // Health check on load
    checkHealth();

    const form = document.getElementById('curriculum-form');
    const generateBtn = document.getElementById('generate-btn');
    const btnText = document.querySelector('.btn-text');
    const spinner = document.getElementById('loading-spinner');
    const errorMsg = document.getElementById('error-message');
    const resultsSection = document.getElementById('results-section');
    
    let currentCurriculumData = null;

    form.addEventListener('submit', async (e) => {
        e.preventDefault();
        
        // Hide errors and results
        errorMsg.classList.add('hidden');
        resultsSection.classList.add('hidden');
        
        // UI loading state
        generateBtn.disabled = true;
        btnText.textContent = "AI is Designing Curriculum...";
        spinner.classList.remove('hidden');

        const payload = {
            skill: document.getElementById('skill').value,
            level: document.getElementById('level').value,
            semesters: document.getElementById('semesters').value,
            weekly_hours: document.getElementById('weekly_hours').value,
            industry_focus: document.getElementById('industry_focus').value
        };

        try {
            const response = await fetch('/api/generate-curriculum', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify(payload)
            });

            if (!response.ok) {
                const errData = await response.json();
                throw new Error(errData.error || 'Failed to generate curriculum');
            }

            const data = await response.json();
            currentCurriculumData = data;
            renderResults(data);

        } catch (error) {
            console.error("Generation Error:", error);
            errorMsg.textContent = error.message;
            errorMsg.classList.remove('hidden');
        } finally {
            generateBtn.disabled = false;
            btnText.textContent = "Generate Curriculum";
            spinner.classList.add('hidden');
        }
    });

    document.getElementById('download-pdf').addEventListener('click', async () => {
        if (!currentCurriculumData) return;
        
        const genId = currentCurriculumData._id;
        let url = '/api/download-pdf';
        
        if (genId) {
            url += `?id=${genId}`;
        }
        
        try {
            const btn = document.getElementById('download-pdf');
            btn.textContent = "Generating PDF...";
            btn.disabled = true;
            
            const response = await fetch('/api/download-pdf', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify(currentCurriculumData)
            });
            
            if (!response.ok) throw new Error("PDF generation failed");
            
            const blob = await response.blob();
            const downloadUrl = window.URL.createObjectURL(blob);
            const a = document.createElement('a');
            a.style.display = 'none';
            a.href = downloadUrl;
            a.download = `Curriculum_${new Date().getTime()}.pdf`;
            document.body.appendChild(a);
            a.click();
            window.URL.revokeObjectURL(downloadUrl);
            
        } catch(err) {
            alert("Error downloading PDF: " + err.message);
        } finally {
            const btn = document.getElementById('download-pdf');
            btn.textContent = "Download PDF";
            btn.disabled = false;
        }
    });

    document.getElementById('download-json').addEventListener('click', () => {
        if (!currentCurriculumData) return;
        
        const dataStr = "data:text/json;charset=utf-8," + encodeURIComponent(JSON.stringify(currentCurriculumData, null, 2));
        const downloadAnchorNode = document.createElement('a');
        downloadAnchorNode.setAttribute("href", dataStr);
        downloadAnchorNode.setAttribute("download", `Curriculum_${new Date().getTime()}.json`);
        document.body.appendChild(downloadAnchorNode); 
        downloadAnchorNode.click();
        downloadAnchorNode.remove();
    });

    function renderResults(data) {
        document.getElementById('program-title').textContent = data.program_title || "Generated Curriculum Program";
        
        const container = document.getElementById('semesters-container');
        container.innerHTML = '';

        if (data.curriculum && Array.isArray(data.curriculum)) {
            data.curriculum.forEach(sem => {
                const semBlock = document.createElement('div');
                semBlock.className = 'semester-block';
                
                const title = document.createElement('h3');
                title.className = 'semester-title';
                title.textContent = `Semester ${sem.semester}`;
                semBlock.appendChild(title);

                const grid = document.createElement('div');
                grid.className = 'courses-grid';

                if (sem.courses && Array.isArray(sem.courses)) {
                    sem.courses.forEach(course => {
                        const card = document.createElement('div');
                        card.className = 'course-card';

                        const topicsHtml = (course.topics || []).map(t => `<span class="topic-pill">${t}</span>`).join('');
                        const outcomesHtml = (course.learning_outcomes || []).map(o => `<li>${o}</li>`).join('');

                        card.innerHTML = `
                            <div class="course-header">
                                <h4 class="course-title">${course.course_name}</h4>
                                <span class="credits-badge">${course.credits} Credits</span>
                            </div>
                            <p class="course-desc">${course.description}</p>
                            
                            <div class="topics-container">
                                ${topicsHtml}
                            </div>
                            
                            <h5 class="outcomes-title">Learning Outcomes:</h5>
                            <ul class="outcomes-list">
                                ${outcomesHtml}
                            </ul>
                        `;
                        grid.appendChild(card);
                    });
                }

                semBlock.appendChild(grid);
                container.appendChild(semBlock);
            });
        }

        if (data.capstone) {
            document.getElementById('capstone-desc').textContent = data.capstone;
            document.getElementById('capstone-container').classList.remove('hidden');
        } else {
            document.getElementById('capstone-container').classList.add('hidden');
        }

        resultsSection.classList.remove('hidden');
        resultsSection.scrollIntoView({ behavior: 'smooth' });
    }

    async function checkHealth() {
        const badge = document.getElementById('status-badge');
        try {
            const res = await fetch('/health');
            if(res.ok) {
                const data = await res.json();
                badge.textContent = `AI Engine Online (${data.model})`;
                badge.classList.add('running');
            } else {
                badge.textContent = 'Backend Offline';
            }
        } catch (e) {
            badge.textContent = 'Backend Not Reachable';
        }
    }
});
