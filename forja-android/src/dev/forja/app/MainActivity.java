package dev.forja.app;

import android.Manifest;
import android.app.Activity;
import android.app.Notification;
import android.app.NotificationChannel;
import android.app.NotificationManager;
import android.app.PendingIntent;
import android.content.SharedPreferences;
import android.content.pm.PackageManager;
import android.os.Build;
import android.webkit.JavascriptInterface;
import android.content.ActivityNotFoundException;
import android.content.Intent;
import android.net.Uri;
import android.os.Bundle;
import android.view.ViewGroup;
import android.webkit.RenderProcessGoneDetail;
import android.webkit.WebChromeClient;
import android.webkit.WebResourceRequest;
import android.webkit.WebResourceResponse;
import android.webkit.WebSettings;
import android.webkit.WebView;
import android.webkit.WebViewClient;

import java.io.IOException;
import java.io.InputStream;
import java.util.HashMap;
import java.util.Map;

/**
 * A WebView over the bundled UI in assets/web. The UI is served from the
 * reserved appassets.androidplatform.net origin so it is a secure context:
 * module workers, fetch and localStorage behave as they do on the web site.
 * Course data comes from the published site and learner code runs in Pyodide.
 */
public class MainActivity extends Activity {
    static final String HOST = "appassets.androidplatform.net";
    static final String ORIGIN = "https://" + HOST + "/";

    static final String EXTRA_ROUTE = "forja_route";
    private static final java.util.regex.Pattern ROUTE = Notifier.ROUTE;

    private WebView web;
    private volatile String pageUrl;   // written on the UI thread, read from the JS bridge thread
    private boolean pageReady = false;
    private String pendingRoute;

    @Override
    protected void onCreate(Bundle state) {
        super.onCreate(state);
        Notifier.createChannels(this);
        StreakReceiver.schedule(this);
        web = createWeb();
        setContentView(web);
        // A notification tap only counts on a fresh launch, not on recreation or relaunch from recents.
        if (state == null && (getIntent().getFlags() & Intent.FLAG_ACTIVITY_LAUNCHED_FROM_HISTORY) == 0) takeRoute(getIntent());
        else stripRoute(getIntent());
        if (state != null) web.restoreState(state);
        else web.loadUrl(ORIGIN + "index.html");
    }

    @Override
    protected void onNewIntent(Intent intent) {
        super.onNewIntent(intent);
        takeRoute(intent);
        deliverRoute();
    }

    private void takeRoute(Intent intent) {
        String r = intent == null ? null : intent.getStringExtra(EXTRA_ROUTE);
        stripRoute(intent);
        if (r != null && ROUTE.matcher(r).matches()) pendingRoute = r;
    }

    /** Replace the activity's intent with a copy that no longer carries the route. */
    private void stripRoute(Intent intent) {
        if (intent == null) return;
        Intent copy = new Intent(intent);
        copy.removeExtra(EXTRA_ROUTE);
        setIntent(copy);
    }

    /** Hand a notification deep link to the UI once the page has loaded (cold or warm start). */
    private void deliverRoute() {
        if (!pageReady || pendingRoute == null) return;
        String r = pendingRoute; pendingRoute = null;
        // r matched [a-z0-9:-] so it is safe inside a JS string literal.
        web.evaluateJavascript("window.forjaOpen && window.forjaOpen('" + r + "')", null);
    }

    private boolean hasNotifyPermission() {
        return Build.VERSION.SDK_INT < 33
            || checkSelfPermission(Manifest.permission.POST_NOTIFICATIONS) == PackageManager.PERMISSION_GRANTED;
    }

    private boolean notificationsOn() {
        NotificationManager nm = getSystemService(NotificationManager.class);
        if (!nm.areNotificationsEnabled()) return false;
        android.app.NotificationChannel ch = nm.getNotificationChannel(Notifier.STAGES);
        return ch == null || ch.getImportance() != NotificationManager.IMPORTANCE_NONE;
    }

    private boolean asked() { return getSharedPreferences("forja", MODE_PRIVATE).getBoolean("asked_notify", false); }

    /** First-time ask from a stage completion: one system dialog, never repeated automatically. */
    private void askOnce() {
        if (Build.VERSION.SDK_INT < 33 || hasNotifyPermission() || asked()) return;
        runOnUiThread(this::showPermissionDialog);
    }

    private void showPermissionDialog() {
        getSharedPreferences("forja", MODE_PRIVATE).edit().putBoolean("asked_notify", true).apply();
        requestPermissions(new String[] { Manifest.permission.POST_NOTIFICATIONS }, 7);
    }

    /** User-initiated (Profile toggle): dialog if the system will still show it, else system settings. */
    private void requestOrSettings() {
        runOnUiThread(() -> {
            if (!hasNotifyPermission()) {
                if (Build.VERSION.SDK_INT >= 33 && (!asked() || shouldShowRequestPermissionRationale(Manifest.permission.POST_NOTIFICATIONS))) showPermissionDialog();
                else openNotificationSettings();
            } else if (!notificationsOn()) openNotificationSettings();
            else reportPermission();
        });
    }

    private void openNotificationSettings() {
        try {
            startActivity(new Intent(android.provider.Settings.ACTION_APP_NOTIFICATION_SETTINGS)
                .putExtra(android.provider.Settings.EXTRA_APP_PACKAGE, getPackageName()));
        } catch (ActivityNotFoundException ignored) { /* no settings app */ }
    }

    private void reportPermission() {
        if (web == null) return;
        web.evaluateJavascript("window.forjaNotifyPermission && window.forjaNotifyPermission(" + (hasNotifyPermission() && notificationsOn()) + ")", null);
    }

    @Override
    public void onRequestPermissionsResult(int code, String[] perms, int[] results) {
        super.onRequestPermissionsResult(code, perms, results);
        reportPermission();
    }

    @Override
    protected void onResume() {
        super.onResume();
        reportPermission();   // the user may have changed it in system settings
    }

    /** Only the bundled UI origin may call the bridge. pageUrl is a UI-thread snapshot; WebView itself must not be touched here. */
    private boolean trusted() {
        try {
            String u = pageUrl;
            return u != null && "https".equals(Uri.parse(u).getScheme()) && HOST.equals(Uri.parse(u).getHost());
        } catch (RuntimeException e) { return false; }
    }

    private class Bridge {
        @JavascriptInterface
        public boolean canNotify() {
            return trusted() && hasNotifyPermission() && notificationsOn();
        }

        @JavascriptInterface
        public void requestNotify() {
            if (trusted()) requestOrSettings();
        }

        @JavascriptInterface
        public void notify(String title, String body, String deepLink) { post(Notifier.STAGES, title, body, deepLink); }

        @JavascriptInterface
        public void notifyStreak(String title, String body, String deepLink) { post(Notifier.STREAK, title, body, deepLink); }

        private void post(String channel, String title, String body, String deepLink) {
            if (!trusted()) return;
            if (!hasNotifyPermission()) {
                // Ask once, the first time something is worth notifying; never nag after that.
                askOnce();
                return;
            }
            String route = deepLink != null && ROUTE.matcher(deepLink).matches() ? deepLink : "";
            int id = route.isEmpty() ? (title + body).hashCode() : (channel + route).hashCode();
            Notifier.post(MainActivity.this, channel, id, title, body, route);
        }

        /** Streak state for the evening reminder (same definition as the UI's streak()). */
        @JavascriptInterface
        public void syncStreak(int streak, String lastActiveDay, String nextRoute, String nextLabel) {
            if (!trusted()) return;
            String day = lastActiveDay != null && lastActiveDay.matches("\\d{4}-\\d{2}-\\d{2}") ? lastActiveDay : "";
            String route = nextRoute != null && ROUTE.matcher(nextRoute).matches() ? nextRoute : "";
            String label = nextLabel == null ? "" : nextLabel.substring(0, Math.min(120, nextLabel.length()));
            StreakReceiver.prefs(MainActivity.this).edit().putInt("streak", Math.max(0, streak))
                .putString("last_active", day).putString("next_route", route).putString("next_label", label).apply();
            StreakReceiver.schedule(MainActivity.this);
        }

        @JavascriptInterface
        public void setStreakReminder(boolean on, int hour) {
            if (!trusted()) return;
            StreakReceiver.prefs(MainActivity.this).edit().putBoolean("remind_on", on).putInt("remind_hour", hour).apply();
            StreakReceiver.schedule(MainActivity.this);
        }

        /** Debug builds only: fire the reminder logic now. */
        @JavascriptInterface
        public boolean testReminder() {
            return trusted() && (getApplicationInfo().flags & android.content.pm.ApplicationInfo.FLAG_DEBUGGABLE) != 0
                && StreakReceiver.remind(MainActivity.this, true);
        }
    }

    private WebView createWeb() {
        WebView w = new WebView(this);
        w.setBackgroundColor(0xFF090A0C);
        WebSettings s = w.getSettings();
        s.setJavaScriptEnabled(true);
        s.setDomStorageEnabled(true);
        s.setDatabaseEnabled(true);
        s.setAllowFileAccess(false);
        s.setAllowContentAccess(false);
        s.setMediaPlaybackRequiresUserGesture(true);
        s.setTextZoom(100);
        s.setSupportZoom(false);
        s.setBuiltInZoomControls(false);
        s.setDisplayZoomControls(false);
        if ((getApplicationInfo().flags & android.content.pm.ApplicationInfo.FLAG_DEBUGGABLE) != 0)
            WebView.setWebContentsDebuggingEnabled(true);
        w.setWebChromeClient(new WebChromeClient());
        w.setWebViewClient(new Client());
        w.addJavascriptInterface(new Bridge(), "ForjaNative");
        return w;
    }

    @Override
    protected void onSaveInstanceState(Bundle out) {
        super.onSaveInstanceState(out);
        web.saveState(out);
    }

    @Override
    @SuppressWarnings("deprecation")
    public void onBackPressed() {
        // The UI owns its own screen stack; it answers whether it consumed back.
        web.evaluateJavascript("window.forjaBack ? window.forjaBack() : false", value -> {
            if (!"true".equals(value)) finish();
        });
    }

    private class Client extends WebViewClient {
        @Override
        public void doUpdateVisitedHistory(WebView view, String url, boolean isReload) { pageUrl = url; }

        @Override
        public void onPageFinished(WebView view, String url) {
            pageUrl = url;
            pageReady = true;
            deliverRoute();
        }

        @Override
        public void onPageStarted(WebView view, String url, android.graphics.Bitmap icon) {
            pageUrl = url;
            pageReady = false;
        }

        @Override
        public boolean shouldOverrideUrlLoading(WebView view, WebResourceRequest req) {
            Uri url = req.getUrl();
            if (HOST.equals(url.getHost())) return false;
            String scheme = url.getScheme();
            if ("http".equals(scheme) || "https".equals(scheme)) {
                try { startActivity(new Intent(Intent.ACTION_VIEW, url)); }
                catch (ActivityNotFoundException ignored) { /* no browser installed */ }
            }
            return true;
        }

        @Override
        public boolean onRenderProcessGone(WebView view, RenderProcessGoneDetail detail) {
            // The renderer died (crash or OOM kill): replace the WebView instead of crashing the app.
            ViewGroup parent = (ViewGroup) view.getParent();
            if (parent != null) parent.removeView(view);
            view.destroy();
            pageUrl = null; pageReady = false;
            web = createWeb();
            setContentView(web);
            web.loadUrl(ORIGIN + "index.html");
            return true;
        }

        @Override
        public WebResourceResponse shouldInterceptRequest(WebView view, WebResourceRequest req) {
            Uri url = req.getUrl();
            if (!HOST.equals(url.getHost())) return null;
            String path = url.getPath();
            if (path == null || path.equals("/")) path = "/index.html";
            if (path.contains("..")) return notFound();
            try {
                InputStream in = getAssets().open("web" + path);
                Map<String, String> headers = new HashMap<>();
                headers.put("Cache-Control", "no-cache");
                headers.put("Access-Control-Allow-Origin", "*");
                return new WebResourceResponse(mime(path), "utf-8", 200, "OK", headers, in);
            } catch (IOException e) {
                return notFound();
            }
        }
    }

    private static WebResourceResponse notFound() {
        return new WebResourceResponse("text/plain", "utf-8", 404, "Not Found",
                new HashMap<>(), null);
    }

    private static String mime(String path) {
        if (path.endsWith(".html")) return "text/html";
        if (path.endsWith(".js") || path.endsWith(".mjs")) return "text/javascript";
        if (path.endsWith(".css")) return "text/css";
        if (path.endsWith(".svg")) return "image/svg+xml";
        if (path.endsWith(".json")) return "application/json";
        if (path.endsWith(".png")) return "image/png";
        if (path.endsWith(".woff2")) return "font/woff2";
        return "application/octet-stream";
    }
}
