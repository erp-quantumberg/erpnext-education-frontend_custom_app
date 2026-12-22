(function () {
	function portalHome() {
		return window.location.origin + '/student-portal#/';
	}

	function isPortalPath(path) {
		if (!path) {
			return false;
		}
		var p = String(path);
		return p === '/student-portal' || p.indexOf('/student-portal#') === 0 || p.indexOf('/student-portal/') === 0;
	}

	function shouldGoPortal(data) {
		if (!data) {
			return false;
		}
		if (data.student_portal) {
			return true;
		}
		return isPortalPath(data.home_page || '') || isPortalPath(data.redirect_to || '');
	}

	function forcePortal() {
		try {
			if (window.localStorage) {
				localStorage.removeItem('last_visited');
			}
		} catch (e) {}
		window.location.href = portalHome();
	}

	function resolveThen(original, ctx, args, data) {
		if (shouldGoPortal(data)) {
			forcePortal();
			return;
		}
		if (!data || (data.message !== 'Logged In' && data.message !== 'No App')) {
			return original.apply(ctx, args);
		}

		var settled = false;
		function done(home) {
			if (settled) {
				return;
			}
			settled = true;
			if (isPortalPath(home)) {
				forcePortal();
				return;
			}
			if (home && typeof home === 'string') {
				try { if (window.localStorage) localStorage.removeItem('last_visited'); } catch (e) {}
				window.location.href = home.startsWith('http') ? home : (window.location.origin + (home.startsWith('/') ? home : '/' + home));
				return;
			}
			original.apply(ctx, args);
		}

		try {
			frappe.call({
				method: 'frontend_custom_app.api.login_redirect.get_post_login_home',
				callback: function (r) {
					done(r && r.message ? r.message : null);
				},
				error: function () {
					done(null);
				}
			});
		} catch (e) {
			done(null);
		}

		setTimeout(function () {
			if (!settled) {
				done(null);
			}
		}, 3000);
	}

	function patch() {
		if (!window.login || !window.login.login_handlers || !window.login.login_handlers[200]) {
			return false;
		}
		if (window.login.__studentPortalPatched) {
			return true;
		}
		var original = window.login.login_handlers[200];
		window.login.login_handlers[200] = function (data) {
			try {
				return resolveThen(original, this, arguments, data);
			} catch (e) {
				return original.apply(this, arguments);
			}
		};
		window.login.__studentPortalPatched = true;
		return true;
	}

	function init() {
		var tries = 0;
		var timer = setInterval(function () {
			tries += 1;
			if (patch() || tries > 120) {
				clearInterval(timer);
			}
		}, 100);
	}

	if (typeof frappe !== 'undefined') {
		frappe.ready(init);
	} else if (document.readyState === 'loading') {
		document.addEventListener('DOMContentLoaded', init);
	} else {
		init();
	}
})();
