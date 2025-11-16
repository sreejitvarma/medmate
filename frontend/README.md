# MedMate React Frontend

Modern, responsive React frontend for the MedMate medication management system.

## 🎨 Features

- **Modern UI**: Built with React 18, TypeScript, and Tailwind CSS
- **Responsive Design**: Works seamlessly on desktop, tablet, and mobile
- **Dual Dashboards**: Separate interfaces for caregivers and patients
- **Real-time Updates**: Live medication tracking and adherence monitoring
- **Secure Authentication**: JWT-based auth with protected routes
- **Beautiful Icons**: Using Lucide React icon library

## 🚀 Quick Start

### Prerequisites

- Node.js 18+ and npm
- Backend API running on http://localhost:8000

### Installation

1. **Install dependencies**:
   ```bash
   cd frontend
   npm install
   ```

2. **Start development server**:
   ```bash
   npm run dev
   ```

3. **Open your browser**:
   Navigate to http://localhost:5173

### Build for Production

```bash
npm run build
npm run preview  # Preview production build
```

## 📁 Project Structure

```
frontend/
├── src/
│   ├── components/          # Reusable components
│   │   └── ProtectedRoute.tsx
│   ├── context/             # React context providers
│   │   └── AuthContext.tsx
│   ├── pages/               # Page components
│   │   ├── LoginPage.tsx
│   │   ├── CaregiverDashboard.tsx
│   │   └── PatientDashboard.tsx
│   ├── services/            # API service layer
│   │   ├── api.ts
│   │   ├── authService.ts
│   │   ├── caregiverService.ts
│   │   └── patientService.ts
│   ├── types/               # TypeScript type definitions
│   │   └── index.ts
│   ├── App.tsx              # Main app component
│   ├── main.tsx             # Entry point
│   └── index.css            # Global styles
├── package.json
├── tsconfig.json
├── vite.config.ts
└── tailwind.config.js
```

## 🎯 Usage

### Login

1. Open http://localhost:5173
2. Select user type (Caregiver or Patient)
3. Enter credentials:

**Demo Caregiver**:
- Email: `demo@medmate.com`
- Password: `demo123456`

**Demo Patient**:
- Email: `bob.patient@medmate.com`
- Password: `patient123`

### Caregiver Dashboard

- View all patients in sidebar
- Select a patient to see their details
- Switch between tabs:
  - **Medications**: View and manage patient medications
  - **Today's Schedule**: See today's medication schedule
  - **Adherence**: View 7-day adherence statistics

### Patient Dashboard

- View summary cards with adherence stats
- Switch between tabs:
  - **Today's Schedule**: See and mark doses as taken/missed
  - **All Medications**: View complete medication list
  - **My Progress**: View 7-day adherence charts

## 🛠️ Technologies

- **React 18**: Modern React with hooks
- **TypeScript**: Type-safe JavaScript
- **Vite**: Fast build tool and dev server
- **Tailwind CSS**: Utility-first CSS framework
- **React Router**: Client-side routing
- **Axios**: HTTP client for API calls
- **Lucide React**: Beautiful icon library

## 🔧 Configuration

### API Proxy

The dev server proxies `/api` requests to `http://localhost:8000`. To change this:

Edit `vite.config.ts`:
```typescript
server: {
  proxy: {
    '/api': {
      target: 'http://your-backend-url:port',
      changeOrigin: true,
      rewrite: (path) => path.replace(/^\/api/, ''),
    },
  },
},
```

### Tailwind Colors

Customize primary colors in `tailwind.config.js`:
```javascript
theme: {
  extend: {
    colors: {
      primary: {
        // Your custom colors
      },
    },
  },
},
```

## 📱 Screenshots

### Login Page
- Clean, modern design with role toggle
- Demo credentials displayed
- Responsive layout

### Caregiver Dashboard
- Patient list sidebar
- Tabbed interface for different views
- Real-time adherence tracking
- Medication management

### Patient Dashboard
- Summary cards with key metrics
- Today's schedule with action buttons
- Progress tracking with visual charts
- Mobile-friendly design

## 🎨 Key Components

### LoginPage
- User type toggle (Caregiver/Patient)
- Form validation
- Error handling
- Demo account display

### CaregiverDashboard
- Patient list with selection
- Multi-tab interface
- Medication management
- Schedule viewing
- Adherence monitoring

### PatientDashboard
- Personal medication view
- Dose marking functionality
- Progress visualization
- Today's schedule

### ProtectedRoute
- Route protection based on auth status
- Redirect to login if unauthorized
- User type validation

### AuthContext
- Global authentication state
- Login/logout functionality
- Token management
- Auto-loading user profile

## 🔐 Security

- JWT tokens stored in localStorage
- Axios interceptor adds auth headers automatically
- Protected routes prevent unauthorized access
- Automatic token refresh on page reload

## 📦 Dependencies

### Production
- `react`: ^18.2.0
- `react-dom`: ^18.2.0
- `react-router-dom`: ^6.20.0
- `axios`: ^1.6.2
- `lucide-react`: ^0.294.0

### Development
- `@types/react`: ^18.2.43
- `@types/react-dom`: ^18.2.17
- `@vitejs/plugin-react`: ^4.2.1
- `typescript`: ^5.2.2
- `vite`: ^5.0.8
- `tailwindcss`: ^3.3.6
- `autoprefixer`: ^10.4.16
- `postcss`: ^8.4.32

## 🚀 Deployment

### Build for Production
```bash
npm run build
```

This creates an optimized build in the `dist/` directory.

### Deploy to Static Hosting

The built files can be deployed to:
- Vercel
- Netlify
- GitHub Pages
- AWS S3 + CloudFront
- Any static hosting service

### Environment Variables

For production, set the API URL:

Create `.env.production`:
```
VITE_API_URL=https://your-api-domain.com
```

Update `src/services/api.ts`:
```typescript
const API_BASE_URL = import.meta.env.VITE_API_URL || '/api';
```

## 🐛 Troubleshooting

### Port already in use
```bash
# Kill process on port 5173
lsof -ti:5173 | xargs kill -9

# Or use a different port
npm run dev -- --port 3000
```

### API Connection Issues
- Ensure backend is running on http://localhost:8000
- Check CORS settings in backend
- Verify proxy configuration in vite.config.ts

### Build Errors
```bash
# Clear cache and reinstall
rm -rf node_modules package-lock.json
npm install
npm run build
```

## 📄 License

This project is part of the MedMate medication management system.

## 👥 Contributing

This is a portfolio/educational project. Feel free to fork and enhance!

---

**Built with ❤️ using React + TypeScript + Tailwind CSS**
