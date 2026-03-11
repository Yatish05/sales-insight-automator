# Sales Insight Automator

A full-stack, AI-powered application that seamlessly analyzes tabular sales data (CSV/Excel) and delivers professional narrative insights directly to a user's inbox.

## Project Architecture

The **Sales Insight Automator** is composed of two primary containerized services:

1. **Frontend (`/frontend`)**: A modern, single-page React application built with Next.js and styled intricately with Tailwind CSS v4. It parses initial form uploads, limits sizes, and drives the interactive state of requests.
2. **Backend (`/backend`)**: A highly concurrent Python FastAPI service. It utilizes Pandas for robust exploratory parsing of the uploaded data streams and constructs metrics (Top Products, Total Revenue). It communicates with the Google Gemini API to retrieve structured narrative business intelligence and relays this dynamically formatted document natively via SMTP.

## Repository Contents

*   `backend/Dockerfile` - Linux Alpine container definition for the Python API.
*   `frontend/Dockerfile` - Node 20+ container definition for the React UI.
*   `docker-compose.yml` - Orchestration file defining the multi-container stack and network configurations.
*   `.github/workflows/ci.yml` - Continuous integration pipeline verifying build steps and static lints.
*   `.env.example` - Template schema for required runtime credentials.

## Environment Configuration

A `.env` file must be present at the root of the Backend application or explicitly passed during runtime. You can construct one from the provided template:

```bash
cp .env.example .env
```

**Required `backend/.env` Values:**
```env
# Gemini Configuration
GEMINI_API_KEY="AIzaSyYourKeyHere"

# SMTP Configuration (Example: Gmail App Passwords)
SMTP_SERVER="smtp.gmail.com"
SMTP_PORT=587                 
SMTP_USERNAME="your-email@gmail.com"   
SMTP_PASSWORD="your-app-password"          
SMTP_FROM_EMAIL="your-email@gmail.com" 

# Frontend Settings (Optional overrides for routing logic)           
NEXT_PUBLIC_API_URL="http://localhost:8000"
```

## Running the Application Locally (Docker Compose)

The easiest way to boot the stack is via standard Docker containers. Ensure you have Docker and Docker Compose installed locally.

1. Ensure your `.env` file credentials are fully populated in the `/backend` directory.
2. From the root of the repository, execute:
   ```bash
   docker compose up --build
   ```
3. Docker will automatically install dependencies and expose the network surfaces:
   * **Frontend Application**: Accessible live at [http://localhost:3000](http://localhost:3000)
   * **Backend API & Swagger Docs**: Accessible live at [http://localhost:8000/docs](http://localhost:8000/docs)

## API Communication Details

The Next.js frontend is configured statically through the `docker-compose.yml` environment variable block (`NEXT_PUBLIC_API_URL`) to execute client-side XHR `fetch()` API POSTs bound towards `http://localhost:8000/api/v1/analyze`, simulating standard micro-service proxy communication limits.

## Production Deployment Flow

1. **Frontend**: Import the `/frontend` directory directly into Next.js optimized hosting (e.g., Vercel or Netlify). Ensure `NEXT_PUBLIC_API_URL` is set to the live hostname of your backend API.
2. **Backend**: Provide the `/backend` directory's `Dockerfile` to a fully managed container service runtime (e.g., Google Cloud Run, AWS AppRunner, Render). Supply the sensitive `.env` secrets into the production container's securely hosted environment variable fields.
