// Canonical host redirect: www.runixcloud.io -> https://runixcloud.io (301).
// Cloudflare Pages _redirects does not support hostname matching, so this
// middleware enforces the apex domain while passing all other requests through.
export async function onRequest(context) {
  const url = new URL(context.request.url);
  if (url.hostname === "www.runixcloud.io") {
    url.hostname = "runixcloud.io";
    url.protocol = "https:";
    return Response.redirect(url.toString(), 301);
  }
  return context.next();
}
