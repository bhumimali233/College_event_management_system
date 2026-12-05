/* ==========================================
            SCROLL REVEAL
========================================== */

const reveals = document.querySelectorAll(
    ".feature-card, .stat-card, .timeline-item, .accordion-item"
);

const revealObserver = new IntersectionObserver(

    (entries) => {

        entries.forEach((entry) => {

            if (entry.isIntersecting) {

                entry.target.classList.add("active");

            }

        });

    },

    {
        threshold: .3,
    }

);

reveals.forEach((item) => {

    revealObserver.observe(item);

});


/* ==========================================
            COUNTER ANIMATION
========================================== */

const counters = document.querySelectorAll(".stat-card h2");

const counterObserver = new IntersectionObserver(

    (entries) => {

        entries.forEach((entry) => {

            if (entry.isIntersecting) {

                animateCounter(entry.target);

                counterObserver.unobserve(entry.target);

            }

        });

    },

    {
        threshold: 0.5,
    }

);

counters.forEach(counter => {

    counterObserver.observe(counter);

});

function animateCounter(counter) {

    let targetText = counter.innerText;

    let target = parseInt(targetText.replace(/\D/g, ""));

    let suffix = targetText.replace(/[0-9]/g, "");

    let count = 0;

    let speed = target / 80;

    const update = () => {

        count += speed;

        if (count < target) {

            counter.innerText = Math.floor(count) + suffix;

            requestAnimationFrame(update);

        }

        else {

            counter.innerText = target + suffix;

        }

    }

    update();

}


/* ==========================================
            NAVBAR SCROLL
========================================== */

const navbar = document.querySelector(".custom-navbar");

window.addEventListener("scroll", () => {

    if (window.scrollY > 80) {

        navbar.classList.add("navbar-scroll");

    }

    else {

        navbar.classList.remove("navbar-scroll");

    }

});


/* ==========================================
            HERO PARALLAX
========================================== */

const heroCard = document.querySelector(".hero-card");

window.addEventListener("mousemove", (e) => {

    if (!heroCard) return;

    let x = (window.innerWidth / 2 - e.clientX) / 35;

    let y = (window.innerHeight / 2 - e.clientY) / 35;

    heroCard.style.transform =
        `rotateY(${x}deg) rotateX(${-y}deg)`;

});


/* ==========================================
            BUTTON RIPPLE
========================================== */

const buttons = document.querySelectorAll(
    ".hero-btn, .cta-btn, .register-btn"
);

buttons.forEach((button) => {

    button.addEventListener("click", function (e) {

        const ripple = document.createElement("span");

        ripple.classList.add("ripple");

        const rect = button.getBoundingClientRect();

        ripple.style.left = e.clientX - rect.left + "px";

        ripple.style.top = e.clientY - rect.top + "px";

        this.appendChild(ripple);

        setTimeout(() => {

            ripple.remove();

        }, 700);

    });

});


/* ==========================================
            CARD HOVER
========================================== */

const cards = document.querySelectorAll(".feature-card");

cards.forEach((card) => {

    card.addEventListener("mousemove", (e) => {

        let rect = card.getBoundingClientRect();

        let x = e.clientX - rect.left;

        let y = e.clientY - rect.top;

        card.style.background =
            `radial-gradient(circle at ${x}px ${y}px,
            rgba(155,92,255,.25),
            #1B1B23 70%)`;

    });

    card.addEventListener("mouseleave", () => {

        card.style.background = "#1B1B23";

    });

});


/* ==========================================
            TYPEWRITER EFFECT
========================================== */

const title = document.querySelector(".hero-text h1");

if (title) {

    const original = title.innerHTML;

    title.innerHTML = "";

    let i = 0;

    function typing() {

        if (i < original.length) {

            title.innerHTML += original.charAt(i);

            i++;

            setTimeout(typing, 18);

        }

    }

    typing();

}