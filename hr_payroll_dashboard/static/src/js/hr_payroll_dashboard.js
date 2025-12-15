odoo.define('hr_payroll_dashboard.PayrollDashboard', function (require) {
"use strict";
var AbstractAction = require('web.AbstractAction');
var core = require('web.core');
var rpc = require('web.rpc');
var _t = core._t;
var QWeb = core.qweb;

var PayrollDashboard = AbstractAction.extend({
    template: 'PayrollDashboardMain',

    events: {
        'click .o_payslips': '_onclickPayslips',
        'click .o_contracts': '_onclickContracts',
        'click .o_attendances': '_onclickAttendances',
        'click .o_leave': '_onclickLeave',
        'click .o_salary_structures': '_onClickSalaryStructure',
        'click  .o_salary_rules': '_onClickSalaryRules',
        'click .o_check_in': '_onCheckIn',
        'click .o_check_out': '_onCheckOut',
        'click .o_courses': '_onClickCourses',
        'click .o_profile_image_edit': '_onEditProfileImage',
        'change .o_hidden_file_input': '_onFileSelected',
        'click .o_courses': '_onClickCourses',
    },

    init: function(parent, context) {
        this._super(parent, context);
        this.login_employee = [];
        this.dashboards_templates = ['EmployeeDetails','ManagerLeaveDashboard', 'PayrollChart','EmployeeBottomSummary'];
    },

    start: function() {
        var self = this;
        this.set("title", 'Dashboard');
        self.update_leave_trend();
        return this._super().then(function() {
            self.render_dashboards();
            self.render_graphs();

        });
    },

willStart: function() {
        var self = this;
        this.login_employee = {};
        return this._super().then(function() {
            // First promise: Get all the employee counts and ID
            var emp_details_promise = self._rpc({
                model: 'hr.employee',
                method: 'get_user_employee_info'
            }).then(function(result) {
                if (result.length) {
                    self.login_employee = result[0];
                } else {
                    self.login_employee = false; // No employee found
                }
            });
            // Second promise: Chained to the first, to get attendance_state
            var chained_promise = emp_details_promise.then(function() {
                // Only run this if we found an employee
                if (self.login_employee && self.login_employee.id) {
                    // This RPC call reads the 'attendance_state' field
                    return self._rpc({
                        model: 'hr.employee',
                        method: 'read',
                        args: [
                            [self.login_employee.id], // Array of IDs
                            ['attendance_state']      // Array of fields
                        ],
                    }).then(function(emp_data) {
                        // emp_data will be like [{id: 7, attendance_state: 'checked_in'}]
                        if (emp_data.length) {
                            // Merge this {attendance_state: '...'} into our main object
                            Object.assign(self.login_employee, emp_data[0]);
                        }
                    });
                }
            });
            
            // Wait for the *entire chain* of promises to finish before starting
            return $.when(chained_promise);
        });
    },
   render_dashboards: function() {
        var self = this;
        if (this.login_employee){
            
            // 1. Render the Sidebar (New)
            var sidebar_html = QWeb.render('PayrollSidebar', {widget: self});
            self.$('.o_payroll_sidebar_container').replaceWith(sidebar_html);

            // 2. Define templates for the Main Content Area
            var templates = [];
            if( self.login_employee.is_manager == true){
                templates = ['EmployeeDetails','EmployeeBottomSummary'];
            }
            else{
                templates = ['EmployeeDetails','EmployeeBottomSummary'];
            }
            
            // 3. Render Main Content
            _.each(templates, function(template) {
                self.$('.o_payroll_dashboard').append(QWeb.render(template, {widget: self}));
            });
            
        }
        else{
            self.$('.o_payroll_dashboard').append(QWeb.render('EmployeeWarning', {widget: self}));
        }
    },
  _onClickCourses: function() {
        var self = this;
        
        // 1. Get the list of Course IDs from Python
        // This will be an array like [1, 5, 22]
        var course_ids = this.login_employee.student_course_ids || [];
        
        // 2. Domain: "Show me courses where ID is in my list"
        var domain = [['id', 'in', course_ids]];
        
        // 3. Admin Check (Hide buttons for students)
        var additional_context = {};
        if (this.login_employee.is_admin === false) {
            additional_context = {
                'create': false,
                'edit': false, 
                'delete': false
            };
        }

        return self.do_action({
            name: _t("My Courses"),
            type: 'ir.actions.act_window',
            
            // ✅ CHANGE MODEL TO op.course
            res_model: 'op.course', 
            
            view_mode: 'tree,form',
            views: [[false, 'list'], [false, 'form']],
            domain: domain,
            context: additional_context,
            target: 'current'
        });
    },
    _onclickPayslips: function(){
    /*
     * Open the Employee Payslips window.
     */
        var self = this;
        var domain = []
        if( self.login_employee.is_manager == false){
            domain = [['employee_id','=', this.login_employee.id]]

        }
       return this.do_action({
                name: _t("Employee Payslips"),
                type: 'ir.actions.act_window',
                res_model: 'hr.payslip',
                view_mode: 'tree,form,calendar',
                views: [[false, 'list'],[false, 'form']],
                domain: domain,
                target: 'current'
            });
    },
    _onEditProfileImage: function(ev) {
            // Prevent recursive clicks if user clicks directly on the input
            if ($(ev.target).is('.o_hidden_file_input')) {
                return;
            }
            this.$('.o_hidden_file_input').click();
        },

        /**
         * ✅ Handle File Selection and Upload
         */
       /**
         * ✅ Handle File Selection and Upload
         */
        /**
         * ✅ Handle File Selection and Upload
         */
        _onFileSelected: function(ev) {
            var self = this;
            var file = ev.target.files[0];

            if (!file) return;

            var reader = new FileReader();
            
            reader.onload = function() {
                // Odoo expects base64 string without the header (e.g., "data:image/png;base64,")
                var base64Data = reader.result.split(',')[1];

                // Write to the Employee Model
                self._rpc({
                    model: 'hr.employee',
                    method: 'write',
                    args: [[self.login_employee.id], {
                        'image_1920': base64Data // Write to main image field
                    }],
                }).then(function() {
                    // Reload dashboard data to show new image
                    self._updateAttendanceTiles(); // This function re-fetches employee info
                    
                    // ✅ FIX: Using do_warn as a reliable notification method
                    self.do_warn(
                        _t("Success"), 
                        _t("Profile picture updated successfully")
                    );
                    
                    // Force re-render sidebar immediately
                    var sidebar_html = QWeb.render('PayrollSidebar', {widget: self});
                    self.$('.o_payroll_sidebar_container').html(sidebar_html);
                });
            };

            reader.readAsDataURL(file);
        },
   _onclickContracts: function(){
    /*
     * Open the Upcoming Quiz window.
     */
        var self = this;
        var user_id = this.login_employee.user_id; // ✅ Get the User ID (uid) from the employee data
        var domain = []
        
        if( self.login_employee.is_manager == false){
            // Filter op.quiz where M2M field ('assigned_employee_ids') contains the current user's ID (uid)
            domain = [['assigned_employee_ids', 'in', [user_id]]];
        }
        
        return self.do_action({
            name: _t("My Upcoming Quiz"),
            type: 'ir.actions.act_window',
            res_model: 'op.quiz', 
            view_mode: 'tree,form',
            views: [[false, 'list'], [false, 'form']],
            context: {"create": false},
            domain: domain,
            target: 'current'
        });
    },
    _onclickAttendances: function(){
    /*
     * Open the Attendance window, restricted ONLY to the logged-in employee.
     */
        var self = this;
        
        // The domain filter ALWAYS applies to the current employee's ID.
        // This prevents Managers from seeing all records when clicking their own tile.
        var domain = [['employee_id','=', this.login_employee.id]]; 
        
        // Note: You can remove the outdated 'attendance_date' filter entirely
        // to show the employee's full attendance history.

        return self.do_action({
            name: _t("My Attendance Records"),
            type: 'ir.actions.act_window',
            res_model: 'hr.attendance',
            view_mode: 'tree,form',
            views: [[false, 'list'],[false, 'form']],
            context: {"create": false},
            domain: domain,
            target: 'current'
        });
    },
 // This is the CORRECTED code
_onclickLeave: function(){
    var self = this;
    var domain = [] // Start with an empty domain
    
    if( self.login_employee.is_manager == false){
        // Only filter by the employee, NOT by date
        domain = [['employee_id','=', this.login_employee.id]]
    }
    
    return self.do_action({
        name: _t("Employee Leave"),
        type: 'ir.actions.act_window',
        res_model: 'hr.leave',
        view_mode: 'tree,form',
        views: [[false, 'list'],[false, 'form']],
        context: {"create": false},
        domain: domain, // This domain will show all leaves
    });
},
    _onClickSalaryRules: function(){
     /*
     * Open the Salary Rules window.
     */
        var self = this;
        return self.do_action({
            name: _t("Salary Rules"),
            type: 'ir.actions.act_window',
            res_model: 'hr.salary.rule',
            view_mode: 'tree,form',
            views: [[false, 'list'],[false, 'form']],
            context: {"create": false},
        });
    },

    /**
     * Handles the 'Check In' click event.
     */
    _onCheckIn: function(ev) {
        var self = this;
        var $tileWrapper = this.$('#o_attendance_tile_wrapper');
        
        $tileWrapper.html('<div class="text-center p-5"><i class="fa fa-spinner fa-spin fa-3x" style="color: #00a65a;"/></div>');

        this._rpc({
            model: 'hr.employee',
            method: 'attendance_manual',
            args: [[this.login_employee.id], null],
            context: this.getSession().user_context,
        })
        .then(function(result) {
            if (result.display_notification) {
                self.display_notification(result.display_notification);
                self.do_action('payroll_dashboard', { clear_breadcrumbs: true });
            } else {
                // Success! Render the 'Check Out' tile.
                var newTileHTML = QWeb.render('PayrollDashboard.CheckOutTile');
                $tileWrapper.html(newTileHTML);
                
                // ✅ UPDATE BOTH TILES
                self._updateAttendanceTiles();
            }
        });
    },

    /**
     * Handles the 'Check Out' click event.
     */
    _onCheckOut: function(ev) {
        var self = this;
        var $tileWrapper = this.$('#o_attendance_tile_wrapper');
        
        $tileWrapper.html('<div class="text-center p-5"><i class="fa fa-spinner fa-spin fa-3x" style="color: #d9534f;"/></div>');
        
        this._rpc({
            model: 'hr.employee',
            method: 'attendance_manual',
            args: [[this.login_employee.id], null],
            context: this.getSession().user_context,
        })
        .then(function(result) {
            if (result.display_notification) {
                self.display_notification(result.display_notification);
                self.do_action('payroll_dashboard', { clear_breadcrumbs: true });
            } else {
                // ✅ CHANGED: Render the 'Check In' tile instead of the 'Locked' tile.
                var newTileHTML = QWeb.render('PayrollDashboard.CheckInTile');
                $tileWrapper.html(newTileHTML);
                
                // ✅ UPDATE BOTH TILES
                self._updateAttendanceTiles();
            }
        });
    },

    /**
     * ✅ NEW HELPER FUNCTION
     * Re-fetches employee info and updates BOTH attendance tiles.
     */
    _updateAttendanceTiles: function() {
        var self = this;
        this._rpc({
            model: 'hr.employee',
            method: 'get_user_employee_info'
        })
        .then(function(result) {
            if (result.length) {
                // 1. Update the original 'Attendances' count tile
                self.$('.o_attendances .stat_count').text(result[0].emp_timesheets);
                
                // 2. Update the new 'Worked Hours' tile
                self.$('.o_worked_hours .stat_count').text(result[0].worked_hours_str);
            }
        });
    },
    _onClickSalaryStructure: function(){
    /*
     * Open the Salary Structures window.
     */
        var self = this;
        return self.do_action({
            name: _t("Salary Structures"),
            type: 'ir.actions.act_window',
            res_model: 'hr.payroll.structure',
            view_mode: 'tree,form',
            views: [[false, 'list'],[false, 'form']],
            context: {"create": false},
        });
    },

    render_expense_graph:function(){
    /**
     * Render the expense graph.
     * This function retrieves employee expense data and renders it as a graph using D3.js.
     * The graph displays the monthly expenses of employees.
     */
       var elem = this.$('.expense_graph');
        var colors = ['#70cac1', '#659d4e', '#208cc2', '#4d6cb1', '#584999', '#8e559e', '#cf3650', '#f65337', '#fe7139',
        '#ffa433', '#ffc25b', '#f8e54b'];
        var color = d3.scale.ordinal().range(colors);
        rpc.query({
            model: "hr.expense",
            method: "get_employee_expense",
        }).then(function (data) {
            if(data){
                data.forEach(function(d) {
                  d.values.forEach(function(d) {
                    d.l_month = d.l_month;
                    d.count = +d.count;
                  });
                });
                var margin = {top: 30, right: 10, bottom: 30, left: 30},
                    width = 400 - margin.left - margin.right,
                    height = 250 - margin.top - margin.bottom
                // Set the ranges
                var x = d3.scale.ordinal()
                    .rangeRoundBands([0, width], 1);
                var y = d3.scale.linear()
                    .range([height, 0]);
                // Define the axes
                var xAxis = d3.svg.axis().scale(x)
                    .orient("bottom");
                var yAxis = d3.svg.axis().scale(y)
                    .orient("left").ticks(5);
                x.domain(data[0].values.map(function(d) { return d.l_month; }));
                y.domain([0, d3.max(data[0].values, d => d.count)])
                var svg = d3.select(elem[0]).append("svg")
                    .attr("width", width + margin.left + margin.right)
                    .attr("height", height + margin.top + margin.bottom)
                    .append("g")
                    .attr("transform", "translate(" + margin.left + "," + margin.top + ")");
                // Add the X Axis
                svg.append("g")
                    .attr("class", "x axis")
                    .attr("transform", "translate(0," + height + ")")
                    .call(xAxis);
                // Add the Y Axis
                svg.append("g")
                    .attr("class", "y axis")
                    .call(yAxis);
                var line = d3.svg.line()
                    .x(function(d) {return x(d.l_month); })
                    .y(function(d) {return y(d.count); });
                let lines = svg.append('g')
                  .attr('class', 'lines');
                lines.selectAll('.line-group')
                    .data(data).enter()
                    .append('g')
                    .attr('class', 'line-group')
                    .append('path')
                    .attr('class', 'line')
                    .attr('d', function(d) { return line(d.values); })
                    .style('stroke', (d, i) => color(i));
                lines.selectAll("circle-group")
                    .data(data).enter()
                    .append("g")
                    .selectAll("circle")
                    .data(function(d) { return d.values;}).enter()
                    .append("g")
                    .attr("class", "circle")
                    .append("circle")
                    .attr("cx", function(d) { return x(d.l_month)})
                    .attr("cy", function(d) { return y(d.count)})
                    .attr("r", 3);
            }
        });
    },

    render_leave_graph:function(){
    /**
     * Render the leave graph.
     * This function retrieves department leave data and renders it as a graph using D3.js.
     * The graph displays the total leave taken by each department over a period of time.
     */
        var self = this;
        var colors = ['#70cac1', '#659d4e', '#208cc2', '#4d6cb1', '#584999', '#8e559e', '#cf3650', '#f65337', '#fe7139',
        '#ffa433', '#ffc25b', '#f8e54b'];
        var color = d3.scale.ordinal().range(colors);
        rpc.query({
                model: "hr.employee",
                method: "get_department_leave",
            }).then(function (data) {
                if (data){
                    var fData = data[0];
                    var dept = data[1];
                    var id = self.$('.leave_graph')[0];
                    var barColor = '#ff618a';
                    fData.forEach(function(d){
                        var total = 0;
                        for (var dpt in dept){
                            total += d.leave[dept[dpt]];
                        }
                    d.total=total;
                    });
                    // function to handle histogram.
                    function histoGram(fD){
                        var hG={},    hGDim = {t: 60, r: 0, b: 30, l: 0};
                        hGDim.w = 350 - hGDim.l - hGDim.r,
                        hGDim.h = 200 - hGDim.t - hGDim.b;
                        //create svg for histogram.
                        var hGsvg = d3.select(id).append("svg")
                            .attr("width", hGDim.w + hGDim.l + hGDim.r)
                            .attr("height", hGDim.h + hGDim.t + hGDim.b).append("g")
                            .attr("transform", "translate(" + hGDim.l + "," + hGDim.t + ")");
                        // create function for x-axis mapping.
                        var x = d3.scale.ordinal().rangeRoundBands([0, hGDim.w], 0.1)
                                .domain(fD.map(function(d) { return d[0]; }));
                        // Add x-axis to the histogram svg.
                        hGsvg.append("g").attr("class", "x axis")
                            .attr("transform", "translate(0," + hGDim.h + ")")
                            .call(d3.svg.axis().scale(x).orient("bottom"));
                        // Create function for y-axis map.
                        var y = d3.scale.linear().range([hGDim.h, 0])
                                .domain([0, d3.max(fD, function(d) { return d[1]; })]);
                        // Create bars for histogram to contain rectangles and freq labels.
                        var bars = hGsvg.selectAll(".bar").data(fD).enter()
                                .append("g").attr("class", "bar");
                        //create the rectangles.
                        bars.append("rect")
                            .attr("x", function(d) { return x(d[0]); })
                            .attr("y", function(d) { return y(d[1]); })
                            .attr("width", x.rangeBand())
                            .attr("height", function(d) { return hGDim.h - y(d[1]); })
                            .attr('fill',barColor)
                            .on("mouseover",mouseover)// mouseover is defined below.
                            .on("mouseout",mouseout);// mouseout is defined below.

                        //Create the frequency labels above the rectangles.
                        bars.append("text").text(function(d){ return d3.format(",")(d[1])})
                            .attr("x", function(d) { return x(d[0])+x.rangeBand()/2; })
                            .attr("y", function(d) { return y(d[1])-5; })
                            .attr("text-anchor", "middle");

                        function mouseover(d){  // utility function to be called on mouseover.
                            // filter for selected state.
                            var st = fData.filter(function(s){ return s.l_month == d[0];})[0],
                                nD = d3.keys(st.leave).map(function(s){ return {type:s, leave:st.leave[s]};});

                            // call update functions of pie-chart and legend.
                            pC.update(nD);
                            leg.update(nD);
                        }

                        function mouseout(d){    // utility function to be called on mouseout.
                            // reset the pie-chart and legend.
                            pC.update(tF);
                            leg.update(tF);
                        }

                        // create function to update the bars. This will be used by pie-chart.
                        hG.update = function(nD, color){
                            // update the domain of the y-axis map to reflect change in frequencies.
                            y.domain([0, d3.max(nD, function(d) { return d[1]; })]);

                            // Attach the new data to the bars.
                            var bars = hGsvg.selectAll(".bar").data(nD);

                            // transition the height and color of rectangles.
                            bars.select("rect").transition().duration(500)
                                .attr("y", function(d) {return y(d[1]); })
                                .attr("height", function(d) { return hGDim.h - y(d[1]); })
                                .attr("fill", color);

                            // transition the frequency labels location and change value.
                            bars.select("text").transition().duration(500)
                                .text(function(d){ return d3.format(",")(d[1])})
                                .attr("y", function(d) {return y(d[1])-5; });
                        }
                        return hG;
                    }

                    // function to handle pieChart.
                    function pieChart(pD){
                        var pC ={},    pieDim ={w:250, h: 250};
                        pieDim.r = Math.min(pieDim.w, pieDim.h) / 2;

                        // create svg for pie chart.
                        var piesvg = d3.select(id).append("svg")
                            .attr("width", pieDim.w).attr("height", pieDim.h).append("g")
                            .attr("transform", "translate("+pieDim.w/2+","+pieDim.h/2+")");

                        // create function to draw the arcs of the pie slices.
                        var arc = d3.svg.arc().outerRadius(pieDim.r - 10).innerRadius(0);

                        // create a function to compute the pie slice angles.
                        var pie = d3.layout.pie().sort(null).value(function(d) { return d.leave; });

                        // Draw the pie slices.
                        piesvg.selectAll("path").data(pie(pD)).enter().append("path").attr("d", arc)
                            .each(function(d) { this._current = d; })
                            .attr("fill", function(d, i){return color(i);})
                            .on("mouseover",mouseover).on("mouseout",mouseout);

                        // create function to update pie-chart. This will be used by histogram.
                        pC.update = function(nD){
                            piesvg.selectAll("path").data(pie(nD)).transition().duration(500)
                                .attrTween("d", arcTween);
                        }
                        // Utility function to be called on mouseover a pie slice.
                        function mouseover(d, i){
                            // call the update function of histogram with new data.
                            hG.update(fData.map(function(v){
                                return [v.l_month,v.leave[d.data.type]];}),color(i));
                        }
                        //Utility function to be called on mouseout a pie slice.
                        function mouseout(d){
                            // call the update function of histogram with all data.
                            hG.update(fData.map(function(v){
                                return [v.l_month,v.total];}), barColor);

                        }
                        // Animating the pie-slice requiring a custom function which specifies
                        // how the intermediate paths should be drawn.
                        function arcTween(a) {
                            var i = d3.interpolate(this._current, a);
                            this._current = i(0);
                            return function(t) { return arc(i(t));    };
                        }
                        return pC;
                    }

                    //                 function to handle legend.
                    function legend(lD){
                        var leg = {};

                        // create table for legend.
                        var legend = d3.select(id).append("table").attr('class','legend');

                        // create one row per segment.
                        var tr = legend.append("tbody").selectAll("tr").data(lD).enter().append("tr");

                        // create the first column for each segment.
                        tr.append("td").append("svg").attr("width", '16').attr("height", '16').append("rect")
                            .attr("width", '16').attr("height", '16')
                            .attr("fill", function(d, i){return color(i);})

                        // create the second column for each segment.
                        tr.append("td").text(function(d){ return d.type;});

                        // create the third column for each segment.
                        tr.append("td").attr("class",'legendFreq')
                            .text(function(d){ return d.l_month;});

                        // create the fourth column for each segment.
                        tr.append("td").attr("class",'legendPerc')
                            .text(function(d){ return getLegend(d,lD);});

                        // Utility function to be used to update the legend.
                        leg.update = function(nD){
                            // update the data attached to the row elements.
                            var l = legend.select("tbody").selectAll("tr").data(nD);

                            // update the frequencies.
                            l.select(".legendFreq").text(function(d){ return d3.format(",")(d.leave);});

                            // update the percentage column.
                            l.select(".legendPerc").text(function(d){ return getLegend(d,nD);});
                        }

                        function getLegend(d,aD){ // Utility function to compute percentage.
                            var perc = (d.leave/d3.sum(aD.map(function(v){ return v.leave; })));
                            if (isNaN(perc)){
                                return d3.format("%")(0);
                                }
                            else{
                                return d3.format("%")(d.leave/d3.sum(aD.map(function(v){ return v.leave; })));
                                }
                        }

                        return leg;
                    }
                    // calculate total frequency by segment for all state.
                    var tF = dept.map(function(d){
                        return {type:d, leave: d3.sum(fData.map(function(t){ return t.leave[d];}))};
                    });

                    // calculate total frequency by state for all segment.
                    var sF = fData.map(function(d){return [d.l_month,d.total];});

                    var hG = histoGram(sF), // create the histogram.
                        pC = pieChart(tF), // create the pie-chart.
                        leg= legend(tF);  // create the legend.
                }
        });
    },
    render_graphs: function(){
    /**
     * Render various graphs related to employee data.
     * This function renders different graphs including employee contracts, time off, payslips,
     * leave, and expenses. It checks if the current user is logged in as an employee and then
     * calls individual functions to render each graph.
     */
        var self = this;
        if (this.login_employee){
            self.render_employee_contracts_graph();
            self.render_employee_time_off_graph();
            self.render_employee_payslips_graph();
            self.render_leave_graph();
            self.render_expense_graph();
            self.render_course_progress_graph();

        }
    },
     render_employee_time_off_graph(){
     /**
     * Render the employee time off graph.
     */
        var self = this;
        var w = 200;
        var h = 200;
        var r = h/2;
        var elem = this.$('.time_off_graph');
        var colors = ['#70cac1', '#659d4e', '#208cc2', '#4d6cb1', '#584999', '#8e559e', '#cf3650', '#f65337', '#fe7139',
        '#ffa433', '#ffc25b', '#f8e54b'];
        var color = d3.scale.ordinal().range(colors);
        rpc.query({
            model: "hr.leave",
            method: "get_employee_time_off",

        }).then(function (data) {
            if (data){
                var segColor = {};
                var vis = d3.select(elem[0]).append("svg:svg").data([data]).attr("width", w).attr("height", h).append("svg:g").attr("transform", "translate(" + r + "," + r + ")");
                var pie = d3.layout.pie().value(function(d){return d.value;});
                var arc = d3.svg.arc().outerRadius(r);
                var arcs = vis.selectAll("g.slice").data(pie).enter().append("svg:g").attr("class", "slice");
                arcs.append("svg:path")
                    .attr("fill", function(d, i){
                        return color(i);
                    })
                    .attr("d", function (d) {
                        return arc(d);
                    });

                var legend = d3.select(elem[0]).append("table").attr('class','legend');
                // create one row per segment.
                var tr = legend.append("tbody").selectAll("tr").data(data).enter().append("tr");
                // create the first column for each segment.
                tr.append("td").append("svg").attr("width", '16').attr("height", '16').append("rect")
                    .attr("width", '16').attr("height", '16')
                    .attr("fill",function(d, i){ return color(i) });
                // create the second column for each segment.
                tr.append("td").attr("style","font-weight: bold;").text(function(d){ return d.label;});
                // create the third column for each segment.
                tr.append("td").attr("class",'legendFreq').attr("style","border: 5px solid transparent; font-weight: bold;")
                    .text(function(d){ return d.value;});
            }
        });

    },
render_course_progress_graph: function() {
        var self = this;
        var data = this.login_employee.course_progress;
        var elem = this.$('.course_progress_graph');

        if (!elem.length) return;
        elem.empty();

        if (!data || data.length === 0) {
            elem.html('<div class="text-center text-muted p-4">No course progress data available.</div>');
            return;
        }

        // 1. Get Container Width
        var containerWidth = elem.width();
        
        // 2. Safety Check: If width is 0 (hidden tab/sidebar collapsed), wait and retry
        // or set a default width to prevent negative calculation.
        if (containerWidth <= 0) {
            containerWidth = 500; // Fallback width to prevent crash
        }

        // 3. Define Margins
        var margin = {top: 20, right: 50, bottom: 30, left: 150};
        
        // 4. Adjust margins if screen is small (Mobile responsiveness)
        if (containerWidth < 400) {
            margin.left = 80; // Reduce left margin on small screens
            margin.right = 20;
        }

        // 5. Calculate Chart Width (The critical part)
        var width = containerWidth - margin.left - margin.right;
        var height = 300 - margin.top - margin.bottom;

        // 6. Prevent Negative Width
        if (width <= 0) width = 1; 

        var svg = d3.select(elem[0]).append("svg")
            .attr("width", width + margin.left + margin.right)
            .attr("height", height + margin.top + margin.bottom)
            .append("g")
            .attr("transform", "translate(" + margin.left + "," + margin.top + ")");

        var y = d3.scale.ordinal()
            .rangeRoundBands([0, height], 0.3)
            .domain(data.map(function(d) { return d.name; }));

        var x = d3.scale.linear()
            .range([0, width])
            .domain([0, 100]);

        var yAxis = d3.svg.axis().scale(y).orient("left");
        var xAxis = d3.svg.axis().scale(x).orient("bottom").ticks(5).tickFormat(function(d) { return d + "%"; });

        svg.append("g").attr("class", "y axis").call(yAxis)
           .style("font-size", "12px")
           .style("font-weight", "bold")
           // Truncate long labels if needed
           .selectAll("text")
           .style("text-anchor", "end")
           .each(function() {
               var self = d3.select(this);
               var text = self.text();
               if (text.length > 18 && containerWidth < 400) {
                   self.text(text.substring(0, 15) + '...');
               }
           });

        svg.append("g").attr("class", "x axis").attr("transform", "translate(0," + height + ")").call(xAxis);

        var bars = svg.selectAll(".bar").data(data).enter().append("g");

        bars.append("rect")
            .attr("y", function(d) { return y(d.name); })
            .attr("height", y.rangeBand())
            .attr("x", 0)
            .attr("width", 0)
            .attr("fill", "#ff9f43")
            .transition().duration(1000)
            .attr("width", function(d) { return x(d.percentage); });

        bars.append("text")
            .attr("y", function(d) { return y(d.name) + y.rangeBand() / 2 + 4; })
            .attr("x", function(d) { return x(d.percentage) + 5; })
            .text(function(d) { return d.percentage + "%"; })
            .style("font-size", "12px")
            .style("fill", "#555")
            .style("opacity", 0)
            .transition().delay(500).duration(500).style("opacity", 1);
    },
    render_employee_payslips_graph(){
       /**
     * Render the Employee payslips graph.
     */
        var self = this;
        var w = 200;
        var h = 200;
        var r = h/2;
        var elem = this.$('.emp_payslips_graph');
        var colors = ['#70cac1', '#659d4e', '#208cc2', '#4d6cb1', '#584999', '#8e559e', '#cf3650', '#f65337', '#fe7139',
        '#ffa433', '#ffc25b', '#f8e54b'];
        var color = d3.scale.ordinal().range(colors);
        rpc.query({
            model: "hr.payslip",
            method: "get_employee_payslips",
        }).then(function (data) {
            if(data){
                var segColor = {};
                var vis = d3.select(elem[0]).append("svg:svg").data([data]).attr("width", w).attr("height", h).append("svg:g").attr("transform", "translate(" + r + "," + r + ")");
                var pie = d3.layout.pie().value(function(d){return d.value;});
                var arc = d3.svg.arc().outerRadius(r);
                var arcs = vis.selectAll("g.slice").data(pie).enter().append("svg:g").attr("class", "slice");
                arcs.append("svg:path")
                    .attr("fill", function(d, i){
                        return color(i);
                    })
                    .attr("d", function (d) {
                        return arc(d);
                    });

                var legend = d3.select(elem[0]).append("table").attr('class','legend');

                // create one row per segment.
                var tr = legend.append("tbody").selectAll("tr").data(data).enter().append("tr");

                // create the first column for each segment.
                tr.append("td").append("svg").attr("width", '16').attr("height", '16').append("rect")
                    .attr("width", '16').attr("height", '16')
                    .attr("fill",function(d, i){ return color(i) });

                // create the second column for each segment.
                tr.append("td").attr("style","font-weight: bold;").text(function(d){ return d.label;});

                // create the third column for each segment.
                tr.append("td").attr("class",'legendFreq').attr("style","border: 5px solid transparent; font-weight: bold;")
                    .text(function(d){ return d.value;});
            }
        });

    },
    render_employee_contracts_graph(){
    /**
     * Render the employee contracts graph.
     */
        var self = this;
        var w = 200;
        var h = 200;
        var r = h/2;
        var elem = this.$('.emp_contracts_graph');
        var colors = ['#70cac1', '#659d4e', '#208cc2', '#4d6cb1', '#584999', '#8e559e', '#cf3650', '#f65337', '#fe7139',
        '#ffa433', '#ffc25b', '#f8e54b'];
        var color = d3.scale.ordinal().range(colors);
        rpc.query({
            model: "hr.contract",
            method: "get_employee_contract",
        }).then(function (data) {
            if(data){
                var segColor = {};
                var vis = d3.select(elem[0]).append("svg:svg").data([data]).attr("width", w).attr("height", h).append("svg:g").attr("transform", "translate(" + r + "," + r + ")");
                var pie = d3.layout.pie().value(function(d){return d.value;});
                var arc = d3.svg.arc().outerRadius(r);
                var arcs = vis.selectAll("g.slice").data(pie).enter().append("svg:g").attr("class", "slice");
                arcs.append("svg:path")
                    .attr("fill", function(d, i){
                        return color(i);
                    })
                    .attr("d", function (d) {
                        return arc(d);
                    });

                var legend = d3.select(elem[0]).append("table").attr('class','legend');

                // create one row per segment.
                var tr = legend.append("tbody").selectAll("tr").data(data).enter().append("tr");

                // create the first column for each segment.
                tr.append("td").append("svg").attr("width", '16').attr("height", '16').append("rect")
                    .attr("width", '16').attr("height", '16')
                    .attr("fill",function(d, i){ return color(i) });

                // create the second column for each segment.
                tr.append("td").attr("style","font-weight: bold;").text(function(d){ return d.label;});

                // create the third column for each segment.
                tr.append("td").attr("class",'legendFreq').attr("style","border: 5px solid transparent; font-weight: bold;")
                    .text(function(d){ return d.value;});
            }
        });

    },
    update_leave_trend: function(){
    /**
     * Update the leave trend graph.
     */
        var self = this;
        rpc.query({
            model: "hr.employee",
            method: "employee_leave_trend",
        }).then(function (data) {
            if(data){
                var elem = self.$('.leave_trend');
                var margin = {top: 30, right: 20, bottom: 30, left: 80},
                    width = 500 - margin.left - margin.right,
                    height = 250 - margin.top - margin.bottom;

                // Set the ranges
                var x = d3.scale.ordinal()
                    .rangeRoundBands([0, width], 1);

                var y = d3.scale.linear()
                    .range([height, 0]);

                // Define the axes
                var xAxis = d3.svg.axis().scale(x)
                    .orient("bottom");

                var yAxis = d3.svg.axis().scale(y)
                    .orient("left").ticks(5);

                var valueline = d3.svg.line()
                    .x(function(d) { return x(d.l_month); })
                    .y(function(d) { return y(d.leave); });


                var svg = d3.select(elem[0]).append("svg")
                    .attr("width", width + margin.left + margin.right)
                    .attr("height", height + margin.top + margin.bottom)
                    .append("g")
                    .attr("transform", "translate(" + margin.left + "," + margin.top + ")");

                x.domain(data.map(function(d) { return d.l_month; }));
                y.domain([0, d3.max(data, function(d) { return d.leave; })]);

                // Add the X Axis
                svg.append("g")
                    .attr("class", "x axis")
                    .attr("transform", "translate(0," + height + ")")
                    .call(xAxis);

                // Add the Y Axis
                svg.append("g")
                    .attr("class", "y axis")
                    .call(yAxis);

                svg.append("path")
                    .attr("class", "line")
                    .attr("d", valueline(data));

                // Add the scatterplot
                svg.selectAll("dot")
                    .data(data)
                    .enter().append("circle")
                    .attr("r", 3)
                    .attr("cx", function(d) { return x(d.l_month); })
                    .attr("cy", function(d) { return y(d.leave); })
                    // .on('mouseover', function() { d3.select(this).transition().duration(500).ease("elastic").attr('r', 3 * 2) })
                    //  .on('mouseout', function() { d3.select(this).transition().duration(500).ease("in-out").attr('r', 3) });
                    .on("mouseover", function() { tooltip.style("display", null);
                        d3.select(this).transition().duration(500).ease("elastic").attr('r', 3 * 2)
                     })
                    .on("mouseout", function() { tooltip.style("display", "none");
                        d3.select(this).transition().duration(500).ease("in-out").attr('r', 3)
                    })
                    .on("mousemove", function(d) {
                        var xPosition = d3.mouse(this)[0] - 15;
                        var yPosition = d3.mouse(this)[1] - 25;
                        tooltip.attr("transform", "translate(" + xPosition + "," + yPosition + ")");
                        tooltip.select("text").text(d.leave);
                    });

                var tooltip = svg.append("g")
                      .attr("class", "tooltip")
                      .style("display", "none");

                    tooltip.append("rect")
                      .attr("width", 30)
                      .attr("height", 20)
                      .attr("fill", "black")
                      .style("opacity", 0.5);

                    tooltip.append("text")
                      .attr("x", 15)
                      .attr("dy", "1.2em")
                      .style("text-anchor", "middle")
                      .attr("font-size", "12px")
                      .attr("font-weight", "bold");
            }
        });
    },

});
core.action_registry.add('payroll_dashboard', PayrollDashboard);
return PayrollDashboard;
});
