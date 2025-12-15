from odoo import models, fields

class OpQuiz(models.Model):
    """
    Model used to schedule an event/quiz and assign students.
    """
    _name = "op.quiz"
    _description = "Event/Quiz Schedule"

    # Renamed 'name' to be the Event Name
    name = fields.Char("Event Name", required=True, index=True)
    
    # New Field: Date of the event
    event_date = fields.Date("Date of Event", required=True, index=True)
    
    # New Field: Start Time of the event (Float is common for time-of-day fields in Odoo)
    event_start_time = fields.Float("Start Time (Hrs)", required=True,
                                    help="Start time of the event measured in hours from midnight (e.g., 9.5 for 9:30 AM).")
    
    # Existing Field: Students/Users assigned to the event
    assigned_employee_ids = fields.Many2many(
        'res.users',  
        string="Assigned Students",
        help="Users/Students assigned to participate in this event."
    )

    # Removed: total_marks and pass_marks