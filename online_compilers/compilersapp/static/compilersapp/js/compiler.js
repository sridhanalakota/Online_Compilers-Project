document.addEventListener('DOMContentLoaded', function () {
    const textarea = document.getElementById('id_code');
    if (!textarea) {
        return;
    }

    function resizeTextArea(el) {
        el.style.height = 'auto';
        el.style.height = `${el.scrollHeight}px`;
    }

    resizeTextArea(textarea);
    textarea.addEventListener('input', function () {
        resizeTextArea(this);
    });
});
