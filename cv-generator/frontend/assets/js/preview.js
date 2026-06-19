document.addEventListener('DOMContentLoaded', () => {
    // Check if we have data in session storage
    const storedData = sessionStorage.getItem('extracted_cv_data');
    if (!storedData) {
        alert('Data CV tidak ditemukan. Silakan unggah dokumen terlebih dahulu.');
        window.location.href = 'index.html';
        return;
    }

    let cvData = JSON.parse(storedData);
    let currentTemplateId = parseInt(sessionStorage.getItem('selected_template_id') || '1');
    let currentFileId = null;

    // Elements
    const templateSelect = document.getElementById('template-select');
    const updatePreviewBtn = document.getElementById('update-preview-btn');
    const downloadPdfBtn = document.getElementById('download-pdf-btn');
    const previewIframe = document.getElementById('preview-iframe');
    const previewLoader = document.getElementById('preview-loader');

    const expListContainer = document.getElementById('experience-list');
    const eduListContainer = document.getElementById('education-list');
    const certListContainer = document.getElementById('certifications-list');
    const addExpBtn = document.getElementById('add-experience-btn');
    const addEduBtn = document.getElementById('add-education-btn');
    const addCertBtn = document.getElementById('add-certification-btn');

    // Initialize template dropdown
    templateSelect.value = currentTemplateId;

    // Populate static fields
    document.getElementById('pi-name').value = cvData.personal_info?.name || '';
    document.getElementById('pi-email').value = cvData.personal_info?.email || '';
    document.getElementById('pi-phone').value = cvData.personal_info?.phone || '';
    document.getElementById('pi-address').value = cvData.personal_info?.address || '';
    document.getElementById('pi-linkedin').value = cvData.personal_info?.linkedin || '';
    document.getElementById('pi-github').value = cvData.personal_info?.github || '';
    document.getElementById('pi-website').value = cvData.personal_info?.website || '';
    
    document.getElementById('cv-summary').value = cvData.summary || '';
    document.getElementById('cv-skills').value = (cvData.skills || []).join(', ');
    document.getElementById('cv-languages').value = (cvData.languages || []).join(', ');

    // Populate dynamic lists
    (cvData.work_experience || []).forEach(exp => renderExperienceItem(exp));
    (cvData.education || []).forEach(edu => renderEducationItem(edu));
    (cvData.certifications || []).forEach(cert => renderCertificationItem(cert));

    // Dynamic item add listeners
    addExpBtn.addEventListener('click', () => {
        renderExperienceItem({ company: '', position: '', start_date: '', end_date: '', responsibilities: [] });
    });

    addEduBtn.addEventListener('click', () => {
        renderEducationItem({ institution: '', degree: '', field: '', start_year: '', end_year: '', gpa: '' });
    });

    addCertBtn.addEventListener('click', () => {
        renderCertificationItem({ name: '', issuer: '', year: '' });
    });

    // Template switcher change
    templateSelect.addEventListener('change', () => {
        currentTemplateId = parseInt(templateSelect.value);
        sessionStorage.setItem('selected_template_id', currentTemplateId);
        triggerPreviewUpdate();
    });

    // Update preview click
    updatePreviewBtn.addEventListener('click', (e) => {
        e.preventDefault();
        triggerPreviewUpdate();
    });

    // Download PDF click
    downloadPdfBtn.addEventListener('click', async (e) => {
        e.preventDefault();
        try {
            // Force save current form state and generate first
            await triggerPreviewUpdate();
            if (currentFileId) {
                const downloadUrl = window.API.getDownloadUrl(currentFileId, 'pdf');
                // Trigger download
                window.location.href = downloadUrl;
            } else {
                alert('Gagal mengunduh PDF. Silakan coba lagi.');
            }
        } catch (err) {
            alert(`Error: ${err.message}`);
        }
    });

    // Render helper: Work Experience
    function renderExperienceItem(exp) {
        const div = document.createElement('div');
        div.className = 'experience-item bg-white p-3 rounded-lg border border-slate-200 relative space-y-2';
        
        // Responsibilities comma list or line list
        const responsibilitiesText = (exp.responsibilities || []).join('\n');

        div.innerHTML = `
            <button type="button" class="remove-item-btn absolute top-2 right-2 text-slate-400 hover:text-red-500 font-bold text-lg">&times;</button>
            <div class="grid grid-cols-2 gap-2">
                <div>
                    <label class="block text-[10px] font-bold text-slate-400">Nama Perusahaan</label>
                    <input type="text" class="exp-company w-full bg-slate-50 border border-slate-250 rounded px-2 py-1 text-xs" value="${exp.company || ''}">
                </div>
                <div>
                    <label class="block text-[10px] font-bold text-slate-400">Posisi / Jabatan</label>
                    <input type="text" class="exp-position w-full bg-slate-50 border border-slate-250 rounded px-2 py-1 text-xs" value="${exp.position || ''}">
                </div>
                <div>
                    <label class="block text-[10px] font-bold text-slate-400">Mulai (MM/YYYY)</label>
                    <input type="text" class="exp-start w-full bg-slate-50 border border-slate-250 rounded px-2 py-1 text-xs" value="${exp.start_date || ''}">
                </div>
                <div>
                    <label class="block text-[10px] font-bold text-slate-400">Selesai (MM/YYYY atau null)</label>
                    <input type="text" class="exp-end w-full bg-slate-50 border border-slate-250 rounded px-2 py-1 text-xs" value="${exp.end_date || ''}" placeholder="Sekarang">
                </div>
                <div class="col-span-2">
                    <label class="block text-[10px] font-bold text-slate-400">Tanggung Jawab (Satu per baris)</label>
                    <textarea class="exp-responsibilities w-full bg-slate-50 border border-slate-250 rounded px-2 py-1 text-xs" rows="2">${responsibilitiesText}</textarea>
                </div>
            </div>
        `;

        div.querySelector('.remove-item-btn').addEventListener('click', () => {
            div.remove();
        });

        expListContainer.appendChild(div);
    }

    // Render helper: Education
    function renderEducationItem(edu) {
        const div = document.createElement('div');
        div.className = 'education-item bg-white p-3 rounded-lg border border-slate-200 relative space-y-2';

        div.innerHTML = `
            <button type="button" class="remove-item-btn absolute top-2 right-2 text-slate-400 hover:text-red-500 font-bold text-lg">&times;</button>
            <div class="grid grid-cols-2 gap-2">
                <div class="col-span-2">
                    <label class="block text-[10px] font-bold text-slate-400">Institusi Pendidikan</label>
                    <input type="text" class="edu-institution w-full bg-slate-50 border border-slate-250 rounded px-2 py-1 text-xs" value="${edu.institution || ''}">
                </div>
                <div>
                    <label class="block text-[10px] font-bold text-slate-400">Gelar (e.g. S1, D3)</label>
                    <input type="text" class="edu-degree w-full bg-slate-50 border border-slate-250 rounded px-2 py-1 text-xs" value="${edu.degree || ''}">
                </div>
                <div>
                    <label class="block text-[10px] font-bold text-slate-400">Jurusan</label>
                    <input type="text" class="edu-field w-full bg-slate-50 border border-slate-250 rounded px-2 py-1 text-xs" value="${edu.field || ''}">
                </div>
                <div>
                    <label class="block text-[10px] font-bold text-slate-400">Tahun Mulai (YYYY)</label>
                    <input type="text" class="edu-start w-full bg-slate-50 border border-slate-250 rounded px-2 py-1 text-xs" value="${edu.start_year || ''}">
                </div>
                <div>
                    <label class="block text-[10px] font-bold text-slate-400">Tahun Selesai (YYYY)</label>
                    <input type="text" class="edu-end w-full bg-slate-50 border border-slate-250 rounded px-2 py-1 text-xs" value="${edu.end_year || ''}">
                </div>
                <div class="col-span-2">
                    <label class="block text-[10px] font-bold text-slate-400">IPK / GPA</label>
                    <input type="text" class="edu-gpa w-full bg-slate-50 border border-slate-250 rounded px-2 py-1 text-xs" value="${edu.gpa || ''}">
                </div>
            </div>
        `;

        div.querySelector('.remove-item-btn').addEventListener('click', () => {
            div.remove();
        });

        eduListContainer.appendChild(div);
    }

    // Render helper: Certification
    function renderCertificationItem(cert) {
        const div = document.createElement('div');
        div.className = 'certification-item bg-white p-3 rounded-lg border border-slate-200 relative space-y-2';

        div.innerHTML = `
            <button type="button" class="remove-item-btn absolute top-2 right-2 text-slate-400 hover:text-red-500 font-bold text-lg">&times;</button>
            <div class="grid grid-cols-2 gap-2">
                <div class="col-span-2">
                    <label class="block text-[10px] font-bold text-slate-400">Nama Sertifikasi</label>
                    <input type="text" class="cert-name w-full bg-slate-50 border border-slate-250 rounded px-2 py-1 text-xs" value="${cert.name || ''}">
                </div>
                <div>
                    <label class="block text-[10px] font-bold text-slate-400">Penerbit</label>
                    <input type="text" class="cert-issuer w-full bg-slate-50 border border-slate-250 rounded px-2 py-1 text-xs" value="${cert.issuer || ''}">
                </div>
                <div>
                    <label class="block text-[10px] font-bold text-slate-400">Tahun</label>
                    <input type="text" class="cert-year w-full bg-slate-50 border border-slate-250 rounded px-2 py-1 text-xs" value="${cert.year || ''}">
                </div>
            </div>
        `;

        div.querySelector('.remove-item-btn').addEventListener('click', () => {
            div.remove();
        });

        certListContainer.appendChild(div);
    }

    // Gather data from form inputs and build CVData object
    function getCVDataFromForm() {
        // Personal Info
        const name = document.getElementById('pi-name').value;
        const email = document.getElementById('pi-email').value || null;
        const phone = document.getElementById('pi-phone').value || null;
        const address = document.getElementById('pi-address').value || null;
        const linkedin = document.getElementById('pi-linkedin').value || null;
        const github = document.getElementById('pi-github').value || null;
        const website = document.getElementById('pi-website').value || null;

        const personal_info = { name, email, phone, address, linkedin, github, website };

        // Summary
        const summary = document.getElementById('cv-summary').value || null;

        // Skills
        const skillsText = document.getElementById('cv-skills').value;
        const skills = skillsText ? skillsText.split(',').map(s => s.trim()).filter(s => s.length > 0) : [];

        // Languages
        const languagesText = document.getElementById('cv-languages').value;
        const languages = languagesText ? languagesText.split(',').map(l => l.trim()).filter(l => l.length > 0) : [];

        // Experience
        const work_experience = [];
        const expItems = expListContainer.querySelectorAll('.experience-item');
        expItems.forEach(item => {
            const company = item.querySelector('.exp-company').value;
            const position = item.querySelector('.exp-position').value;
            const start_date = item.querySelector('.exp-start').value;
            const end_date = item.querySelector('.exp-end').value || null;
            const respText = item.querySelector('.exp-responsibilities').value;
            const responsibilities = respText ? respText.split('\n').map(r => r.trim()).filter(r => r.length > 0) : [];
            
            if (company && position) {
                work_experience.push({ company, position, start_date, end_date, responsibilities });
            }
        });

        // Education
        const education = [];
        const eduItems = eduListContainer.querySelectorAll('.education-item');
        eduItems.forEach(item => {
            const institution = item.querySelector('.edu-institution').value;
            const degree = item.querySelector('.edu-degree').value;
            const field = item.querySelector('.edu-field').value || null;
            const start_year = item.querySelector('.edu-start').value;
            const end_year = item.querySelector('.edu-end').value || null;
            const gpa = item.querySelector('.edu-gpa').value || null;

            if (institution && degree) {
                education.push({ institution, degree, field, start_year, end_year, gpa });
            }
        });

        // Certifications
        const certifications = [];
        const certItems = certListContainer.querySelectorAll('.certification-item');
        certItems.forEach(item => {
            const name = item.querySelector('.cert-name').value;
            const issuer = item.querySelector('.cert-issuer').value || null;
            const year = item.querySelector('.cert-year').value || null;

            if (name) {
                certifications.push({ name, issuer, year });
            }
        });

        return {
            personal_info,
            summary,
            education,
            work_experience,
            skills,
            certifications,
            languages,
            template_id: currentTemplateId
        };
    }

    // Trigger generate API call and reload preview iframe
    async function triggerPreviewUpdate() {
        previewLoader.classList.remove('hidden');
        try {
            const data = getCVDataFromForm();
            // Cache current state in session
            sessionStorage.setItem('extracted_cv_data', JSON.stringify(data));
            
            const result = await window.API.generateCV(data, currentTemplateId);
            
            if (result.success && result.data.file_id) {
                currentFileId = result.data.file_id;
                // Update IFrame src to get inline HTML
                previewIframe.src = window.API.getDownloadUrl(currentFileId, 'html');
            } else {
                throw new Error(result.error || 'Gagal menghasilkan pratinjau.');
            }
        } catch (error) {
            console.error('Error updating preview:', error);
            alert(`Gagal memperbarui pratinjau: ${error.message}`);
        } finally {
            previewLoader.classList.add('hidden');
        }
    }

    // Load initial preview on open
    triggerPreviewUpdate();
});
