document.addEventListener('DOMContentLoaded', function() {
    // Handle form submissions with AJAX
    const forms = document.querySelectorAll('form[data-ajax="true"]');
    forms.forEach(form => {
        form.addEventListener('submit', function(e) {
            e.preventDefault();
            const formData = new FormData(this);
            const url = this.action;
            const method = this.method.toUpperCase();

            fetch(url, {
                method: method,
                body: formData,
                headers: {
                    'X-Requested-With': 'XMLHttpRequest',
                    'X-CSRFToken': getCookie('csrftoken')
                }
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
                    const successElement = document.createElement('div');
                    successElement.className = 'alert alert-success';
                    successElement.textContent = data.message || 'Operation successful!';
                    this.insertAdjacentElement('afterend', successElement);
                    this.reset();

                    // Refresh content if needed
                    if (data.refresh) {
                        window.location.reload();
                    }
                } else {
                    // Handle validation errors
                    const errorElement = document.createElement('div');
                    errorElement.className = 'alert alert-danger';
                    errorElement.textContent = data.message || 'An error occurred';
                    this.insertAdjacentElement('afterend', errorElement);

                    // Display field-specific errors
                    if (data.errors) {
                        Object.keys(data.errors).forEach(field => {
                            const input = this.querySelector(`[name="${field}"]`);
                            if (input) {
                                input.classList.add('is-invalid');
                                const errorMsg = document.createElement('div');
                                errorMsg.className = 'invalid-feedback';
                                errorMsg.textContent = data.errors[field];
                                input.insertAdjacentElement('afterend', errorMsg);
                            }
                        });
                    }
                }
            })
            .catch(error => {
                console.error('Error:', error);
                const errorElement = document.createElement('div');
                errorElement.className = 'alert alert-danger';
                errorElement.textContent = 'An error occurred. Please try again.';
                this.insertAdjacentElement('afterend', errorElement);
            });
        });
    });

    // Handle comment form submissions
    const commentForms = document.querySelectorAll('form.comment-form');
    commentForms.forEach(form => {
        form.addEventListener('submit', function(e) {
            e.preventDefault();
            const formData = new FormData(this);
            const postId = this.dataset.postId;
            const url = `/posts/${postId}/comments/`;

            fetch(url, {
                method: 'POST',
                body: formData,
                headers: {
                    'X-Requested-With': 'XMLHttpRequest',
                    'X-CSRFToken': getCookie('csrftoken')
                }
            })
            .then(response => response.json())
            .then(data => {
                if (data.success) {
                    const commentsSection = document.querySelector(`#comments-section-${postId}`);
                    if (commentsSection) {
                        commentsSection.innerHTML = data.html;
                        form.reset();
                    }
                } else {
                    alert(data.message || 'Failed to submit comment');
                }
            })
            .catch(error => {
                console.error('Error:', error);
                alert('An error occurred while submitting your comment.');
            });
        });
    });

    // Handle like/unlike functionality
    const likeButtons = document.querySelectorAll('.like-button');
    likeButtons.forEach(button => {
        button.addEventListener('click', function() {
            const postId = this.dataset.postId;
            const url = `/posts/${postId}/like/`;

            fetch(url, {
                method: 'POST',
                headers: {
                    'X-Requested-With': 'XMLHttpRequest',
                    'X-CSRFToken': getCookie('csrftoken')
                }
            })
            .then(response => response.json())
            .then(data => {
                if (data.success) {
                    const likeCountElement = document.querySelector(`#like-count-${postId}`);
                    if (likeCountElement) {
                        likeCountElement.textContent = data.like_count;
                    }

                    const likeButton = document.querySelector(`#like-button-${postId}`);
                    if (likeButton) {
                        likeButton.textContent = data.is_liked ? 'Unlike' : 'Like';
                    }
                }
            })
            .catch(error => {
                console.error('Error:', error);
            });
        });
    });

    // Helper function to get CSRF token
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

    // Initialize tooltips
    const tooltipTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="tooltip"]'));
    tooltipTriggerList.map(function (tooltipTriggerEl) {
        return new bootstrap.Tooltip(tooltipTriggerEl);
    });
});