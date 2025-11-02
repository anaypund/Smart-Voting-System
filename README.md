# Smart Voting System with Face Recognition

A secure, Flask-based voting system that uses face recognition and Aadhar verification to authenticate voters.

## Features

- **Voter Registration**: Register with Aadhar number, personal details, and webcam photo capture
- **Face Recognition**: Real-time face verification using live webcam feed
- **Aadhar Verification**: Secure voter authentication using unique Aadhar numbers
- **Duplicate Vote Prevention**: System prevents voters from casting multiple votes
- **Admin Dashboard**: Real-time statistics and vote visualization with Chart.js
- **CSV Export**: Export election results to CSV format

## Tech Stack

- **Backend**: Python Flask
- **Database**: MongoDB Atlas
- **Face Recognition**: face_recognition library with dlib
- **Camera Integration**: OpenCV (cv2)
- **Frontend**: HTML, CSS, Bootstrap 5, JavaScript

## Project Structure

```
.
├── app.py                  # Main Flask application
├── routes/
│   ├── auth.py            # Registration routes
│   ├── vote.py            # Voting and verification routes
│   └── admin.py           # Admin dashboard routes
├── utils/
│   ├── db.py              # MongoDB connection
│   └── face_utils.py      # Face recognition utilities
├── templates/             # HTML templates
├── static/                # CSS and JavaScript files
├── known_faces/           # Stored voter photos and encodings
├── requirements.txt       # Python dependencies
└── seed_data.py          # Database seeding script

## Installation

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Set up environment variables:
   - `MONGODB_URI`: Your MongoDB Atlas connection string
   - `SESSION_SECRET`: Secret key for Flask sessions (already set)
   - `ADMIN_USERNAME`: Admin dashboard username (optional, defaults to 'admin')
   - `ADMIN_PASSWORD`: Admin dashboard password (optional, defaults to 'admin123')

3. Test images for Narendra Modi and Barack Obama are already in `known_faces/` folder

## Usage

1. **Start the application**:
```bash
python app.py
```

2. **Access the system**:
   - Home: http://localhost:5000
   - Register: http://localhost:5000/register
   - Vote: http://localhost:5000/vote
   - Admin: http://localhost:5000/admin

3. **Admin Credentials**:
   - Use the credentials you set in environment variables (ADMIN_USERNAME and ADMIN_PASSWORD)

## MongoDB Setup

**Required**: Set the `MONGODB_URI` environment variable with your MongoDB Atlas connection string.

Example connection string format:
```
mongodb+srv://username:password@cluster.mongodb.net/?appName=YourApp
```

**MongoDB Atlas Configuration**:
1. Verify the cluster is running
2. Check IP whitelist settings (allow 0.0.0.0/0 for testing or add your specific IP)
3. Ensure the database user has read/write permissions
4. Get the connection string from the "Connect" button in Atlas dashboard

## Database Collections

### voters
```json
{
  "aadhar_number": "123456789012",
  "name": "John Doe",
  "email": "john@example.com",
  "phone": "9876543210",
  "photo_path": "known_faces/123456789012.jpg",
  "face_encoding_path": "known_faces/123456789012.npy"
}
```

### candidates
```json
{
  "candidate_id": 1,
  "name": "Candidate A",
  "party": "Party X"
}
```

### votes
```json
{
  "aadhar_number": "123456789012",
  "candidate_id": 1,
  "timestamp": "2025-11-02T10:30:00Z"
}
```

## Seeding Database

Once MongoDB connection is resolved, run:
```bash
python seed_data.py
```

This will populate:
- 4 sample candidates (including Narendra Modi and Barack Obama)
- 2 test voters with face encodings

## Test Voters

After seeding, you can test with:

1. **Narendra Modi**
   - Aadhar: 111111111111
   - Email: modi@test.com

2. **Barack Obama**
   - Aadhar: 222222222222
   - Email: obama@test.com

## How It Works

1. **Registration**:
   - User provides Aadhar number and personal details
   - Webcam captures user's photo
   - System generates face encoding and stores in MongoDB
   
2. **Verification**:
   - User enters Aadhar number
   - System checks for existing registration and previous votes
   - Live face recognition compares webcam feed with stored encoding
   
3. **Voting**:
   - Upon successful verification, user selects a candidate
   - Vote is recorded in MongoDB with timestamp
   - System prevents duplicate voting

4. **Admin Dashboard**:
   - View total voters and votes
   - Visualize vote distribution with charts
   - Export results to CSV

## Security Features

- Session-based authentication
- Face encoding for biometric verification
- Duplicate vote prevention
- Secure admin access

## Notes

- The webcam streaming uses `/video_feed` endpoint
- Face recognition requires good lighting conditions
- Aadhar numbers must be exactly 12 digits
- The system is designed for demonstration purposes
