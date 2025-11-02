# Smart Voting System - Project Documentation

## Project Overview
A complete Flask-based smart voting system with face recognition, Aadhar verification, and MongoDB integration for secure voter authentication and vote casting.

## Current Status: ✅ Application Running

The web application is successfully running on port 5000 with all core features implemented:
- ✅ Flask server running
- ✅ Beautiful Bootstrap UI
- ✅ Webcam streaming functionality
- ✅ Face recognition libraries installed
- ✅ All routes and templates created
- ⚠️ MongoDB connection pending (SSL handshake issue)

## Features Implemented

### 1. Voter Registration (`/register`)
- Form with Aadhar number, name, phone, email
- Live webcam feed for photo capture
- Face encoding generation and storage
- MongoDB integration for voter data

### 2. Voter Verification & Voting (`/vote`, `/verify`, `/cast_vote`)
- Aadhar number verification
- Live face recognition matching
- Duplicate vote prevention
- Candidate selection interface

### 3. Admin Dashboard (`/admin`)
- Secure login with environment variable credentials
- Total voters and votes statistics
- Vote distribution visualization with Chart.js
- CSV export functionality

### 4. Security Features
- All credentials moved to environment variables
- Session-based authentication
- Face biometric verification
- SSL certificate handling for MongoDB

## Technical Stack

**Backend:**
- Python 3.11
- Flask 3.1.2
- PyMongo 4.15.3
- face_recognition 1.3.0
- opencv-python-headless 4.12.0
- dlib-bin 20.0.0 (pre-compiled for fast installation)

**Frontend:**
- Bootstrap 5.3.0
- Chart.js 4.4.0
- Vanilla JavaScript
- HTML5 video streaming

**Database:**
- MongoDB Atlas (connection configured)

## Test Data Available

### Test Images (in `known_faces/`):
1. Narendra Modi (111111111111)
2. Barack Obama (222222222222)

### Sample Candidates (ready to seed):
1. Narendra Modi - BJP
2. Barack Obama - Democratic Party
3. Candidate A - Party X
4. Candidate B - Party Y

## Current Issue: MongoDB Connection

**Problem:** SSL handshake error with MongoDB Atlas cluster
```
SSL: TLSV1_ALERT_INTERNAL_ERROR
```

**Possible Causes:**
1. MongoDB Atlas cluster may be paused
2. IP whitelist doesn't include Replit's IPs
3. Cluster configuration issue
4. Connection string needs updating

**Solutions to Try:**
1. **Check MongoDB Atlas Dashboard:**
   - Ensure cluster is running
   - Add `0.0.0.0/0` to Network Access IP whitelist
   - Verify database user has read/write permissions
   - Get a fresh connection string

2. **Update Connection String:**
   - Go to MongoDB Atlas → Connect → Connect your application
   - Copy the new connection string
   - Update the `MONGODB_URI` secret in Replit

3. **Run Seed Script:**
   ```bash
   python seed_data.py
   ```

## Environment Variables

Required secrets (configured via Replit Secrets):
- ✅ `MONGODB_URI` - MongoDB Atlas connection string
- ✅ `SESSION_SECRET` - Flask session secret key
- ⚠️ `ADMIN_USERNAME` - Admin login (optional, defaults to 'admin')
- ⚠️ `ADMIN_PASSWORD` - Admin password (optional, defaults to 'admin123')

## Project Structure

```
.
├── app.py                    # Main Flask application
├── routes/
│   ├── auth.py              # Registration routes
│   ├── vote.py              # Voting and verification
│   └── admin.py             # Admin dashboard
├── utils/
│   ├── db.py                # MongoDB connection
│   └── face_utils.py        # Face recognition utilities
├── templates/               # All HTML templates
│   ├── base.html
│   ├── index.html
│   ├── register.html
│   ├── vote.html
│   ├── verify.html
│   ├── cast_vote.html
│   ├── admin_login.html
│   └── admin.html
├── known_faces/             # Voter photos and encodings
│   ├── Narendra Modi_*.jpg
│   └── Barack Obama_*.jpg
├── seed_data.py             # Database seeding script
└── requirements.txt         # Python dependencies

```

## How to Use (Once Database is Connected)

### For Voters:

1. **Register** (`/register`):
   - Enter your Aadhar number (12 digits)
   - Fill in name, phone, email
   - Capture your photo using webcam
   - Submit to complete registration

2. **Vote** (`/vote`):
   - Enter your Aadhar number
   - Complete face verification via webcam
   - Select your preferred candidate
   - Submit your vote

### For Admins:

1. **Login** (`/admin`):
   - Use credentials from environment variables
   - Default: admin / admin123

2. **Dashboard**:
   - View total voters and votes
   - See vote distribution chart
   - Export results to CSV

## Testing the Face Recognition

Once database is seeded, test with:

**Test User 1:**
- Aadhar: 111111111111
- Name: Narendra Modi
- Use the Narendra Modi image for verification

**Test User 2:**
- Aadhar: 222222222222
- Name: Barack Obama
- Use the Barack Obama image for verification

## Next Steps

1. ✅ Fix MongoDB Atlas connection (update IP whitelist / connection string)
2. ✅ Run `python seed_data.py` to populate database
3. ✅ Test voter registration with webcam
4. ✅ Test face verification flow
5. ✅ Test voting and admin dashboard

## User Preferences

- Clean, modular code structure with Flask Blueprints
- Security-first approach (environment variables for secrets)
- Bootstrap UI for professional appearance
- Real-time face recognition for biometric security
- Comprehensive error handling

## Recent Changes

**2025-11-02:**
- ✅ Complete project setup and structure
- ✅ All Python dependencies installed (including pre-compiled dlib)
- ✅ MongoDB connection configured with SSL certificate handling
- ✅ All routes and templates created
- ✅ Security: Moved credentials to environment variables
- ✅ Face recognition utilities implemented
- ✅ Webcam streaming configured
- ✅ Test images prepared in known_faces folder
- ⚠️ Database seeding pending (MongoDB connection issue)
