// Light, dark or automatic display. Same stored choice as the CiteLibre applications (key "theme" of shared.js), so the
// guide follows the site when both are on the same address. Without JavaScript the guide follows the device.
(function () {
	var KEY = "theme", MODES = { light: "Clair", dark: "Sombre", auto: "Auto" }, root = document.documentElement, select;
	function stored() {
		try { var mode = localStorage.getItem(KEY); return MODES[mode] ? mode : "auto"; } catch (e) { return "auto"; }
	}
	function apply(mode) {
		if (mode === "auto") { root.removeAttribute("data-mode"); } else { root.setAttribute("data-mode", mode); }
		if (select) { select.value = mode; }
	}
	apply(stored()); // before the first display: no flash
	addEventListener("storage", function (e) { if (e.key === KEY || e.key === null) { apply(stored()); } });
	addEventListener("pageshow", function (e) { if (e.persisted) { apply(stored()); } });
	document.addEventListener("DOMContentLoaded", function () {
		var label = document.createElement("label");
		label.className = "mode";
		label.append("Affichage ");
		select = document.createElement("select");
		Object.keys(MODES).forEach(function (mode) { select.add(new Option(MODES[mode], mode)); });
		select.addEventListener("change", function () {
			try { localStorage.setItem(KEY, select.value); } catch (e) { /* storage blocked: for this page only */ }
			apply(select.value);
		});
		label.append(select);
		document.querySelector(".top .wrap").append(label);
		apply(stored());
	});
})();
