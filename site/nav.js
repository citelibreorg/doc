// Navigation of the pages: menu button on small screens, outline that follows the reading, pictures opened over the
// page, copy button on the commands. Each part is optional: without JavaScript the pages stay complete.
(function () {
	var root = document.documentElement, en = root.lang === "en", small = matchMedia("(max-width: 70rem)");
	var TEXT = en ? { menu: "Menu", close: "Close", copy: "Copy", copied: "Copied" } : { menu: "Menu", close: "Fermer", copy: "Copier", copied: "Copié" };
	function all(selector, parent) { return Array.prototype.slice.call((parent || document).querySelectorAll(selector)); }
	function button(className, text) {
		var b = document.createElement("button");
		b.type = "button";
		b.className = className;
		b.textContent = text;
		return b;
	}

	// menu
	var menu = document.querySelector(".top nav"), burger = button("burger", "");
	function toggle(open) {
		menu.classList.toggle("open", open);
		burger.setAttribute("aria-expanded", open);
		burger.querySelector("path").setAttribute("d", open ? "M6 6l12 12M18 6L6 18" : "M4 7h16M4 12h16M4 17h16");
	}
	burger.innerHTML = '<svg viewBox="0 0 24 24" aria-hidden="true"><path/></svg>';
	burger.setAttribute("aria-label", TEXT.menu);
	burger.title = TEXT.menu;
	burger.addEventListener("click", function () { if (outline) { outline.open = !small.matches; } toggle(!menu.classList.contains("open")); });
	document.querySelector(".top .tools").append(burger);

	// bar: a plain background once the colored head of the page has gone under it
	var head = document.querySelector(".band, .hero");
	function past() { root.classList.toggle("past", head.getBoundingClientRect().bottom < 40); }
	addEventListener("scroll", past, { passive: true });
	past();

	// outline
	var outline = document.querySelector(".outline details"), here, list, marks = [];
	function follow() {
		var line = parseFloat(getComputedStyle(root).scrollPaddingTop) + 64, current = null;
		marks.forEach(function (m) { if (m.target.getBoundingClientRect().top <= line) { current = m; } });
		// the end of the page: its last sections are too short to reach the top
		if (innerHeight + scrollY >= root.scrollHeight - 2) {
			current = marks.filter(function (m) { return "#" + m.target.id === location.hash && m.target.getBoundingClientRect().top >= 0; })[0] || marks[marks.length - 1];
		}
		root.dataset.here = current ? current.target.id : ""; // for the language link, see mode.js
		var shown = current || marks[0], parent = shown.link.parentNode.parentNode.closest("li");
		marks.forEach(function (m) {
			var li = m.link.parentNode;
			li.classList.toggle("current", li === shown.link.parentNode || li === parent);
			if (m === current) { m.link.setAttribute("aria-current", "true"); } else { m.link.removeAttribute("aria-current"); }
		});
		here.textContent = current ? current.link.textContent : "";
		if (!small.matches) {
			list.style.setProperty("--y", shown.link.getBoundingClientRect().top - list.getBoundingClientRect().top + shown.link.offsetHeight / 2 + "px");
		}
	}
	function fold() {
		outline.open = !small.matches;
		outline.firstElementChild.tabIndex = small.matches ? 0 : -1;
	}
	if (outline) {
		list = outline.querySelector("ul");
		here = document.createElement("span");
		here.className = "here";
		outline.querySelector("summary").append(here);
		all("a", list).forEach(function (link) {
			var target = document.getElementById(link.hash.slice(1));
			if (target) { marks.push({ link: link, target: target }); }
		});
		var waiting = false;
		var later = function () { if (!waiting) { waiting = true; requestAnimationFrame(function () { waiting = false; follow(); }); } };
		addEventListener("scroll", later, { passive: true });
		addEventListener("resize", later);
		new ResizeObserver(later).observe(document.body); // font or pictures arrived: the sections moved
		addEventListener("hashchange", later); // a link to a section already on screen does not scroll
		outline.querySelector("summary").addEventListener("click", function (e) { if (small.matches) { toggle(false); } else { e.preventDefault(); } });
		list.addEventListener("click", function (e) { if (small.matches && e.target.closest("a")) { outline.open = false; } });
		small.addEventListener("change", fold);
		fold();
		follow();
	}
	function closeAll() { toggle(false); if (outline && small.matches) { outline.open = false; } }
	toggle(false);
	small.addEventListener("change", function () { toggle(false); });
	document.addEventListener("click", function (e) { if (!e.target.closest(".top, .outline")) { closeAll(); } });
	document.addEventListener("keydown", function (e) {
		if (e.key !== "Escape") { return; }
		if (menu.classList.contains("open")) { burger.focus(); } else if (outline && small.matches && outline.open) { outline.firstElementChild.focus(); }
		closeAll();
	});

	// pictures
	if (window.HTMLDialogElement) {
		var zoom = document.createElement("dialog"), bar = document.createElement("div"), text = document.createElement("p"), close = button("", TEXT.close), picture = document.createElement("img");
		zoom.className = "zoom";
		bar.append(text, close);
		zoom.append(bar, picture);
		document.body.append(zoom);
		zoom.addEventListener("click", function (e) { if (e.target !== text && e.target !== bar) { zoom.close(); } });
		all("a.shot").forEach(function (link) {
			link.addEventListener("click", function (e) {
				if (e.ctrlKey || e.metaKey || e.shiftKey) { return; } // new tab or window, as any link
				e.preventDefault();
				var img = link.querySelector("img");
				picture.src = link.href;
				picture.width = img.getAttribute("width");
				picture.height = img.getAttribute("height");
				picture.alt = "";
				text.textContent = img.alt;
				zoom.setAttribute("aria-label", img.alt);
				zoom.showModal();
			});
		});
	}

	// commands: the browsers only give the clipboard to HTTPS and localhost
	if (navigator.clipboard) {
		all("pre").forEach(function (pre) {
			var box = document.createElement("div"), copy = button("", TEXT.copy);
			box.className = "code";
			pre.before(box);
			box.append(pre, copy);
			copy.addEventListener("click", function () {
				navigator.clipboard.writeText(pre.textContent.trim()).then(function () {
					copy.textContent = TEXT.copied;
					setTimeout(function () { copy.textContent = TEXT.copy; }, 2000);
				});
			});
		});
	}
})();
