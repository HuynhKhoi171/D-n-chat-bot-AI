

import { initializeApp } from "https://www.gstatic.com/firebasejs/11.6.1/firebase-app.js";
import { getFirestore, collection, addDoc, getDocs, getDoc, deleteDoc, doc } from "https://www.gstatic.com/firebasejs/11.6.1/firebase-firestore.js";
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
const db= getFirestore(app);

async function getProductById() {
    const params= new URLSearchParams(window.location.search);
    const productId= params.get("id");
    const productSnap = await getDoc(doc(db, "products", productId));

    if (productSnap.exists()) {
        return {id: productSnap.id, ...productSnap.data()}
    } else {
        console.error("Không tìm thấy sản phẩm");
        return null;
    }
}

async function displayProductDetail() {
    const product = await getProductById();
    if (product) {
        document.querySelector(".container").innerHTML =`<main>
            <h1>${product.title}</h1>
            <p><em>${product.date}</em></p>
            <p>${product.ShortDescription}</p>
            <p>${product.LongDescription}</p>
            <p>${product.LongDescriptions}</p>
            <img src="${product.img}" alt="">
            <p><strong>Đọc thêm:</strong><a href="${product.link}"">"${product.link}"</a></p>
    </main>`
    }
}
displayProductDetail();