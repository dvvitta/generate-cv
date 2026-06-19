const API_BASE_URL = 'http://localhost:8000/api';

window.API = {
    /**
     * Upload files to the backend
     * @param {FileList|File[]} files 
     */
    async uploadFiles(files) {
        const formData = new FormData();
        for (let i = 0; i < files.length; i++) {
            formData.append('files', files[i]);
        }
        
        try {
            const response = await fetch(`${API_BASE_URL}/upload`, {
                method: 'POST',
                body: formData
            });
            const result = await response.json();
            if (!response.ok) {
                throw new Error(result.detail || 'Gagal mengunggah file.');
            }
            return result; // Format: { success: true, data: [file_ids], error: null }
        } catch (error) {
            console.error('Error uploading files:', error);
            throw error;
        }
    },

    /**
     * Request AI information extraction from uploaded files
     * @param {string[]} fileIds 
     */
    async extractCV(fileIds) {
        try {
            const response = await fetch(`${API_BASE_URL}/extract`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({ file_ids: fileIds })
            });
            const result = await response.json();
            if (!response.ok) {
                throw new Error(result.detail || 'Gagal mengekstrak data dari dokumen.');
            }
            return result; // Format: { success: true, data: { cv_data: {...}, session_id: '...' }, error: null }
        } catch (error) {
            console.error('Error extracting CV:', error);
            throw error;
        }
    },

    /**
     * Request PDF generation based on CVData and Template ID
     * @param {Object} cvData 
     * @param {number} templateId 
     */
    async generateCV(cvData, templateId) {
        try {
            const response = await fetch(`${API_BASE_URL}/generate`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({ cv_data: cvData, template_id: parseInt(templateId) })
            });
            const result = await response.json();
            if (!response.ok) {
                throw new Error(result.detail || 'Gagal menghasilkan CV.');
            }
            return result; // Format: { success: true, data: { file_id: '...', preview_url: '...' }, error: null }
        } catch (error) {
            console.error('Error generating CV:', error);
            throw error;
        }
    },

    /**
     * Get the URL for downloading/previewing the CV
     * @param {string} fileId 
     * @param {string} format 'pdf'|'html'
     */
    getDownloadUrl(fileId, format = 'pdf') {
        return `${API_BASE_URL}/download/${fileId}?format=${format}`;
    }
};
