package com.youssef.clashintel;

import android.app.DownloadManager;
import android.content.Context;
import android.content.Intent;
import android.content.SharedPreferences;
import android.database.Cursor;
import android.net.Uri;
import android.os.Build;
import android.os.Environment;
import android.util.Log;

import org.json.JSONObject;

import java.io.ByteArrayOutputStream;
import java.io.File;
import java.io.FileInputStream;
import java.io.InputStream;
import java.net.URI;
import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.util.Arrays;
import java.util.HashSet;
import java.util.Locale;
import java.util.Set;

/**
 * Logique de mise a jour partagee : pont JavaScript (AndroidBridge.call) et futur canal Flutter.
 * Aucune dependance WebView ni Flutter : uniquement le SDK Android et androidx.core (FileProvider).
 */
public final class UpdateController {

    private static final String TAG = "GBUpdateController";

    public static final String DEFAULT_APK_URL =
            "https://github.com/yousseftuto14/the-black-beast/releases/download/v2.3.7-b118/TheGoldenBeast-v2.3.7-b118.apk";
    public static final String DEFAULT_SITE_URL =
            "https://yousseftuto14.github.io/golden-beast-downloads.html";

    private static final String PREFS_NAME = "clash_intel";
    private static final String DEFAULT_FILE_NAME = "TheGoldenBeast-update.apk";
    private static final String K_ID = "updateDownloadId";
    private static final String K_NAME = "updateDownloadName";
    private static final String K_PATH = "updateDownloadPath";
    private static final String K_SHA = "updateExpectedSha256";
    private static final String K_SIZE = "updateExpectedSize";
    private static final String K_PENDING = "updatePendingInstall";

    // Cache local de maintenance : aucun reseau, aucun secret, champs autorises seulement.
    private static final String MAINTENANCE_FILE = "maintenance.json";
    private static final long MAINTENANCE_MAX_BYTES = 65536L;
    private static final String[] MAINTENANCE_KEYS = {
            "maintenance", "full", "message", "started_at", "estimate_minutes",
            "tasks", "updated_at", "eta_seconds"
    };

    private static final Set<String> UPDATE_METHODS = new HashSet<>(Arrays.asList(
            "check", "download", "downloadUpdate", "progress", "status", "downloadStatus",
            "install", "installUpdate", "permission", "ensureUnknownSources", "openSite",
            "getMaintenanceState"));
    private static final Set<String> NO_PAYLOAD_METHODS = new HashSet<>(Arrays.asList(
            "check", "progress", "status", "downloadStatus",
            "install", "installUpdate", "permission", "ensureUnknownSources",
            "getMaintenanceState"));

    private final Context app;
    private final SharedPreferences prefs;

    public UpdateController(Context context) {
        this.app = context.getApplicationContext();
        this.prefs = this.app.getSharedPreferences(PREFS_NAME, Context.MODE_PRIVATE);
    }

    public static boolean isUpdateMethod(String method) {
        return method != null && UPDATE_METHODS.contains(method);
    }

    /** Vrai pour les operations qui exigent un payload ({url,fileName,sha256,size} ou {url}). */
    public static boolean needsPayload(String method) {
        return isUpdateMethod(method) && !NO_PAYLOAD_METHODS.contains(method);
    }

    /** Entree unique utilisee par le canal Flutter (arguments Dart convertis en JSON). */
    public String call(String method, String payload) {
        String m = method == null ? "" : method.trim();
        if (m.isEmpty()) return BridgeJson.error("INVALID_METHOD", "Methode invalide");
        BridgeJson.Payload parsed = BridgeJson.parsePayload(payload);
        if (parsed.error != null) {
            if (needsPayload(m)) return parsed.error;
            return callParsed(m, new JSONObject());
        }
        return callParsed(m, parsed.json);
    }

    /** Entree utilisee par le pont WebView, ou le payload a deja ete valide. */
    public String callParsed(String method, JSONObject p) {
        String m = method == null ? "" : method.trim();
        JSONObject params = p == null ? new JSONObject() : p;
        switch (m) {
            case "check": return check();
            case "download":
            case "downloadUpdate": return downloadUpdate(params);
            case "progress":
            case "status":
            case "downloadStatus": return downloadStatus();
            case "install":
            case "installUpdate": return installUpdate();
            case "permission":
            case "ensureUnknownSources": return permission();
            case "openSite": return openSite(params);
            case "getMaintenanceState": return getMaintenanceState();
            default: return BridgeJson.error("UNKNOWN_METHOD", "Methode inconnue");
        }
    }

    /** Etat local de la mise a jour : pas de reseau, pas d'URL arbitraire chargee. */
    public String check() {
        try {
            JSONObject state = new JSONObject(downloadStatus());
            JSONObject o = new JSONObject();
            o.put("ok", true);
            o.put("status", state.optInt("status", 0));
            o.put("done", state.optLong("done", 0L));
            o.put("total", state.optLong("total", 0L));
            o.put("progress", state.optInt("progress", 0));
            o.put("fileName", prefs.getString(K_NAME, ""));
            o.put("defaultApkUrl", DEFAULT_APK_URL);
            o.put("siteUrl", DEFAULT_SITE_URL);
            return o.toString();
        } catch (Throwable t) {
            BridgeJson.log(TAG, "check", t);
            return BridgeJson.error("NATIVE_ERROR", "Erreur interne (" + BridgeJson.typeOf(t) + ")");
        }
    }

    /**
     * Etat de maintenance lu uniquement depuis le cache local (filesDir/maintenance.json).
     * Aucun appel reseau, aucune URL arbitraire, aucun secret : seuls les champs
     * de maintenance connus sont recopies. Defaut sec : maintenance desactivee.
     */
    public String getMaintenanceState() {
        File file = new File(app.getFilesDir(), MAINTENANCE_FILE);
        JSONObject state = new JSONObject();
        boolean cached = false;
        try {
            state.put("maintenance", false);
            state.put("full", false);
            state.put("message", "");
            if (file.isFile() && file.length() <= MAINTENANCE_MAX_BYTES) {
                JSONObject source = new JSONObject(readSmallText(file));
                for (String key : MAINTENANCE_KEYS) {
                    if (source.has(key)) {
                        try { state.put(key, source.get(key)); } catch (Exception ignored) { }
                    }
                }
                cached = true;
            }
        } catch (Throwable t) {
            BridgeJson.log(TAG, "getMaintenanceState", t);
            cached = false;
        }
        JSONObject out = new JSONObject();
        try {
            out.put("ok", true);
            out.put("cached", cached);
            out.put("path", file.getAbsolutePath());
            out.put("state", state);
        } catch (Exception ignored) { }
        return out.toString();
    }

    /** Lecture bornee du cache local : jamais de contenu illimite ni de chemin fourni par l'appelant. */
    private static String readSmallText(File file) throws Exception {
        InputStream in = new FileInputStream(file);
        try {
            ByteArrayOutputStream out = new ByteArrayOutputStream();
            byte[] buf = new byte[4096];
            int n;
            while ((n = in.read(buf)) != -1) out.write(buf, 0, n);
            return new String(out.toByteArray(), StandardCharsets.UTF_8);
        } finally {
            in.close();
        }
    }

    /** Telecharge l'APK via DownloadManager : le transfert survit a la fermeture de l'application. */
    public String downloadUpdate(JSONObject p) {
        try {
            JSONObject params = p == null ? new JSONObject() : p;
            String url = params.optString("url", DEFAULT_APK_URL);
            if (!isHttpsUrl(url)) return BridgeJson.error("INVALID_URL", "URL de téléchargement invalide");
            String fileName = safeFileName(params.optString("fileName", DEFAULT_FILE_NAME));

            String shaRaw = params.optString("sha256", "");
            String sha256 = cleanSha256(shaRaw);
            if (shaRaw != null && !shaRaw.trim().isEmpty() && sha256.isEmpty()) {
                return BridgeJson.error("INVALID_SHA256", "Empreinte SHA-256 invalide");
            }
            long size = params.optLong("size", 0L);
            if (size < 0L) size = 0L;

            // Un ancien fichier du meme nom ferait choisir un suffixe "-1" a DownloadManager.
            File downloads = Environment.getExternalStoragePublicDirectory(Environment.DIRECTORY_DOWNLOADS);
            File previous = new File(downloads, fileName);
            if (previous.exists()) {
                try { previous.delete(); } catch (Exception ignored) { }
            }

            DownloadManager.Request req = new DownloadManager.Request(Uri.parse(url));
            req.setTitle("The Golden Beast — mise à jour");
            req.setDescription("Nouvelle version " + fileName + " prête à installer");
            req.setNotificationVisibility(DownloadManager.Request.VISIBILITY_VISIBLE_NOTIFY_COMPLETED);
            req.setDestinationInExternalPublicDir(Environment.DIRECTORY_DOWNLOADS, fileName);
            DownloadManager dm = (DownloadManager) app.getSystemService(Context.DOWNLOAD_SERVICE);
            if (dm == null) {
                return BridgeJson.error("NO_DOWNLOAD_MANAGER", "Gestionnaire de téléchargement indisponible");
            }
            long id = dm.enqueue(req);
            prefs.edit().putLong(K_ID, id).putString(K_NAME, fileName).putString(K_PATH, "")
                    .putString(K_SHA, sha256).putLong(K_SIZE, size).apply();
            JSONObject out = new JSONObject();
            out.put("ok", true);
            out.put("id", id);
            out.put("fileName", fileName);
            Log.d(TAG, "telechargement lance (id=" + id + ")");
            return out.toString();
        } catch (Throwable t) {
            BridgeJson.log(TAG, "downloadUpdate", t);
            return BridgeJson.error("NATIVE_ERROR", "Erreur interne (" + BridgeJson.typeOf(t) + ")");
        }
    }

    /** Etat du telechargement : 0 en attente, 1 en cours, 2 termine, -1 echec. */
    public String downloadStatus() {
        Cursor c = null;
        try {
            long id = prefs.getLong(K_ID, -1L);
            if (id < 0L) return statusJson(0, 0L, 0L, null);
            DownloadManager dm = (DownloadManager) app.getSystemService(Context.DOWNLOAD_SERVICE);
            if (dm == null) return statusJson(0, 0L, 0L, null);
            DownloadManager.Query q = new DownloadManager.Query();
            q.setFilterById(id);
            c = dm.query(q);
            if (c == null || !c.moveToFirst()) return statusJson(0, 0L, 0L, null);

            int status = c.getInt(c.getColumnIndex(DownloadManager.COLUMN_STATUS));
            long done = 0L, total = 0L;
            int di = c.getColumnIndex(DownloadManager.COLUMN_BYTES_DOWNLOADED_SO_FAR);
            int ti = c.getColumnIndex(DownloadManager.COLUMN_TOTAL_SIZE_BYTES);
            if (di >= 0) done = c.getLong(di);
            if (ti >= 0) total = c.getLong(ti);

            String localPath = "";
            if (status == DownloadManager.STATUS_SUCCESSFUL) {
                int li = c.getColumnIndex(DownloadManager.COLUMN_LOCAL_URI);
                String localUri = li >= 0 ? c.getString(li) : null;
                if (localUri != null && localUri.startsWith("file://")) {
                    try { localPath = new File(new URI(localUri)).getAbsolutePath(); }
                    catch (Throwable t) { localPath = localUri.substring(7); }
                }
            }

            if (status == DownloadManager.STATUS_SUCCESSFUL) {
                long expected = prefs.getLong(K_SIZE, 0L);
                if (expected > 0L && done != expected) {
                    return statusJson(-1, done, total, "Taille APK invalide");
                }
                if (!localPath.isEmpty()) prefs.edit().putString(K_PATH, localPath).apply();
                return statusJson(2, done, total, null);
            }
            if (status == DownloadManager.STATUS_FAILED) return statusJson(-1, done, total, null);
            return statusJson(1, done, total, null);
        } catch (Throwable t) {
            BridgeJson.log(TAG, "downloadStatus", t);
            return statusJson(0, 0L, 0L, null);
        } finally {
            if (c != null) {
                try { c.close(); } catch (Exception ignored) { }
            }
        }
    }

    /** Lance l'installation de l'APK telecharge, sans navigateur. */
    public String installUpdate() {
        try {
            if (!canInstall()) {
                // Le retour de l'ecran systeme n'est pas un onActivityResult : on note
                // l'intention pour relancer automatiquement depuis onResume().
                prefs.edit().putBoolean(K_PENDING, true).apply();
                openUnknownSourcesSettings();
                return BridgeJson.errorWithReason(
                        "PERMISSION", "permission", "Autorisation « sources inconnues » requise");
            }
            prefs.edit().putBoolean(K_PENDING, false).apply();

            File file = resolveApkFile();
            if (file == null) return BridgeJson.error("APK_NOT_FOUND", "APK introuvable");

            String expected = prefs.getString(K_SHA, "");
            if (expected != null && !expected.isEmpty()) {
                String actual = sha256File(file);
                if (actual == null || !actual.equalsIgnoreCase(expected)) {
                    try { file.delete(); } catch (Exception ignored) { }
                    return BridgeJson.error("BAD_SHA256", "Empreinte SHA-256 invalide - installation refusee");
                }
            }
            long expectedSize = prefs.getLong(K_SIZE, 0L);
            if (expectedSize > 0L && file.length() != expectedSize) {
                return BridgeJson.error("BAD_SIZE", "Taille APK invalide - installation refusee");
            }

            launchInstall(file);
            return BridgeJson.ok();
        } catch (Throwable t) {
            BridgeJson.log(TAG, "installUpdate", t);
            return BridgeJson.error("NATIVE_ERROR", "Erreur interne (" + BridgeJson.typeOf(t) + ")");
        }
    }

    /** Verifie (et ouvre si besoin) l'autorisation d'installer des APK hors Play Store. */
    public String permission() {
        try {
            boolean granted = canInstall();
            JSONObject o = new JSONObject();
            o.put("ok", true);
            o.put("granted", granted);
            if (!granted) {
                prefs.edit().putBoolean(K_PENDING, true).apply();
                openUnknownSourcesSettings();
                o.put("pending", true);
            }
            return o.toString();
        } catch (Throwable t) {
            BridgeJson.log(TAG, "permission", t);
            return BridgeJson.error("NATIVE_ERROR", "Erreur interne (" + BridgeJson.typeOf(t) + ")");
        }
    }

    /** Deuxieme choix d'update : ouverture du site de telechargement dans le navigateur systeme. */
    public String openSite(JSONObject p) {
        try {
            JSONObject params = p == null ? new JSONObject() : p;
            String url = params.optString("url", DEFAULT_SITE_URL);
            if (!isHttpsUrl(url)) return BridgeJson.error("INVALID_URL", "URL invalide");
            Intent intent = new Intent(Intent.ACTION_VIEW, Uri.parse(url));
            intent.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK);
            app.startActivity(intent);
            JSONObject out = new JSONObject();
            out.put("ok", true);
            out.put("url", url);
            return out.toString();
        } catch (Throwable t) {
            BridgeJson.log(TAG, "openSite", t);
            return BridgeJson.error("NATIVE_ERROR", "Erreur interne (" + BridgeJson.typeOf(t) + ")");
        }
    }

    /* ---------- Contrat Flutter deja defini cote Dart (canal .../install) ---------- */

    public boolean canInstallUnknownApps() {
        try { return canInstall(); }
        catch (Throwable t) { BridgeJson.log(TAG, "canInstallUnknownApps", t); return false; }
    }

    /** Ouvre les reglages systeme sans toucher au flux DownloadManager du pont WebView. */
    public boolean requestUnknownSources() {
        try {
            if (canInstall()) return true;
            openUnknownSourcesSettings();
            return false;
        } catch (Throwable t) {
            BridgeJson.log(TAG, "requestUnknownSources", t);
            return false;
        }
    }

    /** Dossier public Download : seul chemin couvert par le file_paths.xml existant. */
    public String getDownloadPath() {
        try {
            File dir = Environment.getExternalStoragePublicDirectory(Environment.DIRECTORY_DOWNLOADS);
            if (!dir.exists()) dir.mkdirs();
            return dir.getAbsolutePath();
        } catch (Throwable t) {
            BridgeJson.log(TAG, "getDownloadPath", t);
            return "";
        }
    }

    /** Installe un APK deja telecharge et verifie cote Dart (sha256 + taille). */
    public boolean installApk(String path) {
        try {
            if (path == null || path.trim().isEmpty()) return false;
            File file = new File(path.trim());
            if (!file.exists() || !file.isFile()) return false;
            if (!canInstall()) {
                openUnknownSourcesSettings();
                return false;
            }
            launchInstall(file);
            return true;
        } catch (Throwable t) {
            BridgeJson.log(TAG, "installApk", t);
            return false;
        }
    }

    /** Appele depuis onResume() : rejoue l'installation si l'autorisation vient d'etre accordee. */
    public boolean flushPendingInstall() {
        if (!prefs.getBoolean(K_PENDING, false)) return false;
        if (!canInstall()) return false;
        prefs.edit().putBoolean(K_PENDING, false).apply();
        String result = installUpdate();
        Log.d(TAG, "installation differee : " + (result.contains("\"ok\":true") ? "ok" : "refusee"));
        return true;
    }

    /** HTTPS strict : pas de clair, pas de credentials dans l'URL, pas de caracteres de controle. */
    public static boolean isHttpsUrl(String value) {
        if (value == null) return false;
        String s = value.trim();
        if (s.isEmpty()) return false;
        for (int i = 0; i < s.length(); i++) {
            char c = s.charAt(i);
            if (c <= 0x20 || c == 0x7f || c == '\\') return false;
        }
        try {
            URI u = new URI(s);
            if (!"https".equalsIgnoreCase(u.getScheme())) return false;
            if (u.getRawAuthority() == null || u.getHost() == null || u.getHost().isEmpty()) return false;
            if (u.getUserInfo() != null && !u.getUserInfo().isEmpty()) return false;
            return true;
        } catch (Throwable t) {
            return false;
        }
    }

    private boolean canInstall() {
        // Avant Android O, « sources inconnues » est un reglage global : pas de controle par paquet.
        if (Build.VERSION.SDK_INT < Build.VERSION_CODES.O) return true;
        return app.getPackageManager().canRequestPackageInstalls();
    }

    private void openUnknownSourcesSettings() {
        try {
            Intent intent = new Intent(
                    android.provider.Settings.ACTION_MANAGE_UNKNOWN_APP_SOURCES,
                    Uri.parse("package:" + app.getPackageName()));
            intent.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK);
            app.startActivity(intent);
        } catch (Throwable t) {
            BridgeJson.log(TAG, "openUnknownSourcesSettings", t);
        }
    }

    private void launchInstall(File file) {
        Uri uri = androidx.core.content.FileProvider.getUriForFile(
                app, app.getPackageName() + ".fileprovider", file);
        Intent intent = new Intent(Intent.ACTION_INSTALL_PACKAGE);
        intent.setData(uri);
        intent.addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION | Intent.FLAG_ACTIVITY_NEW_TASK);
        intent.putExtra(Intent.EXTRA_NOT_UNKNOWN_SOURCE, true);
        app.startActivity(intent);
        Log.d(TAG, "installation lancee via FileProvider");
    }

    private File resolveApkFile() {
        Cursor c = null;
        try {
            String saved = prefs.getString(K_PATH, "");
            if (saved != null && !saved.isEmpty()) {
                File f = new File(saved);
                if (f.exists() && f.isFile()) return f;
            }
            String name = prefs.getString(K_NAME, DEFAULT_FILE_NAME);
            File fallback = new File(Environment.getExternalStoragePublicDirectory(
                    Environment.DIRECTORY_DOWNLOADS), name);
            if (fallback.exists() && fallback.isFile()) return fallback;

            long id = prefs.getLong(K_ID, -1L);
            if (id >= 0L) {
                DownloadManager dm = (DownloadManager) app.getSystemService(Context.DOWNLOAD_SERVICE);
                if (dm != null) {
                    DownloadManager.Query q = new DownloadManager.Query();
                    q.setFilterById(id);
                    c = dm.query(q);
                    if (c != null && c.moveToFirst()) {
                        int li = c.getColumnIndex(DownloadManager.COLUMN_LOCAL_URI);
                        String uri = li >= 0 ? c.getString(li) : null;
                        if (uri != null && uri.startsWith("file://")) {
                            try {
                                File candidate = new File(new URI(uri));
                                if (candidate.exists() && candidate.isFile()) return candidate;
                            } catch (Throwable ignored) { }
                        }
                    }
                }
            }
            return null;
        } finally {
            if (c != null) {
                try { c.close(); } catch (Exception ignored) { }
            }
        }
    }

    private static String statusJson(int status, long done, long total, String error) {
        JSONObject o = new JSONObject();
        try {
            o.put("ok", true);
            o.put("status", status);
            o.put("done", done);
            o.put("total", total);
            o.put("progress", total > 0L
                    ? (int) Math.min(100L, Math.max(0L, (done * 100L) / total)) : 0);
            if (error != null) o.put("error", error);
        } catch (Exception ignored) { }
        return o.toString();
    }

    private static String safeFileName(String raw) {
        String n = raw == null ? "" : raw.trim();
        n = n.replaceAll("[^A-Za-z0-9._-]", "_");
        if (n.isEmpty() || ".".equals(n) || "..".equals(n)) n = DEFAULT_FILE_NAME;
        if (n.length() > 120) n = n.substring(0, 120);
        if (!n.toLowerCase(Locale.ROOT).endsWith(".apk")) n = n + ".apk";
        return n;
    }

    private static String cleanSha256(String raw) {
        if (raw == null) return "";
        String s = raw.trim().toLowerCase(Locale.ROOT).replaceAll("[^0-9a-f]", "");
        return s.length() == 64 ? s : "";
    }

    private static String sha256File(File file) {
        InputStream in = null;
        try {
            MessageDigest md = MessageDigest.getInstance("SHA-256");
            in = new FileInputStream(file);
            byte[] buf = new byte[8192];
            int n;
            while ((n = in.read(buf)) != -1) md.update(buf, 0, n);
            byte[] d = md.digest();
            StringBuilder sb = new StringBuilder(d.length * 2);
            for (byte b : d) sb.append(String.format(Locale.ROOT, "%02x", b & 0xff));
            return sb.toString();
        } catch (Throwable t) {
            return null;
        } finally {
            if (in != null) {
                try { in.close(); } catch (Exception ignored) { }
            }
        }
    }
}
