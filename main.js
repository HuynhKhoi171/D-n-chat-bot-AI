// Import the functions you need from the SDKs you need
import { initializeApp } from "https://www.gstatic.com/firebasejs/11.6.1/firebase-app.js";
import { getFirestore, collection,query,where, addDoc, getDocs, getDoc, deleteDoc, doc } from "https://www.gstatic.com/firebasejs/11.6.1/firebase-firestore.js";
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

async function getProduct() {
    const result = await getDocs(collection(db, "products"));
    const products = [];
    console.log(result)
    result.forEach((doc) =>{
        products.push({ id : doc.id, ...doc.data()});
    });
    return products;
}

async function displayProducts(){
    const productList = document.getElementById("product-list")

    const products = await getProduct();

    products.forEach((product) =>{
        const productDiv = document.createElement("article");
        productDiv.classList.add("post")
        productDiv.innerHTML= `
        <h2 class="post-title"><a href="#">${product.title}</a></h2>
        <p class="post-meta">${product.date} • bởi ${product.by} </p>
        <p>${product.ShortDescription}</p>
        <img src="${product.img}" alt="">
        <button class="read-more">Đọc tiếp →</button>
        `;

        const detailButton = productDiv.querySelector(".read-more")
        detailButton.addEventListener('click', function() {
            window.location.href= `head.html?id=${product.id}`;
        })

        // const deletebutton = productDiv.querySelector(".delete");
        // deletebutton.addEventListener('click', function() {
        //     const productId= deletebutton.getAttribute("data-id");
        //     deleteProduct(productId);
        // });
        productList.appendChild(productDiv);
    })
}
async function deleteProduct(productId){
    await deleteDoc(doc(db,"products", productId));
    alert("Product deleted successfully")
    window.location.reload();
}
displayProducts()

const btnsearch = document.querySelector('#btnsearch') //button
btnsearch.addEventListener('click',  async ()=>{
    
    let data = document.querySelector('#search').value //input
    const result = await getDocs(collection(db, "products"));

    console.log(result)
    result.forEach((doc) =>{
        if(doc.data().title.includes(data)){
            console.log(doc.data())
            window.location.href= `head.html?id=${doc.id}`
        }

    });
    


})