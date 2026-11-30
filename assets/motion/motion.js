/*
 * Motion effects for the classes in motion.css. Written for this skill: no jQuery, no animation library.
 *
 * Rules this file follows (each one is covered by the benchmark's browser test):
 *  - Reduced motion, or an Elementor editor/preview: do nothing and leave the content visible.
 *  - Any failure: remove html.has-motion so nothing stays hidden.
 *  - Persian/Arabic text is never split into letters (that breaks joining). .mo-chars falls back to words.
 *  - Counters format with the page language, so a Persian page counts in Persian digits.
 */
(function () {
	'use strict';

	const doc = document;
	const root = doc.documentElement;
	const media = (q) => (window.matchMedia ? window.matchMedia(q).matches : false);

	function inElementorEditor() {
		const b = doc.body;
		if (b && /(^|\s)elementor-(editor-active|editor-preview)(\s|$)/.test(b.className)) {
			return true;
		}
		const ef = window.elementorFrontend;
		return !!(ef && typeof ef.isEditMode === 'function' && ef.isEditMode());
	}

	if (media('(prefers-reduced-motion: reduce)') || inElementorEditor()) {
		root.classList.remove('has-motion', 'mo-preloading');
		return;
	}

	const lang = root.getAttribute('lang') || 'en';
	const NON_LATIN_SAFE = (() => {
		try {
			return /^[\p{Script=Latin}\p{Script=Cyrillic}\p{Script=Greek}\p{N}\p{P}\p{S}\p{Z}\s]*$/u;
		} catch (e) {
			return null; // very old engine: treat everything as unsafe to split into letters
		}
	})();

	/* Elements Elementor animates itself must not be animated twice. */
	const ownedByElementor = (el) =>
		!!el.closest('.elementor-invisible') || /_animation/.test(el.getAttribute('data-settings') || '');

	const state = { io: null, io2: null, parallax: new Set(), marquees: [], lines: [] };

	/* ---------- helpers ---------- */
	const digitMap = {};
	'٠١٢٣٤٥٦٧٨٩'.split('').forEach((c, i) => (digitMap[c] = String(i)));
	'۰۱۲۳۴۵۶۷۸۹'.split('').forEach((c, i) => (digitMap[c] = String(i)));
	const toLatinDigits = (s) => s.replace(/[٠-٩۰-۹]/g, (c) => digitMap[c]);

	/* The language of an element: its nearest lang attribute (a Persian block inside an English page counts in Persian). */
	const langOf = (el) => {
		const holder = el && el.closest ? el.closest('[lang]') : null;
		return (holder && holder.getAttribute('lang')) || lang;
	};

	function formatter(decimals, grouping, l) {
		const opts = { minimumFractionDigits: decimals, maximumFractionDigits: decimals, useGrouping: grouping };
		try {
			return new Intl.NumberFormat(l || lang, opts);
		} catch (e) {
			return new Intl.NumberFormat('en', opts);
		}
	}

	/* ---------- text reveal ---------- */
	function splitText(el, mode) {
		let wordIndex = 0;
		let charIndex = 0;
		const original = el.textContent;
		const canSplitChars = mode === 'chars' && NON_LATIN_SAFE && NON_LATIN_SAFE.test(original);

		function walk(node) {
			Array.prototype.slice.call(node.childNodes).forEach((n) => {
				if (n.nodeType === 3) {
					const frag = doc.createDocumentFragment();
					n.nodeValue.split(/(\s+)/).forEach((part) => {
						if (!part) {
							return;
						}
						if (/^\s+$/.test(part)) {
							frag.appendChild(doc.createTextNode(part));
							return;
						}
						const w = doc.createElement('span');
						if (canSplitChars) {
							w.className = 'mo-wc';
							w.setAttribute('aria-hidden', 'true');
							const segs = window.Intl && Intl.Segmenter
								? Array.from(new Intl.Segmenter(lang, { granularity: 'grapheme' }).segment(part), (s) => s.segment)
								: Array.from(part);
							segs.forEach((ch) => {
								const c = doc.createElement('span');
								c.className = 'mo-c';
								c.style.setProperty('--mo-i', String(charIndex++));
								c.textContent = ch;
								w.appendChild(c);
							});
						} else {
							w.className = 'mo-w';
							w.style.setProperty('--mo-i', String(wordIndex++));
							w.textContent = part;
						}
						frag.appendChild(w);
					});
					n.parentNode.replaceChild(frag, n);
				} else if (n.nodeType === 1 && !/^(SCRIPT|STYLE|SVG|BR|IMG)$/i.test(n.tagName)) {
					walk(n);
				}
			});
		}

		walk(el);
		if (canSplitChars) {
			const sr = doc.createElement('span');
			sr.className = 'mo-sr';
			sr.textContent = original;
			el.insertBefore(sr, el.firstChild);
		}
		el.classList.add('mo-split', 'is-split');
		return mode === 'lines';
	}

	function numberLines(el) {
		const words = el.querySelectorAll('.mo-w');
		let line = -1;
		let lastTop = null;
		words.forEach((w) => {
			const top = Math.round(w.getBoundingClientRect().top + window.scrollY);
			if (lastTop === null || Math.abs(top - lastTop) > 4) {
				line += 1;
				lastTop = top;
			}
			w.style.setProperty('--mo-i', String(line));
		});
	}

	/* ---------- counters ---------- */
	function setupCounter(el) {
		const walker = doc.createTreeWalker(el, NodeFilter.SHOW_TEXT);
		let node;
		let found = null;
		while ((node = walker.nextNode())) {
			if (/[\d٠-٩۰-۹]/.test(node.nodeValue)) {
				found = node;
				break;
			}
		}
		if (!found) {
			return null;
		}
		const text = found.nodeValue;
		const m = text.match(/[\d٠-٩۰-۹][\d٠-٩۰-۹,٬،.٫]*/);
		const raw = m[0];
		const latin = toLatinDigits(raw).replace(/[,٬،]/g, '').replace('٫', '.');
		const value = parseFloat(latin);
		if (!isFinite(value)) {
			return null;
		}
		const decimals = (latin.split('.')[1] || '').length;
		const grouping = /[,٬،]/.test(raw);
		const before = text.slice(0, m.index);
		const after = text.slice(m.index + raw.length);
		const fmt = formatter(decimals, grouping, langOf(el));
		return { node: found, value, before, after, fmt };
	}

	function runCounter(c) {
		const t0 = performance.now();
		const dur = 1400;
		function frame(now) {
			const p = Math.min(1, (now - t0) / dur);
			const eased = 1 - Math.pow(1 - p, 3);
			c.node.nodeValue = c.before + c.fmt.format(c.value * eased) + c.after;
			if (p < 1) {
				requestAnimationFrame(frame);
			}
		}
		requestAnimationFrame(frame);
	}

	/* ---------- typed text ---------- */
	function runTyped(el) {
		const phrases = (el.getAttribute('data-mo-type') || '').split('|').map((s) => s.trim()).filter(Boolean);
		if (phrases.length < 1) {
			return;
		}
		const elLang = langOf(el);
		const graphemes = (s) =>
			window.Intl && Intl.Segmenter
				? Array.from(new Intl.Segmenter(elLang, { granularity: 'grapheme' }).segment(s), (x) => x.segment)
				: Array.from(s);
		let p = 0;
		el.classList.add('is-typing');
		function type(chars, i, then) {
			if (doc.hidden) {
				setTimeout(() => type(chars, i, then), 400);
				return;
			}
			el.textContent = chars.slice(0, i).join('');
			if (i < chars.length) {
				setTimeout(() => type(chars, i + 1, then), 70);
			} else {
				setTimeout(then, 1600);
			}
		}
		function erase(chars, i) {
			el.textContent = chars.slice(0, i).join('');
			if (i > 0) {
				setTimeout(() => erase(chars, i - 1), 35);
			} else {
				p = (p + 1) % phrases.length;
				setTimeout(next, 300);
			}
		}
		function next() {
			const chars = graphemes(phrases[p]);
			type(chars, 0, () => {
				if (phrases.length > 1) {
					erase(chars, chars.length);
				}
			});
		}
		el.textContent = '';
		next();
	}

	/* ---------- marquee ---------- */
	function buildMarquee(el) {
		let track = el.querySelector(':scope > .mo-marquee__track:not([data-mo-clone])');
		if (!track) {
			track = doc.createElement('div');
			track.className = 'mo-marquee__track';
			while (el.firstChild) {
				track.appendChild(el.firstChild);
			}
			el.appendChild(track);
		}
		el.querySelectorAll(':scope > .mo-marquee__track[data-mo-clone]').forEach((n) => n.remove());
		const w = track.getBoundingClientRect().width;
		if (!w) {
			return;
		}
		const copies = Math.max(1, Math.ceil(el.getBoundingClientRect().width / w));
		for (let i = 0; i < copies; i += 1) {
			const clone = track.cloneNode(true);
			clone.setAttribute('data-mo-clone', '');
			clone.setAttribute('aria-hidden', 'true');
			clone.setAttribute('inert', '');
			el.appendChild(clone);
		}
		const pps = parseFloat(getComputedStyle(el).getPropertyValue('--mo-pps')) || 60;
		el.style.setProperty('--mo-speed', (w / pps).toFixed(1) + 's');
	}

	/* ---------- parallax ---------- */
	let parallaxQueued = false;
	function updateParallax() {
		parallaxQueued = false;
		const h = window.innerHeight;
		state.parallax.forEach((el) => {
			const r = el.getBoundingClientRect();
			if (r.bottom < -100 || r.top > h + 100) {
				return;
			}
			const speed = parseFloat(getComputedStyle(el).getPropertyValue('--mo-speed-y')) || 0.12;
			const y = (r.top + r.height / 2 - h / 2) * -speed;
			el.style.translate = '0 ' + y.toFixed(1) + 'px';
		});
	}
	function queueParallax() {
		if (!parallaxQueued) {
			parallaxQueued = true;
			requestAnimationFrame(updateParallax);
		}
	}

	/* ---------- pointer effects (fine pointers only) ---------- */
	function setupMagnetic(el) {
		const strength = parseFloat(getComputedStyle(el).getPropertyValue('--mo-magnet')) || 0.3;
		el.addEventListener('pointermove', (e) => {
			const r = el.getBoundingClientRect();
			const dx = (e.clientX - (r.left + r.width / 2)) * strength;
			const dy = (e.clientY - (r.top + r.height / 2)) * strength;
			el.style.transform = 'translate(' + dx.toFixed(1) + 'px,' + dy.toFixed(1) + 'px)';
		});
		el.addEventListener('pointerleave', () => {
			el.style.transform = '';
		});
	}

	function setupCursor() {
		const dot = doc.createElement('div');
		dot.className = 'mo-cursor';
		dot.setAttribute('aria-hidden', 'true');
		doc.body.appendChild(dot);
		let tx = 0;
		let ty = 0;
		let x = 0;
		let y = 0;
		let running = false;
		function loop() {
			x += (tx - x) * 0.22;
			y += (ty - y) * 0.22;
			dot.style.transform = 'translate(' + x.toFixed(1) + 'px,' + y.toFixed(1) + 'px)';
			if (Math.abs(tx - x) + Math.abs(ty - y) > 0.3) {
				requestAnimationFrame(loop);
			} else {
				running = false;
			}
		}
		doc.addEventListener('pointermove', (e) => {
			if (e.pointerType && e.pointerType !== 'mouse') {
				return;
			}
			tx = e.clientX;
			ty = e.clientY;
			dot.classList.add('is-on');
			dot.classList.toggle('is-hover', !!(e.target.closest && e.target.closest('a,button,[role="button"],input,select,textarea,label,.mo-cursor-hover')));
			if (!running) {
				running = true;
				requestAnimationFrame(loop);
			}
		}, { passive: true });
		doc.documentElement.addEventListener('pointerleave', () => dot.classList.remove('is-on'));
	}

	/* ---------- scan: find the elements, wire the effects ---------- */
	function scan(scope) {
		const q = (sel) => Array.prototype.slice.call((scope || doc).querySelectorAll(sel)).filter((el) => !el.__mo && !ownedByElementor(el));
		const mark = (el) => (el.__mo = true);

		q('.mo-marquee').forEach((el) => {
			mark(el);
			buildMarquee(el);
			state.marquees.push(el);
		});

		const reveal = [];
		q('.mo-reveal, .mo-image, .mo-stagger').forEach((el) => {
			mark(el);
			if (el.classList.contains('mo-stagger')) {
				Array.prototype.forEach.call(el.children, (c, i) => c.style.setProperty('--mo-i', String(i)));
			}
			reveal.push(el);
		});
		q('.mo-words, .mo-lines, .mo-chars').forEach((el) => {
			mark(el);
			const mode = el.classList.contains('mo-lines') ? 'lines' : el.classList.contains('mo-chars') ? 'chars' : 'words';
			if (splitText(el, mode)) {
				state.lines.push(el);
			}
			reveal.push(el);
		});
		reveal.forEach((el) => state.io.observe(el));

		q('.mo-count').forEach((el) => {
			const c = setupCounter(el);
			mark(el);
			if (c) {
				el.__moCounter = c;
				state.io2.observe(el);
			}
		});
		q('.mo-type').forEach((el) => {
			mark(el);
			state.io2.observe(el);
		});
		q('.mo-parallax').forEach((el) => {
			mark(el);
			state.parallax.add(el);
		});
		if (media('(pointer: fine)')) {
			q('.mo-magnetic').forEach((el) => {
				mark(el);
				setupMagnetic(el);
			});
		}
		if (state.parallax.size) {
			queueParallax();
		}
	}

	/* ---------- preloader (only when the theme turned it on) ---------- */
	function finishPreloader() {
		const pre = doc.querySelector('.mo-preloader');
		if (!pre || !root.classList.contains('mo-preloading')) {
			return;
		}
		const wait = Math.max(0, 450 - performance.now());
		setTimeout(() => {
			pre.classList.add('is-done');
			setTimeout(() => {
				root.classList.remove('mo-preloading');
				pre.remove();
			}, 600);
		}, wait);
	}

	function init() {
		if (!('IntersectionObserver' in window)) {
			root.classList.remove('has-motion', 'mo-preloading');
			return;
		}
		state.io = new IntersectionObserver((entries) => {
			entries.forEach((en) => {
				if (en.isIntersecting) {
					en.target.classList.add('is-in');
					state.io.unobserve(en.target);
				}
			});
		}, { threshold: 0, rootMargin: '0px 0px -8% 0px' });
		state.io2 = new IntersectionObserver((entries) => {
			entries.forEach((en) => {
				if (!en.isIntersecting) {
					return;
				}
				state.io2.unobserve(en.target);
				if (en.target.__moCounter) {
					runCounter(en.target.__moCounter);
				} else if (en.target.classList.contains('mo-type')) {
					runTyped(en.target);
				}
			});
		}, { threshold: 0.3 });

		scan(doc);
		if (doc.body.classList.contains('mo-cursor-on') && media('(pointer: fine)')) {
			setupCursor();
		}

		window.addEventListener('scroll', queueParallax, { passive: true });
		let timer = 0;
		window.addEventListener('resize', () => {
			clearTimeout(timer);
			timer = setTimeout(() => {
				state.lines.forEach(numberLines);
				state.marquees.forEach(buildMarquee);
				queueParallax();
			}, 200);
		});
		const relayout = () => {
			state.lines.forEach(numberLines);
			state.marquees.forEach(buildMarquee);
		};
		if (doc.fonts && doc.fonts.ready) {
			doc.fonts.ready.then(relayout);
		}
		window.addEventListener('load', relayout);
		state.lines.forEach(numberLines);

		root.classList.add('mo-ready');
		finishPreloader();
		window.WPMotion = { refresh: (scope) => scan(scope) };
	}

	try {
		init();
	} catch (e) {
		root.classList.remove('has-motion', 'mo-preloading');
		if (window.console && console.warn) {
			console.warn('motion.js disabled:', e);
		}
	}
})();
