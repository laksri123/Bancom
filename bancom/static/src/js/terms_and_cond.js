const internshipForm = document.getElementById('intern_contactus_form');
const formSubmitBtn = document.getElementById('submit_btn');
const termsModal = document.getElementById('termsModal');
const acceptTermsBtn = document.getElementById('acceptTermsBtn');
const rejectTermsBtn = document.getElementById('rejectTermsBtn');
let globalFormData = null;  // Variable to store form data
let pdf_course = null;
const courseSelect = document.getElementById('course');
const course_field = document.getElementById('new_course_name')
const pdf_button = document.querySelectorAll('.pdf_btn')
error_duplicate_user_modal = document.getElementById('error_modal');
error_modal_close_btn = document.getElementById('error_modal_close_btn');

if (internshipForm && formSubmitBtn) {

    const current_url = window.location.href.split('/')
    const course_name =  current_url[current_url.length-1]


    // if (course_name === 'business-management-internship'){
    //     setTimeout(function() {
    //     courseSelect.value = "Business Management Internship"
    //     pdf_course = "business_management_internship" 
    // }, 300);
    // }
    // else if(course_name === 'business-analyst-internship'){
    //     setTimeout(function() {
    //         courseSelect.value = "Business Analyst Internship"
    //         pdf_course = "business_analyst_internship" 
    //     }, 300);
    // }
    // else if(course_name === 'digital-marketing-internship'){
    //     setTimeout(function() {
    //         courseSelect.value = "Digital Marketing Internship"
    //         pdf_course = "digital_marketing_internship"
    //     }, 300);
    // }
    // else if(course_name === 'human-resource-internship'){
    //     setTimeout(function() {
    //         courseSelect.value = "Human Resource Internship"
    //         pdf_course = "human_resource_internship"
    //     }, 300);
    // }
    // else if(course_name === 'it-internship' && courseSelect){
    //     // setTimeout(function() {
    //         courseSelect.value = "IT Internship"
    //         pdf_course = "information_technology_internship"
    //     // }, 300);
    // }
    // else if(course_name === 'quality-assurance-internship'){
    //     setTimeout(function() {
    //         courseSelect.value = "Quality Assurance Internship"
    //         pdf_course = "quality_assurance_internship"
    //     }, 300);
    // }


    // Show terms and conditions modal on submit btn
    formSubmitBtn.addEventListener('click', function(event) {            
            event.preventDefault();
        if (validateForm()) {    
            globalFormData = new FormData(internshipForm);
            $('#termsModal').modal('show');
        }
        });

    courseSelect.addEventListener('mousedown', function(e) {
            e.preventDefault();
            this.blur();
            return false;
    });    
    

    acceptTermsBtn.addEventListener('click', function(event) {
        event.preventDefault();
        // Hide modal when user accepts terms
        $('#termsModal').modal('hide');

        // Optionally, you can proceed with form submission here
        if (globalFormData) {
            // console.log("globalFormData",globalFormData)
            submitForm(globalFormData);
        } else {
            // console.log("Form data is not available.");
        }
    });

    rejectTermsBtn.addEventListener('click', function(event) {
        event.preventDefault();
        // Hide modal when user rejects terms
        $('#termsModal').modal('hide');
        // window.location.reload();
    });

    pdf_button.forEach(item => {
        item.addEventListener('click', function(event) {
            event.preventDefault();       
            downloadPdf();
        });
    });

    error_modal_close_btn.addEventListener('click', function(event) {
        $('#error_modal').modal('hide');
        // window.location.reload();
    });

    
    
    function downloadPdf() {
        // console.log("pdf_course_name+===>",pdf_course)
        $('#custom_loader').removeClass('d-none');
        const url = `/download/terms/condition/${course_name}`;

        fetch(url, {
            method: 'GET',
            headers: {
                'Content-Type': 'application/json'
            }
        })
        .then(response => {
            if (response.ok) {
                return response.blob();
            }
        //    console.log("response",response)
            throw new Error('Network response was not ok.');
        })
        .then(blob => {
            const url = window.URL.createObjectURL(blob);
            const a = document.createElement('a');
            a.style.display = 'none';
            a.href = url;
            a.download = 'Bancom.pdf'; 
            document.body.appendChild(a);
            a.click();
            window.URL.revokeObjectURL(url);
            $('#custom_loader').addClass('d-none');
            
        })
        .catch(error => {
            console.error('There was a problem with the fetch operation:', error);
        });
    }

    // Handle course selection change
    setTimeout(function() {
        const selectedCourse = courseSelect.value;
        // console.log("selectedCourse",selectedCourse)
        // Show content based on selected course
        if (selectedCourse === 'Business Analyst Internship') {
            document.getElementById('course_ba').style.display = 'block';
            document.getElementById('course_qa').style.display = 'none';
            document.getElementById('course_dm').style.display = 'none';
            document.getElementById('course_hm').style.display = 'none';
            document.getElementById('course_bm').style.display = 'none';
            document.getElementById('course_it').style.display = 'none';
            document.getElementById('defaultContent').style.display = 'none';
            
            // document.getElementById('defaultContent').style.display = 'none';
        } else if (selectedCourse === 'Quality Assurance Internship') {
            document.getElementById('course_ba').style.display = 'none';
            document.getElementById('course_qa').style.display = 'block';
            document.getElementById('course_dm').style.display = 'none';
            document.getElementById('course_hm').style.display = 'none';
            document.getElementById('course_bm').style.display = 'none';
            document.getElementById('course_it').style.display = 'none';
            document.getElementById('defaultContent').style.display = 'none';
        }
          else if (selectedCourse === 'Digital Marketing Internship') {
            document.getElementById('course_ba').style.display = 'none';
            document.getElementById('course_qa').style.display = 'none';
            document.getElementById('course_dm').style.display = 'block';
            document.getElementById('course_hm').style.display = 'none';
            document.getElementById('course_bm').style.display = 'none';
            document.getElementById('course_it').style.display = 'none';
            document.getElementById('defaultContent').style.display = 'none';
        }
        else if (selectedCourse === 'Human Resource Internship') {
            document.getElementById('course_ba').style.display = 'none';
            document.getElementById('course_qa').style.display = 'none';
            document.getElementById('course_dm').style.display = 'none';
            document.getElementById('course_hm').style.display = 'block';
            document.getElementById('course_bm').style.display = 'none';
            document.getElementById('course_it').style.display = 'none';
            document.getElementById('defaultContent').style.display = 'none';
        }

        else if (selectedCourse === 'Business Management Internship') {
            document.getElementById('course_ba').style.display = 'none';
            document.getElementById('course_qa').style.display = 'none';
            document.getElementById('course_dm').style.display = 'none';
            document.getElementById('course_hm').style.display = 'none';
            document.getElementById('course_bm').style.display = 'block';
            document.getElementById('course_it').style.display = 'none';
            document.getElementById('defaultContent').style.display = 'none';
        }
        else if (selectedCourse === 'IT Internship') {
            document.getElementById('course_ba').style.display = 'none';
            document.getElementById('course_qa').style.display = 'none';
            document.getElementById('course_dm').style.display = 'none';
            document.getElementById('course_hm').style.display = 'none';
            document.getElementById('course_bm').style.display = 'none';
            document.getElementById('course_it').style.display = 'block';
            document.getElementById('defaultContent').style.display = 'none';
        }

        else {
            // Default content if no course is selected
            document.getElementById('course_ba').style.display = 'none';
            document.getElementById('course_qa').style.display = 'none';
            document.getElementById('course_dm').style.display = 'none';
            document.getElementById('course_hm').style.display = 'none';
            document.getElementById('course_bm').style.display = 'none';
            document.getElementById('course_qa').style.display = 'none';
            document.getElementById('course_it').style.display = 'none';
            document.getElementById('defaultContent').style.display = 'block';
        }
    // });

}, 1000);
} else {
    // console.log("Form, submit button, or terms modal element not found.");
}

function validateForm() {
    // Implement your form validation logic here
    // Example: Check if all required fields are filled
    const requiredFields = internshipForm.querySelectorAll('[required]');
    let isValid = true;

    requiredFields.forEach(field => {
        if (!field.value.trim()) {
            field.classList.add('invalid-field');
            isValid = false;
        } else {
            field.classList.remove('invalid-field');
        }
    });

    // name verification( no hyperlinks, paragraphs, numbers, special characters)
    const nameField = internshipForm.querySelector('input[name="full_name"]');
    if (nameField) {
        const nameValue = nameField.value.trim();
        const namePattern = /^[a-zA-Z\s]+$/;

        if (!namePattern.test(nameValue)) {
            nameField.classList.add('invalid-field');
            isValid = false;
        } else {
            nameField.classList.remove('invalid-field');
        }
    }

    // College name validation (no hyperlinks, paragraphs, numbers, special characters, etc.)
    const collegeNameField = internshipForm.querySelector('input[name="college_name"]');
    if (collegeNameField) {
        const collegeNameValue = collegeNameField.value.trim();
        const invalidCharacters = /^[a-zA-Z\s]+$/;
        console.log('College Name:', collegeNameValue);
        if (!invalidCharacters.test(collegeNameValue)) {
            collegeNameField.classList.add('invalid-field');
            isValid = false;
        } else {
            collegeNameField.classList.remove('invalid-field');
        }
    }

    // Message verification (no hyperlinks, paragraphs, numbers, special characters)
    const messageField = internshipForm.querySelector('textarea[name="message"]');
    if (messageField) {
        const messageValue = messageField.value.trim();
        const messagePattern = /^[a-zA-Z\s]+$/; // Regular expression to allow only letters and spaces

        if (!messagePattern.test(messageValue)) {
            messageField.classList.add('invalid-field');
            isValid = false;
        } else {
            messageField.classList.remove('invalid-field');
        }
    }

    // Email verification
    const emailField = internshipForm.querySelector('input[type="email"]');
    if (emailField) {
        const emailValue = emailField.value.trim();
        const emailPattern = /^[a-zA-Z0-9._-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$/;
        if (!emailPattern.test(emailValue)) {
            emailField.classList.add('invalid-field');
            isValid = false;
        } else {
            emailField.classList.remove('invalid-field');
        }
    }

    // Contact number verification
    const contactField = internshipForm.querySelector('input[name="contact_no"]');
    if (contactField) {
        const contactValue = contactField.value.trim();
        const contactPattern = /^\d{10}$/; 

        if (!contactPattern.test(contactValue)) {
            contactField.classList.add('invalid-field');
            isValid = false;
        } else {
            contactField.classList.remove('invalid-field');
        }
    }

    return isValid;
}


function submitForm(formData) {
    // console.log("Submitting Form Data:");
    // for (const pair of formData.entries()) {
    //     console.log(pair[0] + ': ' + pair[1]);
    // }
    const model_name = 'student_internship';
    // const payment_page_url = '/internship/form/' + model_name;  /form/website/<string:model_name>
    const payment_page_url = 'https://bancom.io/internship/form/' + model_name;
    $('#custom_loader').removeClass('d-none');
    $.ajax({
        url: payment_page_url,
        data: formData,
        type: 'POST',
        processData: false,
        contentType: false,
        success: function(result) {
            const response = JSON.parse(result);
            const url = response.redirect_url;
            $('#custom_loader').addClass('d-none');
            // console.log("response",response)
            if (url) {
                window.location = url;
            }
            else if(response.payment_pending){
                // console.log("response payment pending",response)
                openErrorPopup(response)
            }
            else if(response.duplicate_user){
                // console.log("response duplicate_user ",response)
                openErrorPopup(response)
            }
            else if(response.course_limit_exceed){
                // console.log("course limit_exceed ",response)
                const error_msg = response.error
                const error_title = response.error_title
                const course = response.course_name
                    
                window.location.href = `/better-luck/${course}`;
            }
            else if (response.total_limit_exceed){
                // console.log("total limit exceed ",response)
                const error_msg = response.error
                const error_title = response.error_title
                const course = response.course_name
                     
                window.location.href = `/enrollment/full`;
            }
            else if(response.payment_cancelled){
                $("#error_modal_submit_btn")[0].innerText = "Complete your payment";
                $("#error_modal_submit_btn").removeClass('d-none')
                openErrorPopup(response);
                $("#error_modal_submit_btn").on('click', function() {
                    const url = response.continue_payment_link;
                    // console.log("continue_payment_link",url)
                    window.location = url;
                    $('#custom_loader').addClass('d-none');
                });
            }
            else if(!response.payment){
                // console.log("response payment ",response)
                $("#error_modal_submit_btn")[0].innerText = "Complete your payment";
                $("#error_modal_submit_btn").removeClass('d-none')
                openErrorPopup(response)
                $("#error_modal_submit_btn").on('click', function() {
                    const url = response.continue_payment_link;
                    // console.log("continue_payment_link",url)
                    window.location = url;
                    $('#custom_loader').addClass('d-none');
                });
            }

            else{
                // console.log("payment conditon not matched in server")
            }
        },
        error: function(xhr, status, error) {
            console.error('Error:', error);
                $('#custom_loader').addClass('d-none');
                $('#error_modal').modal('show');

        }
    });
}


function openErrorPopup(response){
    const error_msg = response.error
    const error_title = response.error_title
    
    $('#error_text')[0].innerText = `${error_msg}`
    $('#error_title')[0].innerText = `${error_title}`
    $('#custom_loader').addClass('d-none');
    $('#error_modal').modal('show'); 
}


