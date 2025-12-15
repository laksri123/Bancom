# -*- coding: utf-8 -*-
################################################################################
#
#    Cybrosys Technologies Pvt. Ltd.
#
#    Copyright (C) 2024-TODAY Cybrosys Technologies(<https://www.cybrosys.com>).
#    Author: Anfas Faisal K (odoo@cybrosys.info)
#
#    You can modify it under the terms of the GNU AFFERO
#    GENERAL PUBLIC LICENSE (AGPL v3), Version 3.
#
#    This program is distributed in the hope that it will be useful,
#    but WITHOUT ANY WARRANTY; without even the implied warranty of
#    MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
#    GNU AFFERO GENERAL PUBLIC LICENSE (AGPL v3) for more details.
#
#    You should have received a copy of the GNU AFFERO GENERAL PUBLIC LICENSE
#    (AGPL v3) along with this program.
#    If not, see <http://www.gnu.org/licenses/>.
#
################################################################################
import pandas as pd
from datetime import timedelta, datetime, date,timezone
from collections import defaultdict
from dateutil.relativedelta import relativedelta
from pytz import utc
from odoo.tools import float_utils
from odoo import api, fields, models
from odoo.http import request
import pytz

ROUNDING_FACTOR = 16


class Employee(models.Model):
    """
    This class extends the HR Employee model to include additional fields
    and functionalities
    """
    _inherit = 'hr.employee'

    is_manager = fields.Boolean(compute='_compute_is_manager',
                                help="Flag indicating whether the employee is a"
                                     "manager.")
    joining_date = fields.Date(string="Joining Date")
    leaving_date = fields.Date(string="Leaving Date")
    
    feedback_notes = fields.Html(string="Employee Feedback")

    def _compute_is_manager(self):
        """Compute function for checking whether it is a manager or not"""
        for rec in self:
            if (rec.env.user.has_group
                ('hr_payroll_community.group_hr_payroll_community_manager')):
                rec.is_manager = True
            else:
                rec.is_manager = False

    @api.model
    def auto_checkin_on_login(self):

        employee = self.env['hr.employee'].search([('user_id', '=', self.env.uid)], limit=1)
        if not employee:
            return False
        
        active_attendance = self.env['hr.attendance'].search([('employee_id', '=', employee.id),
                                                              ('check_out', '=', False)], limit=1)
        
        print("active attendce is=====>", active_attendance)
        if not active_attendance:
            self.env['hr.attendance'].create({
                'employee_id':employee.id,
                'check_in':fields.Datetime.now()
            })
        return True


    @api.model
    def force_checkout_current_session(self):
        print("method are called ===============================================>")

        employee = self.env['hr.employee'].search([('user_id', '=', self.env.uid)], limit=1)
        if not employee:
            print("NO EMPLOYEE FOUND")
            return False

        attendance = self.env['hr.attendance'].search([
            ('employee_id', '=', employee.id),
            ('check_out', '=', False)
        ], limit=1)

        if attendance:
            print("ACTIVE ATTENDANCE FOUND:", attendance.id)

            now = fields.Datetime.now()
            print("CHECK-IN:", attendance.check_in)
            print("CHECK-OUT TRY:", now)

            try:
                attendance.with_context(skip_attendance_validation=True).sudo().write({
                    'check_out': now
                })
                print("CHECK-OUT UPDATED SUCCESSFULLY")
            except Exception as e:
                print("WRITE FAILED:", e)

            return True

        print("NO ACTIVE ATTENDANCE FOUND")
        return False

    
    @api.model
    def get_user_employee_info(self):
        """
        To get the employee information.
        - ATTENDANCE COUNT: Uses 'set()' for BOTH Managers and Employees 
          to ensure we only count UNIQUE days.
        """ 
        uid = request.session.uid
        user = self.env.user
        print("session uid is===================>", uid)
        employee_user_id = self.env['hr.employee'].sudo().search([
            ('user_id', '=', uid)
        ], limit=1)
        print("employeee id of the employe i--------->", employee_user_id.id)

        print("partner id of the employe i--------->", employee_user_id.user_id.partner_id.id)
        employee_user_id = self.env['hr.employee'].sudo().search([
            ('user_id', '=', uid)
        ], limit=1)
        
        # ----------------------------------------------------
        # ✅ STREAMLINED QUIZ COUNT LOGIC (The simplest count)
        # ----------------------------------------------------
        today_date_str = fields.Date.today()
        # Find the number of quizzes where the 'assigned_employee_ids' 
        # (M2M field linked to res.users) contains the current user's ID (uid).
        event_domain = [
            ('assigned_employee_ids', 'in', uid),
            ('event_date', '>=', today_date_str) # Filter for today or future
        ]
        
        # Fetch records, ordering by date and time
        upcoming_events_records = self.env['op.quiz'].sudo().search_read(
            event_domain, 
            fields=['name', 'event_date', 'event_start_time'], 
            order='event_date asc, event_start_time asc'
        )
        print("upcoming events areee===>", upcoming_events_records)
        # --- (Your existing logic for quiz_count remains here) ---
        quiz_count = self.env['op.quiz'].sudo().search_count([('assigned_employee_ids', 'in', uid), ('event_date', '>=', today_date_str)])

       
        
        # We don't need 'op.quiz.result' calculations anymore.
        
        # ----------------------------------------------------
        # ✅ Continue with existing assignments
        # ----------------------------------------------------

        if not employee_user_id:
            return []
        course_progress_data = []
        partner_id = employee_user_id.user_id.partner_id.id
        
        # 2. Count courses where this partner is a member
        # 'slide.channel.partner' is the table that links Courses <-> Partners
        student = self.env['op.student'].sudo().search([
            ('partner_id', '=', user.partner_id.id)
        ], limit=1)
        course_count = 0
        if student:
            # Count for the tile
            course_count = self.env['op.student.course'].sudo().search_count([
                ('student_id', '=', student.id)
            ])
            # ✅ Get the list of actual Course IDs (e.g., [1, 5, 8])
            # 'course_detail_ids' is the One2many field on op.student
            student_course_ids = student.course_detail_ids.mapped('course_id').ids
        if partner_id:
            # Search for all courses the user is a member of
            channel_partner_records = self.env['slide.channel.partner'].sudo().search([
                ('partner_id', '=', partner_id)
            ])
            
            for rec in channel_partner_records:
                # Check channel_id to avoid errors and total_slides to prevent division by zero
                if rec.channel_id and rec.channel_id.total_slides > 0:
                    percentage = (rec.completed_slides_count / rec.channel_id.total_slides) * 100
                    print("percentage data comed------>", percentage)
                    course_progress_data.append({
                        'name': rec.channel_id.name,
                        'percentage': round(percentage, 2)
                    })
                elif rec.channel_id:
                    # Course has 0 slides, count as 0%
                    course_progress_data.append({
                        'name': rec.channel_id.name,
                        'percentage': 0.0
                    })
        
        if not employee_user_id:
            return [] 

        employee = self.env['hr.employee'].sudo().search_read([
                ('id', '=', employee_user_id.id)
            ], limit=1)
        

        # =========================================================
        # 1. ATTENDANCE COUNT (Logic: Total Unique Days)
        # =========================================================
        # Fetch ALL attendance records for this employee
        all_attendances = self.env['hr.attendance'].sudo().search([
            ('employee_id', '=', employee_user_id.id),
          
        ])
        print('all attendec of a employe is==========================>', all_attendances)
        
        # Use a set to filter unique days
        unique_work_days = set()
        for att in all_attendances:
            dt_object = fields.Datetime.to_datetime(att.check_in)
            if dt_object:
                unique_work_days.add(dt_object.date())
            
        # ✅ This count is now correct (Unique Days)
        attendance_count = len(unique_work_days)
        print("attdence- count for the students aree-----=======>", attendance_count)
        
        # ✅ FIX: Force Manager Count to be the same as Employee Count (Unique Days)
        # Unless you want the manager to see the sum of ALL employees, 
        # their personal tile should behave the same way.
        manager_attendance_count = attendance_count


        # =========================================================
        # 2. WORKED HOURS CALCULATION (Live Timer)
        # =========================================================
        india_tz = pytz.timezone('Asia/Kolkata')
        
        # B. Get "Now" in UTC
        utc_now = datetime.now(timezone.utc)
        
        # C. Convert "Now" to India Time
        india_now = utc_now.astimezone(india_tz)
        
        # D. Calculate Midnight (00:00:00) in India
        india_midnight = india_now.replace(hour=0, minute=0, second=0, microsecond=0)
        
        # E. Convert India Midnight BACK to UTC for the Database Search
        # (00:00 IST is usually 18:30 UTC of the previous day)
        utc_search_start = india_midnight.astimezone(timezone.utc).replace(tzinfo=None)
        
        # Convert to string for Odoo domain
        utc_search_start_str = fields.Datetime.to_string(utc_search_start)

        records = self.env['hr.attendance'].sudo().search([
        ('employee_id', '=', employee_user_id.id)
        ], order='check_in desc')

        print("===== ALL ATTENDANCE OF THIS EMPLOYEE =====")
        for r in records:
            print("Check-in:", r.check_in, " Check-out:", r.check_out)
        print("===========================================")

        print(f"DEBUG: India Today Starts: {india_midnight}")
        print(f"DEBUG: DB Search (UTC) > {utc_search_start_str}")

        # F. Search DB for records created AFTER that UTC timestamp
        today_domain = [
            ('employee_id', '=', employee_user_id.id),
            ('check_in', '>=', utc_search_start_str) 
        ]
        
        today_attendances = self.env['hr.attendance'].sudo().search(today_domain)
        print(f"DEBUG: Found {len(today_attendances)} records for India Today.")

        # Get today's date in user timezone (IST automatically)
        today = fields.Date.context_today(self)

        start_dt = fields.Datetime.to_datetime(f"{today} 00:00:00")
        end_dt = fields.Datetime.to_datetime(f"{today} 23:59:59")

        today_records = self.env['hr.attendance'].sudo().search([
            ('employee_id', '=', employee_user_id.id),
            ('check_in', '>=', start_dt ),
            ('check_in', '<=', end_dt),
            
        ])

        total_hours = 0.0

        for rec in today_records:
            if rec.check_out:
                total_hours += rec.worked_hours
            else:
                now_dt = fields.Datetime.now()
                diff = (now_dt - rec.check_in).total_seconds()
                total_hours += diff / 3600

        worked_hours_str = f"{total_hours:.2f} Hrs"

        
        
        # Manager Hours Logic (Sum of their own hours for today)
        manager_total_hours = total_hours
        manager_worked_hours_str = f"{manager_total_hours:.2f} "


        # =========================================================
        # 3. OTHER DASHBOARD DATA
        # =========================================================
        leave_request_count = self.env['hr.leave'].sudo().search_count(
            [('employee_id', '=', employee_user_id.id),
            ('state', 'in', ['confirm', 'validate'])])
        
        manager_leave_request = self.env['hr.leave'].sudo().search_count(
            [('state', 'in', ['confirm', 'validate'])])

        employee_contracts = self.env['hr.contract'].sudo().search_count([
            ('employee_id', '=', employee_user_id.id)])
        
        payslips = self.env['hr.payslip'].sudo().search_count([
            ('employee_id', '=', employee_user_id.id)])
        
        salary_rule_count = self.env['hr.salary.rule'].sudo().search_count([])
        salary_structure_count = self.env['hr.payroll.structure'].sudo().search_count([])

        # Assign final values
        emp_leave = manager_leave_request if employee_user_id.is_manager \
            else leave_request_count
        
        payslip_count = self.env['hr.payslip'].sudo().search_count([]) \
            if employee_user_id.is_manager else payslips
        
        emp_contracts_count = self.env['hr.contract'].sudo().search_count([]) \
            if employee_user_id.is_manager else employee_contracts
        
        #  Now both variables hold the unique count
        final_attendance_count = manager_attendance_count if employee_user_id.is_manager else attendance_count
        final_worked_hours_str = manager_worked_hours_str if employee_user_id.is_manager else worked_hours_str

        current_user = self.env.user
        is_admin = current_user.has_group("base.group_erp_manager")
        is_salesperson = current_user.has_group("sales_team.group_sale_salesman")
        

        if employee:
            data = {
                'id': employee[0]['id'], # Crucial for fetching the image
                'name': employee[0]['name'],
                'job_title': employee[0]['job_title'] or 'N/A',
                 'joining_date':employee[0]['joining_date'],
                'leavinig_date':employee[0]['leaving_date'],
                'work_email': employee[0]['work_email'] or 'N/A',
                'mobile_phone': employee[0]['mobile_phone'] or 'N/A',
                'department_name': employee[0]['department_id'][1] if employee[0]['department_id'] else 'N/A',
                'emp_timesheets': final_attendance_count,
                'worked_hours_str': final_worked_hours_str,
                'quiz_count_upcoming': quiz_count,
                'upcoming_events_list': upcoming_events_records,
                'emp_leave': emp_leave,
                'emp_contracts_count': emp_contracts_count,
                'payslip_count': payslip_count,
                'salary_rule_count': salary_rule_count,
                'salary_structure_count': salary_structure_count,
                'attendance_state': employee[0]['attendance_state'],
                'course_count': course_count,
                'partner_id': partner_id,
                'course_progress': course_progress_data,
                'is_admin': is_admin,
                'is_salesperson': is_salesperson,
                'student_course_ids': student_course_ids,
            }
            employee[0].update(data)
        
        return employee
    def get_work_days_dashboard(self, from_datetime, to_datetime,
                                compute_leaves=False, calendar=None,
                                domain=None):
        """
        Calculate the total work days between two datetimes.
        """
        resource = self.resource_id
        calendar = calendar or self.resource_calendar_id
        if not from_datetime.tzinfo:
            from_datetime = from_datetime.replace(tzinfo=utc)
        if not to_datetime.tzinfo:
            to_datetime = to_datetime.replace(tzinfo=utc)
        from_full = from_datetime - timedelta(days=1)
        to_full = to_datetime + timedelta(days=1)
        intervals = calendar._attendance_intervals_batch(from_full, to_full,
                                                         resource)
        day_total = defaultdict(float)
        for start, stop, meta in intervals[resource.id]:
            day_total[start.date()] += (stop - start).total_seconds() / 3600
        if compute_leaves:
            intervals = calendar._work_intervals_batch(from_datetime,
                                                       to_datetime, resource,
                                                       domain)
        else:
            intervals = calendar._attendance_intervals_batch(from_datetime,
                                                             to_datetime,
                                                             resource)
        day_hours = defaultdict(float)
        for start, stop, meta in intervals[resource.id]:
            day_hours[start.date()] += (stop - start).total_seconds() / 3600
        days = sum(
            float_utils.round(ROUNDING_FACTOR * day_hours[day] / day_total[
                day]) / ROUNDING_FACTOR
            for day in day_hours
        )
        return days

    @api.model
    def get_department_leave(self):
        """ Return department leave details."""
        month_list = [format(datetime.now() - relativedelta(months=i), '%B %Y')
                      for i in range(5, -1, -1)]
        self.env.cr.execute(
            """select id, name from hr_department where active=True """)
        departments = self.env.cr.dictfetchall()
        department_list = [x['name'] for x in departments]
        graph_result = [{
            'l_month': month,
            'leave': {dept['name']: 0 for dept in departments}
        } for month in month_list]
        sql = """
            SELECT h.id, h.employee_id,h.department_id
                 , extract('month' FROM y)::int AS leave_month
                 , to_char(y, 'Month YYYY') as month_year
                 , GREATEST(y                    , h.date_from) AS date_from
                 , LEAST   (y + interval '1 month', h.date_to)   AS date_to
            FROM  (select * from hr_leave where state = 'validate') h
                 , generate_series(date_trunc('month', date_from::timestamp)
                                 , date_trunc('month', date_to::timestamp)
                                 , interval '1 month') y
            where date_trunc('month', GREATEST(y , h.date_from)) >= date_trunc('month', now()) - interval '6 month' and
            date_trunc('month', GREATEST(y , h.date_from)) <= date_trunc('month', now())
            and h.department_id is not null
            """
        self.env.cr.execute(sql)
        results = self.env.cr.dictfetchall()
        leave_lines = [{
            'department': line['department_id'],
            'l_month': line['month_year'],
            'days': self.browse(line['employee_id']).get_work_days_dashboard(
                fields.Datetime.from_string(line['date_from']),
                fields.Datetime.from_string(line['date_to'])
            )
        } for line in results]
        if leave_lines:
            df = pd.DataFrame(leave_lines)
            rf = df.groupby(['l_month', 'department']).sum()
            result_lines = rf.to_dict('index')
            for month in month_list:
                for line in result_lines:
                    if month.replace(' ', '') == line[0].replace(' ', ''):
                        match = list(filter(lambda d: d['l_month'] in [month],
                                            graph_result))[0]['leave']
                        dept_name = self.env['hr.department'].browse(
                            line[1]).name
                        if match:
                            match[dept_name] = result_lines[line]['days']
        for result in graph_result:
            result['l_month'] = result['l_month'].split(' ')[:1][0].strip()[
                                :3] + " " + \
                                result['l_month'].split(' ')[1:2][0]
        return graph_result, department_list

    @api.model
    def employee_leave_trend(self):
        """Return employee monthly leave details"""
        month_list = [format(datetime.now() - relativedelta(months=i), '%B %Y')
                      for i in range(5, -1, -1)]
        uid = request.session.uid
        employee = False
        employee_user = self.env['hr.employee'].sudo().search_read([
            ('user_id', '=', uid)
        ], limit=1)
        employees = self.env['hr.employee'].sudo().search_read([], limit=1)
        if employee_user:
            employee = self.env['hr.employee'].sudo().search_read([
                ('user_id', '=', uid)
            ], limit=1)
        elif employees:
            employee = self.env['hr.employee'].sudo().search_read([], limit=1)
        graph_result = [{
            'l_month': month,
            'leave': 0
        } for month in month_list]
        sql = """
            SELECT h.id, h.employee_id
                 , extract('month' FROM y)::int AS leave_month
                 , to_char(y, 'Month YYYY') as month_year
                 , GREATEST(y                    , h.date_from) AS date_from
                 , LEAST   (y + interval '1 month', h.date_to)   AS date_to
            FROM  (select * from hr_leave where state = 'validate') h
                 , generate_series(date_trunc('month', date_from::timestamp)
                                 , date_trunc('month', date_to::timestamp)
                                 , interval '1 month') y
            where date_trunc('month', GREATEST(y , h.date_from)) >= 
            date_trunc('month', now()) - interval '6 month' and
            date_trunc('month', GREATEST(y , h.date_from)) <= 
            date_trunc('month', now())
            and h.employee_id = %s
            """
        if employee:
            self.env.cr.execute(sql, (employee[0]['id'],))
            results = self.env.cr.dictfetchall()
            leave_lines = [{
                'l_month': line['month_year'],
                'days': self.browse(
                    line['employee_id']).get_work_days_dashboard(
                    fields.Datetime.from_string(line['date_from']),
                    fields.Datetime.from_string(line['date_to'])
                )
            } for line in results]
            if leave_lines:
                df = pd.DataFrame(leave_lines)
                rf = df.groupby(['l_month']).sum()
                result_lines = rf.to_dict('index')
                for line in result_lines:
                    match = list(filter(lambda d: d['l_month'].replace(
                        ' ', '') == line.replace(' ', ''), graph_result))
                    if match:
                        match[0]['leave'] = result_lines[line]['days']
            for result in graph_result:
                result['l_month'] = result['l_month'].split(' ')[:1][0].strip()[
                                    :3] \
                                    + " " + result['l_month'].split(' ')[1:2][0]
            return graph_result
        else:
            return False
        


class HrEmployeePublic(models.Model):
    _inherit = "hr.employee.public"

    # You must define the field here exactly as it is in hr.employee
    joining_date = fields.Date(string="Joining Date", related='employee_id.joining_date', readonly=True)
    leaving_date = fields.Date(string="Leaving Date", related='employee_id.leaving_date', readonly=True)
    feedback_notes = fields.Html(
        string="Feedback Notes",
        related="employee_id.feedback_notes",
        readonly=True
    )
