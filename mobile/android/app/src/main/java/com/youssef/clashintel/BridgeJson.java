package com.youssef.clashintel;

import android.util.Log;

import org.json.JSONObject;

/** Utilitaires JSON partages entre le pont WebView et le canal Flutter. */
final class BridgeJson {

    private BridgeJson() { }

    static String error(String code, String message) {
        JSONObject o = new JSONObject();
        try {
            o.put("ok", false);
            o.put("code", code);
            o.put("error", message);
        } catch (Exception ignored) { }
        return o.toString();
    }

    static String errorWithReason(String code, String reason, String message) {
        JSONObject o = new JSONObject();
        try {
            o.put("ok", false);
            o.put("code", code);
            o.put("reason", reason);
            o.put("error", message);
        } catch (Exception ignored) { }
        return o.toString();
    }

    static String ok() {
        JSONObject o = new JSONObject();
        try { o.put("ok", true); } catch (Exception ignored) { }
        return o.toString();
    }

    /** Journalise uniquement le type de l'exception : son message peut contenir une URL ou un jeton. */
    static void log(String tag, String where, Throwable t) {
        Log.w(tag, where + " : " + typeOf(t));
    }

    static String typeOf(Throwable t) {
        return t == null ? "Erreur" : t.getClass().getSimpleName();
    }

    /** Resultat du controle de payload : json vide + erreur structuree, ou json valide + error null. */
    static final class Payload {
        final JSONObject json;
        final String error;

        Payload(JSONObject json, String error) {
            this.json = json;
            this.error = error;
        }
    }

    static Payload parsePayload(String raw) {
        if (raw == null) return invalid("Payload absent");
        String s = raw.trim();
        if (s.isEmpty()) return invalid("Payload vide");
        if ("undefined".equals(s) || "[object Object]".equals(s) || "null".equals(s)) {
            return invalid("Payload invalide");
        }
        try {
            JSONObject o = new JSONObject(s);
            if (o == null) return invalid("Payload invalide");
            return new Payload(o, null);
        } catch (Throwable t) {
            return invalid("Payload JSON invalide");
        }
    }

    private static Payload invalid(String message) {
        return new Payload(new JSONObject(), error("INVALID_PAYLOAD", message));
    }
}
