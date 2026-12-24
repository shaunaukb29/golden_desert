export const config = {
  matcher: ['/', '/sound', '/audio', '/app', '/repair-cost'],
};

export default function middleware(request) {
  const url = new URL(request.url);
  const params = url.searchParams;
  if (
    params.has('make') ||
    params.has('model') ||
    params.has('symptom') ||
    params.has('ref') ||
    params.has('src')
  ) {
    return new Response(
      '<!DOCTYPE html><html lang="en"><head><meta charset="UTF-8"><meta name="robots" content="noindex"><title>410 Gone</title></head><body><h1>410 Gone</h1><p>This page has been permanently removed.</p></body></html>',
      {
        status: 410,
        headers: {
          'Content-Type': 'text/html; charset=utf-8',
          'X-Robots-Tag': 'noindex',
        },
      }
    );
  }
}
