export default function handler(req, res) {
  res
    .status(410)
    .setHeader('Content-Type', 'text/html; charset=utf-8')
    .setHeader('X-Robots-Tag', 'noindex')
    .send(
      '<!DOCTYPE html><html lang="en"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex"><title>410 Gone – Carithm</title></head><body style="font-family:system-ui,sans-serif;display:flex;align-items:center;justify-content:center;min-height:100vh;margin:0;background:#f8f9fa;color:#333"><div style="text-align:center;padding:2rem"><h1 style="font-size:3.5rem;margin:0;color:#e53e3e">410</h1><p style="font-size:1.1rem;margin:1rem 0">410 &ndash; This page has been permanently removed.</p></div></body></html>'
    );
}
