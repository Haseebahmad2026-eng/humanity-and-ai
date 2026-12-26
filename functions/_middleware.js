// Block internal build files from public serving; everything else static.
// Also serve /og/<slug>.jpg share images: Facebook/X do not render SVG
// og:images, and article photos are JPEGs embedded in people/*.svg
// (the GitHub publishing route is text-only), so decode and serve the JPEG.
const OG_COVER_SLUG = "ai-and-humanity";

export async function onRequest(context) {
  const url = new URL(context.request.url);
  const { pathname } = url;
  if (/^\/(tools|templates|promotion)(\/|$)/.test(pathname) || /\.md$/i.test(pathname)) {
    return new Response("Not found", { status: 404, headers: { "content-type": "text/plain; charset=utf-8", "x-content-type-options": "nosniff" } });
  }
  const og = pathname.match(/^\/og\/([a-z0-9-]+)\.jpg$/);
  if (og) {
    try {
      const slug = og[1] === "cover" ? OG_COVER_SLUG : og[1];
      const assetUrl = new URL(`/assets/images/articles/people/${slug}.svg`, url.origin);
      const asset = await context.env.ASSETS.fetch(assetUrl);
      if (asset.ok) {
        const svg = await asset.text();
        const m = svg.match(/data:image\/jpeg;base64,([A-Za-z0-9+/=]+)/);
        if (m) {
          const bin = atob(m[1]);
          const bytes = new Uint8Array(bin.length);
          for (let i = 0; i < bin.length; i++) bytes[i] = bin.charCodeAt(i);
          return new Response(bytes, {
            headers: {
              "content-type": "image/jpeg",
              "cache-control": "public, max-age=86400",
              "x-content-type-options": "nosniff",
            },
          });
        }
      }
    } catch (e) {
      // fall through to 404 rather than breaking the site
    }
    return new Response("Not found", { status: 404, headers: { "content-type": "text/plain; charset=utf-8" } });
  }
  return context.next();
}
