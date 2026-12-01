document.addEventListener('DOMContentLoaded', function() {
    console.log('Blog website JavaScript loaded');

    // Add any interactive functionality here
    const elements = document.querySelectorAll('.interactive');
    elements.forEach(element => {
        element.addEventListener('click', function() {
            console.log('Element clicked:', this);
        });
    });
});