// Sun / moon button. By default the guide follows the system; the choice is stored under the key of the CiteLibre
// applications ("theme" of shared.js: light, dark or auto), so both follow each other when they are on the same address.
// The language link of the page keeps the section being read. Texts of the button: language of the page.
// Choosing the mode of the system goes back to automatic. Without JavaScript the guide follows the system.
(function () {
	var LABELS = document.documentElement.lang === "en" ? ["Switch to light mode", "Switch to dark mode"] : ["Passer en mode clair", "Passer en mode sombre"];
	var KEY = "theme", root = document.documentElement, system = matchMedia("(prefers-color-scheme: dark)"), button;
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
		if (!button) { return; }
		var mode = shown(), label = mode === "dark" ? LABELS[0] : LABELS[1];
		button.innerHTML = '<svg viewBox="0 0 24 24" aria-hidden="true">' + ICONS[mode] + "</svg>";
		button.setAttribute("aria-label", label);
		button.title = label;
	}
	function reload() { apply(stored()); }
	reload(); // before the first display: no flash
	system.addEventListener("change", draw);
	addEventListener("storage", function (e) { if (e.key === KEY || e.key === null) { reload(); } });
	addEventListener("pageshow", function (e) { if (e.persisted) { reload(); } });
	document.addEventListener("DOMContentLoaded", function () {
		button = document.createElement("button");
		button.type = "button";
		button.className = "mode";
		button.addEventListener("click", function () {
			var next = shown() === "dark" ? "light" : "dark";
			if (next === systemMode()) { next = "auto"; }
			try { localStorage.setItem(KEY, next); } catch (e) { /* storage blocked: for this page only */ }
			apply(next);
		});
		document.querySelector(".top .tools").append(button);
		draw();
		var lang = document.querySelector(".top .lang");
		lang.addEventListener("click", function () { lang.hash = location.hash; }); // same sections in both languages
	});
})();
