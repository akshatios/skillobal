# FastAPI Admin Panel Frontend Testing

यह एक simple testing frontend है आपके FastAPI backend के लिए।

## प्रोजेक्ट Structure

```
├── backend/              # आपका FastAPI backend
│   ├── auth/
│   │   ├── auth_router.py
│   │   └── views/
│   │       ├── adminLogin.py
│   │       ├── checkAdmin.py
│   │       └── createToken.py
│   ├── core/
│   ├── dashboard/
│   ├── user/
│   ├── courses/
│   ├── slider/
│   └── main.py
└── frontend/             # Testing frontend
    ├── index.html        # Main testing interface
    └── README.md         # This file
```

## Backend Analysis Summary

आपका backend एक complete admin panel है:

### Authentication System:
- **Login Endpoint**: `POST /admin/login`
- **Default Credentials**: 
  - Email: `admin@gmail.com`
  - Password: `admin12345`
- **JWT Token Based Authentication**
- **MongoDB with Motor (async driver)**

### Protected Endpoints:
- `GET /admin/dashboard` - Dashboard data
- `GET /admin/users` - User management
- `GET /admin/courses` - Course management  
- `GET /admin/slider` - Slider content management

### Middleware:
- **CORS enabled** for all origins
- **Custom JWT authentication middleware**
- **Token verification** on protected routes

## How to Use the Frontend

### Step 1: Start Your Backend
```bash
cd "C:\Users\USER\Desktop\New folder"
python -m uvicorn main:app --reload
```

यह आपका FastAPI server start करेगा on `http://localhost:8000`

### Step 2: Open the Frontend
1. Browser में `frontend/index.html` file को open करें
2. या Double-click करके open करें

### Step 3: Test the Login
1. Default credentials already भरे हुए हैं:
   - Email: `admin@gmail.com`
   - Password: `admin12345`
2. **Login** button पर click करें
3. Successful login के बाद dashboard page दिखेगा

### Step 4: Test API Endpoints
Dashboard में आप सभी protected endpoints को test कर सकते हैं:
- **Dashboard** button - Dashboard data
- **Users** button - User data  
- **Courses** button - Course data
- **Slider** button - Slider data

## Features

### Login Page:
- ✅ Email/Password validation
- ✅ Error handling for wrong credentials
- ✅ Loading states
- ✅ Success messages
- ✅ Auto-filled default credentials

### Dashboard Page:
- ✅ JWT token information display
- ✅ Token expiry time
- ✅ User info from token
- ✅ API endpoint testing buttons
- ✅ Response display with formatting
- ✅ Logout functionality
- ✅ Session management

### Security Features:
- ✅ Token stored in localStorage
- ✅ Auto-logout on token expiry
- ✅ Bearer token authentication
- ✅ Session validation

## Configuration

अगर आपका backend different port पर running है, तो `index.html` में line 290 पर URL change करें:

```javascript
const API_BASE_URL = 'http://localhost:8000'; // Change this if needed
```

## Backend Endpoints Summary

| Method | Endpoint | Purpose | Auth Required |
|--------|----------|---------|---------------|
| GET | `/` | Home message | No |
| POST | `/admin/login` | Admin login | No |
| GET | `/admin/dashboard` | Dashboard data | Yes |
| GET | `/admin/users` | User management | Yes |
| GET | `/admin/courses` | Course data | Yes |
| GET | `/admin/slider` | Slider data | Yes |

## Troubleshooting

### Backend Connection Issues:
- Make sure FastAPI server is running on port 8000
- Check if MongoDB connection is working
- Verify .env file has correct MONGO_URI

### CORS Issues:
- आपका backend already CORS enable है for all origins
- अगर फिर भी issue आए तो browser console check करें

### Token Issues:
- Tokens expire after 60 minutes (default)
- Auto-logout होगा expiry पर
- Invalid tokens automatically clear हो जाते हैं

## Testing Different Scenarios

### Valid Login:
- Email: `admin@gmail.com`
- Password: `admin12345`

### Invalid Credentials:
- Wrong email/password से 401 error आएगा
- Frontend में error message show होगा

### Token Expiry:
- 60 minutes बाद token expire हो जाएगा
- API calls 401 return करेंगे
- Auto-logout हो जाएगा

## Mobile Responsive

Frontend mobile-friendly है और सभी screen sizes पर काम करता है।

---

**Happy Testing!** 🚀

यदि कोई issues आएं तो backend logs और browser console दोनों check करें।
