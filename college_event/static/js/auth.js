// =========================================
// SHOW / HIDE PASSWORD
// =========================================

function togglePassword(fieldId = "password", eyeId = "eyeIcon") {

    const input = document.getElementById(fieldId);
    const eye = document.getElementById(eyeId);

    if (!input) return;

    if (input.type === "password") {

        input.type = "text";

        if (eye) {

            eye.classList.remove("bi-eye");
            eye.classList.add("bi-eye-slash");

        }

    } else {

        input.type = "password";

        if (eye) {

            eye.classList.remove("bi-eye-slash");
            eye.classList.add("bi-eye");

        }

    }

}

// =========================================
// PAGE FADE IN
// =========================================

window.addEventListener("load", () => {

    document.body.style.opacity = "0";

    setTimeout(() => {

        document.body.style.transition = "opacity .8s ease";

        document.body.style.opacity = "1";

    }, 100);

});

// =========================================
// CARD ANIMATION
// =========================================

const card = document.querySelector(".login-card");

if(card){

    card.style.transform = "translateY(50px)";
    card.style.opacity = "0";

    setTimeout(()=>{

        card.style.transition = ".8s";

        card.style.transform = "translateY(0)";
        card.style.opacity = "1";

    },300);

}

// =========================================
// INPUT GLOW
// =========================================

const inputs = document.querySelectorAll(".input-box input");

inputs.forEach(input=>{

    input.addEventListener("focus",()=>{

        input.parentElement.style.boxShadow =
        "0 0 20px rgba(139,92,246,.45)";

    });

    input.addEventListener("blur",()=>{

        input.parentElement.style.boxShadow =
        "none";

    });

});

// =========================================
// PASSWORD STRENGTH
// =========================================

const password = document.getElementById("password");

if(password){

password.addEventListener("keyup",()=>{

let value=password.value;

let strength="";

if(value.length<6){

strength="Weak";

}

else if(value.length<10){

strength="Medium";

}

else{

strength="Strong";

}

console.log("Password :",strength);

});

}

// =========================================
// CONFIRM PASSWORD
// =========================================

const form=document.querySelector("form");

if(form){

form.addEventListener("submit",(e)=>{

const pass=document.getElementById("password");

const confirm=document.getElementById("confirmPassword");

if(pass && confirm){

if(pass.value!==confirm.value){

e.preventDefault();

alert("Passwords do not match!");

confirm.focus();

}

}

});

}

// =========================================
// BUTTON RIPPLE EFFECT
// =========================================

const buttons=document.querySelectorAll(".main-btn");

buttons.forEach(button=>{

button.addEventListener("click",function(e){

const circle=document.createElement("span");

const diameter=Math.max(

button.clientWidth,

button.clientHeight

);

const radius=diameter/2;

circle.style.width=circle.style.height=`${diameter}px`;

circle.style.left=`${e.clientX-button.offsetLeft-radius}px`;

circle.style.top=`${e.clientY-button.offsetTop-radius}px`;

circle.classList.add("ripple");

const ripple=button.getElementsByClassName("ripple")[0];

if(ripple){

ripple.remove();

}

button.appendChild(circle);

});

});

// =========================================
// TILT EFFECT
// =========================================


// =========================================
// FLOATING LABEL EFFECT
// =========================================

inputs.forEach(input=>{

input.addEventListener("keyup",()=>{

if(input.value.length>0){

input.parentElement.classList.add("filled");

}else{

input.parentElement.classList.remove("filled");

}

});

});

// =========================================
// MOUSE GLOW
// =========================================

const glow=document.createElement("div");

glow.style.position="fixed";

glow.style.width="300px";

glow.style.height="300px";

glow.style.borderRadius="50%";

glow.style.pointerEvents="none";

glow.style.background="radial-gradient(circle, rgba(139,92,246,.18), transparent 70%)";

glow.style.filter="blur(20px)";

glow.style.zIndex="-1";

document.body.appendChild(glow);

document.addEventListener("mousemove",(e)=>{

glow.style.left=e.clientX-150+"px";

glow.style.top=e.clientY-150+"px";

});

// =========================================
// SMOOTH BUTTON HOVER
// =========================================

buttons.forEach(btn=>{

btn.addEventListener("mouseenter",()=>{

btn.style.transform="translateY(-4px) scale(1.02)";

});

btn.addEventListener("mouseleave",()=>{

btn.style.transform="translateY(0px) scale(1)";

});

});

// =========================================
// GOOGLE BUTTON EFFECT
// =========================================

const google=document.querySelector(".google-btn");

if(google){

google.addEventListener("mouseenter",()=>{

google.style.boxShadow="0 0 20px rgba(255,255,255,.15)";

});

google.addEventListener("mouseleave",()=>{

google.style.boxShadow="none";

});
// =========================================
// GLOBAL SPOTLIGHT EFFECT
// =========================================

document.addEventListener("DOMContentLoaded", () => {

    const canvas = document.getElementById("spotlightCanvas");

    if (!canvas) return;

    const ctx = canvas.getContext("2d");

    let mouseX = window.innerWidth / 2;
    let mouseY = window.innerHeight / 2;

    let currentX = mouseX;
    let currentY = mouseY;

    function resizeCanvas() {
        canvas.width = window.innerWidth;
        canvas.height = window.innerHeight;
    }

    resizeCanvas();

    window.addEventListener("resize", resizeCanvas);

    document.addEventListener("mousemove", (e) => {
        mouseX = e.clientX;
        mouseY = e.clientY;
    });

    function animate() {

        currentX += (mouseX - currentX) * 0.12;
        currentY += (mouseY - currentY) * 0.12;

        ctx.clearRect(0, 0, canvas.width, canvas.height);

        const radius = 220;

        const gradient = ctx.createRadialGradient(
            currentX,
            currentY,
            0,
            currentX,
            currentY,
            radius
        );

        gradient.addColorStop(0, "rgba(255,255,255,.45)");
        gradient.addColorStop(.3, "rgba(255,255,255,.15)");
        gradient.addColorStop(1, "rgba(255,255,255,0)");

        ctx.fillStyle = gradient;
        ctx.beginPath();
        ctx.arc(currentX, currentY, radius, 0, Math.PI * 2);
        ctx.fill();

        requestAnimationFrame(animate);
    }

    animate();

});

}

// =========================================
// END
// =========================================