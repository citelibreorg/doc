// Sun / moon switch, the current mode is highlighted. By default the guide follows the system; the choice is stored under the key of the CiteLibre
// applications ("theme" of shared.js: light, dark or auto), so both follow each other when they are on the same address.
// The language link of the page keeps the section being read. Texts of the switch: language of the page.
// Choosing the mode of the system goes back to automatic. Without JavaScript the guide follows the system.
(function () {
	var TEXT = document.documentElement.lang === "en" ? { group: "Display", light: "Light mode", dark: "Dark mode" } : { group: "Affichage", light: "Mode clair", dark: "Mode sombre" };
	var KEY = "theme", root = document.documentElement, system = matchMedia("(prefers-color-scheme: dark)"), buttons = {};
	var ICONS = {
		light: '<circle cx="12" cy="12" r="4"/><path d="M12 2v3M12 19v3M2 12h3M19 12h3M4.9 4.9l2.1 2.1M17 17l2.1 2.1M4.9 19.1L7 17M17 7l2.1-2.1"/>',
		dark: '<path d="M20 14.5A8.5 8.5 0 0 1 9.5 4a8.5 8.5 0 1 0 10.5 10.5z"/>'
	};
	function systemMode() { return system.matches ? "dark" : "light"; }
	function stored() {
		try { var mode = localStorage.getItem(KEY); return mode === "light" || mode === "dark" ? mode : "auto"; } catch (e) { return "auto"; }
	}
	function shown() { return root.getAttribute("data-mode") || systemMode(); }
	function apply(mode) {
		if (mode === "auto") { root.removeAttribute("data-mode"); } else { root.setAttribute("data-mode", mode); }
		draw();
	}
	function draw() {
		Object.keys(buttons).forEach(function (mode) { buttons[mode].setAttribute("aria-pressed", mode === shown()); });
	}
	function reload() { apply(stored()); }
	root.classList.add("js"); // for guide.css
	reload(); // before the first display: no flash
	system.addEventListener("change", draw);
	addEventListener("storage", function (e) { if (e.key === KEY || e.key === null) { reload(); } });
	addEventListener("pageshow", function (e) { if (e.persisted) { reload(); } });
	document.addEventListener("DOMContentLoaded", function () {
		var group = document.createElement("div");
		group.className = "switch";
		group.setAttribute("role", "group");
		group.setAttribute("aria-label", TEXT.group);
		["light", "dark"].forEach(function (mode) {
			var button = buttons[mode] = document.createElement("button");
			button.type = "button";
			button.innerHTML = '<svg viewBox="0 0 24 24" aria-hidden="true">' + ICONS[mode] + "</svg>";
			button.setAttribute("aria-label", TEXT[mode]);
			button.title = TEXT[mode];
			button.addEventListener("click", function () {
				if (mode === shown()) { return; }
				var choice = mode === systemMode() ? "auto" : mode;
				try { localStorage.setItem(KEY, choice); } catch (e) { /* storage blocked: for this page only */ }
				if (document.startViewTransition) { document.startViewTransition(function () { apply(choice); }); } else { apply(choice); } // the night falls on the city
			});
			group.append(button);
		});
		document.querySelector(".top .tools").append(group);
		draw();
		var lang = document.querySelector(".top .lang");
		lang.addEventListener("click", function () { lang.hash = "here" in root.dataset ? root.dataset.here : location.hash; }); // same sections in both languages
	});
})();
