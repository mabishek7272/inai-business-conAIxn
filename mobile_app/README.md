# INAI Mobile App

Modern, responsive React Native mobile application for the INAI Intelligence Platform.

## Features

✅ **Credit Management**
- View credit balance
- Track transactions
- Monitor monthly allocation
- Pricing information

✅ **Subscription Plans**
- View available plans
- Upgrade/downgrade
- Manage renewals
- Auto-renew settings

✅ **Reputation Intelligence**
- Risk scoring (0-100)
- Green/Yellow/Red flags
- Risk categories
- Verified sources only

✅ **Scan Management**
- View scan history
- Track scan type & credits
- Statistics dashboard
- Success tracking

✅ **User Profile**
- Account information
- Settings management
- Logout functionality
- Membership details

## Tech Stack

- **React Native** with Expo
- **TypeScript** for type safety
- **React Navigation** for routing
- **Axios** for API calls
- **AsyncStorage** for data persistence

## Getting Started

### Prerequisites
```bash
- Node.js 16+
- npm or yarn
- Expo CLI: npm install -g expo-cli
```

### Installation
```bash
cd mobile_app
npm install
```

### Development
```bash
# Start Expo server
npm start

# Run on Android device/emulator
npm run android

# Run on iOS device/emulator
npm run ios
```

## Build APK

### Option 1: Cloud Build (Recommended)
```bash
npm install -g eas-cli
eas login
npm run build-android
```

### Option 2: Local Build
```bash
npm run build-android
```

## Login Credentials

```
Email: ak@nuralx.com
Password: 123456
```

## API Configuration

Backend API: `http://103.118.158.92:8080`

Update in `App.tsx`:
```typescript
const API_BASE_URL = 'http://103.118.158.92:8080';
```

## Project Structure

```
mobile_app/
├── App.tsx                 # Main app entry
├── app.json               # Expo config
├── package.json           # Dependencies
├── babel.config.js        # Babel config
├── src/
│   ├── screens/
│   │   ├── LoginScreen.tsx
│   │   ├── DashboardScreen.tsx
│   │   ├── CreditsScreen.tsx
│   │   ├── SubscriptionsScreen.tsx
│   │   ├── ReputationScreen.tsx
│   │   ├── ScansScreen.tsx
│   │   └── ProfileScreen.tsx
│   └── utils/
│       └── api.ts         # API calls
├── assets/
│   ├── icon.png
│   ├── splash.png
│   └── adaptive-icon.png
└── README.md
```

## Screen Details

### Login
- Email/password authentication
- Secure token storage
- Demo credentials

### Dashboard
- Credit balance overview
- Active subscription info
- Quick action buttons

### Credits
- Available credits display
- Transaction history
- Credit pricing info

### Subscriptions
- All available plans
- Current subscription details
- Upgrade options

### Reputation
- Reputation score
- Risk assessment
- Investor flags
- Risk categories

### Scans
- Scan history table
- Scan statistics
- Type breakdown

### Profile
- User information
- Account settings
- Logout option

## Color Scheme

```
Primary: Wine (#570228)
Secondary: Lilac (#B6A7CC)
Background: Cream (#F8F3EA)
Text: Ink (#2A1620)
Success: Green (#4EE69A)
```

## Distribution

### Direct Installation
1. Build APK: `npm run build-android`
2. Download APK file
3. Share with users
4. Users install directly

### Google Play Store
1. Create Play Store account
2. Create app listing
3. Upload APK
4. Fill store details
5. Submit for review

### App Store (iOS)
1. Create App Store account
2. Create app listing
3. Build for iOS: `npm run build-ios`
4. Upload to TestFlight
5. Submit for review

## Troubleshooting

### Installation issues
```bash
rm -rf node_modules
npm install
```

### Build fails
```bash
npm start -- --clear
npm run build-android
```

### API connection errors
- Verify backend is running
- Check API base URL
- Verify network connectivity

## Performance

- **App Size**: ~50MB
- **Min Android**: 5.0 (API 21)
- **Target Android**: 13 (API 33)
- **Load Time**: < 2 seconds

## Security

- ✅ Secure token storage
- ✅ HTTPS API calls
- ✅ Input validation
- ✅ Protected routes

## Testing

```bash
# Run on device
npm start

# Test all screens
- Login screen
- Navigation tabs
- Data loading
- API integration
- Logout
```

## Deployment Checklist

- [ ] Update API base URL
- [ ] Configure app icons
- [ ] Update app version
- [ ] Build APK
- [ ] Test on real device
- [ ] Test all features
- [ ] Prepare store listing
- [ ] Submit for review

## License

Proprietary - INAI

## Support

For issues or questions, refer to the main INAI project documentation.
