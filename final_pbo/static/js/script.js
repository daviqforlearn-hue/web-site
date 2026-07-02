/* ==========================================================
   SISTEM MANAJEMEN DEADLINE & PRIORITAS TUGAS
   script.js
========================================================== */

document.addEventListener("DOMContentLoaded", function () {

    console.log("Application Loaded Successfully");

    /* ==========================================
       AUTO CLOSE ALERT
    ========================================== */

    const alerts = document.querySelectorAll(".alert");

    alerts.forEach(alert => {
        setTimeout(() => {

            alert.style.transition = "0.5s";
            alert.style.opacity = "0";

            setTimeout(() => {
                alert.remove();
            },500);

        },3000);
    });

    /* ==========================================
       CONFIRM DELETE
    ========================================== */

    const deleteButtons = document.querySelectorAll(".btn-delete");

    deleteButtons.forEach(button => {

        button.addEventListener("click", function(e){

            const result = confirm("Yakin ingin menghapus data ini?");

            if(!result){
                e.preventDefault();
            }

        });

    });

    /* ==========================================
       TOGGLE PASSWORD
    ========================================== */

    const togglePassword = document.querySelector("#togglePassword");
    const password = document.querySelector("#password");

    if(togglePassword && password){

        togglePassword.addEventListener("click", function(){

            const type =
            password.getAttribute("type") === "password"
            ? "text"
            : "password";

            password.setAttribute("type",type);

            this.classList.toggle("fa-eye");
            this.classList.toggle("fa-eye-slash");

        });

    }

    /* ==========================================
       LOADING BUTTON
    ========================================== */

    const submitButtons = document.querySelectorAll(".btn-loading");

    submitButtons.forEach(btn=>{

        btn.addEventListener("click",function(){

            this.disabled=true;

            const original=this.innerHTML;

            this.innerHTML="Loading...";

            setTimeout(()=>{

                this.innerHTML=original;
                this.disabled=false;

            },2000);

        });

    });

    /* ==========================================
       SEARCH TABLE
    ========================================== */

    const searchInput=document.querySelector("#searchInput");

    if(searchInput){

        searchInput.addEventListener("keyup",function(){

            const keyword=this.value.toLowerCase();

            const rows=document.querySelectorAll("tbody tr");

            rows.forEach(row=>{

                row.style.display=
                row.innerText.toLowerCase().includes(keyword)
                ? ""
                : "none";

            });

        });

    }

    /* ==========================================
       ACTIVE SIDEBAR
    ========================================== */

    const currentPage=window.location.pathname;

    const menuLinks=document.querySelectorAll(".sidebar a");

    menuLinks.forEach(link=>{

        if(currentPage===link.getAttribute("href")){

            link.parentElement.classList.add("active");

        }

    });

    /* ==========================================
       CHARACTER COUNTER
    ========================================== */

    const textarea=document.querySelector("textarea");

    if(textarea){

        const counter=document.createElement("small");

        counter.style.float="right";
        counter.style.color="#666";

        textarea.parentNode.appendChild(counter);

        textarea.addEventListener("input",()=>{

            counter.innerHTML=
            textarea.value.length+" karakter";

        });

    }

    /* ==========================================
       DEADLINE WARNING
    ========================================== */

    const deadline=document.querySelector("#deadline");

    if(deadline){

        deadline.addEventListener("change",function(){

            const today=new Date();

            const selected=new Date(this.value);

            if(selected<today){

                alert("Deadline tidak boleh sebelum hari ini.");

                this.value="";

            }

        });

    }

    /* ==========================================
       PRIORITY COLOR
    ========================================== */

    const priority=document.querySelector("#priority");

    if(priority){

        priority.addEventListener("change",function(){

            switch(this.value){

                case "High":
                    this.style.borderColor="red";
                    break;

                case "Medium":
                    this.style.borderColor="orange";
                    break;

                case "Low":
                    this.style.borderColor="green";
                    break;

                default:
                    this.style.borderColor="#ccc";

            }

        });

    }

    /* ==========================================
       SCROLL TO TOP
    ========================================== */

    const topButton=document.createElement("button");

    topButton.innerHTML="↑";

    topButton.id="topButton";

    topButton.style.position="fixed";
    topButton.style.bottom="25px";
    topButton.style.right="25px";
    topButton.style.width="45px";
    topButton.style.height="45px";
    topButton.style.borderRadius="50%";
    topButton.style.border="none";
    topButton.style.background="#0d6efd";
    topButton.style.color="white";
    topButton.style.display="none";
    topButton.style.cursor="pointer";
    topButton.style.fontSize="20px";

    document.body.appendChild(topButton);

    window.addEventListener("scroll",()=>{

        if(window.scrollY>300){

            topButton.style.display="block";

        }else{

            topButton.style.display="none";

        }

    });

    topButton.addEventListener("click",()=>{

        window.scrollTo({

            top:0,

            behavior:"smooth"

        });

    });

    /* ==========================================
       TABLE ROW HOVER
    ========================================== */

    document.querySelectorAll("tbody tr").forEach(row=>{

        row.addEventListener("mouseenter",()=>{

            row.style.transition=".3s";

        });

    });

    /* ==========================================
       DASHBOARD CARD ANIMATION
    ========================================== */

    const cards=document.querySelectorAll(".card");

    cards.forEach((card,index)=>{

        card.style.opacity="0";

        card.style.transform="translateY(30px)";

        setTimeout(()=>{

            card.style.transition=".5s";

            card.style.opacity="1";

            card.style.transform="translateY(0)";

        },index*150);

    });

});