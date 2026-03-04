const express = require('express');
const multer = require('multer');
const axios = require('axios');
const fs = require('fs');
const path = require('path');
const FormData = require('form-data');

const app = express();
const upload = multer({ dest: 'uploads/' });

app.use(express.static(path.join(__dirname, 'public')));


app.use(express.static(path.join(__dirname, 'public')));


// POST endpoint for all tests
['kidney', 'pneumonia', 'drug', 'skin'].forEach(test => {
  app.post(`/upload/${test}`, upload.single('image'), async (req, res) => {
    const formData = new FormData();
    formData.append('image', fs.createReadStream(req.file.path));

    try {
      const response = await axios.post(`http://127.0.0.1:5000/predict/${test}`, formData, {
        headers: formData.getHeaders()
      });
      res.json(response.data);
    } catch (err) {
      res.status(500).json({ error: err.message });
    } finally {
      fs.unlink(req.file.path, () => {});
    }
  });
});

app.listen(3000, () => {
  console.log('Frontend running at http://localhost:3000');
});
