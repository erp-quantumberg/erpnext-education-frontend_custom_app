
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

    function removeTopbar() {
        var bars = document.querySelectorAll('.backend-dashboard-topbar');
        bars.forEach(function (bar) { bar.remove(); });
        var pageHead = page.page_head && page.page_head[0];
        if (pageHead) {
            pageHead.classList.add('backend-dashboard-page-head');
        }
    }

    function syncFrameTheme() {
        if (window.backendDashboardThemeSync && window.backendDashboardThemeSync.apply) {
            window.backendDashboardThemeSync.apply();
        }
    }
    frame.addEventListener('load', syncFrameTheme);
    frame.src = '/assets/frontend_custom_app/frontend/index.html?_=' + Date.now() + getRoute();
    removeTopbar();
    fitFrame();
    syncFrameTheme();
    setTimeout(function () { fitFrame(); syncFrameTheme(); }, 150);
    setTimeout(function () { fitFrame(); syncFrameTheme(); }, 600);
    window.addEventListener('resize', fitFrame);
};

frappe.pages['messages'].on_page_show = function () {
    var bars = document.querySelectorAll('.backend-dashboard-topbar');
    bars.forEach(function (bar) { bar.remove(); });
    var page = frappe.pages['messages'];
    var pageHead = page && page.page_head && page.page_head[0];
    if (pageHead) {
        pageHead.classList.add('backend-dashboard-page-head');
        pageHead.style.setProperty('display', 'none', 'important');
    }
    var frame = document.querySelector('#page-messages iframe');
    if (frame) {
        var available = Math.floor(window.innerHeight - frame.getBoundingClientRect().top - 8);
        frame.style.height = Math.max(available, 320) + 'px';
    }
};
