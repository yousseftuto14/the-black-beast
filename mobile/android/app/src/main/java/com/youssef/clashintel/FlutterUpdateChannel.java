package com.youssef.clashintel;

import android.app.Activity;
import android.util.Log;

import org.json.JSONArray;
import org.json.JSONObject;

import java.lang.reflect.Constructor;
import java.lang.reflect.Field;
import java.lang.reflect.InvocationHandler;
import java.lang.reflect.Method;
import java.lang.reflect.Proxy;
import java.util.ArrayList;
import java.util.Iterator;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;

/**
 * Ponts "method channel" Flutter SANS dependance de compilation au SDK Flutter.
 *
 * Les classes io.flutter.* sont resolues par reflection : ce fichier compile dans le
 * projet Android actuel (WebView, sans plugin Flutter) et devient actif des qu'un hote
 * Flutter fournit un BinaryMessenger.
 *
 * Deux contrats sont exposes :
 *  - com.youssef.goldenbeast/update : check / download / progress / install /
 *    permission / openSite -> Map<String,Object> (result.success).
 *  - com.youssef.the_golden_beast/install : canInstallUnknownApps / requestUnknownSources /
 *    getDownloadPath / installApk -> bool ou String (contrat deja utilise par le lot Dart).
 *  getMaintenanceState est disponible sur les deux canaux : Map<String,Object> en lecture seule.
 */
public final class FlutterUpdateChannel {

    private static final String TAG = "GBUpdateChannel";

    public static final String CHANNEL = "com.youssef.goldenbeast/update";
    public static final String INSTALL_CHANNEL = "com.youssef.the_golden_beast/install";

    private static final class Ref {
        final Object channel;
        final Method setHandler;

        Ref(Object channel, Method setHandler) {
            this.channel = channel;
            this.setHandler = setHandler;
        }
    }

    private final List<Ref> refs = new ArrayList<>();

    private FlutterUpdateChannel() { }

    /** Enregistrement explicite depuis un hote Flutter (FlutterActivity / FlutterFragment). */
    public static FlutterUpdateChannel register(Object binaryMessenger, UpdateController api) {
        if (binaryMessenger == null || api == null) return null;
        FlutterUpdateChannel out = new FlutterUpdateChannel();
        boolean update = out.add(binaryMessenger, CHANNEL, false, api);
        boolean install = out.add(binaryMessenger, INSTALL_CHANNEL, true, api);
        if (!update && !install) return null;
        Log.d(TAG, "Canaux Flutter enregistres (update=" + update + ", install=" + install + ")");
        return out;
    }

    /** Appele depuis MainActivity.onCreate : sans getBinaryMessenger(), ne fait rien. */
    public static FlutterUpdateChannel attachIfAvailable(Activity activity, UpdateController api) {
        if (activity == null || api == null) return null;
        try {
            Method getter = activity.getClass().getMethod("getBinaryMessenger");
            Object messenger = getter.invoke(activity);
            if (messenger == null) {
                Log.d(TAG, "Aucun BinaryMessenger (mode WebView)");
                return null;
            }
            return register(messenger, api);
        } catch (NoSuchMethodException e) {
            Log.d(TAG, "Activite WebView : pas de getBinaryMessenger(), canaux ignores");
            return null;
        } catch (Throwable t) {
            Log.w(TAG, "Attachement Flutter ignore : " + BridgeJson.typeOf(t));
            return null;
        }
    }

    public void detach() {
        for (Ref ref : refs) {
            try {
                ref.setHandler.invoke(ref.channel, (Object) null);
            } catch (Throwable t) {
                BridgeJson.log(TAG, "detach", t);
            }
        }
        refs.clear();
    }

    private boolean add(Object messenger, String name, final boolean installContract,
                        final UpdateController api) {
        try {
            Class<?> channelClass = Class.forName("io.flutter.plugin.common.MethodChannel");
            Constructor<?> ctor = null;
            for (Constructor<?> c : channelClass.getConstructors()) {
                Class<?>[] types = c.getParameterTypes();
                if (types.length == 2 && String.class.equals(types[1])
                        && types[0].isInstance(messenger)) {
                    ctor = c;
                    break;
                }
            }
            if (ctor == null) {
                Log.w(TAG, "Constructeur MethodChannel(BinaryMessenger,String) introuvable");
                return false;
            }
            Object ch = ctor.newInstance(messenger, name);

            Class<?> handlerClass = Class.forName("io.flutter.plugin.common.MethodChannel$MethodCallHandler");
            Method set = channelClass.getMethod("setMethodCallHandler", handlerClass);

            // Validation de l'API Flutter attendue avant d'installer le handler.
            Class<?> resultClass = Class.forName("io.flutter.plugin.common.MethodChannel$Result");
            resultClass.getMethod("success", Object.class);
            resultClass.getMethod("notImplemented");
            Class.forName("io.flutter.plugin.common.MethodCall");

            InvocationHandler listener = (proxy, m, args) -> {
                String called = m.getName();
                if ("onMethodCall".equals(called)) {
                    handle(args, api, installContract);
                    return null;
                }
                if ("hashCode".equals(called)) return System.identityHashCode(proxy);
                if ("equals".equals(called)) return proxy == args[0];
                if ("toString".equals(called)) return "GBUpdateChannelHandler";
                return null;
            };
            Object handler = Proxy.newProxyInstance(
                    handlerClass.getClassLoader(), new Class<?>[]{handlerClass}, listener);
            set.invoke(ch, handler);
            refs.add(new Ref(ch, set));
            return true;
        } catch (Throwable t) {
            // Mode WebView : l'absence du SDK Flutter est un fonctionnement normal.
            Log.d(TAG, "Canal " + name + " ignore : " + BridgeJson.typeOf(t));
            return false;
        }
    }

    private static void handle(Object[] args, UpdateController api, boolean installContract) {
        if (args == null || args.length < 2 || args[0] == null || args[1] == null) return;
        Object call = args[0];
        Object result = args[1];
        try {
            Object rawMethod = readMember(call, "method");
            Object rawArguments = readMember(call, "arguments");
            String method = rawMethod == null ? "" : String.valueOf(rawMethod);
            JSONObject params = argumentsToJson(rawArguments);

            if (installContract) {
                handleInstall(method, params, result, api);
                return;
            }
            String response = api.call(method, params.toString());
            Map<String, Object> payload = toMap(response);
            Object code = payload.get("code");
            if ("UNKNOWN_METHOD".equals(code) || "INVALID_METHOD".equals(code)) {
                resultMethod(result, "notImplemented");
            } else {
                resultMethod(result, "success", payload);
            }
        } catch (Throwable t) {
            BridgeJson.log(TAG, "onMethodCall", t);
            try {
                Map<String, Object> error = new LinkedHashMap<>();
                error.put("ok", Boolean.FALSE);
                error.put("error", "Erreur interne (" + BridgeJson.typeOf(t) + ")");
                resultMethod(result, "success", error);
            } catch (Throwable ignored) { }
        }
    }

    /** Contrat Dart existant : retourns primitifs bool / String. */
    private static void handleInstall(String method, JSONObject params, Object result,
                                      UpdateController api) throws Exception {
        if ("canInstallUnknownApps".equals(method)) {
            resultMethod(result, "success", Boolean.valueOf(api.canInstallUnknownApps()));
        } else if ("requestUnknownSources".equals(method)) {
            resultMethod(result, "success", Boolean.valueOf(api.requestUnknownSources()));
        } else if ("getDownloadPath".equals(method)) {
            resultMethod(result, "success", api.getDownloadPath());
        } else if ("installApk".equals(method)) {
            resultMethod(result, "success",
                    Boolean.valueOf(api.installApk(params.optString("path", ""))));
        } else if ("getMaintenanceState".equals(method)) {
            resultMethod(result, "success", toMap(api.getMaintenanceState()));
        } else {
            resultMethod(result, "notImplemented");
        }
    }

    /** Appelle success(Object) ou notImplemented() sur MethodChannel.Result par reflection. */
    private static Object resultMethod(Object result, String name, Object... value) throws Exception {
        Class<?> type = Class.forName("io.flutter.plugin.common.MethodChannel$Result");
        if ("success".equals(name)) {
            return type.getMethod("success", Object.class).invoke(result, value.length > 0 ? value[0] : null);
        }
        return type.getMethod("notImplemented").invoke(result);
    }

    /** MethodCall.method / MethodCall.arguments : champ public ou getter zero-argument. */
    private static Object readMember(Object target, String name) throws Exception {
        try {
            Field f = target.getClass().getField(name);
            return f.get(target);
        } catch (NoSuchFieldException ignored) { }
        try {
            Method m = target.getClass().getMethod(name);
            return m.invoke(target);
        } catch (NoSuchMethodException ignored) { }
        return null;
    }

    /** Arguments StandardMessageCodec (Map/List/String/Number/Boolean) -> JSON. */
    private static JSONObject argumentsToJson(Object raw) {
        if (raw instanceof String) {
            try { return new JSONObject((String) raw); }
            catch (Throwable ignored) { return new JSONObject(); }
        }
        JSONObject out = new JSONObject();
        if (raw instanceof Map<?, ?>) {
            for (Map.Entry<?, ?> e : ((Map<?, ?>) raw).entrySet()) {
                Object value = toJsonValue(e.getValue());
                if (value != null) {
                    try { out.put(String.valueOf(e.getKey()), value); } catch (Throwable ignored) { }
                }
            }
        }
        return out;
    }

    private static Object toJsonValue(Object v) {
        if (v == null) return JSONObject.NULL;
        if (v instanceof String || v instanceof Number || v instanceof Boolean) return v;
        if (v instanceof Map<?, ?>) {
            JSONObject o = new JSONObject();
            for (Map.Entry<?, ?> e : ((Map<?, ?>) v).entrySet()) {
                Object x = toJsonValue(e.getValue());
                if (x != null) {
                    try { o.put(String.valueOf(e.getKey()), x); } catch (Throwable ignored) { }
                }
            }
            return o;
        }
        if (v instanceof Iterable<?>) {
            JSONArray a = new JSONArray();
            for (Object x : (Iterable<?>) v) a.put(toJsonValueOrNull(x));
            return a;
        }
        if (v instanceof Object[]) {
            JSONArray a = new JSONArray();
            for (Object x : (Object[]) v) a.put(toJsonValueOrNull(x));
            return a;
        }
        return null; // types binaires du codec ignores volontairement
    }

    private static Object toJsonValueOrNull(Object v) {
        Object x = toJsonValue(v);
        return x == null ? JSONObject.NULL : x;
    }

    /** JSON natif -> Map<String,Object> consommable par StandardMessageCodec cote Dart. */
    private static Map<String, Object> toMap(String json) {
        Map<String, Object> out = new LinkedHashMap<>();
        try {
            JSONObject o = new JSONObject(json);
            Iterator<String> keys = o.keys();
            while (keys.hasNext()) {
                String k = keys.next();
                out.put(k, fromJson(o.get(k)));
            }
        } catch (Throwable t) {
            out.put("ok", Boolean.FALSE);
            out.put("error", "Réponse native invalide");
        }
        return out;
    }

    private static Object fromJson(Object v) {
        if (v == JSONObject.NULL) return null;
        if (v instanceof JSONObject) return toMap(v.toString());
        if (v instanceof JSONArray) {
            JSONArray a = (JSONArray) v;
            List<Object> l = new ArrayList<>();
            for (int i = 0; i < a.length(); i++) l.add(fromJson(a.opt(i)));
            return l;
        }
        return v;
    }
}
