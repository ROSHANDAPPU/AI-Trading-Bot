# 📱 Trading Dashboard Mobile App

## Setup Instructions

### Prerequisites
- Node.js 16+ installed
- React Native CLI: `npm install -g react-native-cli`
- Android Studio (for Android development)
- Xcode (for iOS development - macOS only)

### Installation

1. **Navigate to mobile app directory:**
   ```bash
   cd mobile_dashboard
   ```

2. **Install dependencies:**
   ```bash
   npm install
   ```

3. **iOS Setup (macOS only):**
   ```bash
   cd ios && pod install && cd ..
   ```

4. **Android Setup:**
   - Open Android Studio
   - Open `android` folder as a project
   - Download required SDK versions
   - Create AVD (Android Virtual Device)

### Running the App

#### Android
```bash
npm run android
```

#### iOS (macOS only)
```bash
npm run ios
```

#### Metro Bundler (Development Server)
```bash
npm start
```

### Features

✅ **Real-time Dashboard**
- Account balance and equity
- Performance charts
- AI trading signals
- Open positions overview

✅ **Portfolio Management**
- Multi-asset portfolio view
- Sector allocation breakdown
- Risk metrics
- Rebalancing alerts

✅ **Trading History**
- Complete trade history
- Performance analytics
- Profit/loss tracking
- Export capabilities

✅ **AI Signals**
- Real-time AI predictions
- Confidence levels
- Signal notifications
- Historical accuracy

✅ **Settings & Configuration**
- Trading parameters
- Notification preferences
- Theme selection
- Security settings

### API Integration

The app connects to your localhost trading server:
- **Base URL:** `http://localhost:3001`
- **Endpoints:** Dashboard, Portfolio, Trades, AI Signals
- **Real-time:** WebSocket connections for live updates

### Push Notifications

Configure push notifications for:
- New AI signals
- Trade executions
- Account alerts
- Performance milestones

### Security Features

- Biometric authentication
- Encrypted local storage
- Secure API communication
- Session management

### Troubleshooting

**Metro bundler issues:**
```bash
npx react-native start --reset-cache
```

**Android build issues:**
```bash
cd android && ./gradlew clean && cd ..
```

**iOS build issues:**
```bash
cd ios && xcodebuild clean && cd ..
```

### Build for Production

#### Android APK
```bash
cd android
./gradlew assembleRelease
```

#### iOS App Store
```bash
cd ios
xcodebuild archive -workspace TradingDashboard.xcworkspace -scheme TradingDashboard
```

### App Store Deployment

1. **Android (Google Play Store):**
   - Generate signed APK
   - Upload to Google Play Console
   - Complete app listing
   - Submit for review

2. **iOS (Apple App Store):**
   - Archive in Xcode
   - Upload to App Store Connect
   - Complete app metadata
   - Submit for review

### Custom Themes

The app supports multiple themes:
- Dark mode (default)
- Light mode
- High contrast
- Custom color schemes

### Performance Optimization

- Image optimization
- Bundle size reduction
- Memory management
- Network request caching

---

🚀 **Your mobile trading dashboard is ready!**

Start the development server and begin trading on the go with professional-grade mobile interface.
