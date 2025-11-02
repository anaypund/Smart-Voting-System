# Database Setup Guide

## MongoDB Atlas SSL Issue

Your MongoDB Atlas cluster is experiencing SSL handshake errors. This is typically caused by:

1. **Cluster Configuration**: The cluster may not be properly configured
2. **Network Access**: IP whitelist may not include your connection
3. **Cluster Status**: The cluster may be paused or having issues
4. **Connection String**: The connection string format may need updating

## Steps to Resolve:

### Option 1: Fix MongoDB Atlas (Recommended)

1. **Go to MongoDB Atlas Dashboard** (https://cloud.mongodb.com)

2. **Check Cluster Status**:
   - Ensure your cluster is running (not paused)
   - Look for any alerts or warnings

3. **Update Network Access**:
   - Click "Network Access" in the left sidebar
   - Click "Add IP Address"
   - Add `0.0.0.0/0` to allow access from anywhere (for testing)
   - Or add the specific IP addresses shown in Replit

4. **Verify Database User**:
   - Click "Database Access"
   - Ensure your user has "Read and write to any database" permissions

5. **Get New Connection String**:
   - Click on your cluster's "Connect" button
   - Choose "Connect your application"
   - Select "Python" and driver version "3.6 or later"
   - Copy the new connection string
   - Update the `MONGODB_URI` secret in Replit with the new string

6. **Test Connection**:
   ```bash
   python seed_data.py
   ```

### Option 2: Use Replit's Built-in Database

Alternatively, you could migrate to use Replit's PostgreSQL database:
- Click the "Database" icon in Replit sidebar
- Create a PostgreSQL database
- Modify the code to use PostgreSQL instead of MongoDB

### Option 3: Manual Data Entry

You can manually add data through the web interface:

1. **Add Candidates**: Once the database connects, use the admin interface
2. **Register Voters**: Use the `/register` page with the test images

## Test Data Reference

Once database connects, the seed script will add:

### Candidates:
- **Candidate 1**: Narendra Modi (BJP)
- **Candidate 2**: Barack Obama (Democratic Party)
- **Candidate 3**: Candidate A (Party X)
- **Candidate 4**: Candidate B (Party Y)

### Test Voters:
- **Voter 1**: 
  - Name: Narendra Modi
  - Aadhar: 111111111111
  - Email: modi@test.com
  - Phone: 9999999991

- **Voter 2**:
  - Name: Barack Obama
  - Aadhar: 222222222222
  - Email: obama@test.com
  - Phone: 9999999992

## Testing the System

Once the database is connected and seeded:

1. **Test Voting as Narendra Modi**:
   - Go to `/vote`
   - Enter Aadhar: `111111111111`
   - Complete face verification
   - Cast your vote

2. **Test Voting as Barack Obama**:
   - Go to `/vote`
   - Enter Aadhar: `222222222222`
   - Complete face verification
   - Cast your vote

3. **View Results**:
   - Go to `/admin`
   - Login with admin credentials
   - View vote statistics and charts
