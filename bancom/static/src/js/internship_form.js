   
// // Calling python controller on click of submit button from intership form xml file.
//    const form = document.getElementById('intern_contactus_form');
//     const submit_btn = document.getElementById('submit_btn');

//     if (form && submit_btn) {
//         submit_btn.addEventListener('click', function(event) {
//             event.preventDefault();
//             const formData = new FormData(form);
//             console.log("form data",formData)
//             const model_name = 'student_internship';
//             const payment_page_url = '/internship/form/' + model_name;
//             $.ajax({
//                 url: payment_page_url,
//                 data: formData,
//                 type: 'POST',
//                 processData: false,
//                 contentType: false,
//                 success: function(result) {
//                     const response = JSON.parse(result)
//                     const url = response.redirect_url
//                     if(url){
//                         window.location = url;
//                     }
//                 }
//                 });
//         });
//     } else {
//         // console.error("Form or submit button element not found.");
//     }




    