
frappe.pages['messages'].on_page_load = function (wrapper) {
    var page = frappe.ui.make_app_page({
        parent: wrapper,
        title: 'Messages',
        single_column: true
    });

    page.main.css({
        padding: '0',
        margin: '0',
        overflow: 'visible'
    });

    var frame = document.createElement('iframe');
    frame.title = 'Messages';
    frame.style.width = '100%';
    frame.style.height = '700px';
    frame.style.border = '0';
    frame.style.display = 'block';
    page.main[0].appendChild(frame);

    function getRoute() {
        var params = new URLSearchParams(window.location.search || '');
        var group = params.get('group');
        var hash = '#/messages?';
        if (group) {
            hash += 'group=' + encodeURIComponent(group) + '&';
        }
        hash += 'embed=1';
        return hash;
    }

    function fitFrame() {
        var rect = frame.getBoundingClientRect();
        if (!rect.width && !rect.height) return;
        var available = Math.floor(window.innerHeight - rect.top - 8);
        frame.style.height = Math.max(available, 320) + 'px';
    }

    function mountTopbar() {
        function run() {
            if (window.backendDashboardTopbarCreate) {
                window.backendDashboardTopbarCreate(frappe.pages['messages'], 'User');
            }
        }
        if (window.backendDashboardTopbarCreate) {
            run();
        } else {
            $.getScript('/assets/frontend_custom_app/js/desk_dashboard_topbar.js?v=12').done(run);
        }
    }

    frame.src = '/assets/frontend_custom_app/frontend/index.html?_=' + Date.now() + getRoute();
    mountTopbar();
    fitFrame();
    window.addEventListener('resize', fitFrame);
};

frappe.pages['messages'].on_page_show = function () {
    if (window.backendDashboardTopbarCreate) {
        window.backendDashboardTopbarCreate(frappe.pages['messages'], 'User');
    } else {
        $.getScript('/assets/frontend_custom_app/js/desk_dashboard_topbar.js?v=12').done(function () {
            if (window.backendDashboardTopbarCreate) {
                window.backendDashboardTopbarCreate(frappe.pages['messages'], 'User');
            }
        });
    }
};
