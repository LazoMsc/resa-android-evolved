package org.resa.evolved;

import android.app.Activity;
import android.content.SharedPreferences;
import android.system.Os;
import android.widget.*;
import org.json.*;
import java.io.*;
import java.util.*;

final class ModPlan {
    static final List<ModPlan> mods = new ArrayList<>();
    File dir;
    String id, name, error = "";
    int priority, state;
    boolean enabled;
    List<String> requires = new ArrayList<>(), conflicts = new ArrayList<>();

    static JSONObject read(File f) throws Exception {
        if (!f.isFile() || f.length() > 262144) throw new IOException("Archivo no valido");
        byte[] data = new byte[(int) f.length()];
        try (DataInputStream in = new DataInputStream(new FileInputStream(f))) {
            in.readFully(data);
        }
        return new JSONObject(new String(data, "UTF-8"));
    }

    static void ids(JSONObject j, String key, List<String> out) throws JSONException {
        if (!j.has(key)) return;
        JSONArray a = j.getJSONArray(key);
        for (int i=0; i<a.length(); i++) {
            if (!(a.get(i) instanceof String)) throw new JSONException(key);
            out.add(a.getString(i));
        }
    }

    ModPlan(File folder, SharedPreferences prefs) {
        dir = folder;
        name = folder.getName();
        id = "legacy:" + name;
        enabled = true;
        try {
            File manifest = new File(folder, "mod.json");
            if (manifest.exists()) {
                JSONObject j = read(manifest);
                if (!Integer.valueOf(1).equals(j.get("schema_version")) ||
                    !Arrays.asList("1.0","2.0").contains(j.optString("modloader_version","2.0")))
                    throw new JSONException("Version incompatible");
                if (!(j.get("id") instanceof String) || !j.getString("id").matches("[a-z0-9][a-z0-9._-]{0,127}"))
                    throw new JSONException("ID invalido");
                id = j.getString("id");
                name = j.getString("name") + " " + j.getString("version") + " / " + j.optString("author","");
                if (j.has("priority") && !(j.get("priority") instanceof Integer) ||
                    j.has("enabled") && !(j.get("enabled") instanceof Boolean))
                    throw new JSONException("priority/enabled");
                priority = j.optInt("priority",0);
                enabled = j.optBoolean("enabled",true);
                ids(j,"dependencies",requires);
                ids(j,"conflicts",conflicts);
                if (j.has("requirements") && !"2.0".equals(j.getJSONObject("requirements").optString("gles_min","2.0")))
                    throw new JSONException("El motor usa GLES 2.0");
            }
            priority = prefs.getInt("priority/"+dir.getName(),priority);
            enabled = prefs.getBoolean("enabled/"+dir.getName(),enabled);
            if (!enabled) error = "Desactivado";
        } catch (Exception e) { error = "mod.json: " + e.getMessage(); }
    }

    boolean resolve(Map<String,ModPlan> index, List<ModPlan> active) {
        if (!error.isEmpty()) return false;
        if (state == 2) return true;
        if (state == 1 || active.size() > 128) {
            error = "Ciclo o cadena demasiado larga";
            return false;
        }
        state = 1;
        active.add(this);
        for (String key : requires) {
            ModPlan dep = index.get(key);
            if (dep == null || !dep.resolve(index,active)) {
                if (error.isEmpty()) error = "Falta dependencia activa " + key;
                break;
            }
        }
        active.remove(active.size()-1);
        state = 2;
        return error.isEmpty();
    }

    void textures(StringBuilder rules) {
        File file = new File(dir,"textures.json");
        if (file.exists()) try {
            JSONObject doc = read(file);
            if (doc.getInt("version") != 1) throw new JSONException("version");
            JSONArray rows = doc.getJSONArray("textures");
            for (int i=0; i<rows.length(); i++) {
                JSONObject row = rows.getJSONObject(i);
                String dict = row.optString("dictionary","");
                String name = row.getString("texture");
                File png = new File(dir,row.getString("replacement")).getCanonicalFile();
                if (!png.getPath().startsWith(dir.getCanonicalPath()+"/") || !png.isFile() ||
                    !png.getName().endsWith(".png") || png.getPath().contains("\n") ||
                    !name.matches("[a-zA-Z0-9_. -]{1,32}") || row.has("material")) continue;
                java.util.zip.CRC32 crc = new java.util.zip.CRC32();
                crc.update(dict.toUpperCase(Locale.ROOT).getBytes("UTF-8"));
                String prefix = dict.isEmpty() ? "*" : Long.toString(crc.getValue() ^ 0xffffffffL);
                rules.append(prefix).append('/').append(name).append('\n').append(png).append('\n');
            }
        } catch (Exception e) { error = "textures.json: "+e.getMessage(); }
        File[] files = new File(dir,"textures/replace").listFiles();
        if (files == null) return;
        Arrays.sort(files);
        for (File png : files) {
            String n = png.getName();
            if (png.isFile() && n.matches("[a-zA-Z0-9_. -]{1,32}\\.png"))
                rules.append("*/").append(n,0,n.length()-4).append('\n').append(png).append('\n');
        }
    }

    static void prepare(Activity a, File root) {
        SharedPreferences prefs = a.getSharedPreferences("modplan",0);
        prepare(root,prefs);
    }

    static void prepare(File root, SharedPreferences prefs) {
        mods.clear();
        File[] dirs = root.listFiles();
        if (dirs == null) dirs = new File[0];
        Map<String,ModPlan> index = new HashMap<>();
        for (File f : dirs) {
            if (!f.isDirectory() || f.getName().matches("(?s)[._].*") || f.getName().contains("\n")) continue;
            ModPlan m = new ModPlan(f,prefs);
            mods.add(m);
            if (m.error.isEmpty()) {
                ModPlan old = index.put(m.id,m);
                if (old != null) old.error = m.error = "ID duplicado";
            }
        }
        Collections.sort(mods, (x,y) -> {
            int n = Integer.compare(y.priority,x.priority);
            if (n == 0) n = x.dir.getName().compareToIgnoreCase(y.dir.getName());
            return n != 0 ? n : x.dir.compareTo(y.dir);
        });
        for (ModPlan m : mods) m.resolve(index,new ArrayList<>());
        Set<String> accepted = new HashSet<>(), excluded = new HashSet<>();
        for (ModPlan m : mods) {
            if (!m.error.isEmpty()) continue;
            if (excluded.contains(m.id) || !Collections.disjoint(accepted,m.conflicts)) {
                m.error = "Conflicto con mod prioritario";
                continue;
            }
            accepted.add(m.id);
            excluded.addAll(m.conflicts);
        }
        for (ModPlan m : mods) m.state = 0;
        StringBuilder order = new StringBuilder(), rules = new StringBuilder();
        for (ModPlan m : mods)
            if (m.resolve(index,new ArrayList<>()) && !prefs.getBoolean("safe",false)) {
                order.append(m.dir.getName()).append('\n');
                m.textures(rules);
            }
        try {
            Os.setenv("RESA_INSPECT",prefs.getBoolean("inspect",false) ? "1" : "",true);
            Os.setenv("RESA_TEXTURES",rules.toString(),true);
            Os.setenv("RESA_MOD_ORDER",order.toString(),true); }
        catch (Exception e) { android.util.Log.e("reSA","ModLoader",e); }
    }

    static void controls(Activity a, LinearLayout list) {
        SharedPreferences prefs = a.getSharedPreferences("modplan",0);
        Button install = new Button(a);
        install.setText("Instalar ZIP");
        install.setOnClickListener(v -> a.startActivityForResult(
            new android.content.Intent(android.content.Intent.ACTION_OPEN_DOCUMENT)
                .addCategory(android.content.Intent.CATEGORY_OPENABLE).setType("application/zip"), ModZip.REQUEST));
        list.addView(install);
        CheckBox safe = new CheckBox(a);
        safe.setText("Modo seguro sin ModLoader (al reiniciar)");
        safe.setChecked(prefs.getBoolean("safe",false));
        safe.setOnCheckedChangeListener((v,on)->prefs.edit().putBoolean("safe",on).apply());
        list.addView(safe);
        CheckBox inspect = new CheckBox(a);
        inspect.setText("Registrar texturas al reiniciar (puede ralentizar la carga)");
        inspect.setChecked(prefs.getBoolean("inspect",false));
        inspect.setOnCheckedChangeListener((v,on)->prefs.edit().putBoolean("inspect",on).apply());
        list.addView(inspect);
        for (ModPlan m : mods) {
            String key = m.dir.getName();
            CheckBox box = new CheckBox(a);
            box.setText(m.name+" / "+m.error+" ["+key+"]");
            box.setChecked(prefs.getBoolean("enabled/"+key,m.enabled));
            box.setOnCheckedChangeListener((v,on)->prefs.edit().putBoolean("enabled/"+key,on).apply());
            list.addView(box);
            Button b = new Button(a);
            b.setText("Prioridad al reiniciar: "+prefs.getInt("priority/"+key,m.priority));
            b.setOnClickListener(v -> {
                EditText field = new EditText(a);
                field.setInputType(4098);
                field.setText(""+prefs.getInt("priority/"+key,m.priority));
                new android.app.AlertDialog.Builder(a).setView(field).setPositiveButton("Guardar",(dialog,i)->{
                    try {
                        int value = Integer.parseInt(field.getText().toString());
                        prefs.edit().putInt("priority/"+key,value).apply();
                        b.setText("Prioridad al reiniciar: "+value);
                    } catch (NumberFormatException ex) { Toast.makeText(a,"Entero invalido",0).show(); }
                }).show();
            });
            list.addView(b);
        }
    }
}
