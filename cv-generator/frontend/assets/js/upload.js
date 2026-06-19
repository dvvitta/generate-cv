document.addEventListener('DOMContentLoaded', () => {
    const dropzone = document.getElementById('dropzone');
    const fileInput = document.getElementById('file-input');
    const previewContainer = document.getElementById('file-preview-container');
    const previewList = document.getElementById('file-preview-list');
    
    // Store selected files
    window.selectedFiles = [];

    // Setup drag and drop events
    ['dragenter', 'dragover'].forEach(eventName => {
        dropzone.addEventListener(eventName, (e) => {
            e.preventDefault();
            e.stopPropagation();
            dropzone.classList.add('dropzone-active');
        }, false);
    });

    ['dragleave', 'drop'].forEach(eventName => {
        dropzone.addEventListener(eventName, (e) => {
            e.preventDefault();
            e.stopPropagation();
            dropzone.classList.remove('dropzone-active');
        }, false);
    });

    dropzone.addEventListener('drop', (e) => {
        const dt = e.dataTransfer;
        const files = dt.files;
        handleFiles(files);
    });

    dropzone.addEventListener('click', () => {
        fileInput.click();
    });

    fileInput.addEventListener('change', () => {
        handleFiles(fileInput.files);
    });

    function handleFiles(files) {
        if (window.selectedFiles.length + files.length > 5) {
            alert('Maksimal file yang diunggah adalah 5 file.');
            return;
        }

        const allowedExts = ['.jpg', '.jpeg', '.png', '.pdf', '.webp'];

        for (let i = 0; i < files.length; i++) {
            const file = files[i];
            const ext = '.' + file.name.split('.').pop().toLowerCase();
            const sizeMB = file.size / (1024 * 1024);

            if (!allowedExts.includes(ext)) {
                alert(`File ${file.name} tidak diizinkan. Hanya menerima: PNG, JPG, PDF, WEBP.`);
                continue;
            }

            if (sizeMB > 10) {
                alert(`File ${file.name} melebihi batas maksimal 10MB.`);
                continue;
            }

            window.selectedFiles.push(file);
            renderFilePreview(file, window.selectedFiles.length - 1);
        }

        updatePreviewContainerVisibility();
    }

    function renderFilePreview(file, index) {
        const item = document.createElement('div');
        item.className = 'flex items-center justify-between p-3 bg-slate-50 border border-slate-200 rounded-lg text-sm transition-all-200';
        item.dataset.index = index;

        const isPDF = file.name.toLowerCase().endsWith('.pdf');
        
        let iconHtml = '';
        if (isPDF) {
            iconHtml = `<span class="text-2xl text-red-500 mr-3">📄</span>`;
        } else {
            iconHtml = `<span class="text-2xl text-blue-500 mr-3">🖼️</span>`;
        }

        item.innerHTML = `
            <div class="flex items-center truncate">
                ${iconHtml}
                <div class="truncate">
                    <p class="font-medium text-slate-700 truncate">${file.name}</p>
                    <p class="text-xs text-slate-400">${(file.size / 1024).toFixed(1)} KB</p>
                </div>
            </div>
            <button class="remove-btn text-slate-400 hover:text-red-500 p-1 font-bold text-lg" type="button">&times;</button>
        `;

        item.querySelector('.remove-btn').addEventListener('click', (e) => {
            e.stopPropagation();
            window.selectedFiles.splice(index, 1);
            // Refresh preview list
            refreshPreviewList();
        });

        previewList.appendChild(item);
    }

    function refreshPreviewList() {
        previewList.innerHTML = '';
        window.selectedFiles.forEach((file, index) => {
            renderFilePreview(file, index);
        });
        updatePreviewContainerVisibility();
    }

    function updatePreviewContainerVisibility() {
        if (window.selectedFiles.length > 0) {
            previewContainer.classList.remove('hidden');
        } else {
            previewContainer.classList.add('hidden');
        }
    }
});
