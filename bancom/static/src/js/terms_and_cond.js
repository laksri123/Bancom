const internshipForm = document.getElementById('intern_contactus_form');
const formSubmitBtn = document.getElementById('submit_btn');
const termsModal = document.getElementById('termsModal');
const acceptTermsBtn = document.getElementById('acceptTermsBtn');
const rejectTermsBtn = document.getElementById('rejectTermsBtn');
let globalFormData = null;  // Variable to store form data
const courseSelect = document.getElementById('course');
const course_field = document.getElementById('new_course_name')



if (internshipForm && formSubmitBtn) {

    const current_url = window.location.href.split('/')
    const course_name =  current_url[current_url.length-1]



    if (course_name === 'business-management-internship'){
        setTimeout(function() {
        courseSelect.value = "Business Management"  
    }, 300);
    }
    else if(course_name === 'business-analyst-internship'){
        setTimeout(function() {
            courseSelect.value = "Business Analyst Internship" 
        }, 300);
    }
    else if(course_name === 'digital-marketing-internship'){
        setTimeout(function() {
            courseSelect.value = "Digital Marketing Internship"
        }, 300);
    }
    else if(course_name === 'human-resource-internship'){
        setTimeout(function() {
            courseSelect.value = "Human Resource Internship"
        }, 300);
    }
    else if(course_name === 'it-internship'){
        setTimeout(function() {
            courseSelect.value = "IT Internship"
        }, 300);
    }
    else if(course_name === 'quality-assurance-internship'){
        setTimeout(function() {
            courseSelect.value = "Quality Assurance Internship"
        }, 300);
    }


        // Show terms and conditions modal
        formSubmitBtn.addEventListener('click', function(event) {
            
            event.preventDefault();
        if (validateForm()) {    
            globalFormData = new FormData(internshipForm);
            console.log("Form Data Entries:");
            for (const pair of globalFormData.entries()) {
                console.log(pair[0] + ': ' + pair[1]);
            }
            // Show terms and conditions modal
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
            console.log("globalFormData",globalFormData)
            submitForm(globalFormData);
        } else {
            console.log("Form data is not available.");
        }
    });

    rejectTermsBtn.addEventListener('click', function(event) {
        event.preventDefault();
        // Hide modal when user rejects terms
        $('#termsModal').modal('hide');
        // window.location = "/contactus-thank-you"
        console.log("hello")
        // Optionally handle rejection scenario, e.g., inform user or prevent submission
    });

            // Handle course selection change
    // courseSelect.addEventListener('change', function() {
    setTimeout(function() {
        const selectedCourse = courseSelect.value;
        console.log("selectedCourse",selectedCourse)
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

        else if (selectedCourse === 'Business Management') {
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
    console.log("Form, submit button, or terms modal element not found.");
}

function validateForm() {
    // Implement your form validation logic here
    // Example: Check if all required fields are filled
    const requiredFields = internshipForm.querySelectorAll('[required]');
    let isValid = true;

    requiredFields.forEach(field => {
        if (!field.value.trim()) {
            isValid = false;
        }
    });

    return isValid;
}

function submitForm(formData) {
    // Log form data entries for debugging before submitting
    console.log("Submitting Form Data:");
    for (const pair of formData.entries()) {
        console.log(pair[0] + ': ' + pair[1]);
    }
    const model_name = 'student_internship';
    const payment_page_url = '/internship/form/' + model_name;
    $.ajax({
        url: payment_page_url,
        data: formData,
        type: 'POST',
        processData: false,
        contentType: false,
        success: function(result) {
            const response = JSON.parse(result);
            const url = response.redirect_url;
            console.log("respnse",response)
            if (url) {
                window.location = url;
            }
        },
        error: function(xhr, status, error) {
            console.error('Error:', error);
        }
    });
}


