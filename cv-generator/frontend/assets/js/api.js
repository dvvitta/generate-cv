const API_BASE_URL = 'http://127.0.0.1:8000/api';

window.API = {

    // UPLOAD FILE
   
    async uploadFiles(files) {

        const formData = new FormData();

        for (let i = 0; i < files.length; i++) {
            formData.append('files', files[i]);
        }

        try {

            const response = await fetch(
                `${API_BASE_URL}/upload`,
                {
                    method: 'POST',
                    body: formData
                }
            );

            console.log("UPLOAD STATUS:", response.status);

            const result = await response.json();

            console.log("UPLOAD RESULT:", result);

            if (!response.ok) {
                throw new Error(
                    result.detail ||
                    'Gagal upload file'
                );
            }

            return result;

        } catch (error) {

            console.error(
                "Error uploading files:",
                error
            );

            throw error;
        }
    },

   
    // EXTRACT CV
   
    async extractCV(fileIds) { // Kembalikan parameter ke fileIds
    try {
        console.log("================================");
        console.log("MULAI EXTRACT");
        console.log("fileIds:", fileIds);

        // Gunakan URL yang sudah terbukti pas menembak ke backend
        const TARGET_URL = 'http://127.0.0.1:8000/api/extract';

        const response = await fetch(
            TARGET_URL,
            {
                method: 'POST',
                headers: {
                    // Beritahu backend kalau kita mengirim data teks JSON rapi
                    'Content-Type': 'application/json'
                },
                // Kirim ID File yang dibungkus dalam objek JSON
                body: JSON.stringify({
                    file_ids: fileIds
                })
            }
        );

        console.log("Status:", response.status);
        console.log("OK:", response.ok);

        const text = await response.text();
        console.log("RAW RESPONSE:", text);

        let result = null;
        try {
            result = JSON.parse(text);
        } catch (jsonError) {
            console.log("JSON PARSE ERROR", jsonError);
            throw new Error("Backend tidak mengirim JSON.\n\n" + text);
        }

        if (!response.ok) {
            throw new Error(result.detail || result.error || "Backend Error");
        }

        return result;

    } catch (error) {
        console.log("===== ERROR DI extractCV =====");
        console.log(error);
        throw error;
    }
},

 
    // GENERATE CV
  
    async generateCV(cvData, templateId) {

        try {

            const response = await fetch(
                `${API_BASE_URL}/generate`,
                {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json'
                    },
                    body: JSON.stringify({
                        cv_data: cvData,
                        template_id: parseInt(templateId)
                    })
                }
            );

            const result = await response.json();

            if (!response.ok) {

                throw new Error(
                    result.detail ||
                    'Gagal generate CV'
                );
            }

            return result;

        } catch (error) {

            console.error(
                "Error generating CV:",
                error
            );

            throw error;
        }
    },

 
    // DOWNLOAD URL

    getDownloadUrl(fileId, format = 'pdf') {

        return `${API_BASE_URL}/download/${fileId}?format=${format}`;
    }
};