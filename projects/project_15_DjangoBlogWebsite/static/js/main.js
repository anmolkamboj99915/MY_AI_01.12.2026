document.addEventListener('DOMContentLoaded', function() {
    // Handle form submissions with CSRF token
    const forms = document.querySelectorAll('form[data-csrf]');
    forms.forEach(form => {
        form.addEventListener('submit', function(e) {
            e.preventDefault();
            const csrfToken = this.dataset.csrf;
            const formData = new FormData(this);

            fetch(this.action, {
                method: this.method,
                headers: {
                    'X-CSRFToken': csrfToken,
                    'X-Requested-With': 'XMLHttpRequest'
                },
                body: formData
            })
            .then(response => {
                if (!response.ok) {
                    throw new Error('Network response was not ok');
                }
                return response.json();
            })
            .then(data => {
                if (data.success) {
                    // Handle successful form submission
                    if (data.redirect) {
                        window.location.href = data.redirect;
                    } else {
                        this.reset();
                        // Trigger any post-submission events
                        document.dispatchEvent(new CustomEvent('formSubmitted', { detail: data }));
                    }
                } else {
                    // Handle validation errors
                    if (data.errors) {
                        showErrors(this, data.errors);
                    }
                }
            })
            .catch(error => {
                console.error('Error:', error);
                alert('An error occurred. Please try again.');
            });
        });
    });

    // Handle like/unlike buttons for blog posts
    const likeButtons = document.querySelectorAll('.like-button');
    likeButtons.forEach(button => {
        button.addEventListener('click', function() {
            const postId = this.dataset.postId;
            const isLiked = this.dataset.isLiked === 'true';
            const action = isLiked ? 'unlike' : 'like';

            fetch(`/api/posts/${postId}/${action}/`, {
                method: 'POST',
                headers: {
                    'X-CSRFToken': getCookie('csrftoken'),
                    'X-Requested-With': 'XMLHttpRequest'
                }
            })
            .then(response => response.json())
            .then(data => {
                if (data.success) {
                    // Update UI
                    const likeCount = this.querySelector('.like-count');
                    const icon = this.querySelector('i');

                    if (isLiked) {
                        likeCount.textContent = parseInt(likeCount.textContent) - 1;
                        icon.classList.remove('fas');
                        icon.classList.add('far');
                        this.dataset.isLiked = 'false';
                    } else {
                        likeCount.textContent = parseInt(likeCount.textContent) + 1;
                        icon.classList.remove('far');
                        icon.classList.add('fas');
                        this.dataset.isLiked = 'true';
                    }
                }
            })
            .catch(error => console.error('Error:', error));
        });
    });

    // Handle comment submissions
    const commentForms = document.querySelectorAll('.comment-form');
    commentForms.forEach(form => {
        form.addEventListener('submit', function(e) {
            e.preventDefault();
            const postId = this.dataset.postId;
            const formData = new FormData(this);

            fetch(`/api/posts/${postId}/comments/`, {
                method: 'POST',
                headers: {
                    'X-CSRFToken': getCookie('csrftoken'),
                    'X-Requested-With': 'XMLHttpRequest'
                },
                body: formData
            })
            .then(response => response.json())
            .then(data => {
                if (data.success) {
                    // Add new comment to the list
                    const commentsList = document.querySelector(`#comments-list-${postId}`);
                    const newComment = document.createElement('div');
                    newComment.className = 'comment';
                    newComment.innerHTML = `
                        <div class="comment-author">${data.comment.author}</div>
                        <div class="comment-content">${data.comment.content}</div>
                        <div class="comment-date">${new Date(data.comment.created_at).toLocaleString()}</div>
                    `;
                    commentsList.prepend(newComment);
                    this.reset();
                } else {
                    alert('Error submitting comment');
                }
            })
            .catch(error => console.error('Error:', error));
        });
    });

    // Helper function to get CSRF token from cookie
    function getCookie(name) {
        let cookieValue = null;
        if (document.cookie && document.cookie !== '') {
            const cookies = document.cookie.split(';');
            for (let i = 0; i < cookies.length; i++) {
                const cookie = cookies[i].trim();
                if (cookie.substring(0, name.length + 1) === (name + '=')) {
                    cookieValue = decodeURIComponent(cookie.substring(name.length + 1));
                    break;
                }
            }
        }
        return cookieValue;
    }

    // Helper function to display form errors
    function showErrors(form, errors) {
        // Clear previous errors
        const errorElements = form.querySelectorAll('.error-message');
        errorElements.forEach(el => el.remove());

        // Display new errors
        for (const [field, messages] of Object.entries(errors)) {
            const input = form.querySelector(`[name="${field}"]`);
            if (input) {
                const errorElement = document.createElement('div');
                errorElement.className = 'error-message text-danger';
                errorElement.textContent = messages.join(' ');
                input.parentNode.insertBefore(errorElement, input.nextSibling);
            }
        }
    }

    // Initialize any third-party libraries
    if (typeof M !== 'undefined') {
        M.AutoInit();
    }
});