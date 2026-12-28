# CodeAlpha URL Shortener

A simple URL shortener built with Python, Flask and SQLite for the CodeAlpha Backend Development Internship.

## Features

- Accepts long URLs and creates unique 7-character short codes.
- Stores short-code/original-URL mappings in SQLite.
- Redirects visitors from a short URL to its original destination.
- Includes a responsive HTML/CSS frontend and copy button.
- Includes a JSON API endpoint: `POST /api/shorten`.
- Validates URLs and returns a custom 404 page for unknown codes.

## Requirements

- Python 3.9+
- pip

## Run locally

1. Open this project folder in VS Code or a terminal.
2. Create and activate a virtual environment:

   **Windows**
   ```bash
   python -m venv .venv
   .venv\\Scripts\\activate
   ```

   **macOS/Linux**
   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   ```

3. Install dependencies:

   ```bash
   pip install -r requirements.txt
   ```

4. Start the server:

   ```bash
   python app.py
   ```

5. Open `http://127.0.0.1:5000` in your browser.

The SQLite database is created automatically when the application starts.

## API usage

Send a JSON POST request to `http://127.0.0.1:5000/api/shorten`:

```bash
curl -X POST http://127.0.0.1:5000/api/shorten ^
  -H "Content-Type: application/json" ^
  -d "{\"url\":\"https://www.example.com/a/very/long/page\"}"
```

Example success response:

```json
{
  "short_code": "aB12xYz",
  "original_url": "https://www.example.com/a/very/long/page",
  "short_url": "http://127.0.0.1:5000/aB12xYz"
}
```

Open the returned `short_url` to be redirected.

## GitHub upload

Create a GitHub repository named exactly:

`CodeAlpha_URLShortener`

Then, from this project folder:

```bash
git init
git add .
git commit -m "Build CodeAlpha URL Shortener"
git branch -M main
git remote add origin https://github.com/YOUR-USERNAME/CodeAlpha_URLShortener.git
git push -u origin main
```

Replace `YOUR-USERNAME` with your GitHub username.

## Suggested project demo

1. Start the Flask server.
2. Paste a long URL into the input box.
3. Click **Shorten URL**.
4. Copy the generated short link.
5. Open it in a new tab and show that it redirects.
6. Demonstrate the API using Postman or curl.

## Important notes

- This is a local development project. The short links work while the Flask app is running on your computer.
- For public links, deploy the app to a hosting provider and configure a production secret key.
- The Flask development server and `debug=True` are for local development only. Do not use them as a production server.
- Do not commit `database.db`, `.env`, passwords, or secret keys.
