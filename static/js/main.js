// Header shadow, mobile menu, scroll-to-top
const header = document.querySelector('.site-header');
const toTop = document.querySelector('.fab-top');
const toggle = document.querySelector('.nav-toggle');

function onScroll() {
    header.classList.toggle('scrolled', window.scrollY > 10);
    if (toTop) toTop.classList.toggle('show', window.scrollY > 600);
}
window.addEventListener('scroll', onScroll, { passive: true });
onScroll();

if (toggle) {
    toggle.addEventListener('click', () => {
        const open = header.classList.toggle('nav-open');
        toggle.setAttribute('aria-expanded', open);
    });
}
if (toTop) toTop.addEventListener('click', () => window.scrollTo({ top: 0, behavior: 'smooth' }));

// Reveal on scroll
const revealEls = document.querySelectorAll('.reveal');
if ('IntersectionObserver' in window) {
    const io = new IntersectionObserver((entries) => {
        entries.forEach(e => { if (e.isIntersecting) { e.target.classList.add('in'); io.unobserve(e.target); } });
    }, { threshold: 0.12 });
    revealEls.forEach(el => io.observe(el));
} else {
    revealEls.forEach(el => el.classList.add('in'));
}

// Count-up stats
const counters = document.querySelectorAll('[data-count]');
if (counters.length && 'IntersectionObserver' in window) {
    const reduce = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
    const co = new IntersectionObserver((entries) => {
        entries.forEach(e => {
            if (!e.isIntersecting) return;
            const el = e.target, end = +el.dataset.count, t0 = performance.now(), dur = 1400;
            co.unobserve(el);
            if (reduce) { el.textContent = end; return; }
            (function tick(now) {
                const p = Math.min((now - t0) / dur, 1);
                el.textContent = Math.round(end * (1 - Math.pow(1 - p, 3)));
                if (p < 1) requestAnimationFrame(tick);
            })(t0);
        });
    }, { threshold: 0.6 });
    counters.forEach(c => co.observe(c));
}

// Portfolio filters
document.querySelectorAll('.filter-btn').forEach(btn => {
    btn.addEventListener('click', () => {
        document.querySelectorAll('.filter-btn').forEach(b => b.classList.remove('active'));
        btn.classList.add('active');
        const f = btn.dataset.filter;
        document.querySelectorAll('.project').forEach(p => { p.hidden = f !== 'all' && p.dataset.tag !== f; });
    });
});

// Lightbox with keyboard + prev/next
const lb = document.getElementById('lightbox');
if (lb) {
    const img = lb.querySelector('img'), cap = lb.querySelector('.lb-caption');
    let items = [], idx = 0, lastFocus = null;
    const show = i => {
        idx = (i + items.length) % items.length;
        img.src = items[idx].dataset.full; img.alt = items[idx].dataset.title; cap.textContent = items[idx].dataset.title;
    };
    const open = el => {
        items = [...document.querySelectorAll('.project:not([hidden])')];
        lastFocus = el; show(items.indexOf(el)); lb.classList.add('open'); document.body.style.overflow = 'hidden';
        lb.querySelector('.lb-close').focus();
    };
    const close = () => { lb.classList.remove('open'); document.body.style.overflow = ''; if (lastFocus) lastFocus.focus(); };
    document.querySelectorAll('.project').forEach(p => p.addEventListener('click', () => open(p)));
    lb.querySelector('.lb-close').addEventListener('click', close);
    lb.querySelector('.lb-prev').addEventListener('click', () => show(idx - 1));
    lb.querySelector('.lb-next').addEventListener('click', () => show(idx + 1));
    lb.addEventListener('click', e => { if (e.target === lb) close(); });
    document.addEventListener('keydown', e => {
        if (!lb.classList.contains('open')) return;
        if (e.key === 'Escape') close();
        if (e.key === 'ArrowLeft') show(idx - 1);
        if (e.key === 'ArrowRight') show(idx + 1);
    });
}
