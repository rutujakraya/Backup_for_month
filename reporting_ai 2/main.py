"""
Application Entry Point

Starts FastAPI server and registers report APIs.
"""

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from api.report_api import router as report_router
import pyppeteer
import os

app = FastAPI(title="AI Reporting Engine")

# --------------------------------------------------
# REGISTER REPORT API
# --------------------------------------------------
app.include_router(report_router)

# --------------------------------------------------
# SERVE UI
# --------------------------------------------------
app.mount("/", StaticFiles(directory="frontend/build", html=True), name="static")


# --------------------------------------------------
# DOWNLOAD REPORT ENDPOINT
# --------------------------------------------------
@app.get("/download-report")
async def download_report():
    browser = await pyppeteer.launch()
    page = await browser.newPage()
    await page.goto('http://localhost:8000')
    await page.waitForSelector('.min-h-screen')  # Wait for dashboard to load
    pdf = await page.pdf({'format': 'A4'})
    os.makedirs('downloaded_report', exist_ok=True)
    with open('downloaded_report/report.pdf', 'wb') as f:
        f.write(pdf)
    await browser.close()
    return FileResponse('downloaded_report/report.pdf', media_type='application/pdf', filename='report.pdf')


# --------------------------------------------------
# HEALTH CHECK
# --------------------------------------------------
@app.get("/health")
def health():
    return {"status": "Reporting Engine Running"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8000, log_level="info")