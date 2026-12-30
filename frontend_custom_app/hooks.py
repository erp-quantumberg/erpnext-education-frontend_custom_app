app_name = "frontend_custom_app"
app_title = "Frontend Custom App"
app_publisher = "Vaibhav Hirgond"
app_description = "Frontend Custom Application"
app_email = "vaibhavhirgond2004@gmail.com"
app_license = "mit"


get_website_user_home_page = "frontend_custom_app.redirects.get_role_home_page"


fixtures = [
    {
        "dt": "Custom Field",
        "filters": [
            [
                "dt",
                "in",
                ["Instructor", "Student", "Course Enrollment"]
            ]
        ],
    },
    {
        "dt": "Property Setter",
        "filters": [
            [
                "doc_type",
                "in",
                ["Instructor", "Student", "Course Enrollment", "Student Attendance", "Attendance"]
            ]
        ],
    },
    {
        "dt": "List View Settings",
        "filters": [
            ["name", "in", ["Student Attendance", "Attendance"]]
        ],
    },
]


# Apps
# ------------------

# required_apps = []

# Each item in the list will be shown as an app in the apps page
# add_to_apps_screen = [
# 	{
# 		"name": "frontend_custom_app",
# 		"logo": "/assets/frontend_custom_app/logo.png",
# 		"title": "Frontend Custom App",
# 		"route": "/frontend_custom_app",
# 		"has_permission": "frontend_custom_app.api.permission.has_app_permission"
# 	}
# ]

# Includes in <head>
# ------------------

# include js, css files in header of desk.html
app_include_css = "/assets/frontend_custom_app/css/desk_dashboard_topbar.css?v=16"
app_include_js = [
    "/assets/frontend_custom_app/js/qagent_stability.js?v=1",
    "/assets/frontend_custom_app/js/messages_notifications.js?v=11",
    "/assets/frontend_custom_app/js/attendance_list_filters.js?v=1",
    "/assets/frontend_custom_app/js/desk_dashboard_topbar.js?v=16",
]

# include js, css files in header of web template
# web_include_css = "/assets/frontend_custom_app/css/frontend_custom_app.css"
web_include_js = "/assets/frontend_custom_app/js/login_redirect.js?v=1"

# include custom scss in every website theme (without file extension ".scss")
# website_theme_scss = "frontend_custom_app/public/scss/website"

# include js, css files in header of web form
# webform_include_js = {"doctype": "public/js/doctype.js"}
# webform_include_css = {"doctype": "public/css/doctype.css"}

# include js in page
# Keep the page script loadable even if the Page module is set to "Education"
# (so desk routing resolves under the Education workspace). The script file
# itself lives in this app.
page_js = {"education-dashboard": "frontend_custom_app/page/education_dashboard/education_dashboard.js"}

# include js in doctype views
# doctype_js = {"doctype" : "public/js/doctype.js"}
# doctype_list_js = {"doctype" : "public/js/doctype_list.js"}
# doctype_tree_js = {"doctype" : "public/js/doctype_tree.js"}
# doctype_calendar_js = {"doctype" : "public/js/doctype_calendar.js"}

# Svg Icons
# ------------------
# include app icons in desk
# app_include_icons = "frontend_custom_app/public/icons.svg"

# Home Pages
# ----------

# application home page (will override Website Settings)
# home_page = "login"

# website user home page (by Role)
# role_home_page = {
# 	"Role": "home_page"
# }

# Generators
# ----------

# automatically create page for each record of this doctype
# website_generators = ["Web Page"]

# automatically load and sync documents of this doctype from downstream apps
# importable_doctypes = [doctype_1]

# Jinja
# ----------

# add methods and filters to jinja environment
# jinja = {
# 	"methods": "frontend_custom_app.utils.jinja_methods",
# 	"filters": "frontend_custom_app.utils.jinja_filters"
# }

# Installation
# ------------

# before_install = "frontend_custom_app.install.before_install"
after_install = [
    "frontend_custom_app.patches.setup_default_message_group.execute",
    "frontend_custom_app.patches.add_messages_to_education_sidebar.execute",
    "frontend_custom_app.patches.configure_education_sidebar.execute",
    "frontend_custom_app.patches.fix_messages_page.execute",
]

# Uninstallation
# ------------

# before_uninstall = "frontend_custom_app.uninstall.before_uninstall"
# after_uninstall = "frontend_custom_app.uninstall.after_uninstall"

# Integration Setup
# ------------------
# To set up dependencies/integrations with other apps
# Name of the app being installed is passed as an argument

# before_app_install = "frontend_custom_app.utils.before_app_install"
# after_app_install = "frontend_custom_app.utils.after_app_install"

# Integration Cleanup
# -------------------
# To clean up dependencies/integrations with other apps
# Name of the app being uninstalled is passed as an argument

# before_app_uninstall = "frontend_custom_app.utils.before_app_uninstall"
# after_app_uninstall = "frontend_custom_app.utils.after_app_uninstall"

# Build
# ------------------
# To hook into the build process

# after_build = "frontend_custom_app.build.after_build"

# Desk Notifications
# ------------------
# See frappe.core.notifications.get_notification_config

# notification_config = "frontend_custom_app.notifications.get_notification_config"

# Permissions
# -----------
# Learners only ever read their own rows through the generic REST
# API; staff and education operators keep full access.

from frontend_custom_app.api.permissions import RESTRICTED_FOR_STUDENTS  # noqa: E402

permission_query_conditions = {
    doctype: "frontend_custom_app.api.permissions.student_query_conditions"
    for doctype in RESTRICTED_FOR_STUDENTS
}

has_permission = {
    doctype: "frontend_custom_app.api.permissions.student_has_permission"
    for doctype in RESTRICTED_FOR_STUDENTS
}

permission_query_conditions["Student Attendance"] = (
    "frontend_custom_app.api.permissions.instructor_attendance_query_conditions"
)

has_permission["Student Attendance"] = (
    "frontend_custom_app.api.permissions.instructor_attendance_has_permission"
)

# Course visibility follows the logged-in instructor's Instructor Log
# assignments: an instructor can only list, search, open and edit the
# courses the Administrator assigned to them on their own log rows.
# Staff, administrators, students and guests keep the unrestricted
# Course permissions above - a controller may only ever deny.
permission_query_conditions["Course"] = (
    "frontend_custom_app.api.permissions.course_query_conditions"
)

has_permission["Course"] = "frontend_custom_app.api.permissions.course_has_permission"

# Document Events
# ---------------
# Hook on document methods and events

# doc_events = {
# 	"*": {
# 		"on_update": "method",
# 		"on_cancel": "method",
# 		"on_trash": "method"
# 	}
# }

# Post-login redirect: send student-portal accounts to /student-portal
# (see frontend_custom_app.api.login_redirect for details). Runs through
# LoginManager's on_login trigger - no Frappe core file is modified.
on_login = [
    "frontend_custom_app.api.login_redirect.redirect_student_after_login",
]

doc_events = {
    "Payment Entry": {
        "on_submit": "frontend_custom_app.api.payment.payment_entry_submitted",
        "on_cancel": "frontend_custom_app.api.student_notifications.payment_entry_cancelled",
    },
    "Sales Invoice": {
        "on_submit": "frontend_custom_app.api.student_notifications.sales_invoice_submitted",
        "on_cancel": "frontend_custom_app.api.student_notifications.sales_invoice_cancelled",
    },
    "Student Attendance": {
        "on_submit": "frontend_custom_app.api.student_notifications.attendance_submitted",
        "on_update_after_submit": "frontend_custom_app.api.student_notifications.attendance_updated",
    },
    "Student Leave Application": {
        "on_submit": "frontend_custom_app.api.student_notifications.leave_approved",
        "on_cancel": "frontend_custom_app.api.student_notifications.leave_rejected",
    },
    "Assessment Result": {
        "on_submit": "frontend_custom_app.api.student_notifications.assessment_result_submitted"
    },
    "Assessment Plan": {
        "on_submit": "frontend_custom_app.api.student_notifications.assessment_plan_submitted"
    },
    "Student Group": {
        "after_insert": "frontend_custom_app.api.messages.student_group_after_insert",
        "on_update": "frontend_custom_app.api.messages.student_group_on_update",
        "after_rename": "frontend_custom_app.api.messages.student_group_after_rename",
        "on_trash": "frontend_custom_app.api.messages.student_group_on_trash",
    },
}

scheduler_events = {
    "all": ["frontend_custom_app.api.messages.process_meeting_schedule"],
    "daily": ["frontend_custom_app.api.student_notifications.notify_upcoming_classes"]
}
# Scheduled Tasks
# ---------------

# scheduler_events = {
# 	"all": [
# 		"frontend_custom_app.tasks.all"
# 	],
# 	"daily": [
# 		"frontend_custom_app.tasks.daily"
# 	],
# 	"hourly": [
# 		"frontend_custom_app.tasks.hourly"
# 	],
# 	"weekly": [
# 		"frontend_custom_app.tasks.weekly"
# 	],
# 	"monthly": [
# 		"frontend_custom_app.tasks.monthly"
# 	],
# }

# Testing
# -------

# before_tests = "frontend_custom_app.install.before_tests"

# Extend DocType Class
# ------------------------------
#
# Specify custom mixins to extend the standard doctype controller.
# extend_doctype_class = {
# 	"Task": "frontend_custom_app.custom.task.CustomTaskMixin"
# }

# Overriding Methods
# ------------------------------
#
# override_whitelisted_methods = {
# 	"frappe.desk.doctype.event.event.get_events": "frontend_custom_app.event.get_events"
# }
#
# each overriding function accepts a `data` argument;
# generated from the base implementation of the doctype dashboard,
# along with any modifications made in other Frappe apps
# override_doctype_dashboards = {
# 	"Task": "frontend_custom_app.task.get_dashboard_data"
# }

# exempt linked doctypes from being automatically cancelled
#
# auto_cancel_exempted_doctypes = ["Auto Repeat"]

# Ignore links to specified DocTypes when deleting documents
# -----------------------------------------------------------

# ignore_links_on_delete = ["Communication", "ToDo"]

# Request Events
# ----------------
# before_request = ["frontend_custom_app.utils.before_request"]
after_request = ["frontend_custom_app.api.login_redirect.rewrite_student_login_response"]

# Job Events
# ----------
# before_job = ["frontend_custom_app.utils.before_job"]
# after_job = ["frontend_custom_app.utils.after_job"]

# User Data Protection
# --------------------

# user_data_fields = [
# 	{
# 		"doctype": "{doctype_1}",
# 		"filter_by": "{filter_by}",
# 		"redact_fields": ["{field_1}", "{field_2}"],
# 		"partial": 1,
# 	},
# 	{
# 		"doctype": "{doctype_2}",
# 		"filter_by": "{filter_by}",
# 		"partial": 1,
# 	},
# 	{
# 		"doctype": "{doctype_3}",
# 		"strict": False,
# 	},
# 	{
# 		"doctype": "{doctype_4}"
# 	}
# ]

# Authentication and authorization
# --------------------------------

# auth_hooks = [
# 	"frontend_custom_app.auth.validate"
# ]

# Automatically update python controller files with type annotations for this app.
# export_python_type_annotations = True

# default_log_clearing_doctypes = {
# 	"Logging DocType Name": 30  # days to retain logs
# }

# Translation
# ------------
# List of apps whose translatable strings should be excluded from this app's translations.
# ignore_translatable_strings_from = []
