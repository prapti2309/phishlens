# PhishLens — Local Development Guide

## Prerequisites
- **Node.js:** v26.2.0+ (`npm` 11.13.0+)
- **Python:** 3.12+ (`.venv` at repo root)
- **Wrangler CLI:** Installed locally in `apps/api/node_modules/.bin/wrangler`

## Start Local Services
1. **Python Inference Service (`http://127.0.0.1:8000`):**
   ```powershell
   npm run dev:inference
   ```
2. **Cloudflare Workers API (`http://127.0.0.1:8787`):**
   ```powershell
   npm run dev:api
   ```
3. **React Frontend (`http://localhost:5173`):**
   ```powershell
   npm run dev:web
   ```

## Local D1 Migration
```powershell
npm --prefix apps/api exec wrangler -- d1 migrations apply phishlens-db-dev --local
```
