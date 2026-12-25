// Block internal build files from public serving; everything else static.
export async function onRequest(context) {
  const { pathname } = new URL(context.request.url);
  if (/^\/(tools|templates|promotion)(\/|$)/.test(pathname) || /\.md$/i.test(pathname)) {
    return new Response("Not found", { status: 404, headers: { "content-type": "text/plain; charset=utf-8", "x-content-type-options": "nosniff" } });
  }
  return context.next();
}
