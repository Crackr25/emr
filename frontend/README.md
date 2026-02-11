# EMR Frontend - React + TypeScript + Vite

Strict TypeScript frontend for the HIPAA-compliant EMR system with PDF analysis and ICD-10 code extraction.

## Features

- ✅ **Strict TypeScript** - Full type safety with strict mode enabled
- ✅ **React 18** - Modern React with hooks
- ✅ **Vite** - Fast development and build tooling
- ✅ **Tailwind CSS** - Utility-first CSS framework
- ✅ **Axios** - HTTP client with interceptors
- ✅ **React Router** - Client-side routing with protected routes
- ✅ **JWT Authentication** - Automatic token attachment to requests
- ✅ **PDF Upload** - File validation and upload component
- ✅ **ICD-10 Display** - Color-coded table with relevance levels

## Setup Instructions

### 1. Install Dependencies

```powershell
cd c:\Users\CK-2\Desktop\emr\frontend
npm install
```

### 2. Start Development Server

```powershell
npm run dev
```

The frontend will be available at: `http://localhost:3000`

### 3. Build for Production

```powershell
npm run build
```

## Project Structure

```
frontend/
├── src/
│   ├── components/
│   │   ├── Login.tsx          # Login page with form validation
│   │   ├── Dashboard.tsx      # Main dashboard with PDF upload
│   │   └── FileUpload.tsx     # Generic PDF file upload component
│   ├── api.ts                 # Axios configuration with types
│   ├── App.tsx                # Main app with routing
│   ├── main.tsx               # Entry point
│   ├── index.css              # Tailwind CSS imports
│   └── vite-env.d.ts          # Vite type definitions
├── index.html
├── package.json
├── tsconfig.json              # TypeScript configuration
├── vite.config.ts             # Vite configuration
├── tailwind.config.js         # Tailwind CSS configuration
└── postcss.config.js          # PostCSS configuration
```

## Type Definitions

### AuthResponse
```typescript
interface AuthResponse {
  access_token: string;
  token_type: string;
}
```

### ICD10Code
```typescript
interface ICD10Code {
  code: string;
  description: string;
  relevance: 'High' | 'Medium' | 'Low';
}
```

### PDFAnalysisResponse
```typescript
interface PDFAnalysisResponse {
  filename: string;
  page_count: number;
  extracted_text_length: number;
  icd10_codes: ICD10Code[];
  analysis_summary: string | null;
}
```

### User
```typescript
interface User {
  id: number;
  email: string;
  role: 'admin' | 'doctor' | 'nurse';
  is_active: boolean;
  created_at: string;
  updated_at: string;
}
```

## API Configuration

The `api.ts` file provides:

- **Automatic token attachment** - JWT token from localStorage is automatically added to all requests
- **Request interceptor** - Adds `Authorization: Bearer <token>` header
- **Response interceptor** - Handles 401 errors and redirects to login
- **Type-safe API calls** - All API functions have strict TypeScript types

## Components

### Login.tsx
- Strict form event typing (`React.FormEvent<HTMLFormElement>`)
- Email and password validation
- Error handling with typed axios errors
- Saves token and user data to localStorage
- Redirects to dashboard on success

### Dashboard.tsx
- Protected route (requires authentication)
- Displays user information
- File upload integration
- Results display with color-coded table
- Logout functionality

### FileUpload.tsx
- Generic component for PDF uploads
- File type validation (PDF only)
- File size validation (max 10MB)
- Loading state handling
- Error display

## Tailwind CSS Classes

### Relevance Level Colors

- **High** - `bg-red-100 text-red-800 border-red-200` (Red)
- **Medium** - `bg-yellow-100 text-yellow-800 border-yellow-200` (Yellow)
- **Low** - `bg-green-100 text-green-800 border-green-200` (Green)

### Row Background Colors

- **High** - `bg-red-50`
- **Medium** - `bg-yellow-50`
- **Low** - `bg-green-50`

## Usage Example

### 1. Login
```typescript
// Navigate to http://localhost:3000/login
// Enter credentials:
// Email: doctor@emr.com
// Password: doctor123
```

### 2. Upload PDF
```typescript
// On dashboard, click "Choose File"
// Select a medical PDF document
// Click "Analyze PDF"
// View ICD-10 codes sorted by priority
```

### 3. View Results
The table displays:
- Priority number (1, 2, 3...)
- ICD-10 code (e.g., E11.9)
- Description (e.g., "Type 2 diabetes mellitus without complications")
- Relevance badge (High/Medium/Low with color coding)

## Development Notes

- All TypeScript errors shown in the IDE are expected until `npm install` is run
- The proxy configuration in `vite.config.ts` forwards `/api` requests to `http://localhost:8000`
- Protected routes automatically redirect to login if not authenticated
- Token expiration is handled automatically by the response interceptor

## Scripts

- `npm run dev` - Start development server
- `npm run build` - Build for production
- `npm run preview` - Preview production build

## Browser Support

- Chrome (latest)
- Firefox (latest)
- Safari (latest)
- Edge (latest)

## Next Steps

- Add loading skeletons
- Implement toast notifications
- Add pagination for large result sets
- Export results to CSV/PDF
- Add search and filter functionality
- Implement dark mode
