# -*- coding: utf-8 -*-
###############################################################################
#
#    OpenEduCat Inc
#    Copyright (C) 2009-TODAY OpenEduCat Inc(<http://www.openeducat.org>).
#
#    This program is free software: you can redistribute it and/or modify
#    it under the terms of the GNU Lesser General Public License as
#    published by the Free Software Foundation, either version 3 of the
#    License, or (at your option) any later version.
#
#    This program is distributed in the hope that it will be useful,
#    but WITHOUT ANY WARRANTY; without even the implied warranty of
#    MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
#    GNU Lesser General Public License for more details.
#
#    You should have received a copy of the GNU Lesser General Public License
#    along with this program.  If not, see <http://www.gnu.org/licenses/>.
#
###############################################################################

from odoo import models, fields, api,_
from odoo.exceptions import ValidationError


class OpClassroom(models.Model):
    _name = "op.classroom"
    _description = "Classroom"

    name = fields.Char('Name', size=16, required=True)
    code = fields.Char('Code', size=16, required=True, copy=False, default='New')
    course_id = fields.Many2one('op.course', 'Course')
    batch_id = fields.Many2one('op.batch', 'Batch')
    capacity = fields.Integer(string='No of Person')
    facilities = fields.One2many('op.facility.line', 'classroom_id',
                                 string='Facility Lines')
    asset_line = fields.One2many('op.asset', 'asset_id',
                                 string='Asset')
    student_line_ids = fields.Many2many(
        'op.student',     
        string='Students',

    )
    student_user_id = fields.Many2one(
        'res.users',
        string='Responsible User'
    )

    active = fields.Boolean(default=True)

    _sql_constraints = [
        ('unique_classroom_code',
         'unique(code)', 'Code should be unique per classroom!')]
    


    @api.constrains('student_line_ids', 'capacity')
    def _check_classroom_capacity(self):
        for room in self:
            # ✅ FIX: Removed "if room.capacity > 0"
            # Now, if capacity is 0 and you add 1 student, 1 > 0 is True, so it raises the error.
            if len(room.student_line_ids) > room.capacity:
                raise ValidationError(
                    _("Capacity Limit Exceeded!\n\n"
                      "The classroom capacity is set to %s, but you have assigned %s students.\n"
                      "Please increase the capacity or remove students.") % (room.capacity, len(room.student_line_ids))
                )

    def _sync_students_course(self):
        for classroom in self:
            if not classroom.course_id or not classroom.batch_id:
                continue

            for student in classroom.student_line_ids:
                existing = self.env['op.student.course'].search([
                    ('student_id', '=', student.id),
                    ('course_id', '=', classroom.course_id.id),
                    ('batch_id', '=', classroom.batch_id.id),
                ], limit=1)

                if not existing:
                    self.env['op.student.course'].create({
                        'student_id': student.id,
                        'course_id': classroom.course_id.id,
                        'batch_id': classroom.batch_id.id,
                        'state': 'running',
                    })


    @api.onchange('course_id')
    def onchange_course(self):
        self.batch_id = False
        


    @api.model
    def create(self, vals):
        if vals.get('code', 'New') == 'New':
            vals['code'] = self.env['ir.sequence'].next_by_code('op.classroom') or 'New'

        record = super(OpClassroom, self).create(vals)

        if record.course_id and record.batch_id and record.student_line_ids:
            record._sync_students_course()

        return record

    
    def write(self, vals):
        res = super(OpClassroom, self).write(vals)

        for rec in self:
            if rec.course_id and rec.batch_id and rec.student_line_ids:
                rec._sync_students_course()

        return res




