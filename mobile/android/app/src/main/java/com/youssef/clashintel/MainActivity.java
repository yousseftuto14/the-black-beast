package com.youssef.clashintel;

import android.app.Activity;
import android.app.Notification;
import android.app.NotificationChannel;
import android.app.NotificationManager;
import android.content.Context;
import android.content.Intent;
import android.content.SharedPreferences;
import android.content.pm.PackageManager;
import android.net.ConnectivityManager;
import android.net.NetworkInfo;
import android.net.Uri;
import android.os.Build;
import android.os.Bundle;
import android.webkit.JavascriptInterface;
import android.webkit.ValueCallback;
import android.webkit.WebChromeClient;
import android.webkit.WebResourceError;
import android.webkit.WebResourceRequest;
import android.webkit.WebSettings;
import android.webkit.WebView;
import android.webkit.WebViewClient;
import android.widget.Toast;

import org.json.JSONArray;
import org.json.JSONObject;

import java.io.BufferedReader;
import java.io.InputStreamReader;
import java.net.HttpURLConnection;
import java.net.URL;
import java.nio.charset.StandardCharsets;
import java.util.Arrays;
import java.util.HashSet;
import java.util.Set;
import java.util.concurrent.CountDownLatch;
import java.util.concurrent.Executors;
import java.util.concurrent.TimeUnit;

/** Activité principale : WebView plein écran + pont natif pour l'API et les médias. */
public class MainActivity extends Activity {

    private static final int REQUEST_FILE = 1001;
    private static final int REQUEST_PERMISSIONS = 1002;
    private static final int REQUEST_NOTIFICATIONS = 1003;
    private static final String CHANNEL_ID = "blackbeast_chat";
    private static final String API_BASE = "https://api.clashroyale.com/v1/";
    private static final Set<String> METHODS_WITH_PAYLOAD = new HashSet<>(Arrays.asList(
            "saveSettings", "saveNick", "apiGet", "notify", "openExternal"));
    // L'APK final charge le site en ligne : les mises à jour de l'interface
    // sont visibles sur le téléphone sans réinstaller l'application.
    private static final String REMOTE_URL = "file:///android_asset/index.html";

    private WebView web;
    private ValueCallback<Uri[]> filePathCallback;
    private SharedPreferences prefs;
    private UpdateController updates;

    @Override
    protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        prefs = getSharedPreferences("clash_intel", Context.MODE_PRIVATE);
        updates = new UpdateController(this);
        createNotificationChannel();

        web = new WebView(this);
        setContentView(web);

        WebSettings s = web.getSettings();
        s.setJavaScriptEnabled(true);
        s.setDomStorageEnabled(true);
        s.setDatabaseEnabled(true);
        s.setAllowFileAccess(true);
        s.setAllowContentAccess(true);
        s.setLoadWithOverviewMode(true);
        s.setUseWideViewPort(true);
        s.setMediaPlaybackRequiresUserGesture(false);
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.JELLY_BEAN) {
            s.setAllowUniversalAccessFromFileURLs(true);
            s.setAllowFileAccessFromFileURLs(true);
        }

        web.addJavascriptInterface(new Bridge(), "AndroidBridge");
        // Canal Flutter optionnel : sans SDK Flutter / BinaryMessenger, l'appel est un no-op sûr.
        FlutterUpdateChannel.attachIfAvailable(this, updates);
        web.setWebViewClient(new WebViewClient() {
            @Override
            public boolean shouldOverrideUrlLoading(WebView view, WebResourceRequest request) {
                Uri uri = request.getUrl();
                String scheme = uri.getScheme();
                if ("http".equals(scheme) || "https".equals(scheme)) {
                    if (uri.getPath() != null && uri.getPath().endsWith("/download/app.apk")) {
                        try {
                            JSONObject o = new JSONObject();
                            o.put("url", uri.toString());
                            String result = new Bridge().call("downloadUpdate", o.toString());
                            boolean started = result != null && result.contains("\"ok\":true");
                            Toast.makeText(MainActivity.this, started
                                    ? "Téléchargement de la mise à jour lancé"
                                    : "Lien de mise à jour refusé (HTTPS requis)", Toast.LENGTH_SHORT).show();
                        } catch (Exception ignored) {}
                        return true;
                    }
                    if (uri.toString().contains("127.0.0.1") || uri.toString().contains("localhost")) {
                        return false;
                    }
                    startActivity(new Intent(Intent.ACTION_VIEW, uri));
                    return true;
                }
                return false;
            }

            private boolean fallbackTried = false;
            @Override
            public void onReceivedError(WebView view, WebResourceRequest request, WebResourceError error) {
                if (!fallbackTried && request != null && request.isForMainFrame()) {
                    fallbackTried = true;
                    view.loadUrl("file:///android_asset/index.html");
                }
            }
        });
        web.setWebChromeClient(new WebChromeClient() {
            @Override
            public boolean onShowFileChooser(WebView view, ValueCallback<Uri[]> cb, FileChooserParams params) {
                if (filePathCallback != null) filePathCallback.onReceiveValue(null);
                filePathCallback = cb;
                Intent intent = params.createIntent();
                intent.setType("*/*");
                String[] types = {"image/*", "video/*", "audio/*"};
                intent.putExtra(Intent.EXTRA_MIME_TYPES, types);
                try {
                    startActivityForResult(Intent.createChooser(intent, "Choisir un fichier"), REQUEST_FILE);
                } catch (Exception e) {
                    filePathCallback = null;
                    Toast.makeText(MainActivity.this, "Aucune application de fichier disponible", Toast.LENGTH_SHORT).show();
                    return false;
                }
                return true;
            }

            @Override
            public void onPermissionRequest(final android.webkit.PermissionRequest request) {
                final String[] resources = request.getResources();
                for (String r : resources) {
                    if (android.webkit.PermissionRequest.RESOURCE_AUDIO_CAPTURE.equals(r)
                            && checkSelfPermission(android.Manifest.permission.RECORD_AUDIO)
                            != PackageManager.PERMISSION_GRANTED) {
                        requestPermissions(new String[]{android.Manifest.permission.RECORD_AUDIO}, REQUEST_PERMISSIONS);
                        request.deny();
                        return;
                    }
                }
                request.grant(resources);
            }
        });

        // Aucune permission n'est demandee au demarrage : le micro est demande
        // uniquement quand l'utilisateur envoie une note vocale (onPermissionRequest).
        // Départ en ligne : charger le site public pour que les mises à jour de l'interface
        // soient visibles sans réinstaller l'APK. Les assets embarqués restent le filet
        // de sécurité hors ligne via onReceivedError plus bas.
        web.loadUrl(REMOTE_URL);
    }

    private void createNotificationChannel() {
        if (Build.VERSION.SDK_INT >= 26) {
            NotificationChannel channel = new NotificationChannel(
                    CHANNEL_ID, "The Golden Beast", NotificationManager.IMPORTANCE_DEFAULT);
            channel.setDescription("Nouveaux messages du clan");
            ((NotificationManager) getSystemService(Context.NOTIFICATION_SERVICE)).createNotificationChannel(channel);
        }
    }

    private boolean networkAvailable() {
        ConnectivityManager cm = (ConnectivityManager) getSystemService(Context.CONNECTIVITY_SERVICE);
        NetworkInfo info = cm == null ? null : cm.getActiveNetworkInfo();
        return info != null && info.isConnected();
    }

    private void postNotification(String title, String text) {
        if (Build.VERSION.SDK_INT >= 33 && checkSelfPermission(android.Manifest.permission.POST_NOTIFICATIONS)
                != PackageManager.PERMISSION_GRANTED) {
            requestPermissions(new String[]{android.Manifest.permission.POST_NOTIFICATIONS}, REQUEST_NOTIFICATIONS);
            return;
        }
        Notification.Builder b = Build.VERSION.SDK_INT >= 26
                ? new Notification.Builder(this, CHANNEL_ID) : new Notification.Builder(this);
        b.setSmallIcon(android.R.drawable.stat_notify_chat)
                .setContentTitle(title == null || title.isEmpty() ? "The Golden Beast" : title)
                .setContentText(text == null ? "" : text)
                .setAutoCancel(true);
        ((NotificationManager) getSystemService(Context.NOTIFICATION_SERVICE)).notify(42, b.build());
    }

    private String loadTarget(boolean remote) {
        runOnUiThread(() -> web.loadUrl(remote ? REMOTE_URL : "file:///android_asset/index.html"));
        return "{\"ok\":true}";
    }

    @Override
    protected void onActivityResult(int requestCode, int resultCode, Intent intent) {
        super.onActivityResult(requestCode, resultCode, intent);
        if (requestCode == REQUEST_FILE && filePathCallback != null) {
            filePathCallback.onReceiveValue(WebChromeClient.FileChooserParams.parseResult(resultCode, intent));
            filePathCallback = null;
        }
    }

    @Override
    protected void onResume() {
        super.onResume();
        // Le retour des « sources inconnues » n'est pas un onActivityResult : on relance ici.
        if (updates != null) updates.flushPendingInstall();
    }

    @Override
    public void onBackPressed() {
        if (web != null && web.canGoBack()) web.goBack();
        else super.onBackPressed();
    }

    /** Pont JavaScript expose a l'application web. Toutes les methodes renvoient du JSON. */
    public class Bridge {

        @JavascriptInterface
        public String call(String method, String payload) {
            try {
                String m = method == null ? "" : method.trim();
                if (m.isEmpty()) return BridgeJson.error("INVALID_METHOD", "Methode invalide");

                boolean needsPayload = METHODS_WITH_PAYLOAD.contains(m) || UpdateController.needsPayload(m);
                BridgeJson.Payload parsed = BridgeJson.parsePayload(payload);
                JSONObject p;
                if (parsed.error != null) {
                    if (needsPayload) return parsed.error;
                    // Les methodes sans argument sont appelees sans payload par le JS historique.
                    p = new JSONObject();
                } else {
                    p = parsed.json;
                }

                if (UpdateController.isUpdateMethod(m)) return updates.callParsed(m, p);

                switch (m) {
                    case "getConfig": return getConfig();
                    case "isOnline": return isOnline();
                    case "saveSettings": return saveSettings(p);
                    case "saveNick": return saveNick(p);
                    case "apiGet": return apiGet(p);
                    case "notify": return nativeNotify(p);
                    case "goOnline": return loadTarget(true);
                    case "goOffline": return loadTarget(false);
                    case "openAppSettings": return openAppSettings();
                    case "openExternal": return openExternal(p);
                    default: return BridgeJson.error("UNKNOWN_METHOD", "Methode inconnue");
                }
            } catch (Throwable t) {
                BridgeJson.log("GBBridge", "call", t);
                return BridgeJson.error("NATIVE_ERROR", "Erreur interne (" + BridgeJson.typeOf(t) + ")");
            }
        }

        /** Délégation au contrôleur partagé (même payload {url,fileName,sha256,size} que le JS historique). */
        private String downloadUpdate(JSONObject p) {
            return updates.callParsed("downloadUpdate", p);
        }

        /** État du téléchargement : 0 en attente, 1 en cours, 2 terminé, -1 échec. */
        private String downloadStatus() {
            return updates.callParsed("downloadStatus", new JSONObject());
        }

        /** Lance l'installation de l'APK téléchargé depuis l'application, sans navigateur. */
        private String installUpdate() {
            return updates.callParsed("installUpdate", new JSONObject());
        }

        /** Vérifie et demande l'autorisation d'installer des APK hors Play Store. */
        private String ensureUnknownSources() {
            return updates.callParsed("ensureUnknownSources", new JSONObject());
        }

        /** Ouvre les réglages Android de l'application pour permettre de désinstaller un ancien doublon. */
        private String openAppSettings() {
            runOnUiThread(() -> {
                try {
                    Intent intent = new Intent(android.provider.Settings.ACTION_APPLICATION_DETAILS_SETTINGS);
                    intent.setData(Uri.parse("package:" + getPackageName()));
                    startActivity(intent);
                } catch (Exception e) {
                    Toast.makeText(MainActivity.this, "Réglages indisponibles", Toast.LENGTH_SHORT).show();
                }
            });
            return "{\"ok\":true}";
        }

        /** Ouvre un flux OAuth dans le navigateur système (Google interdit l'OAuth en WebView). */
        private String openExternal(JSONObject p) {
            String url = p.optString("url", "");
            if (!UpdateController.isHttpsUrl(url)) return BridgeJson.error("INVALID_URL", "URL invalide");
            try {
                Intent intent = new Intent(Intent.ACTION_VIEW, Uri.parse(url));
                intent.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK);
                startActivity(intent);
                return BridgeJson.ok();
            } catch (Throwable t) {
                BridgeJson.log("GBBridge", "openExternal", t);
                return BridgeJson.error("NATIVE_ERROR", "Erreur interne (" + BridgeJson.typeOf(t) + ")");
            }
        }

        private String nativeNotify(JSONObject p) {
            postNotification(p.optString("title", ""), p.optString("text", ""));
            return "{\"ok\":true}";
        }

        private String getConfig() throws Exception {
            JSONObject o = new JSONObject();
            o.put("version", BuildConfig.VERSION_NAME);
            o.put("build", BuildConfig.VERSION_CODE);
            o.put("maintenance", false);
            o.put("offline", !networkAvailable());
            o.put("serverUrl", prefs.getString("serverUrl", ""));
            o.put("token", prefs.getString("token", ""));
            o.put("nick", prefs.getString("nick", ""));
            return o.toString();
        }

        private String saveSettings(JSONObject p) throws Exception {
            SharedPreferences.Editor e = prefs.edit();
            if (p.has("serverUrl")) e.putString("serverUrl", p.getString("serverUrl"));
            if (p.has("token")) e.putString("token", p.getString("token"));
            e.apply();
            return "{\"ok\":true}";
        }

        private String saveNick(JSONObject p) throws Exception {
            if (p.has("nick")) prefs.edit().putString("nick", p.getString("nick")).apply();
            return "{\"ok\":true}";
        }

        private String isOnline() {
            JSONObject o = new JSONObject();
            try {
                ConnectivityManager cm = (ConnectivityManager) getSystemService(Context.CONNECTIVITY_SERVICE);
                NetworkInfo info = cm == null ? null : cm.getActiveNetworkInfo();
                o.put("online", info != null && info.isConnected());
            } catch (Exception e) {
                try { o.put("online", false); } catch (Exception ignored) { }
            }
            return o.toString();
        }

        private String apiGet(JSONObject p) {
            final String path = p.optString("path", "cards");
            final String token = p.optString("token", "");
            final String[] result = new String[1];
            final CountDownLatch latch = new CountDownLatch(1);
            Executors.newSingleThreadExecutor().execute(() -> {
                HttpURLConnection conn = null;
                try {
                    URL url = new URL(API_BASE + path.replaceAll("^/+", ""));
                    conn = (HttpURLConnection) url.openConnection();
                    conn.setRequestMethod("GET");
                    conn.setConnectTimeout(12000);
                    conn.setReadTimeout(15000);
                    conn.setRequestProperty("Authorization", "Bearer " + token);
                    conn.setRequestProperty("Accept", "application/json");
                    int code = conn.getResponseCode();
                    BufferedReader reader = new BufferedReader(new InputStreamReader(
                            code >= 400 ? conn.getErrorStream() : conn.getInputStream(), StandardCharsets.UTF_8));
                    StringBuilder sb = new StringBuilder();
                    String line;
                    while ((line = reader.readLine()) != null) sb.append(line);
                    reader.close();
                    JSONObject out = new JSONObject();
                    if (code != 200) {
                        out.put("error", "HTTP " + code + " : " + sb.substring(0, Math.min(220, sb.length())));
                    } else {
                        String body = sb.toString();
                        if (body.trim().startsWith("[")) out.put("data", new JSONArray(body));
                        else out.put("data", new JSONObject(body));
                    }
                    result[0] = out.toString();
                } catch (Throwable t) {
                    BridgeJson.log("GBBridge", "apiGet", t);
                    JSONObject out = new JSONObject();
                    try { out.put("error", "Erreur réseau (" + BridgeJson.typeOf(t) + ")"); }
                    catch (Exception ignored) { }
                    result[0] = out.toString();
                } finally {
                    if (conn != null) conn.disconnect();
                    latch.countDown();
                }
            });
            try {
                if (!latch.await(25, TimeUnit.SECONDS)) return "{\"error\":\"Timeout réseau\"}";
            } catch (InterruptedException e) {
                return "{\"error\":\"Interrompu\"}";
            }
            return result[0] == null ? "{\"error\":\"Réponse vide\"}" : result[0];
        }
    }

    /** Échappement JSON défensif (aucune valeur sensible n'est journalisée). */
    private static String escape(String s) {
        if (s == null) return "";
        StringBuilder b = new StringBuilder(s.length() + 16);
        for (int i = 0; i < s.length(); i++) {
            char c = s.charAt(i);
            if (c == '\\') b.append("\\\\");
            else if (c == '"') b.append("\\\"");
            else if (c < 0x20 || c == 0x7f) b.append(' ');
            else b.append(c);
        }
        return b.toString();
    }
}
