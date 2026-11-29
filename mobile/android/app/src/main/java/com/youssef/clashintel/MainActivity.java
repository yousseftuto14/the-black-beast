package com.youssef.clashintel;

import android.app.Activity;
import android.app.DownloadManager;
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
    // L'APK final charge le site en ligne : les mises à jour de l'interface
    // sont visibles sur le téléphone sans réinstaller l'application.
    private static final String REMOTE_URL = "file:///android_asset/index.html";

    private WebView web;
    private ValueCallback<Uri[]> filePathCallback;
    private SharedPreferences prefs;

    @Override
    protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        prefs = getSharedPreferences("clash_intel", Context.MODE_PRIVATE);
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
                            new Bridge().call("downloadUpdate", o.toString());
                            Toast.makeText(MainActivity.this, "Téléchargement de la mise à jour lancé", Toast.LENGTH_SHORT).show();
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
    public void onBackPressed() {
        if (web != null && web.canGoBack()) web.goBack();
        else super.onBackPressed();
    }

    /** Pont JavaScript expose a l'application web. Toutes les methodes renvoient du JSON. */
    public class Bridge {

        @JavascriptInterface
        public String call(String method, String payload) {
            try {
                String safe = (payload == null || payload.trim().isEmpty()
                        || "undefined".equals(payload) || "[object Object]".equals(payload)) ? "{}" : payload.trim();
                JSONObject p = new JSONObject(safe);
                switch (method) {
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
                    case "downloadUpdate": return downloadUpdate(p);
                    case "downloadStatus": return downloadStatus();
                    case "installUpdate": return installUpdate();
                    case "ensureUnknownSources": return ensureUnknownSources();
                    default: return "{\"error\":\"Methode inconnue\"}";
                }
            } catch (Exception e) {
                return "{\"error\":\"" + escape(e.getMessage()) + "\"}";
            }
        }

        /** Télécharge l'APK via DownloadManager : le téléchargement continue même si l'application est fermée. */
        private String downloadUpdate(JSONObject p) {
            try {
                String url = p.optString("url", "https://github.com/yousseftuto14/the-black-beast/releases/download/v2.3.6-b117/TheGoldenBeast-v2.3.6-b117.apk");
                if (!url.startsWith("https://")) return "{\"error\":\"URL de téléchargement invalide\"}";
                String fileName = p.optString("fileName", "TheGoldenBeast-update.apk");
                fileName = fileName.replaceAll("[^A-Za-z0-9._-]", "_");
                if (!fileName.toLowerCase().endsWith(".apk")) fileName = fileName + ".apk";
                String sha256 = p.optString("sha256", "").trim().toLowerCase();
                long expectedSize = p.optLong("size", 0);
                // Un ancien fichier du même nom ferait choisir un suffixe "-1" à DownloadManager :
                // on le supprime pour que le nom enregistré soit toujours le bon.
                java.io.File downloads = android.os.Environment.getExternalStoragePublicDirectory(
                        android.os.Environment.DIRECTORY_DOWNLOADS);
                java.io.File previous = new java.io.File(downloads, fileName);
                if (previous.exists()) { try { previous.delete(); } catch (Exception ignored) {} }
                DownloadManager.Request req = new DownloadManager.Request(Uri.parse(url));
                req.setTitle("The Golden Beast — mise à jour");
                req.setDescription("Nouvelle version " + fileName + " prête à installer");
                req.setNotificationVisibility(DownloadManager.Request.VISIBILITY_VISIBLE_NOTIFY_COMPLETED);
                req.setDestinationInExternalPublicDir(android.os.Environment.DIRECTORY_DOWNLOADS, fileName);
                DownloadManager dm = (DownloadManager) getSystemService(Context.DOWNLOAD_SERVICE);
                if (dm == null) return "{\"error\":\"Gestionnaire de téléchargement indisponible\"}";
                long id = dm.enqueue(req);
                prefs.edit().putLong("updateDownloadId", id).putString("updateDownloadName", fileName)
                        .putString("updateDownloadPath", "").putString("updateExpectedSha256", sha256)
                        .putLong("updateExpectedSize", expectedSize).apply();
                return "{\"ok\":true,\"id\":" + id + ",\"fileName\":\"" + escape(fileName) + "\"}";
            } catch (Exception e) {
                return "{\"error\":\"" + escape(e.getMessage()) + "\"}";
            }
        }

        /** État du téléchargement : 0 en attente, 1 en cours, 2 terminé, -1 échec. */
        private String downloadStatus() {
            try {
                long id = prefs.getLong("updateDownloadId", -1);
                if (id < 0) return "{\"status\":0}";
                DownloadManager dm = (DownloadManager) getSystemService(Context.DOWNLOAD_SERVICE);
                DownloadManager.Query q = new DownloadManager.Query();
                q.setFilterById(id);
                android.database.Cursor c = dm.query(q);
                if (c == null || !c.moveToFirst()) return "{\"status\":0}";
                int colStatus = c.getColumnIndex(DownloadManager.COLUMN_STATUS);
                int status = c.getInt(colStatus);
                long done = 0, total = 0;
                int colDone = c.getColumnIndex(DownloadManager.COLUMN_BYTES_DOWNLOADED_SO_FAR);
                int colTotal = c.getColumnIndex(DownloadManager.COLUMN_TOTAL_SIZE_BYTES);
                if (colDone >= 0) done = c.getLong(colDone);
                if (colTotal >= 0) total = c.getLong(colTotal);
                // Le gestionnaire peut renommer le fichier (ex. "-1.apk") : on enregistre le vrai chemin.
                String localPath = "";
                int colLocal = c.getColumnIndex(DownloadManager.COLUMN_LOCAL_URI);
                if (status == DownloadManager.STATUS_SUCCESSFUL && colLocal >= 0) {
                    String localUri = c.getString(colLocal);
                    if (localUri != null && localUri.startsWith("file://")) {
                        try { localPath = new java.io.File(java.net.URI.create(localUri)).getAbsolutePath(); }
                        catch (Exception ignored) { localPath = localUri.substring(7); }
                    }
                }
                c.close();
                if (status == DownloadManager.STATUS_SUCCESSFUL) {
                    long expectedSize = prefs.getLong("updateExpectedSize", 0);
                    if (expectedSize > 0 && done != expectedSize) {
                        return "{\"status\":-1,\"error\":\"Taille APK invalide\"}";
                    }
                    if (!localPath.isEmpty()) prefs.edit().putString("updateDownloadPath", localPath).apply();
                    return "{\"status\":2,\"done\":" + done + ",\"total\":" + total + "}";
                }
                if (status == DownloadManager.STATUS_FAILED) return "{\"status\":-1}";
                return "{\"status\":1,\"done\":" + done + ",\"total\":" + total + "}";
            } catch (Exception e) {
                return "{\"status\":0,\"error\":\"" + escape(e.getMessage()) + "\"}";
            }
        }

        /** Lance l'installation de l'APK téléchargé depuis l'application, sans navigateur. */
        private String installUpdate() {
            try {
                if (!getPackageManager().canRequestPackageInstalls()) {
                    try {
                        Intent intent = new Intent(android.provider.Settings.ACTION_MANAGE_UNKNOWN_APP_SOURCES,
                                Uri.parse("package:" + getPackageName()));
                        intent.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK);
                        startActivity(intent);
                    } catch (Exception ignored) {}
                    return "{\"ok\":false,\"reason\":\"permission\"}";
                }
                java.io.File file = null;
                String savedPath = prefs.getString("updateDownloadPath", "");
                if (savedPath != null && !savedPath.isEmpty()) {
                    java.io.File candidate = new java.io.File(savedPath);
                    if (candidate.exists()) file = candidate;
                }
                if (file == null) {
                    String fileName = prefs.getString("updateDownloadName", "TheGoldenBeast-update.apk");
                    java.io.File candidate = new java.io.File(android.os.Environment.getExternalStoragePublicDirectory(
                            android.os.Environment.DIRECTORY_DOWNLOADS), fileName);
                    if (candidate.exists()) file = candidate;
                }
                if (file == null) {
                    long id = prefs.getLong("updateDownloadId", -1);
                    if (id >= 0) {
                        DownloadManager dm = (DownloadManager) getSystemService(Context.DOWNLOAD_SERVICE);
                        DownloadManager.Query q = new DownloadManager.Query();
                        q.setFilterById(id);
                        android.database.Cursor c = dm == null ? null : dm.query(q);
                        if (c != null && c.moveToFirst()) {
                            int col = c.getColumnIndex(DownloadManager.COLUMN_LOCAL_URI);
                            String uri = col >= 0 ? c.getString(col) : null;
                            c.close();
                            if (uri != null && uri.startsWith("file://")) {
                                try {
                                    java.io.File candidate = new java.io.File(java.net.URI.create(uri));
                                    if (candidate.exists()) file = candidate;
                                } catch (Exception ignored) {}
                            }
                        }
                    }
                }
                if (file == null || !file.exists()) return "{\"error\":\"APK introuvable\"}";
                String expected = prefs.getString("updateExpectedSha256", "");
                if (expected != null && !expected.isEmpty()) {
                    String actual = sha256File(file);
                    if (actual == null || !actual.equalsIgnoreCase(expected)) {
                        try { file.delete(); } catch (Exception ignored) {}
                        return "{\"error\":\"Empreinte SHA-256 invalide - installation refusee\"}";
                    }
                }
                Uri uri = androidx.core.content.FileProvider.getUriForFile(
                        MainActivity.this, getPackageName() + ".fileprovider", file);
                Intent intent = new Intent(Intent.ACTION_INSTALL_PACKAGE);
                intent.setData(uri);
                intent.setFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION | Intent.FLAG_ACTIVITY_NEW_TASK);
                intent.putExtra(Intent.EXTRA_NOT_UNKNOWN_SOURCE, true);
                startActivity(intent);
                return "{\"ok\":true}";
            } catch (Exception e) {
                return "{\"error\":\"" + escape(e.getMessage()) + "\"}";
            }
        }

        /** Empreinte SHA-256 d'un fichier : verification de l'APK avant installation. */
        private String sha256File(java.io.File file) {
            try {
                java.security.MessageDigest md = java.security.MessageDigest.getInstance("SHA-256");
                java.io.FileInputStream in = new java.io.FileInputStream(file);
                byte[] buf = new byte[8192];
                int n;
                while ((n = in.read(buf)) != -1) md.update(buf, 0, n);
                in.close();
                byte[] d = md.digest();
                StringBuilder sb = new StringBuilder(d.length * 2);
                for (byte b : d) sb.append(String.format("%02x", b & 0xff));
                return sb.toString();
            } catch (Exception e) {
                return null;
            }
        }

        /** Vérifie et demande l'autorisation d'installer des APK hors Play Store. */
        private String ensureUnknownSources() {
            try {
                if (getPackageManager().canRequestPackageInstalls()) return "{\"granted\":true}";
                Intent intent = new Intent(android.provider.Settings.ACTION_MANAGE_UNKNOWN_APP_SOURCES,
                        Uri.parse("package:" + getPackageName()));
                intent.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK);
                startActivity(intent);
                return "{\"granted\":false,\"pending\":true}";
            } catch (Exception e) {
                return "{\"granted\":false,\"error\":\"" + escape(e.getMessage()) + "\"}";
            }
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
            if (!url.startsWith("https://")) return "{\"error\":\"URL invalide\"}";
            try {
                Intent intent = new Intent(Intent.ACTION_VIEW, Uri.parse(url));
                intent.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK);
                startActivity(intent);
                return "{\"ok\":true}";
            } catch (Exception e) {
                return "{\"error\":\"" + escape(e.getMessage()) + "\"}";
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
                } catch (Exception e) {
                    JSONObject out = new JSONObject();
                    try { out.put("error", e.getMessage()); } catch (Exception ignored) { }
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

    private static String escape(String s) {
        if (s == null) return "";
        return s.replace("\\", "\\\\").replace("\"", "\\\"").replace("\n", " ");
    }
}
