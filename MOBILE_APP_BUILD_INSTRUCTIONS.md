# Build and Download INAI APK

## Your Expo Account
- Email: `amgi.cloud1@gmail.com`
- Password: `190125@Abi` (keep this secure!)

## Build APK - Easy Steps

### Step 1: Install EAS CLI
```bash
npm install -g eas-cli
```

### Step 2: Login to Expo
```bash
eas login
```
When prompted:
- Email: `amgi.cloud1@gmail.com`
- Password: `190125@Abi`

### Step 3: Navigate to Mobile App
```bash
cd mobile_app
```

### Step 4: Build APK (Cloud Build - No Android SDK Needed)
```bash
eas build --platform android --profile preview
```

**The build will start in the cloud!** ☁️

### Step 5: Wait for Build to Complete
- Build takes approximately **15-20 minutes**
- You can close your terminal, the build runs in the cloud
- You'll receive an email when ready

### Step 6: Download Your APK

#### Option A: Via Expo Dashboard (Easiest)
1. Visit: https://expo.dev/builds
2. Login with your Expo account
3. Find your INAI build
4. Click "Download"
5. APK downloaded to your Downloads folder ✅

#### Option B: Via Terminal
```bash
eas build:list
# Shows recent builds with download links
```

---

## 📲 Install on Android Device

### Method 1: Direct Installation (Easiest)
1. Download the APK file to your Android phone
2. Open **Files** app
3. Go to **Downloads** folder
4. Tap the **INAI APK** file
5. Select **Install**
6. Allow permissions
7. **Tap "Open"** to launch

### Method 2: ADB Installation
```bash
adb install INAI.apk
```

---

## 🔗 Download Links

After build completes, your APK will be available at:

**Direct Download:**
```
https://expo.dev/builds
```

**Build Status Page:**
```
https://expo.dev/accounts/amgi.cloud/projects/inai-app/builds
```

---

## ⚙️ Build Configuration

**App Details:**
- Name: INAI
- Package: com.inai.app
- Version: 1.0.0
- Min Android: 5.0 (API 21)
- Size: ~50MB

**Login:**
- Email: `ak@nuralx.com`
- Password: `123456`

**API:**
- Server: `http://103.118.158.92:8080`

---

## ✅ Build Checklist

- [ ] Installed EAS CLI
- [ ] Logged into Expo account
- [ ] Ran `eas build --platform android --profile preview`
- [ ] Build completed (check email)
- [ ] Downloaded APK from Expo dashboard
- [ ] Installed on Android device
- [ ] Opened INAI app
- [ ] Logged in with demo account
- [ ] Tested all features

---

## 🎨 Features in APK

✅ Login screen
✅ Dashboard with overview
✅ Credit management
✅ Subscription plans
✅ Reputation intelligence
✅ Scan history
✅ User profile
✅ Real-time API integration
✅ Animated logo
✅ Professional UI

---

## 🐛 Troubleshooting

### Build fails
```bash
# Clear cache and rebuild
rm -rf node_modules
npm install
eas build --platform android --profile preview
```

### Can't login to Expo
- Verify email: `amgi.cloud1@gmail.com`
- Verify password: `190125@Abi`
- Reset password: https://expo.dev/password-reset

### APK won't install
- Enable "Install from Unknown Sources" in phone settings
- Check Android version (min 5.0)
- Clear app cache if updating

### App won't connect to API
- Verify backend is running: http://103.118.158.92:8080/health
- Check network connection
- Verify API URL in code: `http://103.118.158.92:8080`

---

## 📤 Share Your APK

### Option 1: Direct File Share
- Send APK file to friends/colleagues
- They install directly

### Option 2: GitHub Release
```bash
gh release create v1.0.0 --notes "INAI v1.0.0" INAI.apk
```
Users download from: https://github.com/mabishek7272/inai-business-conAIxn/releases

### Option 3: Google Play Store
- Create Play Store account
- Upload APK to store
- Get official app listing
- Users install from Play Store

### Option 4: Host on Server
- Upload APK to your server
- Share download link
- Users download and install

---

## 📱 APK File Information

- **Filename**: `app-release-v1.0.0.apk` (or similar)
- **Size**: ~50MB
- **Package**: com.inai.app
- **Supports**: Android 5.0 - 13+

---

## 🎯 Next Steps

1. **Build APK** using the instructions above
2. **Download APK** from Expo dashboard
3. **Install on device** 
4. **Share with users** using one of the methods above
5. **Monitor usage** via backend analytics

---

## 💡 Pro Tips

- ✅ Save the APK file in a secure location
- ✅ Version your APKs (v1.0.0, v1.0.1, etc.)
- ✅ Test on multiple devices
- ✅ Keep your Expo credentials secure
- ✅ Monitor Expo dashboard for build history

---

**Your APK is ready to build! Start with Step 1 above.** 🚀
