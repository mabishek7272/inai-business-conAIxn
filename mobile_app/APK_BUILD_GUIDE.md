# INAI Mobile App - APK Build Guide

## 📱 Build APK for Android

### Prerequisites
- Node.js (v16+)
- npm or yarn
- Expo CLI: `npm install -g expo-cli`
- EAS CLI: `npm install -g eas-cli`

### Step 1: Setup Expo Account
```bash
expo login
# OR
eas login
```

### Step 2: Build APK
```bash
cd mobile_app

# Option A: Using EAS (Recommended - builds in cloud)
eas build --platform android --type apk

# Option B: Local build (requires Android SDK)
eas build --platform android --type apk --local
```

### Step 3: Download APK
After the build completes, download the APK from the EAS dashboard:
- Link: https://expo.dev/builds
- Or use: `eas build:list` to see your builds

### Installation
#### Option 1: Direct Device Installation
1. Download APK to Android device
2. Open file manager
3. Tap the APK file
4. Select "Install"
5. Grant permissions
6. Launch INAI app

#### Option 2: ADB Installation
```bash
adb install app-release.apk
```

## 🎨 App Features

### Login Screen
- Email: `ak@nuralx.com`
- Password: `123456`

### Navigation
- **Dashboard**: Overview of credits & subscription
- **Credits**: Credit balance & transactions
- **Plans**: View subscription plans & upgrade
- **Reputation**: Risk intelligence & scoring
- **Scans**: Scan history & statistics
- **Profile**: User info & settings

### Color Scheme
- **Cream**: #F8F3EA (Background)
- **Wine**: #570228 (Primary)
- **Lilac**: #B6A7CC (Accent)

### API Integration
- Base URL: `http://103.118.158.92:8080`
- All endpoints integrated with REST API
- Real-time data updates

## 📊 Build Configuration

### app.json
```json
{
  "expo": {
    "name": "INAI",
    "slug": "inai-app",
    "version": "1.0.0",
    "android": {
      "package": "com.inai.app"
    }
  }
}
```

### package.json Dependencies
- expo: ^49.0.0
- react-native: 0.72.6
- @react-navigation/native
- @react-navigation/bottom-tabs
- axios (API calls)
- @react-native-async-storage

## 🚀 Distribution

### Google Play Store
1. Create Google Play account
2. Create app listing
3. Upload APK (minimum 2 versions)
4. Fill app store details
5. Submit for review

### Direct Distribution
- Host APK on your server
- Users download and install directly

### GitHub Releases
```bash
gh release create v1.0.0 --notes "First release" app.apk
```

## 🔧 Development

### Start Development Server
```bash
npm start
```

### Run on Android Device/Emulator
```bash
npm run android
```

### Build APK (Expo Go)
```bash
expo build:android
```

## 📱 APK Details

- **Min Android**: 5.0 (API 21)
- **Target Android**: 13 (API 33)
- **File Size**: ~50MB
- **Package Name**: com.inai.app
- **Version Code**: 1
- **Version**: 1.0.0

## ✅ Testing Checklist

- [ ] Login works
- [ ] All 5 navigation tabs accessible
- [ ] Dashboard loads correctly
- [ ] Credits displayed properly
- [ ] Subscriptions show plans
- [ ] Reputation scores load
- [ ] Scan history displays
- [ ] User profile works
- [ ] Logout functionality works
- [ ] API calls successful

## 🐛 Troubleshooting

### Build fails
```bash
rm -rf node_modules
npm install
eas build --platform android --type apk
```

### App won't start
- Check API base URL (103.118.158.92:8080)
- Verify backend is running
- Check network connectivity

### Login issues
- Verify credentials: ak@nuralx.com / 123456
- Check API authentication endpoint
- Review backend logs

## 📞 Support

For issues or questions:
1. Check logs: `npx expo-cli logs`
2. Review README in main project
3. Check GitHub issues

## 🎉 Release

### Current Version: 1.0.0

Build your APK and share with users!

```
APK Location: /mobile_app/app-release.apk
Installation: See "Installation" section above
```
