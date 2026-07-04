// server.js
require('dotenv').config();
const express = require('express');
const cors = require('cors');
const { GoogleGenerativeAI } = require('@google/generative-ai');

const app = express();
app.use(cors());
app.use(express.json());

// Khởi tạo Gemini với API Key bảo mật từ file .env
const genAI = new GoogleGenerativeAI(process.env.GOOGLE_API_KEY);

app.post('/api/chat', async (req, res) => {
    try {
        const userMessage = req.body.message;
        
        // GIẢ LẬP: Ở bước này, bạn sẽ truy vấn Database của bạn để lấy bài báo liên quan
        const baiBaoLienQuan = "Trận đấu giữa đội A và B kết thúc với tỷ số 2-1 nghiêng về đội A..."; 
        
        // Tạo một prompt kết hợp dữ liệu của bạn và câu hỏi của người dùng
        const promptToGemini = `
        Bạn là một trợ lý ảo trên trang web tin tức. Hãy dựa vào thông tin sau để trả lời người dùng.
        Thông tin tin tức: ${baiBaoLienQuan}
        
        Câu hỏi của người dùng: ${userMessage}
        `;

        const model = genAI.getGenerativeModel({ model: "gemini-1.5-flash" });
        const result = await model.generateContent(promptToGemini);
        const response = await result.response;
        
        res.json({ reply: response.text() });
    } catch (error) {
        console.error(error);
        res.status(500).json({ error: 'Đã xảy ra lỗi khi kết nối với AI.' });
    }
});

app.listen(3000, () => console.log('Server Backend đang chạy ở cổng 3000'));