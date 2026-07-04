// Import the functions you need from the SDKs you need
import { initializeApp } from "https://www.gstatic.com/firebasejs/11.6.1/firebase-app.js";
import { getAuth, GoogleAuthProvider, signInWithPopup, signOut, createUserWithEmailAndPassword, signInWithEmailAndPassword} from "https://www.gstatic.com/firebasejs/11.6.1/firebase-auth.js";
// TODO: Add SDKs for Firebase products that you want to use
// https://firebase.google.com/docs/web/setup#available-libraries

// Your web app's Firebase configuration
// For Firebase JS SDK v7.20.0 and later, measurementId is optional
const firebaseConfig = {
  apiKey: "AIzaSyA9n_jAi6zsofFo7ymhVNuPYswYzGW0uYs",
  authDomain: "khoi-5507c.firebaseapp.com",
  projectId: "khoi-5507c",
  storageBucket: "khoi-5507c.firebasestorage.app",
  messagingSenderId: "899512211776",
  appId: "1:899512211776:web:86dda1e9d6598644f7c2a5",
  measurementId: "G-LV3KP2Y6BH"
};

// Initialize Firebase
const app = initializeApp(firebaseConfig);

const auth= getAuth(app);
const provider = new GoogleAuthProvider();

let btn = document.querySelector("#gg");

btn.addEventListener("click", function() {
    signInWithPopup(auth, provider)
    .then((result)=> {
        const user =result.user;
        alert("Login successfully!" + user.displayName);
        window.location.href="main.html";
    })
})

document.querySelector(".sign-in").addEventListener("click", () => {
    const email = document.querySelector("input[type='email']").value.trim();
    const password = document.querySelector("input[type='password']").value.trim();
  if (!email || !password){
    alert("Vui lòng nhập đầy đủ email và mật khẩu.");
    return;
  }
  signInWithEmailAndPassword(auth, email, password)
   .then((user) =>{
      console.log(user);
      alert(`Chào mừng, ${user.user.email}`);
      window.location.href="main.html";
   })
   .catch((error) =>{
     alert("Đăng nhập không thành công. Vui lòng kiểm tra lại email và mật khẩu.");
     console.error(error.message);
   })
})
