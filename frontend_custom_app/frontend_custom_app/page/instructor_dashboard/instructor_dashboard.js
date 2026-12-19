
frappe.pages['instructor-dashboard'].on_page_load = function (wrapper) {
    var page = frappe.ui.make_app_page({
        parent: wrapper,
        title: 'Instructor Dashboard',
        single_column: true
    });

    page.main.css({
        padding: '0',
        margin: '0',
        overflow: 'visible'
    });

    var frame = document.createElement('iframe');
    frame.src = '/assets/frontend_custom_app/frontend/index.html?_=' + Date.now() + '#/instructor?embed=1';
    frame.title = 'Instructor Dashboard';
    frame.style.width = '100%';
    frame.style.height = '700px';
    frame.style.border = '0';
    frame.style.display = 'block';
    page.main[0].appendChild(frame);

    function fitFrame() {
        var rect = frame.getBoundingClientRect();
        if (!rect.width && !rect.height) {
            return;
        }
        var available = Math.floor(window.innerHeight - rect.top - 8);
        frame.style.height = Math.max(available, 320) + 'px';
    }

    function mountTopbar() {
        function run() {
            if (window.backendDashboardTopbarCreate) {
                window.backendDashboardTopbarCreate(frappe.pages['instructor-dashboard'], 'Instructor');
            }
        }
        if (window.backendDashboardTopbarCreate) {
            run();
        } else {
            $.getScript('/assets/frontend_custom_app/js/desk_dashboard_topbar.js?v=12').done(run);
        }
    }

    mountTopbar();
    fitFrame();
    window.addEventListener('resize', fitFrame);
};

frappe.pages['instructor-dashboard'].on_page_show = function () {
    if (window.backendDashboardTopbarCreate) {
        window.backendDashboardTopbarCreate(frappe.pages['instructor-dashboard'], 'Instructor');
    } else {
        $.getScript('/assets/frontend_custom_app/js/desk_dashboard_topbar.js?v=12').done(function () {
            if (window.backendDashboardTopbarCreate) {
                window.backendDashboardTopbarCreate(frappe.pages['instructor-dashboard'], 'Instructor');
            }
        });
    }
};
