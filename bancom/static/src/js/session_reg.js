// document.addEventListener('DOMContentLoaded', function () {
    // console.log('hello');
    document.getElementById('session').style.display = 'none';
    document.getElementById('session_date').style.display = 'none';
    
    const sessionForm = document.getElementById('session_form');
    const submitButton = document.getElementById('sub_btn');
    // console.log("submitButton===,>",submitButton)
    // console.log("sessionForm===,>",sessionForm)


    if (sessionForm && submitButton) {
        submitButton.addEventListener('click', function (event) {
            // console.log("form submission starts")
            event.preventDefault();

            if (validateForm()) {
                // console.log('hi')
                const formData = new FormData(sessionForm);
                // console.log(FormData);
                submitForm(formData);
            }
        });
    }

    function validateForm() {
        // console.log("validation starts")
        const requiredFields = sessionForm.querySelectorAll('[required]');
        let isValid = true;
        // console.log("requiredFields",requiredFields)

        requiredFields.forEach(field => {
            if (!field.value.trim()) {
                field.classList.add('invalid-field');
                isValid = false;
                // console.log("field is invalid",field)
            } else {
                field.classList.remove('invalid-field');
                // console.log("field is valid",field)
            }
        });

        // Email validation
        const emailField = sessionForm.querySelector('input[type="email"]');
        if (emailField) {
            const emailValue = emailField.value.trim();
            const emailPattern = /^[a-zA-Z0-9._-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$/;
            if (!emailPattern.test(emailValue)) {
                emailField.classList.add('invalid-field');
                isValid = false;
                 // console.log("emailField is invalid",emailField)
            } else {
                emailField.classList.remove('invalid-field');
                // console.log("emailField is valid",emailField)
            }
        }

        // Phone number validation
        const phoneField = sessionForm.querySelector('input[type="tel"]');
        if (phoneField) {
            const phoneValue = phoneField.value.trim();
            const phonePattern = /^\d{10}$/; // Validate 10-digit numbers
            if (!phonePattern.test(phoneValue)) {
                phoneField.classList.add('invalid-field');
                isValid = false;
                // console.log("phoneField is invalid",phoneField)
            } else {
                phoneField.classList.remove('invalid-field');
                // console.log("phoneField is valid",phoneField)
            }
        }
        console.log("isValid",isValid)

        return isValid;
    }

    function submitForm(formData) {
        const submitUrl = '/submit-session-reg';
        const loader = document.getElementById('custom_loader');

        if (loader) loader.classList.remove('d-none');

        fetch(submitUrl, {
            method: 'POST',
            body: formData,
        })
            .then(response => response.json())
            .then(data => {
                if (loader) loader.classList.add('d-none');
                if (data.success) {
                    window.location.href = data.redirect_url || '/contactus-thank-you';
                } else {
                    alert(data.message || 'Submission failed. Please try again.');
                }
            })
            .catch(error => {
                if (loader) loader.classList.add('d-none');
                console.error('Error:', error);
                alert('An error occurred while submitting the form. Please try again.');
            });
    }