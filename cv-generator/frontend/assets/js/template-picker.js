document.addEventListener('DOMContentLoaded', () => {
    // Default template is 1 (Classic ATS)
    window.selectedTemplateId = 1;

    const cards = document.querySelectorAll('.template-card');

    cards.forEach(card => {
        card.addEventListener('click', () => {
            const templateId = parseInt(card.dataset.id);
            window.selectedTemplateId = templateId;

            // Remove active style from all cards
            cards.forEach(c => {
                c.classList.remove('border-blue-600', 'ring-2', 'ring-blue-100');
                c.classList.add('border-slate-200');
                
                const checkmark = c.querySelector('.checkmark');
                if (checkmark) checkmark.classList.add('hidden');
            });

            // Add active style to selected card
            card.classList.remove('border-slate-200');
            card.classList.add('border-blue-600', 'ring-2', 'ring-blue-100');
            
            const checkmark = card.querySelector('.checkmark');
            if (checkmark) checkmark.classList.remove('hidden');
        });
    });
});
