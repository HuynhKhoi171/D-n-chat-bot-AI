// Import the functions you need from the SDKs you need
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

async function saveProduct(){
    const title = document.getElementById("title").value;
    const img = document.getElementById("img").value;
    const by = document.getElementById("by").value;
    const date = document.getElementById("date").value;
    const ShortDescription = document.getElementById("ShortDescription").value;
    const LongDescription = document.getElementById("LongDescription").value;
    const LongDescriptions = document.getElementById("LongDescriptions").value
    const link = document.getElementById("link").value
    
    const docRef = await addDoc(collection(db, "products"),{
        title: title,
        img: img,
        by: by,
        date: date,
        ShortDescription: ShortDescription,
        LongDescription: LongDescription,
        LongDescriptions: LongDescriptions,
        link: link,

    });
    alert("Product added successfully with ID:"+docRef.id);
    window.location.reload();
}
document.getElementById("save-product").addEventListener('click',saveProduct);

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
        const productDiv = document.createElement("div");
        productDiv.classList.add("item")
        productDiv.innerHTML= `
        <div class="product-item">
            <img class="img" src="${product.img}">
             <div>
            <h2 class="name" >${product.title}</h2
              <p class="price" ><strong>Date:</strong> ${product.date}</p>
            </div>
            <button class='delete' data-id='${product.id}'">Delete</button>
            <div class="vl"></div>
            <div class="vl1"></div>
        </div>`;


        const deletebutton = productDiv.querySelector(".delete");
        deletebutton.addEventListener('click', function() {
            const productId= deletebutton.getAttribute("data-id");
            deleteProduct(productId);
        });
        productList.appendChild(productDiv);
    })
}
async function deleteProduct(productId){
    await deleteDoc(doc(db,"products", productId));
    alert("Product deleted successfully")
    window.location.reload();
}
displayProducts()